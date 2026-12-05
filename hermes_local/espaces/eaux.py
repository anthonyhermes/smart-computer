"""
Outils déterministes de traitement des eaux (100 % local, aucun modèle d'IA).

Bilans de charges, dépassements de normes, doses de réactifs (chaînés à la
stœchiométrie vérifiée de `hermes_local.core.chimie`) et comparaison pondérée
des filières de traitement biologique.

Compatibilité : Python 3.12+
"""

import logging
from typing import Any, Dict, List

from hermes_local.core.chimie import ChimieError, equilibrer, masse_molaire

logger = logging.getLogger(__name__)


class EauxError(Exception):
    """Erreur de calcul de traitement des eaux (paramètres invalides...)."""


def depassement(parametre: str, mesure_mg_l: float, limite_mg_l: float,
                formule: str = "") -> Dict[str, Any]:
    """Compare une mesure à une limite de rejet et exprime l'écart en mol/L si formule fournie."""
    if mesure_mg_l < 0 or limite_mg_l <= 0:
        raise EauxError("mesure >= 0 et limite > 0 requis")
    res: Dict[str, Any] = {
        "parametre": parametre,
        "mesure_mg_l": mesure_mg_l,
        "limite_mg_l": limite_mg_l,
        "depasse": mesure_mg_l > limite_mg_l,
        "ratio": round(mesure_mg_l / limite_mg_l, 4),
        "ecart_mg_l": round(mesure_mg_l - limite_mg_l, 6),
    }
    if formule:
        mm = masse_molaire(formule)["masse_molaire_g_mol"]
        res["masse_molaire_g_mol"] = mm
        res["ecart_mmol_l"] = round((mesure_mg_l - limite_mg_l) / mm, 9)
    return res


def bilan_charges(debit_m3_j: float, concentrations_mg_l: Dict[str, float]) -> Dict[str, Any]:
    """Charges polluantes journalières (kg/j) : débit (m3/j) x concentration (mg/L)."""
    if debit_m3_j <= 0:
        raise EauxError("débit (m3/j) > 0 requis")
    charges = {p: round(debit_m3_j * c / 1000.0, 6) for p, c in concentrations_mg_l.items()}
    return {"debit_m3_j": debit_m3_j, "charges_kg_j": charges,
            "total_kg_j": round(sum(charges.values()), 6)}


def dose_reactif(equation: str, cible: str, reactif: str, mesure_mg_l: float,
                 limite_mg_l: float, debit_m3_j: float) -> Dict[str, Any]:
    """
    Dose théorique de réactif (kg/j) pour ramener `cible` sous la limite.
    Chaîne : écart (mg/L) -> mol/L (masse molaire) -> stœchiométrie -> kg/j.
    """
    if mesure_mg_l <= limite_mg_l:
        return {"dose_theorique_kg_j": 0.0, "motif": "pas de dépassement, aucune dose nécessaire"}
    if debit_m3_j <= 0:
        raise EauxError("débit (m3/j) > 0 requis")
    eq = equilibrer(equation)
    coeff = {**eq["reactifs"], **eq["produits"]}
    if cible not in coeff or reactif not in coeff:
        raise EauxError(f"'{cible}' ou '{reactif}' absent de l'équation {equation!r}")
    try:
        ecart_mmol_l = depassement(cible, mesure_mg_l, limite_mg_l, formule=cible)["ecart_mmol_l"]
    except ChimieError:
        raise EauxError(f"formule de la cible inconnue : {cible!r}")
    mol_cible_l = ecart_mmol_l / 1000.0
    mol_reactif_l = mol_cible_l * coeff[reactif] / coeff[cible]
    mm_reactif = masse_molaire(reactif)["masse_molaire_g_mol"]
    kg_j = mol_reactif_l * debit_m3_j * 1000.0 * mm_reactif / 1000.0
    return {
        "equation": eq["equilibree"],
        "cible": cible,
        "reactif": reactif,
        "ecart_mmol_l": round(ecart_mmol_l, 9),
        "dose_theorique_kg_j": round(kg_j, 6),
        "remarque": "dose stœchiométrique théorique ; prévoir un excès (x1,5-2) et valider par jar-test",
    }


FILIERS_BIOLOGIQUES: Dict[str, Dict[str, float]] = {
    "boue_activée": {"encombrement": 3, "cout_investissement": 3, "cout_exploitation": 3,
                      "qualite_rejet": 5, "robustesse": 3, "production_boues": 2},
    "MBBR": {"encombrement": 4, "cout_investissement": 4, "cout_exploitation": 4,
             "qualite_rejet": 4, "robustesse": 4, "production_boues": 4},
    "MBR": {"encombrement": 5, "cout_investissement": 1, "cout_exploitation": 2,
            "qualite_rejet": 5, "robustesse": 3, "production_boues": 3},
    "lagunage": {"encombrement": 1, "cout_investissement": 5, "cout_exploitation": 5,
                 "qualite_rejet": 2, "robustesse": 4, "production_boues": 5},
    "filtres_plantés": {"encombrement": 2, "cout_investissement": 4, "cout_exploitation": 5,
                        "qualite_rejet": 3, "robustesse": 4, "production_boues": 4},
    "méthanisation": {"encombrement": 3, "cout_investissement": 2, "cout_exploitation": 3,
                      "qualite_rejet": 3, "robustesse": 2, "production_boues": 4},
}

CRITERES = list(next(iter(FILIERS_BIOLOGIQUES.values())).keys())


def comparer_filieres(poids: Dict[str, float]) -> Dict[str, Any]:
    """Compare les filières biologiques selon des poids sur les critères (1-5, 5 = meilleur)."""
    inconnus = set(poids) - set(CRITERES)
    if inconnus:
        raise EauxError(f"critères inconnus : {sorted(inconnus)} (disponibles : {CRITERES})")
    total_poids = sum(poids.values())
    if total_poids <= 0:
        raise EauxError("la somme des poids doit être > 0")
    scores = {f: round(sum(poids.get(c, 0.0) * s[c] for c in CRITERES) / total_poids, 3)
              for f, s in FILIERS_BIOLOGIQUES.items()}
    classement = sorted(scores.items(), key=lambda kv: -kv[1])
    return {"poids": poids, "scores": scores, "classement": [f for f, _ in classement]}
