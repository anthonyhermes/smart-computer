"""
Sauvegarde chiffrée de Hermes Local.

`backup()` copie tout Config.BASE_DIR (~/.hermes_local) dans un dossier
de sauvegarde daté : chaque fichier est chiffré octet par octet (Fernet,
clé maître locale) + manifeste JSON avec hash SHA-256 du clair.
`restore()` déchiffre une sauvegarde vers une destination.

Rien ne quitte la machine ; la clé maître reste locale.

Compatibilité : Python 3.12+
"""

import hashlib
import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from hermes_local.core.config import Config
from hermes_local.securite.crypto import LocalCrypto, CryptoError

logger = logging.getLogger(__name__)

DEFAULT_SRC = Config.BASE_DIR
DEFAULT_DEST_ROOT = Config.BACKUP_DIR
MANIFEST = "manifest.json"
# Matériel de clé JAMAIS embarqué dans une sauvegarde : la clé maître et le
# token API restent séparés des données (vol de disque/backup = données
# illisibles). À sauvegarder séparément (keyring OS, support externe).
EXCLUSIONS = {".master_key", ".master_key.old.enc", ".api_token"}


def _hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def backup(src: Optional[Union[str, Path]] = None,
           dest: Optional[Union[str, Path]] = None,
           crypto: Optional[LocalCrypto] = None) -> Dict[str, Any]:
    """
    Sauvegarde chiffrée de `src` (défaut : Config.BASE_DIR) vers
    `dest` (défaut : Config.BACKUP_DIR/<timestamp>) ou un dossier choisi.
    Retourne {dossier, fichiers, taille_octets, date}.
    """
    src = Path(src or DEFAULT_SRC)
    if not src.exists():
        raise FileNotFoundError(f"Source introuvable : {src}")
    crypto = crypto or LocalCrypto()
    if dest is None:
        dest = Path(DEFAULT_DEST_ROOT) / datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)

    manifest: List[Dict[str, Any]] = []
    exclusions: List[str] = []
    taille = 0
    for f in sorted(src.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(src)
        if f.name in EXCLUSIONS:
            exclusions.append(rel.as_posix())
            continue
        data = f.read_bytes()
        chiffre = crypto.encrypt_bytes(data)
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        (dest / rel).write_bytes(chiffre)
        (dest / rel).chmod(0o600)
        manifest.append({
            "src": str(rel),
            "sha256_clair": _hash(data),
            "taille": len(data)
        })
        taille += len(data)

    meta = {
        "version": 1,
        "date": datetime.now().isoformat(timespec="seconds"),
        "source": str(src),
        "fichiers": manifest,
        "exclusions": exclusions,
        "note_exclusions": "clés/tokens jamais embarqués : à sauvegarder séparément",
    }
    # Lot 8d (C6 finition) : les preuves de suppression (logs/suppressions.jsonl,
    # hash chaînés, jamais de contenu) sont incluses dans le manifeste, et les
    # documents supprimés de la KB avec une preuve complète sont listés comme
    # exclus du magasin vectoriel sauvegardé.
    try:
        from hermes_local.systeme.suppression import (
            SUPPRESSIONS_FICHIER, lire_preuves, verifier_fichier_suppressions,
        )
        chemin_sup = src / "logs" / SUPPRESSIONS_FICHIER
        if not chemin_sup.exists():
            chemin_sup = Config.LOGS_DIR / SUPPRESSIONS_FICHIER
        if chemin_sup.exists():
            preuves = lire_preuves(chemin_sup)
            try:
                rel_sup = chemin_sup.relative_to(src).as_posix()
            except ValueError:
                rel_sup = str(chemin_sup)
            docs_supprimes = sorted({
                p.get("quoi", {}).get("doc_id")
                for p in preuves
                if isinstance(p.get("quoi"), dict)
                and p["quoi"].get("type") == "kb_document"
                and p["quoi"].get("doc_id")
                and all(st.get("supprime") for st in p.get("stores", []))
            })
            meta["suppressions"] = {
                "fichier": rel_sup,
                "nombre": len(preuves),
                "verification": verifier_fichier_suppressions(chemin_sup),
                "docs_supprimes": docs_supprimes,
                "preuves": preuves,
            }
        else:
            meta["suppressions"] = {
                "fichier": None, "nombre": 0, "docs_supprimes": [], "preuves": [],
                "verification": {"ok": True, "lignes": 0, "rompue_a": None},
            }
    except Exception as e:
        meta["suppressions"] = {"erreur": str(e)}
    (dest / MANIFEST).write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"dossier": str(dest), "fichiers": len(manifest), "taille_octets": taille,
            "date": meta["date"]}


