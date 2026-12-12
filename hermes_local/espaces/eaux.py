"""
Outils déterministes de traitement des eaux (100 % local, aucun modèle d'IA).

Bilans de charges, dépassements de normes, doses de réactifs (chaînés à la
stœchiométrie vérifiée de `hermes_local.core.chimie`) et comparaison pondérée
des filières de traitement biologique.

Compatibilité : Python 3.12+
"""

import logging
import math
from typing import Any, Dict, List

from hermes_local.core.chimie import ChimieError, equilibrer, masse_molaire

logger = logging.getLogger(__name__)


class EauxError(Exception):
    """Erreur de calcul de traitement des eaux (paramètres invalides...)."""


def _fini(v: Any, nom: str) -> float:
    """Coerce en float et rejette NaN/inf (les comparaisons NaN passent sinon tous les gardes `<= 0`)."""
    if isinstance(v, bool):
        raise EauxError(f"{nom} doit être un nombre (reçu : {v!r})")
    try:
        f = float(v)
    except (TypeError, ValueError) as e:
        raise EauxError(f"{nom} doit être un nombre (reçu : {v!r})") from e
    if not math.isfinite(f):
        raise EauxError(f"{nom} doit être fini, pas NaN/inf (reçu : {v!r})")
    return f


def depassement(parametre: str, mesure_mg_l: float, limite_mg_l: float,
                formule: str = "") -> Dict[str, Any]:
    """Compare une mesure à une limite de rejet et exprime l'écart en mol/L si formule fournie."""
    mesure_mg_l = _fini(mesure_mg_l, "mesure_mg_l")
    limite_mg_l = _fini(limite_mg_l, "limite_mg_l")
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
    debit_m3_j = _fini(debit_m3_j, "debit_m3_j")
    if debit_m3_j <= 0:
        raise EauxError("débit (m3/j) > 0 requis")
    for p, c in concentrations_mg_l.items():
        if _fini(c, f"concentration[{p}]") < 0:
            raise EauxError(f"concentration de {p} négative : {c}")
    charges = {p: round(debit_m3_j * c / 1000.0, 6) for p, c in concentrations_mg_l.items()}
    return {"debit_m3_j": debit_m3_j, "charges_kg_j": charges,
            "total_kg_j": round(sum(charges.values()), 6)}


def dose_reactif(equation: str, cible: str, reactif: str, mesure_mg_l: float,
                 limite_mg_l: float, debit_m3_j: float) -> Dict[str, Any]:
    """
    Dose théorique de réactif (kg/j) pour ramener `cible` sous la limite.
    Chaîne : écart (mg/L) -> mol/L (masse molaire) -> stœchiométrie -> kg/j.
    """
    mesure_mg_l = _fini(mesure_mg_l, "mesure_mg_l")
    limite_mg_l = _fini(limite_mg_l, "limite_mg_l")
    debit_m3_j = _fini(debit_m3_j, "debit_m3_j")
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
    for c, w in poids.items():
        _fini(w, f"poids[{c}]")
    total_poids = sum(poids.values())
    if total_poids <= 0:
        raise EauxError("la somme des poids doit être > 0")
    scores = {f: round(sum(poids.get(c, 0.0) * s[c] for c in CRITERES) / total_poids, 3)
              for f, s in FILIERS_BIOLOGIQUES.items()}
    classement = sorted(scores.items(), key=lambda kv: -kv[1])
    return {"poids": poids, "scores": scores, "classement": [f for f, _ in classement]}


def production_boues(debit_m3_j: float, mes_entree_g_m3: float, mes_sortie_g_m3: float,
                     dco_entree_g_m3: float, dco_sortie_g_m3: float,
                     rendement_y: float = 0.45) -> Dict[str, Any]:
    """Production de boues (kg MS/j) : MES retenues + rendement x DCO éliminée."""
    debit_m3_j = _fini(debit_m3_j, "debit_m3_j")
    mes_entree_g_m3 = _fini(mes_entree_g_m3, "mes_entree_g_m3")
    mes_sortie_g_m3 = _fini(mes_sortie_g_m3, "mes_sortie_g_m3")
    dco_entree_g_m3 = _fini(dco_entree_g_m3, "dco_entree_g_m3")
    dco_sortie_g_m3 = _fini(dco_sortie_g_m3, "dco_sortie_g_m3")
    rendement_y = _fini(rendement_y, "rendement_y")
    if debit_m3_j <= 0:
        raise EauxError("débit (m3/j) > 0 requis")
    mes_retenues = (mes_entree_g_m3 - mes_sortie_g_m3) * debit_m3_j / 1000.0
    dco_eliminee = (dco_entree_g_m3 - dco_sortie_g_m3) * debit_m3_j / 1000.0
    return {
        "mes_retenues_kg_j": round(mes_retenues, 4),
        "dco_eliminee_kg_j": round(dco_eliminee, 4),
        "boues_ms_kg_j": round(mes_retenues + rendement_y * dco_eliminee, 4),
    }


