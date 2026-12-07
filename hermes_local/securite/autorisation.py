#!/usr/bin/env python3
"""
Couche d'autorisation des actions (chantier C3).

Principe : une reponse LLM est une DONNEE, jamais une instruction. Aucune action
(ecriture, suppression, envoi externe, commande, modification de config) ne peut
etre executee sans autorisation explicite cote executeur, independamment de ce que
decide le modele.

Niveaux :
  - "lecture"   : toujours autorise
  - "ecriture"  : exige une confirmation humaine explicite (confirmed=True)
  - "sensible"  : confirmation requise + interdit si contexte sensible ou local-only

Chaque decision est journalisee (JSONL, Config.LOGS_DIR/autorisations.jsonl).

Compatibilite : Python 3.12+
"""

import json
import logging
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

NIVEAU_LECTURE = "lecture"
NIVEAU_ECRITURE = "ecriture"
NIVEAU_SENSIBLE = "sensible"

# Actions declarees et leur niveau par defaut (surchargeable par contexte)
ACTIONS_PAR_DEFAUT = {
    "taches/done": NIVEAU_ECRITURE,
    "skills/run": NIVEAU_ECRITURE,
    "fichier/ecrire": NIVEAU_ECRITURE,
    "fichier/supprimer": NIVEAU_SENSIBLE,
    "api/externe": NIVEAU_SENSIBLE,
    "config/modifier": NIVEAU_SENSIBLE,
    "sandbox/executer": NIVEAU_SENSIBLE,
    "kb/ask": NIVEAU_LECTURE,
    "kb/search": NIVEAU_LECTURE,
    "chat": NIVEAU_LECTURE,
}


class AutorisationError(Exception):
    """Action refusee par la politique d'autorisation."""


class ActionPolicy:
    def __init__(self, journal: Optional[Path] = None):
        from hermes_local.core.config import Config
        self.journal = Path(journal) if journal else Config.LOGS_DIR / "autorisations.jsonl"

    def niveau(self, action: str) -> str:
        return ACTIONS_PAR_DEFAUT.get(action, NIVEAU_SENSIBLE)  # inconnu = sensible

    def _log(self, action: str, niveau: str, autorise: bool, contexte: str, source: str) -> None:
        try:
            self.journal.parent.mkdir(parents=True, exist_ok=True)
            with open(self.journal, "a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "ts": time.time(), "action": action, "niveau": niveau,
                    "autorise": autorise, "contexte": contexte, "source": source,
                }, ensure_ascii=False) + "\n")
        except OSError as e:
            logger.warning("Journal autorisations illisible (%s)", e)

    def check(self, action: str, contexte: str = "pro",
              confirmed: bool = False, source: str = "humain",
              local_only: bool = False) -> bool:
        """Retourne True si l'action est autorisee, leve AutorisationError sinon."""
        niveau = self.niveau(action)
        autorise = False
        if niveau == NIVEAU_LECTURE:
            autorise = True
        elif niveau == NIVEAU_ECRITURE:
            autorise = bool(confirmed)
        elif niveau == NIVEAU_SENSIBLE:
            autorise = bool(confirmed) and not local_only and contexte != "prive"
        self._log(action, niveau, autorise, contexte, source)
        if not autorise:
            raise AutorisationError(
                f"Action '{action}' refusee (niveau {niveau}, contexte {contexte}) : "
                "confirmation humaine explicite requise cote executeur."
            )
        return True


policy = ActionPolicy()


def check_action(action: str, **kwargs) -> bool:
    return policy.check(action, **kwargs)
