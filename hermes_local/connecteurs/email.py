"""Connecteur « email » — lecture seule de mails LOCAUX (C20 P3, ADR-0006).

Principes :
- aucune connexion reseau, aucun envoi, aucune ecriture sur les sources ;
- sources acceptees : fichiers .eml et boites .mbox (export local) ;
- permission granulaire « email:lire » verifiee a chaque appel ;
- chaque acces (autorise ou refuse) est journalise via _audit du paquet.

Compatibilite : Python 3.12+
"""

import hashlib
import re
from email import message_from_bytes
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Dict, List

from hermes_local.connecteurs import _audit, verifier_permission

# Separateur mbox : ligne commençant par « From " en debut de ligne.
_SEPARATEUR_MBOX = re.compile(rb"(?m)^From .*$")

_SUFFIXES = {".eml", ".mbox"}


def _lister_sources(dossier: str) -> List[Path]:
    """Retourne les fichiers .eml/.mbox du dossier (ou le fichier lui-meme)."""
    racine = Path(dossier)
    if racine.is_file():
        return [racine] if racine.suffix.lower() in _SUFFIXES else []
    if not racine.is_dir():
        return []
    return sorted(p for p in racine.rglob("*") if p.is_file() and p.suffix.lower() in _SUFFIXES)


def _decouper_mbox(donnees: bytes) -> List[bytes]:
    """Découpe un .mbox en messages bruts (lecture seule, en mémoire)."""
    morceaux = _SEPARATEUR_MBOX.split(donnees)
    # Le premier morceau precede le premier « From » : vide ou artefact, on l'ignore.
    # On retire le saut de ligne résiduel en tête de chaque message (sinon le
    # parseur croit les en-têtes terminés).
    return [m.lstrip(b"\r\n") for m in morceaux[1:] if m.strip()]


def _decoder_entete(valeur: Any) -> str:
    """Décode un en-tête (mots encodés RFC 2047) en texte lisible."""
    if valeur is None:
        return ""
    try:
        return str(make_header(decode_header(str(valeur))))
    except Exception:
        return str(valeur)


def _messages_source(source: Path, racine: Path) -> List[Dict[str, Any]]:
    """Parse une source (.eml ou .mbox) en métadonnées + texte brut."""
    rel = source.relative_to(racine) if source.is_relative_to(racine) else source
    brut = source.read_bytes()
    if source.suffix.lower() == ".mbox":
        bruts = _decouper_mbox(brut)
    else:
        bruts = [brut]
    out = []
    for i, b in enumerate(bruts):
        msg = message_from_bytes(b)
        sujet = _decoder_entete(msg.get("Subject"))
        expediteur = _decoder_entete(msg.get("From"))
        date_brute = str(msg.get("Date", ""))
        try:
            date_iso = parsedate_to_datetime(date_brute).isoformat()
        except (TypeError, ValueError):
            date_iso = date_brute
        if source.suffix.lower() == ".mbox":
            mid = f"{rel.as_posix()}#{i}"
        else:
            mid = rel.as_posix()
        out.append({
            "id": mid,
            "empreinte": hashlib.sha256(b).hexdigest()[:16],
            "expediteur": expediteur,
            "sujet": sujet,
            "date": date_iso,
            "source": str(source),
            "taille": len(b),
            "_brut": b.decode("utf-8", errors="replace"),
        })
    return out


def _scanner(dossier: str, limite: int) -> List[Dict[str, Any]]:
    """Scanne le dossier et retourne les métadonnées de tous les messages."""
    racine = Path(dossier)
    if racine.is_file():
        racine = racine.parent
    messages: List[Dict[str, Any]] = []
    for source in _lister_sources(dossier):
        messages.extend(_messages_source(source, racine))
        if len(messages) >= limite:
            break
    return messages[:limite]


def lister(dossier: str, permissions: List[str], profil: str = "default",
           limite: int = 200) -> List[Dict[str, str]]:
    """Liste les métadonnées des mails locaux du dossier (.eml/.mbox).

    Retourne une liste de dicts : id, expediteur, sujet, date, source, taille.
    """
    if not verifier_permission("email", permissions, profil):
        raise PermissionError("permission requise: email:lire")
    messages = _scanner(dossier, limite)
    _audit("email", "liste", dossier, True, profil)
    return [{k: v for k, v in m.items() if not k.startswith("_")} for m in messages]


def lire(dossier: str, message_id: str, permissions: List[str],
         profil: str = "default") -> str:
    """Retourne le texte brut du message identifié par `message_id`."""
    if not verifier_permission("email", permissions, profil):
        raise PermissionError("permission requise: email:lire")
    for m in _scanner(dossier, limite=10000):
        if m["id"] == message_id:
            _audit("email", "lecture", f"{dossier}::{message_id}", True, profil)
            return m["_brut"]
    _audit("email", "lecture", f"{dossier}::{message_id}", True, profil)
    raise FileNotFoundError(f"message introuvable: {message_id}")
