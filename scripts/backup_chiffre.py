#!/usr/bin/env python3
"""backup_chiffre.py — snapshot CHIFFRÉ (GPG AES256) de ~/.hermes_local.

Sécurité :
  - passphrase jamais en argument CLI ni loguée : lue depuis --passphrase-file
    ou env HERMES_BACKUP_PASSPHRASE, et passée à gpg via --passphrase-fd 0
  - chiffrement symétrique AES256 (gpg --symmetric)
  - --verify : déchiffre et vérifie l'intégrité de l'archive (tar lisible)
  - rotation : garde les --keep derniers snapshots (défaut 5)

Usage:
  python scripts/backup_chiffre.py                          # snapshot horodaté
  python scripts/backup_chiffre.py --list                   # liste les snapshots
  python scripts/backup_chiffre.py --verify backup_....gpg  # vérifie un snapshot
  python scripts/backup_chiffre.py --dry-run                # affiche sans écrire
"""
import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = Path(r"C:/Users/antho/.hermes_local")
DEFAULT_DEST = DEFAULT_SOURCE.parent / "_backups_chiffres"


def _passphrase(args) -> str:
    if args.passphrase_file:
        return Path(args.passphrase_file).read_text(encoding="utf-8").strip()
    pw = os.environ.get("HERMES_BACKUP_PASSPHRASE", "")
    if not pw:
        raise RuntimeError("Passphrase requise : --passphrase-file ou env HERMES_BACKUP_PASSPHRASE")
    return pw


def _gpg():
    g = shutil.which("gpg") or shutil.which("gpg.exe")
    if not g:
        raise RuntimeError("gpg introuvable (installer GnuPG)")
    return g


def creer_snapshot(source: Path, dest: Path, pw: str, keep: int, dry_run: bool = False) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    out = dest / f"hermes_local_{ts}.tar.gpg"
    i = 1
    while out.exists():  # deux snapshots la même seconde -> suffixe
        out = dest / f"hermes_local_{ts}_{i}.tar.gpg"
        i += 1
    if dry_run:
        return out
    with tempfile.NamedTemporaryFile(suffix=".tar", delete=False) as tf:
        tar_path = Path(tf.name)
    try:
        with tarfile.open(tar_path, "w:gz") as tar:
            tar.add(source, arcname=source.name)
        r = subprocess.run([_gpg(), "--batch", "--yes", "--symmetric",
                            "--cipher-algo", "AES256", "--passphrase-fd", "0",
                            "-o", str(out), str(tar_path)],
                           input=pw.encode("utf-8"), capture_output=True)
        if r.returncode != 0:
            raise RuntimeError("gpg a échoué : " + r.stderr.decode("utf-8", errors="replace"))
    finally:
        tar_path.unlink(missing_ok=True)
    # rotation
    snaps = sorted(dest.glob("hermes_local_*.tar.gpg"), key=lambda p: p.stat().st_mtime)
    for old in snaps[:-keep] if keep > 0 else []:
        old.unlink()
    return out


def lister_snapshots(dest: Path):
    return sorted(dest.glob("hermes_local_*.tar.gpg"), key=lambda p: p.stat().st_mtime, reverse=True)


def verifier_snapshot(gpg_file: Path, pw: str) -> int:
    """Déchiffre et compte les entrées du tar. Retourne le nb de fichiers (0 si invalide)."""
    r = subprocess.run([_gpg(), "--batch", "--yes", "--decrypt", "--passphrase-fd", "0",
                        str(gpg_file)], input=pw.encode("utf-8"), capture_output=True)
    if r.returncode != 0:
        return 0
    n = 0
    with tarfile.open(fileobj=__import__("io").BytesIO(r.stdout), mode="r:gz") as tar:
        n = sum(1 for _ in tar)
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Snapshot chiffré GPG de ~/.hermes_local")
    ap.add_argument("--source", default=str(DEFAULT_SOURCE))
    ap.add_argument("--dest", default=str(DEFAULT_DEST))
    ap.add_argument("--keep", type=int, default=5, help="Nombre de snapshots conservés (défaut 5)")
    ap.add_argument("--passphrase-file", help="Fichier contenant la passphrase (jamais en CLI)")
    ap.add_argument("--list", action="store_true", help="Lister les snapshots existants")
    ap.add_argument("--verify", metavar="FICHIER_GPG", help="Vérifier (déchiffrer + lire le tar) un snapshot")
    ap.add_argument("--dry-run", action="store_true", help="N'écrit rien, affiche le nom prévu")
    args = ap.parse_args(argv)

    dest = Path(args.dest)
    if args.list:
        for p in lister_snapshots(dest):
            print(f"{p.name}  {round(p.stat().st_size/1e6,1)} Mo  {dt.datetime.fromtimestamp(p.stat().st_mtime):%Y-%m-%d %H:%M}")
        return 0
    pw = _passphrase(args)
    if args.verify:
        n = verifier_snapshot(Path(args.verify), pw)
        print(f"{'OK' if n else 'INVALIDE'} : {n} entrée(s) dans {args.verify}")
        return 0 if n else 1
    out = creer_snapshot(Path(args.source), dest, pw, args.keep, args.dry_run)
    print(("[dry-run] " if args.dry_run else "") + f"snapshot : {out} "
          f"({len(lister_snapshots(dest))} snapshot(s) conservé(s), keep={args.keep})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