def siccite_desydratation(masse_boues_kg: float, siccite_init_pct: float,
                          siccite_cible_pct: float) -> Dict[str, Any]:
    """Eau à retirer (kg) pour passer d'une siccité initiale à une siccité cible (% MS)."""
    masse_boues_kg = _fini(masse_boues_kg, "masse_boues_kg")
    siccite_init_pct = _fini(siccite_init_pct, "siccite_init_pct")
    siccite_cible_pct = _fini(siccite_cible_pct, "siccite_cible_pct")
    if not 0 < siccite_init_pct < siccite_cible_pct <= 100:
        raise EauxError("0 < siccite_init < siccite_cible <= 100 requis")
    if masse_boues_kg < 0:
        raise EauxError("masse_boues_kg >= 0 requis")
    ms = masse_boues_kg * siccite_init_pct / 100.0
    eau_init = masse_boues_kg - ms
    masse_cible = ms / (siccite_cible_pct / 100.0)
    return {
        "ms_kg": round(ms, 3),
        "eau_a_retirer_kg": round(eau_init - (masse_cible - ms), 3),
        "masse_gateau_kg": round(masse_cible, 3),
        "siccite_cible_pct": siccite_cible_pct,
    }


def epaississement(debit_m3_j: float, conc_entree_g_m3: float, conc_sortie_g_m3: float,
                   taux_capture: float = 0.95) -> Dict[str, Any]:
    """Épaississeur gravitaire : débit de sousverse et charge récupérée."""
    debit_m3_j = _fini(debit_m3_j, "debit_m3_j")
    conc_entree_g_m3 = _fini(conc_entree_g_m3, "conc_entree_g_m3")
    conc_sortie_g_m3 = _fini(conc_sortie_g_m3, "conc_sortie_g_m3")
    taux_capture = _fini(taux_capture, "taux_capture")
    if debit_m3_j <= 0 or conc_entree_g_m3 <= 0 or conc_sortie_g_m3 <= conc_entree_g_m3:
        raise EauxError("débit > 0 et 0 < conc_entree < conc_sortie requis")
    if not 0 < taux_capture < 1:
        raise EauxError("taux_capture dans ]0, 1[")
    charge_kg_j = debit_m3_j * conc_entree_g_m3 / 1000.0
    recuperee = charge_kg_j * taux_capture
    debit_sousverse = recuperee * 1000.0 / conc_sortie_g_m3
    return {
        "charge_entree_kg_j": round(charge_kg_j, 4),
        "recuperee_kg_j": round(recuperee, 4),
        "debit_sousverse_m3_j": round(debit_sousverse, 3),
        "debit_surnageant_m3_j": round(debit_m3_j - debit_sousverse, 3),
    }


def dose_coagulant(debit_m3_j: float, dose_mg_l: float, reactif: str = "FeCl3") -> Dict[str, Any]:
    """Consommation de coagulant (kg/j) + masse molaire vérifiée du réactif."""
    debit_m3_j = _fini(debit_m3_j, "debit_m3_j")
    dose_mg_l = _fini(dose_mg_l, "dose_mg_l")
    if debit_m3_j <= 0 or dose_mg_l < 0:
        raise EauxError("débit > 0 et dose >= 0 requis")
    mm = masse_molaire(reactif)["masse_molaire_g_mol"]
    return {
        "reactif": reactif,
        "masse_molaire_g_mol": mm,
        "dose_mg_l": dose_mg_l,
        "conso_kg_j": round(debit_m3_j * dose_mg_l / 1000.0, 4),
    }


