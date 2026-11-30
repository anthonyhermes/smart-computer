#!/usr/bin/env python3
"""gen_releases.py — génère docs/RELEASES.md depuis l'historique git local.

Lecture seule sur le dépôt (git log) ; écrit uniquement le fichier de sortie.
Regroupe les commits par date (décroissant) au format court.

Usage:
  python scripts/gen_releases.py                     # docs/RELEASES.md (50 derniers commits)
  python scripts/gen_releases.py --max 100 --out docs/RELEASES.md
  python scripts/gen_releases.py --repo /chemin --out /tmp/R.md     # dépôt externe (tests)
"""
import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def lire_commits(repo: Path, max_commits: int):
    """Retourne [(date_iso, hash_court, sujet)] via git log (lecture seule)."""
    r = subprocess.run(
        ["git", "-C", str(repo), "-c", "i18n.logOutputEncoding=utf-8", "log",
         f"--max-count={max_commits}", '--pretty=format:%h|%ad|%s', "--date=short"],
        capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git log a échoué : {r.stderr.decode('utf-8', errors='replace').strip()}")
    commits = []
    for line in r.stdout.decode("utf-8", errors="replace").splitlines():
        if "|" not in line:
            continue
        h, d, s = line.split("|", 2)
        commits.append((d.strip(), h.strip(), s.strip()))
    return commits


def generer_markdown(commits, date_gen: str) -> str:
    par_date = {}
    for d, h, s in commits:
        par_date.setdefault(d, []).append((h, s))
    lignes = [
        "# Release notes — smart-computer (hermes-local)",
        "",
        f"Généré automatiquement le {date_gen} depuis `git log` (lecture seule, aucun commit créé).",
        "",
    ]
    for d in sorted(par_date, reverse=True):
        lignes.append(f"## {d}")
        lignes.append("")
        for h, s in par_date[d]:
            lignes.append(f"- `{h}` {s}")
        lignes.append("")
    return "\n".join(lignes)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Génère RELEASES.md depuis git log")
    ap.add_argument("--repo", default=str(ROOT), help="Dépôt git source (défaut: ce dépôt)")
    ap.add_argument("--out", default=str(ROOT / "docs" / "RELEASES.md"))
    ap.add_argument("--max", type=int, default=50, help="Nombre max de commits (défaut 50)")
    args = ap.parse_args(argv)

    commits = lire_commits(Path(args.repo), args.max)
    md = generer_markdown(commits, dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(f"{len(commits)} commits -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
