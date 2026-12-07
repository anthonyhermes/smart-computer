#!/usr/bin/env python3
"""
Journalisation structuree (chantier C16) : evenements JSONL avec trace_id.

Un evenement = une ligne JSON dans Config.LOGS_DIR/events.jsonl :
commande, espace, source du modele, duree, taille du contexte, erreur,
session_id, trace_id (propage entre CLI, cache, Ollama et serveur loopback).

Compatibilite : Python 3.12+
"""

import json
import logging
import time
import uuid
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def new_trace_id() -> str:
    return uuid.uuid4().hex[:16]


def log_event(trace_id: Optional[str] = None, **fields: Any) -> str:
    """Ecrit un evenement structure. Retourne le trace_id utilise."""
    from hermes_local.core.config import Config
    trace_id = trace_id or new_trace_id()
    entry: Dict[str, Any] = {"ts": time.time(), "trace_id": trace_id}
    entry.update(fields)
    try:
        Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        with open(Config.LOGS_DIR / "events.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
    except OSError as e:
        logger.warning("Journal events illisible (%s)", e)
    return trace_id
