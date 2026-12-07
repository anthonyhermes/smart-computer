#!/usr/bin/env python3
"""
Journalisation structuree (chantier C16) : evenements JSONL avec trace_id
et audit chaine (prev / hash).

Un evenement = une ligne JSON dans Config.LOGS_DIR/events.jsonl :
commande, espace, source du modele, duree, taille du contexte, erreur,
session_id, trace_id (propage entre CLI, cache, Ollama et serveur loopback).

Audit chaine (C16) : chaque nouvelle ligne embarque en plus
- "prev" : hash de la ligne precedente du journal (GENESIS pour la 1re ligne,
  sha256 de la ligne brute pour une ancienne ligne non chainee) ;
- "hash" : sha256(prev + contenu), le contenu etant la serialisation JSON
  canonique (cles triees) de l'evenement sans prev/hash.
`verifier_chaine(chemin)` rejoue la chaine et signale la premiere ligne
rompue. Les anciennes lignes sans champ "hash" sont tolerees (retrocompat) :
elles ne cassent pas la chaine, la ligne suivante pointe vers leur hash brut.

Compatibilite : Python 3.12+
"""


import hashlib
import json
import logging
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional, Union

logger = logging.getLogger(__name__)

# Valeur "prev" de la toute premiere ligne d'un journal (pas de ligne precedente)
GENESIS = "0" * 64

# Nom du fichier journal dans Config.LOGS_DIR
EVENTS_FICHIER = "events.jsonl"


def new_trace_id() -> str:
    return uuid.uuid4().hex[:16]


def _serialise(entry: Dict[str, Any]) -> str:
    """Serialisation JSON canonique (cles triees) utilisee pour le hash."""
    return json.dumps(entry, ensure_ascii=False, default=str, sort_keys=True)


def _hash_contenu(prev: str, contenu: str) -> str:
    """hash d'une ligne = sha256(prev + contenu)."""
    return hashlib.sha256((prev + contenu).encode("utf-8")).hexdigest()


def _hash_ligne_brute(ligne: str) -> str:
    """Hash de secours d'une ligne ancienne non chainee (sans champ "hash")."""
    return hashlib.sha256(ligne.rstrip("\r\n").encode("utf-8")).hexdigest()


def _dernier_prev(chemin: Path) -> str:
    """Valeur "prev" pour la prochaine ligne : hash de la derniere ligne du
    journal (son champ "hash" si la ligne est chainee, sinon sha256 de la
    ligne brute). GENESIS si le fichier est absent, vide ou illisible."""
    try:
        with open(chemin, "rb") as f:
            f.seek(0, 2)
            taille = f.tell()
            fenetre = min(taille, 65536)  # la derniere ligne tient dans 64 Ko
            f.seek(taille - fenetre)
            bloc = f.read().decode("utf-8", errors="replace")
    except OSError:
        return GENESIS
    lignes = [l for l in bloc.splitlines() if l.strip()]
    if not lignes:
        return GENESIS
    derniere = lignes[-1]
    try:
        entry = json.loads(derniere)
        if isinstance(entry, dict) and entry.get("hash"):
            return str(entry["hash"])
    except ValueError:
        pass
    return _hash_ligne_brute(derniere)


def log_event(trace_id: Optional[str] = None, **fields: Any) -> str:
    """Ecrit un evenement structure chaine (prev + hash). Retourne le trace_id utilise.

    Retrocompat : signature inchangee pour l'appelant ; seules les lignes
    ecrites gagnent les champs "prev" et "hash".
    """
    from hermes_local.core.config import Config
    trace_id = trace_id or new_trace_id()
    entry: Dict[str, Any] = {"ts": time.time(), "trace_id": trace_id}
    entry.update(fields)
    try:
        Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        chemin = Config.LOGS_DIR / EVENTS_FICHIER
        prev = _dernier_prev(chemin)
        contenu = _serialise(entry)
        entry["prev"] = prev
        entry["hash"] = _hash_contenu(prev, contenu)
        with open(chemin, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
    except OSError as e:
        logger.warning("Journal events illisible (%s)", e)
    return trace_id


def verifier_chaine(chemin: Union[str, Path]) -> Dict[str, Any]:
    """Verifie l'integrite de la chaine d'audit d'un journal JSONL.

    Retourne {"ok": bool, "lignes": int, "rompue_a": Optional[int]} :
    "lignes" = nombre total de lignes du fichier, "rompue_a" = numero (1-based) de la
    premiere ligne dont prev/hash ne correspond pas (None si chaine intacte,
    0 si le fichier est illisible). Les lignes anciennes sans "hash" sont
    tolerees et ne rompent pas la chaine.
    """
    chemin = Path(chemin)
    resultat: Dict[str, Any] = {"ok": True, "lignes": 0, "rompue_a": None}
    try:
        texte = chemin.read_text(encoding="utf-8")
    except OSError as e:
        resultat.update(ok=False, rompue_a=0, erreur=str(e))
        return resultat
    lignes = [l for l in texte.splitlines() if l.strip()]
    resultat["lignes"] = len(lignes)
    prev_attendu = GENESIS
    for i, ligne in enumerate(lignes, start=1):
        try:
            entry = json.loads(ligne)
        except ValueError:
            resultat.update(ok=False, rompue_a=i)
            return resultat
        if not isinstance(entry, dict):
            resultat.update(ok=False, rompue_a=i)
            return resultat
        if "hash" in entry:
            contenu = _serialise({k: v for k, v in entry.items() if k not in ("prev", "hash")})
            hash_attendu = _hash_contenu(str(entry.get("prev", "")), contenu)
            if entry.get("prev") != prev_attendu or entry.get("hash") != hash_attendu:
                resultat.update(ok=False, rompue_a=i)
                return resultat
            prev_attendu = str(entry["hash"])
        else:
            # Ligne legacy non chainee : toleree ; la suivante doit pointer
            # vers le hash brut de cette ligne.
            prev_attendu = _hash_ligne_brute(ligne)
    return resultat
