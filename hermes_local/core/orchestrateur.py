#!/usr/bin/env python3
"""
Orchestrateur central (chantier C12, Lot 5).

Hybride : l'IA comprend et organise la demande, le Python calcule et execute.
Cinq composants : planificateur, routeur, executeur, verificateur, superviseur.

Niveaux d'autonomie (autorisation imposee cote executeur via ActionPolicy, C3) :
  1 - autonome   : lecture, calculs, syntheses
  2 - supervise  : creation/modification de documents, classement (confirmation)
  3 - validation : suppression, envoi externe, config, code non approuve

Par defaut, toute mission est en DRY-RUN (aucune action executee).

Compatibilite : Python 3.12+
"""

import json
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from hermes_local.securite.autorisation import ActionPolicy, AutorisationError, policy as _policy

logger = logging.getLogger(__name__)

NIVEAU_AUTONOME = 1
NIVEAU_SUPERVISE = 2
NIVEAU_VALIDATION = 3

# action -> niveau requis
NIVEAUX_ACTIONS = {
    "lire": NIVEAU_AUTONOME,
    "calculer": NIVEAU_AUTONOME,
    "synthetiser": NIVEAU_AUTONOME,
    "rechercher": NIVEAU_AUTONOME,
    "rediger": NIVEAU_SUPERVISE,
    "classer": NIVEAU_SUPERVISE,
    "modifier_projet": NIVEAU_SUPERVISE,
    "supprimer": NIVEAU_VALIDATION,
    "envoyer": NIVEAU_VALIDATION,
    "api_externe": NIVEAU_VALIDATION,
    "executer_code": NIVEAU_VALIDATION,
}


@dataclass
class Etape:
    action: str
    description: str
    params: Dict[str, Any] = field(default_factory=dict)
    niveau: int = NIVEAU_AUTONOME


@dataclass
class RapportMission:
    demande: str
    etapes: List[Dict[str, Any]]
    dry_run: bool
    ok: bool
    erreurs: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {"demande": self.demande, "dry_run": self.dry_run, "ok": self.ok,
                "etapes": self.etapes, "erreurs": self.erreurs}


class Orchestrateur:
    """Planifie et execute une mission en respectant les niveaux d'autonomie."""

    def __init__(self, policy: Optional[ActionPolicy] = None,
                 handlers: Optional[Dict[str, Callable]] = None):
        self.policy = policy or _policy
        # handlers : action -> callable(params) -> resultat (lecture seule par defaut)
        self.handlers = handlers or {}

    def niveau_requis(self, action: str) -> int:
        return NIVEAUX_ACTIONS.get(action, NIVEAU_VALIDATION)

    def planifier(self, demande: str) -> List[Etape]:
        """Decompose la demande en etapes. Hybride : LLM si dispo, sinon heuristique."""
        try:
            from hermes_local.core.ia_local import ia_manager
            prompt = (
                "Décompose cette demande en étapes courtes. Actions possibles: "
                + ", ".join(sorted(NIVEAUX_ACTIONS))
                + ". Réponds UNIQUEMENT en JSON: [{\"action\": ..., \"description\": ...}]\n"
                + f"Demande: {demande}"
            )
            rep, src = ia_manager.generate(prompt, use_cache=True)
            if rep and src != "unavailable":
                try:
                    data = json.loads(rep[rep.index("["):rep.rindex("]") + 1])
                    return [Etape(action=e["action"], description=e.get("description", ""),
                                  niveau=self.niveau_requis(e["action"]))
                            for e in data if isinstance(e, dict) and "action" in e]
                except (ValueError, IndexError):
                    pass
        except Exception:
            pass
        # repli deterministe : une lecture + une synthese
        return [Etape("rechercher", f"Rechercher dans les documents autorisés: {demande}"),
                Etape("synthetiser", f"Synthétiser une réponse pour: {demande}")]

    def executer(self, demande: str, niveau_max: int = NIVEAU_AUTONOME,
                 dry_run: bool = True, confirmed: bool = False,
                 etapes: Optional[List[Etape]] = None) -> RapportMission:
        etapes = etapes if etapes is not None else self.planifier(demande)
        rapport = RapportMission(demande=demande, etapes=[], dry_run=dry_run, ok=True)
        for e in etapes:
            entree = {"action": e.action, "description": e.description,
                      "niveau": e.niveau, "statut": "planifie"}
            if dry_run:
                entree["statut"] = "dry-run (non exécuté)"
                rapport.etapes.append(entree)
                continue
            # autorisation cote executeur (C3) : niveau requis vs niveau_max + confirmation
            autorise = False
            try:
                if e.niveau <= niveau_max and e.niveau == NIVEAU_AUTONOME:
                    autorise = True
                elif e.niveau <= niveau_max and confirmed:
                    self.policy.check(e.action, confirmed=True)
                    autorise = True
            except AutorisationError as ex:
                rapport.erreurs.append(f"{e.action}: {ex}")
                entree["statut"] = "REFUSÉ (autorisation)"
                rapport.ok = False
                rapport.etapes.append(entree)
                continue
            if not autorise:
                entree["statut"] = "hors niveau_max (validation requise)"
                rapport.erreurs.append(f"{e.action}: niveau {e.niveau} > niveau_max {niveau_max}")
                rapport.ok = False
                rapport.etapes.append(entree)
                continue
            handler = self.handlers.get(e.action)
            if handler is None:
                entree["statut"] = "pas de handler (lecture seule par défaut)"
            else:
                try:
                    entree["resultat"] = handler(e.params)
                    entree["statut"] = "ok"
                except Exception as ex:
                    entree["statut"] = f"erreur: {ex}"
                    rapport.erreurs.append(f"{e.action}: {ex}")
                    rapport.ok = False
            rapport.etapes.append(entree)
        return rapport


orchestrateur = Orchestrateur()
