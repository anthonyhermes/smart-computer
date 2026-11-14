"""
Lecture de mails locaux (Hermes Local, espace pro).

Parse des fichiers .eml (stdlib email) et des boîtes mbox (stdlib mailbox),
sans aucun accès réseau : résumé par l'IA locale et extraction d'actions
(vers le gestionnaire de tâches).

Compatibilité : Python 3.12+
"""

import email
import logging
import mailbox
from email import policy
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.ia_local import ia_manager

logger = logging.getLogger(__name__)


def _corps_texte(msg) -> str:
    """Extrait le corps texte d'un message email (text/plain préféré)."""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and part.get_content_disposition() != "attachment":
                try:
                    return part.get_content()
                except Exception:
                    payload = part.get_payload(decode=True)
                    if payload:
                        return payload.decode(part.get_content_charset() or "utf-8", errors="ignore")
        return ""
    try:
        return msg.get_content()
    except Exception:
        payload = msg.get_payload(decode=True)
        if payload:
            return payload.decode(msg.get_content_charset() or "utf-8", errors="ignore")
        return str(msg.get_payload() or "")


def _msg_to_dict(msg) -> Dict[str, Any]:
    return {
        "sujet": str(msg.get("Subject", "")),
        "de": str(msg.get("From", "")),
        "a": str(msg.get("To", "")),
        "date": str(msg.get("Date", "")),
        "corps": _corps_texte(msg)
    }


def lire_eml(path) -> Dict[str, Any]:
    """Lit un fichier .eml."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    with path.open("rb") as f:
        msg = email.message_from_binary_file(f, policy=policy.default)
    return _msg_to_dict(msg)


def lire_mbox(path) -> List[Dict[str, Any]]:
    """Lit une boîte mbox locale."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    box = mailbox.mbox(str(path))
    return [_msg_to_dict(m) for m in box]


def resumer_mail(path, extraire_actions: bool = True,
                 task_manager=None) -> Dict[str, Any]:
    """
    Résume un mail local (IA locale) et extrait éventuellement les actions
    dans le gestionnaire de tâches.
    """
    infos = lire_eml(path)
    texte = f"De : {infos['de']}\nSujet : {infos['sujet']}\n\n{infos['corps'][:6000]}"
    resume, source = ia_manager.generate(
        "Résume ce mail en 3 phrases maximum et liste les actions/demandes "
        "explicites s'il y en a.\n\n" + texte,
        temperature=0.2
    )
    actions = []
    if extraire_actions and infos["corps"].strip():
        from hermes_local.espaces.taches import TaskManager
        tm = task_manager or TaskManager()
        actions = [t.to_dict() for t in tm.extract_from_text(infos["corps"][:4000])]
    return {
        "fichier": str(path),
        "sujet": infos["sujet"],
        "de": infos["de"],
        "date": infos["date"],
        "resume": resume,
        "source": source,
        "actions": actions
    }
