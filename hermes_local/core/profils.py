"""
Profils multi-utilisateurs locaux (C20 P3, ADR-0006).

Chaque profil est un sous-dossier de <BASE_DIR racine>/profils/<nom>/ avec :
- sa PROPRE clé maître Fernet (`.master_key`, chmod 600), générée
  explicitement à la création : elle ne passe JAMAIS par la variable
  d'environnement HERMES_MASTER_KEY, qui serait sinon partagée entre tous
  les profils (aucune isolation) ;
- le dossier du profil verrouillé en 0700 (POSIX) ;
- un journal d'audit partagé `profils.jsonl` (chmod 600) à la racine de
  `profils/` : chaque création / activation y est journalisée (horodatée).

Le profil actif est résolu par `Config.profil_actif()` : variable
d'environnement HERMES_PROFIL (prioritaire) puis fichier
<racine>/profils/actif.json (écrit par `utiliser_profil` / `cli.py profil use`).
Quand un profil est actif, `Config.BASE_DIR` pointe vers `profils/<nom>`
(voir core/config.py) : cache, KB, espaces, sessions, clé maître... sont
alors strictement isolés par profil.

Exemple :
    from hermes_local.core.profils import creer_profil, utiliser_profil
    creer_profil("alice")        # crée <racine>/profils/alice + sa clé maître
    utiliser_profil("alice")     # écrit <racine>/profils/actif.json

Compatibilité : Python 3.12+
"""

import json
import logging
import os
import stat
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config, nom_profil_valide

logger = logging.getLogger(__name__)

AUDIT_FILE = "profils.jsonl"      # journal d'audit partagé (à la racine de profils/)
ACTIF_FILE = "actif.json"         # profil actif (écrit par utiliser_profil)
MASTER_KEY_NAME = ".master_key"   # clé maître dédiée à CHAQUE profil


class ProfilError(Exception):
    """Erreur de gestion des profils (nom invalide, profil existant/introuvable...)."""


def _racine(base_dir: Optional[Any] = None) -> Path:
    """Racine des données HORS profil actif (BASE_DIR_RACINE par défaut)."""
    if base_dir is not None:
        return Path(base_dir)
    return Path(Config.BASE_DIR_RACINE)


def _profils_dir(base_dir: Optional[Any] = None) -> Path:
    """Dossier registre des profils : <racine>/profils (toujours à la racine)."""
    return _racine(base_dir) / "profils"


def _audit_file(base_dir: Optional[Any] = None) -> Path:
    return _profils_dir(base_dir) / AUDIT_FILE


def _actif_file(base_dir: Optional[Any] = None) -> Path:
    return _profils_dir(base_dir) / ACTIF_FILE


def _journaliser(action: str, profil: Optional[str] = None,
                 detail: str = "", base_dir: Optional[Any] = None) -> None:
    """Ajoute une ligne horodatée au journal d'audit profils.jsonl (chmod 600)."""
    f = _audit_file(base_dir)
    f.parent.mkdir(parents=True, exist_ok=True)
    entree = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "profil": profil,
        "detail": detail,
    }
    with f.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entree, ensure_ascii=False) + "\n")
    f.chmod(stat.S_IRUSR | stat.S_IWUSR)  # 600 : le journal n'est lisible que par le propriétaire