def gac_freundlich(debit_m3_j: float, c0_g_m3: float, ce_g_m3: float,
                   k: float = 5.0, n: float = 2.5, densite_kg_m3: float = 450.0,
                   ebct_min: float = 10.0) -> Dict[str, Any]:
    """Dimensionnement charbon actif (GAC) par isotherme de Freundlich qe = k*Ce^(1/n)."""
    debit_m3_j = _fini(debit_m3_j, "debit_m3_j")
    c0_g_m3 = _fini(c0_g_m3, "c0_g_m3")
    ce_g_m3 = _fini(ce_g_m3, "ce_g_m3")
    k = _fini(k, "k")
    n = _fini(n, "n")
    if debit_m3_j <= 0 or c0_g_m3 <= 0 or not 0 <= ce_g_m3 < c0_g_m3:
        raise EauxError("débit > 0 et 0 <= Ce < C0 requis")
    if k <= 0 or n <= 0:
        raise EauxError("k > 0 et n > 0 requis")
    qe = k * ce_g_m3 ** (1.0 / n) if ce_g_m3 > 0 else k * (c0_g_m3 * 0.01) ** (1.0 / n)
    charge_kg_j = debit_m3_j * (c0_g_m3 - ce_g_m3) / 1000.0
    masse_kg = charge_kg_j * 30.0 / qe  # 30 j de durée de vie visée
    volume_m3 = masse_kg / densite_kg_m3
    return {
        "qe_g_kg": round(qe, 4),
        "charge_kg_j": round(charge_kg_j, 4),
        "masse_gac_kg": round(masse_kg, 2),
        "volume_lit_m3": round(volume_m3, 3),
        "surface_m2": round(volume_m3 / 2.0, 3),
        "ebct_min": ebct_min,
        "duree_vie_j": 30.0,
    }


def tour_refroidissement(debit_circulation_m3_h: float, delta_t_c: float,
                         pertes_evap_pct: float = 1.0, cycles: float = 5.0) -> Dict[str, Any]:
    """Tour de refroidissement : appoint et purge selon les cycles de concentration."""
    debit_circulation_m3_h = _fini(debit_circulation_m3_h, "debit_circulation_m3_h")
    delta_t_c = _fini(delta_t_c, "delta_t_c")
    pertes_evap_pct = _fini(pertes_evap_pct, "pertes_evap_pct")
    cycles = _fini(cycles, "cycles")
    if debit_circulation_m3_h <= 0 or delta_t_c <= 0 or cycles <= 1:
        raise EauxError("débit > 0, deltaT > 0, cycles > 1 requis")
    if not 0 < pertes_evap_pct < 10:
        raise EauxError("pertes évaporation dans ]0, 10[ %")
    evap_m3_h = debit_circulation_m3_h * pertes_evap_pct / 100.0
    purge_m3_h = evap_m3_h / (cycles - 1.0)
    appoint_m3_h = evap_m3_h + purge_m3_h
    return {
        "evaporation_m3_h": round(evap_m3_h, 3),
        "purge_m3_h": round(purge_m3_h, 3),
        "appoint_m3_h": round(appoint_m3_h, 3),
        "cycles": cycles,
    }


def chaudiere(durete_th_mmol: float = 0.0, salinite_eau_mg_l: float = 100.0,
              purge_pct: float = 5.0, debit_vapeur_t_h: float = 1.0) -> Dict[str, Any]:
    """Eau de chaudière : charge sels et débit de purge."""
    debit_vapeur_t_h = _fini(debit_vapeur_t_h, "debit_vapeur_t_h")
    purge_pct = _fini(purge_pct, "purge_pct")
    durete_th_mmol = _fini(durete_th_mmol, "durete_th_mmol")
    salinite_eau_mg_l = _fini(salinite_eau_mg_l, "salinite_eau_mg_l")
    if debit_vapeur_t_h <= 0 or not 0 <= purge_pct < 100:
        raise EauxError("débit vapeur > 0 et purge dans [0, 100[ %")
    if durete_th_mmol < 0 or salinite_eau_mg_l < 0:
        raise EauxError("dureté et salinité >= 0 requises")
    debit_purge_t_h = debit_vapeur_t_h * purge_pct / 100.0
    return {
        "dureté_entree_th_mmol": durete_th_mmol,
        "debit_purge_t_h": round(debit_purge_t_h, 4),
        "sels_apportes_kg_j": round(debit_vapeur_t_h * 1000 * salinite_eau_mg_l / 1000 / 24, 4),
        "purge_pct": purge_pct,
        "rappel": "adoucissement amont recommandé si TH > 0,1 mmol/L",
    }
