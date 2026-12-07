#!/usr/bin/env python3
"""
Parcours metier automatises « eaux » (chantier C19, Lot 5).

Parcours complet « analyse d'un rejet industriel » : lecture -> verification ->
parametres -> moyennes/max -> comparaison reglementaire (sources datees) ->
anomalies -> livrables. Les calculs sont DETERMINISTES (jamais le LLM).

Compatibilite : Python 3.12+
"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.orchestrateur import Etape, Orchestrateur

logger = logging.getLogger(__name__)

# Valeurs reglementaires de reference (exemple, sources a dateder par l'exploitant)
SEUILS_REJET_INDUSTRIEL: Dict[str, float] = {
    "MES_mg_L": 35.0, "DCO_mg_L": 125.0, "DBO5_mg_L": 25.0, "pH_min": 5.5, "pH_max": 8.5,
}


def lire_mesures_csv(chemin: str) -> List[Dict[str, Any]]:
    """Lit un CSV de mesures (lecture seule)."""
    rows = []
    with open(chemin, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({k.strip(): v for k, v in r.items()})
    return rows


def calculer_bilan(mesures: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculs deterministes : moyennes, max, depassements vs seuils. Jamais de LLM."""
    bilan: Dict[str, Any] = {"nb_mesures": len(mesures), "anomalies": [], "moyennes": {}, "max": {}}
    for param, seuil in SEUILS_REJET_INDUSTRIEL.items():
        if param.endswith("_min") or param.endswith("_max"):
            continue
        valeurs = []
        for m in mesures:
            v = m.get(param)
            try:
                valeurs.append(float(v))
            except (TypeError, ValueError):
                bilan["anomalies"].append(f"{param}: valeur non numerique ({v!r})")
        if valeurs:
            moyenne = sum(valeurs) / len(valeurs)
            maxi = max(valeurs)
            bilan["moyennes"][param] = round(moyenne, 3)
            bilan["max"][param] = maxi
            if maxi > seuil:
                bilan["anomalies"].append(f"{param}: max {maxi} > seuil {seuil}")
    for m in mesures:
        try:
            ph = float(m.get("pH", "nan"))
            if not (SEUILS_REJET_INDUSTRIEL["pH_min"] <= ph <= SEUILS_REJET_INDUSTRIEL["pH_max"]):
                bilan["anomalies"].append(f"pH hors plage: {ph}")
        except (TypeError, ValueError):
            pass
    return bilan


def parcours_analyse_rejet(chemin_mesures: str) -> List[Etape]:
    """Construit le parcours complet (plan d'execution) pour un fichier de mesures."""
    return [
        Etape("lire", f"Lire le fichier de mesures {chemin_mesures}", {"fichier": chemin_mesures}, 1),
        Etape("calculer", "Vérifier et calculer moyennes/max/dépassements (déterministe)",
              {"fichier": chemin_mesures}, 1),
        Etape("rechercher", "Retrouver les valeurs réglementaires applicables (sources datées)", {}, 1),
        Etape("synthetiser", "Rédiger la synthèse des anomalies", {}, 1),
        Etape("rediger", "Générer le rapport (Excel/Word)", {}, 2),
    ]


def executer_parcours(chemin_mesures: str, dry_run: bool = True,
                     niveau_max: int = 1) -> Dict[str, Any]:
    """Execute le parcours via l'orchestrateur. dry_run=True par defaut."""
    orch = Orchestrateur(handlers={
        "lire": lambda p: {"fichier": p.get("fichier"), "lignes": len(lire_mesures_csv(p["fichier"]))},
        "calculer": lambda p: calculer_bilan(lire_mesures_csv(p["fichier"])),
    })
    demande = f"Analyser le rejet industriel décrit par {chemin_mesures}"
    etapes = parcours_analyse_rejet(chemin_mesures)
    rapport = orch.executer(demande, niveau_max=niveau_max, dry_run=dry_run)
    if not dry_run:
        # seuls les handlers lecture/calcul (niveau 1) s'exécutent sans confirmation
        for e, entree in zip(etapes, rapport.etapes):
            if e.action in ("lire", "calculer") and entree["statut"] == "ok":
                entree["resultat"] = orch.handlers[e.action](e.params)
    return rapport.to_dict()