def list_backups(dest_root: Optional[Union[str, Path]] = None) -> List[Dict[str, Any]]:
    """Liste les sauvegardes disponibles (dossiers avec manifest.json)."""
    root = Path(dest_root or DEFAULT_DEST_ROOT)
    if not root.exists():
        return []
    out = []
    for d in sorted(root.iterdir()):
        if d.is_dir() and (d / MANIFEST).exists():
            try:
                meta = json.loads((d / MANIFEST).read_text(encoding="utf-8"))
                out.append({"dossier": str(d), "date": meta.get("date", ""),
                            "fichiers": len(meta.get("fichiers", []))})
            except (json.JSONDecodeError, OSError):
                continue
    return out


def restore(backup_dir: Union[str, Path],
            target: Optional[Union[str, Path]] = None,
            crypto: Optional[LocalCrypto] = None,
            verifier: bool = True) -> Dict[str, Any]:
    """
    Restaure une sauvegarde chiffrée vers `target` (défaut : Config.BASE_DIR).
    Vérifie le hash SHA-256 de chaque fichier déchiffré si verifier=True.
    """
    backup_dir = Path(backup_dir)
    manifest_path = backup_dir / MANIFEST
    if not manifest_path.exists():
        raise FileNotFoundError(f"Pas de {MANIFEST} dans {backup_dir}")
    meta = json.loads(manifest_path.read_text(encoding="utf-8"))
    crypto = crypto or LocalCrypto()
    target = Path(target or DEFAULT_SRC)
    target.mkdir(parents=True, exist_ok=True)

    restaures, erreurs = 0, []
    for item in meta.get("fichiers", []):
        src_enc = backup_dir / item["src"]
        if not src_enc.exists():
            erreurs.append(f"manquant : {item['src']}")
            continue
        try:
            clair = crypto.decrypt_bytes(src_enc.read_bytes())
        except CryptoError as e:
            erreurs.append(f"{item['src']} : {e}")
            continue
        if verifier and _hash(clair) != item.get("sha256_clair"):
            erreurs.append(f"{item['src']} : hash SHA-256 invalide, ignoré")
            continue
        dst = target / item["src"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(clair)
        restaures += 1
    return {"cible": str(target), "restaures": restaures, "erreurs": erreurs}


def verify_backup(backup_dir: Union[str, Path],
                  crypto: Optional[LocalCrypto] = None) -> Dict[str, Any]:
    """C5 : vérification par restauration à blanc dans un répertoire temporaire.

    Déchiffre chaque fichier, compare le hash SHA-256 du manifeste, détruit le
    temporaire. N'écrit jamais dans la cible réelle.
    """
    import tempfile
    backup_dir = Path(backup_dir)
    with tempfile.TemporaryDirectory(prefix="hermes_verify_") as tmp:
        res = restore(backup_dir, target=tmp, crypto=crypto, verifier=True)
    return {
        "dossier": str(backup_dir),
        "ok": not res["erreurs"],
        "verifies": res["restaures"],
        "erreurs": res["erreurs"],
    }


def supprimer_backup(backup_dir: Union[str, Path]) -> bool:
    """Supprime un dossier de sauvegarde (avec son manifest)."""
    backup_dir = Path(backup_dir)
    if not (backup_dir / MANIFEST).exists():
        return False
    shutil.rmtree(backup_dir)
    return True
