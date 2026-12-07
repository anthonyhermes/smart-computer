"""Connecteur « navigateur » — lecture seule d'une COPIE locale de l'historique (C20 P3, ADR-0006).

Principes :
- on n'ouvre JAMAIS le fichier live du navigateur : on attend une COPIE locale ;
- la copie SQLite (Chrome/Firefox) est ouverte en mode URI « mode=ro&immutable=1 » :
  aucune ecriture, aucun fichier -wal/-journal cree, aucun verrou pris ;
- aucun acces reseau ;
- permission granulaire « navigateur:lire » verifiee a chaque appel ;
- chaque acces (autorise ou refuse) est journalise via _audit du paquet.

Compatibilite : Python 3.12+
"""

import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List

from hermes_local.connecteurs import _audit, verifier_permission

# Ecart entre l'epoque Chrome (1601-01-01) et l'epoque Unix, en secondes.
_EPOCH_CHROME = 11644473600


def _uri_lecture_seule(chemin: str) -> str:
    """URI SQLite strictement lecture seule + immutable (aucun verrou, aucun journal)."""
    uri = Path(chemin).resolve().as_uri()
    return f"{uri}?mode=ro&immutable=1"


def _convertir_ts(valeur: int, navigateur: str) -> float:
    """Convertit un horodatage Chrome/Firefox (microsecondes) en secondes Unix."""
    if not valeur:
        return 0.0
    if navigateur == "chrome":
        return valeur / 1_000_000 - _EPOCH_CHROME
    return valeur / 1_000_000  # firefox : microsecondes depuis l'epoque Unix


def historique(chemin_sqlite: str, jours: int, permissions: List[str],
               profil: str = "default", limite: int = 1000) -> List[Dict[str, Any]]:
    """Retourne les entrées d'historique (url, titre, ts) des `jours` derniers jours.

    `ts` est exprime en secondes Unix. Le fichier pointe vers une COPIE locale,
    jamais vers la base live du navigateur.
    """
    if not verifier_permission("navigateur", permissions, profil):
        raise PermissionError("permission requise: navigateur:lire")
    p = Path(chemin_sqlite)
    if not p.is_file():
        _audit("navigateur", "historique", chemin_sqlite, True, profil)
        return []
    cutoff = time.time() - max(0, jours) * 86400
    entrees: List[Dict[str, Any]] = []
    # Connexion strictement lecture seule : mode=ro + immutable=1 (aucun journal,
    # aucun verrou, aucune ecriture possible sur la copie).
    conn = sqlite3.connect(_uri_lecture_seule(chemin_sqlite), uri=True)
    try:
        tables = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        if "urls" in tables:  # schema Chrome/Chromium
            lignes = conn.execute(
                "SELECT url, title, last_visit_time FROM urls").fetchall()
            for url, titre, brut in lignes:
                ts = _convertir_ts(brut or 0, "chrome")
                entrees.append({"url": url, "titre": titre or "", "ts": ts})
        elif "moz_places" in tables:  # schema Firefox
            lignes = conn.execute(
                "SELECT url, title, last_visit_date FROM moz_places").fetchall()
            for url, titre, brut in lignes:
                ts = _convertir_ts(brut or 0, "firefox")
                entrees.append({"url": url, "titre": titre or "", "ts": ts})
        else:
            _audit("navigateur", "historique", chemin_sqlite, True, profil)
            return []
    finally:
        conn.close()
    entrees = [e for e in entrees if e["ts"] >= cutoff]
    entrees.sort(key=lambda e: e["ts"], reverse=True)
    _audit("navigateur", "historique", chemin_sqlite, True, profil)
    return entrees[:limite]
