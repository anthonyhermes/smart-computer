"""Connecteurs locaux en LECTURE SEULE (chantier C20, Lot 6, niveau P2).

Principes :
- lecture seule par defaut (aucune ecriture, aucune suppression, aucun envoi)
- permissions granulaires par connecteur ("fichiers:lire", "calendrier:lire")
- journal d'audit de chaque acces (Config.LOGS_DIR/connecteurs.jsonl)
- aucun reseau

Compatibilite : Python 3.12+
"""

import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

PERMISSIONS_REQUISES = {
    "fichiers": "fichiers:lire",
    "calendrier": "calendrier:lire",
    "email": "email:lire",
    "navigateur": "navigateur:lire",
}

# Liste publique des connecteurs lecture seule disponibles (C20 P3, ADR-0006).
CONNECTEURS_DISPONIBLES = ["fichiers", "calendrier", "email", "navigateur"]


def connecteurs_disponibles() -> List[str]:
    """Retourne la liste publique des connecteurs lecture seule disponibles."""
    return list(CONNECTEURS_DISPONIBLES)


def __getattr__(name: str):
    """Re-export paresseux des connecteurs mail/navigateur (évite l'import circulaire)."""
    if name in ("lister_emails", "lire_email"):
        from hermes_local.connecteurs import email as _email
        return _email.lister if name == "lister_emails" else _email.lire
    if name == "historique_navigateur":
        from hermes_local.connecteurs import navigateur as _nav
        return _nav.historique
    raise AttributeError(f"module {__name__!r} sans attribut {name!r}")


def _audit(connecteur: str, action: str, cible: str, autorise: bool, profil: str = "default") -> None:
    from hermes_local.core.config import Config
    entry = {"ts": time.time(), "connecteur": connecteur, "action": action,
             "cible": cible, "autorise": autorise, "profil": profil}
    try:
        Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        with open(Config.LOGS_DIR / "connecteurs.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as e:
        logger.warning("Journal connecteurs illisible (%s)", e)


def verifier_permission(connecteur: str, permissions: List[str], profil: str = "default") -> bool:
    """Verifie la permission granulaire du connecteur. Audit logue (refus inclus)."""
    requis = PERMISSIONS_REQUISES.get(connecteur)
    autorise = requis is not None and requis in permissions
    _audit(connecteur, "permission", requis or "?", autorise, profil)
    return autorise


def lire_fichiers(racine: str, permissions: List[str], profil: str = "default",
                  limite: int = 100) -> List[str]:
    """Connecteur fichiers (lecture seule) : liste les fichiers sous `racine`."""
    if not verifier_permission("fichiers", permissions, profil):
        raise PermissionError(f"permission requise: {PERMISSIONS_REQUISES['fichiers']}")
    root = Path(racine)
    if not root.exists():
        return []
    fichiers = [str(f) for f in sorted(root.rglob("*")) if f.is_file()][:limite]
    _audit("fichiers", "liste", racine, True, profil)
    return fichiers


def lire_calendrier(chemin_ics: str, permissions: List[str], profil: str = "default") -> List[Dict[str, str]]:
    """Connecteur calendrier (lecture seule) : parse les evenements d'un .ics."""
    if not verifier_permission("calendrier", permissions, profil):
        raise PermissionError(f"permission requise: {PERMISSIONS_REQUISES['calendrier']}")
    p = Path(chemin_ics)
    if not p.exists():
        return []
    evenements, courant = [], {}
    for ligne in p.read_text(encoding="utf-8", errors="replace").splitlines():
        ligne = ligne.strip()
        if ligne == "BEGIN:VEVENT":
            courant = {}
        elif ligne == "END:VEVENT":
            evenements.append(courant)
        elif ":" in ligne and courant is not None:
            cle, val = ligne.split(":", 1)
            courant[cle.split(";")[0]] = val
    _audit("calendrier", "lecture", chemin_ics, True, profil)
    return evenements