def creer_profil(nom: str, base_dir: Optional[Any] = None) -> Dict[str, Any]:
    """Crée un profil : dossier 0700 + clé maître dédiée 0600 + ligne d'audit.

    Lève ProfilError si le nom est invalide ou si le profil existe déjà.
    """
    if not nom_profil_valide(nom):
        raise ProfilError(
            f"Nom de profil invalide : {nom!r} "
            "(1-64 caractères : lettres, chiffres, '.', '_', '-', sans chemin)"
        )
    pdir = _profils_dir(base_dir)
    dossier = pdir / nom
    if dossier.exists():
        raise ProfilError(f"Le profil '{nom}' existe déjà ({dossier})")
    pdir.mkdir(parents=True, exist_ok=True)
    if os.name == "posix":
        pdir.chmod(0o700)  # le registre des profils n'est listable que par le propriétaire
    dossier.mkdir(parents=True)
    if os.name == "posix":
        dossier.chmod(0o700)
    # Clé maître PROPRE au profil : générée explicitement ici, jamais lue
    # depuis HERMES_MASTER_KEY (qui serait commune à tous les profils).
    from hermes_local.securite.crypto import LocalCrypto
    cle = LocalCrypto.generate_key()
    key_file = dossier / MASTER_KEY_NAME
    key_file.write_text(cle + "\n", encoding="ascii")
    key_file.chmod(stat.S_IRUSR | stat.S_IWUSR)  # 600
    LocalCrypto(key=cle, key_file=key_file)  # valide le format de la clé
    logger.info("Profil créé : %s (clé maître dédiée %s)", dossier, key_file)
    _journaliser("creer", profil=nom, detail=str(dossier), base_dir=base_dir)
    return {"nom": nom, "dossier": str(dossier), "master_key_file": str(key_file)}


def lister_profils(base_dir: Optional[Any] = None) -> List[Dict[str, Any]]:
    """Liste les profils existants, avec le drapeau 'actif' sur le profil courant."""
    pdir = _profils_dir(base_dir)
    actif = profil_actif(base_dir=base_dir)
    profils: List[Dict[str, Any]] = []
    if pdir.is_dir():
        for d in sorted(pdir.iterdir()):
            if d.is_dir() and nom_profil_valide(d.name):
                key_file = d / MASTER_KEY_NAME
                profils.append({
                    "nom": d.name,
                    "dossier": str(d),
                    "actif": d.name == actif,
                    "master_key_file": str(key_file),
                    "a_master_key": key_file.exists(),
                })
    return profils


def utiliser_profil(nom: str, base_dir: Optional[Any] = None) -> Dict[str, Any]:
    """Active un profil : écrit <racine>/profils/actif.json (0600) + audit.

    Au prochain lancement, Config.BASE_DIR pointera vers ce profil.
    HERMES_PROFIL reste prioritaire sur ce fichier.
    """
    if not nom_profil_valide(nom):
        raise ProfilError(f"Nom de profil invalide : {nom!r}")
    dossier = _profils_dir(base_dir) / nom
    if not dossier.is_dir():
        raise ProfilError(
            f"Profil '{nom}' introuvable ({dossier}) : "
            f"créez-le d'abord avec `profil add {nom}`"
        )
    pdir = _profils_dir(base_dir)
    pdir.mkdir(parents=True, exist_ok=True)
    actif = _actif_file(base_dir)
    actif.write_text(
        json.dumps({
            "profil": nom,
            "ts": datetime.now(timezone.utc).isoformat(),
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    actif.chmod(stat.S_IRUSR | stat.S_IWUSR)  # 600
    logger.info("Profil actif : %s (%s)", nom, dossier)
    _journaliser("utiliser", profil=nom, detail=str(dossier), base_dir=base_dir)
    return {"profil": nom, "dossier": str(dossier)}


def profil_actif(base_dir: Optional[Any] = None) -> Optional[str]:
    """Nom du profil actif : HERMES_PROFIL (env, prioritaire) > actif.json. None si aucun."""
    env = os.environ.get("HERMES_PROFIL", "").strip()
    if env:
        return env or None
    try:
        data = json.loads(_actif_file(base_dir).read_text(encoding="utf-8"))
        nom = data.get("profil")
    except (OSError, ValueError):
        return None
    return nom if nom_profil_valide(nom) else None


def lire_audit(base_dir: Optional[Any] = None, limite: Optional[int] = None) -> List[Dict[str, Any]]:
    """Relit le journal d'audit profils.jsonl (liste de lignes JSON, ordre chronologique)."""
    f = _audit_file(base_dir)
    if not f.exists():
        return []
    lignes = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    if limite is not None:
        lignes = lignes[-limite:]
    return lignes
