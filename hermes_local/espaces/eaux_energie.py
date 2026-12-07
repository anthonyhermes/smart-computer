"""
Efficacité énergétique des STEP & suivi ISO 50001 (chantier C31, lot 9x).

Calculs 100 % déterministes (stdlib uniquement, aucun appel LLM) :

- bilan électrique d'une STEP : pompage (HMT -> kW, réutilise
  ``eaux_dim.pompage``, brique amont du skill ``eaux_pompage``), aération
  (AOR -> SOR -> débit d'air -> puissance isentropique des surpresseurs,
  réutilise ``eaux_dim.sor_depuis_aor``, brique amont du skill
  ``eaux_oxygene_opex``), autres postes ;
- KPI énergétiques : kWh/m3 traité, kWh/kg DCO éliminée, part d'énergie
  renouvelable, comparaison à des valeurs de référence embarquées ;
- suivi ISO 50001:2018 : EnPI vs ligne de situation énergétique (EnB),
  objectifs chiffrés, alertes, exigences documentaires ;
- trajectoire de neutralité énergétique DERU 2 (directive (UE) 2024/3019,
  art. 11) : couverture ENR actuelle, écart, paliers jusqu'au 31/12/2045,
  échéances d'audits énergétiques (tous les 4 ans).

Toutes les sorties sont des dicts JSON-sérialisables avec unités et sources.
Niveau de confiance 3 (dimensionnement préliminaire / aide au pilotage,
non calé sur site). Les benchmarks embarqués sont indicatifs.

Aucune dépendance lourde : si un modèle lourd devait être ajouté un jour
(ex. simulation de procédé), il suivrait le pattern d'import différé avec
fallback explicite de ``eaux_watertap.py`` (EauxError si absent).

Compatibilité : Python 3.12+.
"""

import logging
from datetime import date
from typing import Any, Dict, List, Optional

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_dim import pompage, sor_depuis_aor

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constantes physiques (unités SI)
# ---------------------------------------------------------------------------

G = 9.81                 # accélération de la pesanteur (m/s2)
RHO_EAU = 1000.0         # masse volumique de l'eau (kg/m3)
RHO_AIR_NM3 = 1.293      # masse volumique de l'air normal (kg/Nm3, 0 °C, 1 atm) — cohérent avec eaux_dim.daf
R_AIR = 287.05           # constante spécifique de l'air (J/(kg.K))
K_AIR = 1.4              # exposant isentropique de l'air
T_ASP_K = 293.15         # température d'aspiration des surpresseurs (K, 20 °C)
P_ATM_PA = 101325.0      # pression atmosphérique (Pa)
RENDEMENT_SURPRESSEUR = 0.70  # rendement global surpresseur + moteur (usuel 0,65-0,75)

EH_DCO_KG_J = 0.120      # charge polluante journalière par EH (120 g DCO/EH/j, convention DERU)

# ---------------------------------------------------------------------------
# Tableaux embarqués, versionnés (source + révision)
# ---------------------------------------------------------------------------

# Valeurs de référence indicatives kWh/m3 traité selon la taille de la STEP.
BENCHMARKS_KWH_M3: List[Dict[str, Any]] = [
    {"tranche_eh": "< 10 000 EH", "eh_min": 0, "eh_max": 10000,
     "kwh_m3_min": 0.8, "kwh_m3_max": 1.5},
    {"tranche_eh": "10 000 - 100 000 EH", "eh_min": 10000, "eh_max": 100000,
     "kwh_m3_min": 0.5, "kwh_m3_max": 1.0},
    {"tranche_eh": ">= 100 000 EH", "eh_min": 100000, "eh_max": None,
     "kwh_m3_min": 0.3, "kwh_m3_max": 0.7},
]
BENCHMARK_KWH_KG_DCO = {"kwh_kg_dco_min": 1.0, "kwh_kg_dco_max": 3.0}
BENCHMARKS_SOURCE = (
    "Plages indicatives de la littérature STEP (agences de l'eau françaises, "
    "benchmarks européens IWA/STOWA, ~2010-2020) ; l'aération représente "
    "50-70 % du poste électrique. Révision embarquée : 2025-01. À caler sur site."
)

# Directive (UE) 2024/3019 (DERU 2), article 11 — neutralité énergétique.
DERU2_ART11: Dict[str, Any] = {
    "texte": "Directive (UE) 2024/3019 du 27/11/2024 concernant le traitement des eaux "
             "résiduaires urbaines (refonte), JOUE L, 2024/3019, 12/12/2024, CELEX 32024L3019",
    "entree_en_vigueur": "2025-01-01",
    "transposition_avant": "2027-07-31",
    "seuil_eh": 10000,
    "echeance_neutralite": "2045-12-31",
    "niveau_obligation": (
        "national (État membre) : au plus tard le 31/12/2045, la consommation énergétique "
        "totale de l'ensemble des STEP >= 10 000 EH doit être couverte par de l'énergie "
        "renouvelable produite par ou pour le compte de leurs propriétaires/exploitants, "
        "sur site ou hors site (l'achat d'énergie renouvelable ne compte pas, sauf "
        "dérogation limitée pour de l'énergie non fossile externe en 2040 et 2045)"
    ),
    "audits_energetiques": [
        {"seuil_eh": 100000, "premiere_echeance": "2028-12-31", "periodicite_annees": 4},
        {"seuil_eh": 10000, "premiere_echeance": "2032-12-31", "periodicite_annees": 4},
    ],
    "source": "EUR-Lex, CELEX 32024L3019 (JOUE 12/12/2024), art. 11",
    "revision": "2025-01",
}

# Exigences documentaires ISO 50001:2018 (système de management de l'énergie).
ISO_50001_EXIGENCES: List[Dict[str, str]] = [
    {"clause": "4.4.3", "exigence": "Revue énergétique (usages significatifs, opportunités d'amélioration)"},
    {"clause": "6.2", "exigence": "Objectifs, cibles et plans d'actions énergie chiffrés"},
    {"clause": "6.5", "exigence": "Lignes de situation énergétiques (EnB) définies"},
    {"clause": "6.6", "exigence": "Indicateurs de performance énergétique (EnPI) suivis"},
    {"clause": "9.1", "exigence": "Surveillance, mesurage, analyse et évaluation des EnPI"},
    {"clause": "9.2", "exigence": "Audits internes du SMEn"},
    {"clause": "9.3", "exigence": "Revue de direction du SMEn"},
    {"clause": "10.1", "exigence": "Non-conformités et actions correctives"},
]
ISO_50001_SOURCE = "ISO 50001:2018 — Systèmes de management de l'énergie — Exigences (révision embarquée 2025-01)"

SOURCES_MODULE = [
    "hermes_local.espaces.eaux_dim (pompage : P = rho.g.Q.HMT/eta ; sor_depuis_aor : AOR -> SOR -> débit d'air)",
    "Compression isentropique de l'air (k = 1,4, R = 287,05 J/(kg.K), T_asp = 293,15 K)",
    BENCHMARKS_SOURCE,
    DERU2_ART11["source"] + ", art. 11",
    ISO_50001_SOURCE,
]

# ---------------------------------------------------------------------------
# Postes énergétiques
# ---------------------------------------------------------------------------

def puissance_surpresseur(debit_air_nm3_h: float, pression_bar: float = 0.5,
                          rendement: float = RENDEMENT_SURPRESSEUR) -> Dict[str, Any]:
    """
    Puissance électrique d'un surpresseur (compression isentropique de l'air).

    w = (k/(k-1)).R.T.((p2/p1)^((k-1)/k) - 1) en J/kg ; P = Q(Nm3/s).rho_air.w/eta.
    Renvoie la puissance (kW) et l'énergie journalière (kWh/j, 24 h de marche).
    """
    if debit_air_nm3_h <= 0 or pression_bar < 0 or not 0 < rendement <= 1:
        raise EauxError("debit_air_nm3_h > 0, pression_bar >= 0, rendement dans ]0, 1] requis")
    q_nm3_s = debit_air_nm3_h / 3600.0
    p1 = P_ATM_PA
    p2 = P_ATM_PA + pression_bar * 1e5
    w = (K_AIR / (K_AIR - 1.0)) * R_AIR * T_ASP_K * ((p2 / p1) ** ((K_AIR - 1.0) / K_AIR) - 1.0)
    p_kw = q_nm3_s * RHO_AIR_NM3 * w / rendement / 1000.0
    return {
        "puissance_kw": round(p_kw, 3),
        "travail_isentropique_j_kg": round(w, 1),
        "debit_air_nm3_h": debit_air_nm3_h,
        "pression_bar": pression_bar,
        "rendement": rendement,
        "kwh_j": round(p_kw * 24.0, 2),
        "unites": {"puissance_kw": "kW", "travail_isentropique_j_kg": "J/kg",
                   "debit_air_nm3_h": "Nm3/h", "pression_bar": "bar relatif", "kwh_j": "kWh/j"},
        "sources": ["Compression isentropique de l'air (k=1,4, R=287,05 J/(kg.K), T_asp=293,15 K, rho=1,293 kg/Nm3)"],
    }


def bilan_energetique(debit_m3_j: float, kwh_total_j: float = 0.0, hmt_m: float = 0.0,
                      rendement: float = 0.7, aor_kg_j: float = 0.0, pression_bar: float = 0.5,
                      sOTE_pct: float = 25.0, kwh_autres_j: float = 0.0,
                      dco_eliminee_kg_j: float = 0.0) -> Dict[str, Any]:
    """
    Bilan électrique d'une STEP (kWh/j) et intensité énergétique (kWh/m3, kWh/kg DCO).

    Deux modes :
    - mode « mesuré » : ``kwh_total_j`` > 0 (compteur général), les postes estimés
      par le procédé (pompage HMT, aération AOR) sont alors donnés en recoupement ;
    - mode « estimé » : ``kwh_total_j`` = 0, le total est la somme des postes
      pompage (HMT via ``eaux_dim.pompage``), aération (AOR -> SOR -> air ->
      surpresseur isentropique via ``eaux_dim.sor_depuis_aor``) et autres.
    """
    if debit_m3_j <= 0:
        raise EauxError("debit_m3_j > 0 requis")
    if kwh_total_j < 0 or kwh_autres_j < 0 or aor_kg_j < 0 or dco_eliminee_kg_j < 0:
        raise EauxError("kWh, AOR et DCO >= 0 requis")
    if hmt_m < 0 or pression_bar < 0:
        raise EauxError("hmt_m et pression_bar >= 0 requis")
    if not 0 < rendement <= 1:
        raise EauxError("rendement dans ]0, 1] requis")
    if not 0 < sOTE_pct < 100:
        raise EauxError("sOTE_pct dans ]0, 100[ requis")

    postes: List[Dict[str, Any]] = []

    # Poste pompage : P = rho.g.Q.HMT/eta (brique eaux_pompage / eaux_dim.pompage)
    kwh_pompage_j = 0.0
    if hmt_m > 0:
        q_m3_h = debit_m3_j / 24.0
        p = pompage(q_m3_h, hmt_m, rendement)
        kwh_pompage_j = p["puissance_absorbee_kw"] * 24.0
        postes.append({
            "poste": "pompage", "puissance_kw": p["puissance_absorbee_kw"],
            "kwh_j": round(kwh_pompage_j, 2),
            "detail": {"debit_m3_h": round(q_m3_h, 3), "hmt_m": hmt_m, "rendement": rendement},
            "source": "eaux_dim.pompage (P = rho.g.Q.HMT/eta) — skill eaux_pompage",
        })

    # Poste aération : AOR -> SOR -> débit d'air -> surpresseur (brique eaux_oxygene_opex)
    kwh_aeration_j = 0.0
    if aor_kg_j > 0:
        s = sor_depuis_aor(aor_kg_j, sOTE_pct=sOTE_pct)
        sp = puissance_surpresseur(s["debit_air_nm3_h"], pression_bar)
        kwh_aeration_j = sp["kwh_j"]
        postes.append({
            "poste": "aeration", "puissance_kw": sp["puissance_kw"],
            "kwh_j": kwh_aeration_j,
            "detail": {"sor_kg_o2_j": s["sor_kg_o2_j"], "debit_air_nm3_h": s["debit_air_nm3_h"],
                       "pression_bar": pression_bar, "sOTE_pct": sOTE_pct},
            "source": "eaux_dim.sor_depuis_aor (AOR->SOR) + surpresseur isentropique — skill eaux_oxygene_opex",
        })

    if kwh_autres_j > 0:
        postes.append({
            "poste": "autres", "puissance_kw": round(kwh_autres_j / 24.0, 3),
            "kwh_j": round(kwh_autres_j, 2), "detail": {},
            "source": "saisie exploitant (agitation, tertiaire, déshydratation, locaux...)",
        })

    kwh_estime_j = kwh_pompage_j + kwh_aeration_j + kwh_autres_j
    mode = "mesure" if kwh_total_j > 0 else "estime"
    kwh_total = kwh_total_j if kwh_total_j > 0 else kwh_estime_j

    parts = [{"poste": p["poste"],
              "part_pct": round(100.0 * p["kwh_j"] / kwh_total, 1) if kwh_total > 0 else 0.0}
             for p in postes]

    res: Dict[str, Any] = {
        "mode": mode,
        "debit_m3_j": debit_m3_j,
        "postes": postes,
        "parts_pct": parts,
        "kwh_estime_j": round(kwh_estime_j, 2),
        "kwh_total_j": round(kwh_total, 2),
        "kwh_m3": round(kwh_total / debit_m3_j, 4),
        "unites": {"kwh_j": "kWh/j", "kwh_m3": "kWh/m3 traité", "puissance_kw": "kW",
                   "part_pct": "%", "kwh_kg_dco": "kWh/kg DCO éliminée"},
        "sources": SOURCES_MODULE,
        "warnings": [],
    }
    if dco_eliminee_kg_j > 0:
        res["kwh_kg_dco"] = round(kwh_total / dco_eliminee_kg_j, 4)
    else:
        res["kwh_kg_dco"] = None
    if mode == "estime":
        res["warnings"].append(
            "Bilan estimé à partir du procédé (HMT, AOR) : les postes réels mesurés "
            "(sous-compteurs) peuvent différer ; caler sur site.")
    elif kwh_estime_j > 0 and kwh_total_j > 0:
        ecart = 100.0 * (kwh_estime_j - kwh_total_j) / kwh_total_j
        res["ecart_estime_vs_mesure_pct"] = round(ecart, 1)
        if abs(ecart) > 20.0:
            res["warnings"].append(
                f"Écart > 20 % entre l'estimation procédé ({round(kwh_estime_j, 1)} kWh/j) "
                f"et le compteur général ({round(kwh_total_j, 1)} kWh/j) : vérifier les postes non modélisés.")
    return res


# ---------------------------------------------------------------------------
# KPI énergétiques
# ---------------------------------------------------------------------------

def _tranche_benchmark(eh: float) -> Optional[Dict[str, Any]]:
    for t in BENCHMARKS_KWH_M3:
        if eh >= t["eh_min"] and (t["eh_max"] is None or eh < t["eh_max"]):
            return t
    return None


def kpi_energie(debit_m3_j: float, kwh_j: float, kwh_renouvelable_j: float = 0.0,
                dco_entree_mg_l: float = 0.0, dco_sortie_mg_l: float = 0.0,
                dco_eliminee_kg_j: float = 0.0, enb_kwh_m3: float = 0.0,
                jours: int = 1) -> Dict[str, Any]:
    """
    KPI énergétiques d'une STEP : kWh/m3, kWh/kg DCO éliminée, part ENR,
    position vs benchmarks embarqués, évolution vs référence (EnB kWh/m3).

    ``jours`` : durée de la période de comptage (kWh/j -> kWh sur la période).
    """
    if debit_m3_j <= 0 or kwh_j < 0 or kwh_renouvelable_j < 0:
        raise EauxError("debit_m3_j > 0, kwh_j >= 0, kwh_renouvelable_j >= 0 requis")
    if dco_entree_mg_l < 0 or dco_sortie_mg_l < 0 or dco_entree_mg_l < dco_sortie_mg_l:
        raise EauxError("0 <= dco_sortie_mg_l <= dco_entree_mg_l requis")
    if dco_eliminee_kg_j < 0 or enb_kwh_m3 < 0 or jours <= 0:
        raise EauxError("dco_eliminee_kg_j >= 0, enb_kwh_m3 >= 0, jours > 0 requis")

    kwh_m3 = kwh_j / debit_m3_j

    # DCO éliminée (kg/j) : saisie directe ou bilan entrée-sortie (mg/L = g/m3)
    if dco_eliminee_kg_j <= 0 and dco_entree_mg_l > 0:
        dco_eliminee_kg_j = debit_m3_j * (dco_entree_mg_l - dco_sortie_mg_l) / 1000.0
    kwh_kg_dco = (kwh_j / dco_eliminee_kg_j) if dco_eliminee_kg_j > 0 else None

    part_enr_pct = (100.0 * kwh_renouvelable_j / kwh_j) if kwh_j > 0 else None

    # Taille de la station (EH) et benchmark kWh/m3
    eh: Optional[float] = None
    charge_kg_j = debit_m3_j * dco_entree_mg_l / 1000.0 if dco_entree_mg_l > 0 else None
    if charge_kg_j is not None and charge_kg_j > 0:
        eh = charge_kg_j / EH_DCO_KG_J
    tranche = _tranche_benchmark(eh) if eh is not None else None
    if tranche is not None:
        if kwh_m3 < tranche["kwh_m3_min"]:
            statut_m3 = "en dessous de la plage de référence (très performant ou sous-comptage)"
        elif kwh_m3 > tranche["kwh_m3_max"]:
            statut_m3 = "au-dessus de la plage de référence (poste aération/pompage à investiguer)"
        else:
            statut_m3 = "dans la plage de référence"
    else:
        statut_m3 = "tranche de taille inconnue (DCO entrée non fournie)"
    if kwh_kg_dco is not None:
        b = BENCHMARK_KWH_KG_DCO
        if kwh_kg_dco < b["kwh_kg_dco_min"]:
            statut_dco = "en dessous de la plage de référence"
        elif kwh_kg_dco > b["kwh_kg_dco_max"]:
            statut_dco = "au-dessus de la plage de référence (aération à optimiser : SOTE, régulation O2)"
        else:
            statut_dco = "dans la plage de référence"
    else:
        statut_dco = "DCO éliminée inconnue"

    variation_pct = None
    if enb_kwh_m3 > 0:
        variation_pct = 100.0 * (kwh_m3 - enb_kwh_m3) / enb_kwh_m3

    warnings: List[str] = []
    if part_enr_pct is not None and part_enr_pct > 100.0:
        warnings.append("Production ENR > consommation : surplus valorisable (autoconsommation, revente).")
    if tranche is not None and kwh_m3 > tranche["kwh_m3_max"]:
        warnings.append("kWh/m3 au-dessus de la plage usuelle pour cette taille : audit énergétique conseillé (DERU 2 art. 11).")

    return {
        "debit_m3_j": debit_m3_j,
        "jours": jours,
        "kwh_j": kwh_j,
        "kwh_periode_kwh": round(kwh_j * jours, 1),
        "kwh_renouvelable_j": kwh_renouvelable_j,
        "kwh_m3": round(kwh_m3, 4),
        "dco_eliminee_kg_j": round(dco_eliminee_kg_j, 3) if dco_eliminee_kg_j > 0 else None,
        "kwh_kg_dco": round(kwh_kg_dco, 4) if kwh_kg_dco is not None else None,
        "part_enr_pct": round(part_enr_pct, 2) if part_enr_pct is not None else None,
        "charge_eh": round(eh, 0) if eh is not None else None,
        "tranche_benchmark": tranche["tranche_eh"] if tranche else None,
        "statut_kwh_m3": statut_m3,
        "statut_kwh_kg_dco": statut_dco,
        "enb_kwh_m3": enb_kwh_m3 if enb_kwh_m3 > 0 else None,
        "variation_vs_ref_pct": round(variation_pct, 2) if variation_pct is not None else None,
        "unites": {"kwh_j": "kWh/j", "kwh_periode_kwh": "kWh", "kwh_m3": "kWh/m3 traité",
                   "kwh_kg_dco": "kWh/kg DCO éliminée", "part_enr_pct": "%",
                   "dco_eliminee_kg_j": "kg DCO/j", "charge_eh": "EH",
                   "variation_vs_ref_pct": "%"},
        "sources": SOURCES_MODULE,
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# Suivi ISO 50001:2018
# ---------------------------------------------------------------------------

def iso50001_suivi(kwh_j: float, debit_m3_j: float, enb_kwh_m3: float,
                   dco_eliminee_kg_j: float = 0.0, ratio_cible: float = 0.0,
                   seuil_alerte_pct: float = 10.0, jours: int = 365) -> Dict[str, Any]:
    """
    Suivi ISO 50001:2018 d'une STEP : EnPI (kWh/m3, kWh/kg DCO) vs EnB
    (``enb_kwh_m3``), objectif chiffré (``ratio_cible`` en %, ex. -10 = -10 %),
    alerte si |variation| > ``seuil_alerte_pct``, checklist des exigences.
    """
    if kwh_j < 0 or debit_m3_j <= 0 or enb_kwh_m3 <= 0:
        raise EauxError("kwh_j >= 0, debit_m3_j > 0, enb_kwh_m3 (EnB) > 0 requis")
    if dco_eliminee_kg_j < 0 or jours <= 0 or seuil_alerte_pct < 0:
        raise EauxError("dco_eliminee_kg_j >= 0, jours > 0, seuil_alerte_pct >= 0 requis")

    kwh_m3 = kwh_j / debit_m3_j
    enb = enb_kwh_m3
    variation_pct = 100.0 * (kwh_m3 - enb) / enb
    kwh_kg_dco = (kwh_j / dco_eliminee_kg_j) if dco_eliminee_kg_j > 0 else None

    # Objectif : ratio_cible en % appliqué à l'EnB (ex. -10 % -> cible = 0,9 x EnB)
    kwh_m3_cible = enb * (1.0 + ratio_cible / 100.0) if ratio_cible != 0.0 else None
    objectif_atteint = (kwh_m3 <= kwh_m3_cible + 1e-12) if kwh_m3_cible is not None else None

    alerte = abs(variation_pct) > seuil_alerte_pct
    if objectif_atteint is False:
        statut = "hors objectif ISO 50001"
    elif alerte:
        statut = "alerte : variation EnPI > seuil"
    else:
        statut = "dans la trajectoire"

    checklist = []
    for ex in ISO_50001_EXIGENCES:
        clause = ex["clause"]
        if clause == "6.5":
            couvert = True  # EnB fournie (enb_kwh_m3 > 0, validé plus haut)
        elif clause == "6.6":
            couvert = True  # EnPI kWh/m3 calculé ; kWh/kg DCO si DCO fournie
        elif clause == "6.2":
            couvert = ratio_cible != 0.0
        elif clause == "9.1":
            couvert = kwh_j > 0 and jours > 0
        else:
            couvert = False  # processus documentaire (revue, audit, NC) hors calcul
        checklist.append({"clause": clause, "exigence": ex["exigence"],
                          "statut": "couvert par le calcul" if couvert else "à documenter (processus SMEn)"})

    actions: List[str] = []
    if kwh_kg_dco is None:
        actions.append("6.6 : renseigner la DCO éliminée (kg/j) pour suivre l'EnPI kWh/kg DCO.")
    if ratio_cible == 0.0:
        actions.append("6.2 : définir un objectif chiffré (ratio_cible, ex. -10 %/an sur l'EnB).")
    if alerte:
        actions.append(f"9.1 : variation EnPI de {round(variation_pct, 1)} % > seuil {seuil_alerte_pct} % : "
                       "investiguer le poste le plus consommateur (voir eaux_bilan_energetique).")
    if objectif_atteint is False and kwh_m3_cible is not None:
        actions.append(f"6.2 : EnPI {round(kwh_m3, 4)} kWh/m3 > cible {round(kwh_m3_cible, 4)} kWh/m3 "
                       f"(EnB {enb} kWh/m3, objectif {ratio_cible} %) : plan d'action requis.")

    return {
        "enpi_kwh_m3": round(kwh_m3, 4),
        "enpi_kwh_kg_dco": round(kwh_kg_dco, 4) if kwh_kg_dco is not None else None,
        "enb_kwh_m3": enb,
        "variation_enb_pct": round(variation_pct, 2),
        "kwh_m3_cible": round(kwh_m3_cible, 4) if kwh_m3_cible is not None else None,
        "objectif_atteint": objectif_atteint,
        "seuil_alerte_pct": seuil_alerte_pct,
        "alerte": alerte,
        "statut": statut,
        "periode_jours": jours,
        "checklist_iso50001": checklist,
        "actions": actions,
        "unites": {"enpi_kwh_m3": "kWh/m3", "enb_kwh_m3": "kWh/m3 (EnB)",
                   "enpi_kwh_kg_dco": "kWh/kg DCO éliminée", "variation_enb_pct": "%"},
        "sources": [ISO_50001_SOURCE] + SOURCES_MODULE,
        "warnings": ["Suivi indicatif (niveau 3) : l'audit interne ISO 50001 et la revue de direction "
                     "restent des processus documentaires hors calcul."],
    }


# ---------------------------------------------------------------------------
# Trajectoire neutralité énergétique DERU 2 (art. 11)
# ---------------------------------------------------------------------------

def _annee_echeance(echeance: str) -> int:
    try:
        d = date.fromisoformat(echeance)
    except ValueError as e:
        raise EauxError(f"echeance au format ISO AAAA-MM-JJ requis, reçu : {echeance!r}") from e
    return d.year


def neutralite_deru2(kwh_j: float, kwh_renouvelable_j: float = 0.0,
                     dco_charge_kg_j: float = 0.0, debit_m3_j: float = 0.0,
                     dco_entree_mg_l: float = 0.0, debut: int = 2025,
                     echeance: str = "2045-12-31") -> Dict[str, Any]:
    """
    Trajectoire de neutralité énergétique d'une STEP selon DERU 2 art. 11
    (directive (UE) 2024/3019) : couverture ENR actuelle, écart à combler,
    paliers linéaires jusqu'à l'échéance (100 % au 31/12/2045), échéances
    d'audits énergétiques (tous les 4 ans, 2028 si >= 100 000 EH, 2032 sinon).

    Hypothèse de planification : consommation constante (kWh/j) ; les leviers
    sont la production ENR et/ou la sobriété (réduction de kwh_j).
    """
    if kwh_j <= 0:
        raise EauxError("kwh_j > 0 requis")
    if kwh_renouvelable_j < 0 or dco_charge_kg_j < 0:
        raise EauxError("kwh_renouvelable_j et dco_charge_kg_j >= 0 requis")
    if debit_m3_j < 0 or dco_entree_mg_l < 0:
        raise EauxError("debit_m3_j et dco_entree_mg_l >= 0 requis")
    annee_ech = _annee_echeance(echeance)
    if not 2000 <= debut <= annee_ech:
        raise EauxError(f"debut (année) dans [2000, {annee_ech}] requis")

    # Charge polluante (kg DCO/j) -> EH (120 g DCO/EH/j)
    charge_kg_j: Optional[float] = dco_charge_kg_j if dco_charge_kg_j > 0 else None
    if charge_kg_j is None and debit_m3_j > 0 and dco_entree_mg_l > 0:
        charge_kg_j = debit_m3_j * dco_entree_mg_l / 1000.0
    eh = (charge_kg_j / EH_DCO_KG_J) if charge_kg_j else None

    seuil = DERU2_ART11["seuil_eh"]
    if eh is None:
        concerne = None
        statut_perimetre = "charge (EH) inconnue : indiquer dco_charge_kg_j ou debit_m3_j + dco_entree_mg_l"
    else:
        concerne = eh >= seuil
        statut_perimetre = (f"concerné par l'art. 11 DERU 2 (>= {seuil} EH)"
                            if concerne else f"hors périmètre art. 11 (< {seuil} EH)")

    couverture_pct = 100.0 * kwh_renouvelable_j / kwh_j
    ecart_kwh_j = kwh_j - kwh_renouvelable_j

    # Paliers linéaires de couverture ENR de `debut` à l'échéance (100 %)
    jalons = sorted({a for a in (debut, 2028, 2032, 2035, 2040, annee_ech) if debut <= a <= annee_ech})
    trajectoire = []
    for a in jalons:
        if annee_ech > debut:
            cible = min(100.0, couverture_pct + (100.0 - couverture_pct) * (a - debut) / (annee_ech - debut))
        else:
            cible = 100.0
        trajectoire.append({
            "annee": a,
            "couverture_enr_cible_pct": round(cible, 1),
            "enr_cible_kwh_j": round(cible / 100.0 * kwh_j, 1),
            "effort_restant_kwh_j": round(max(0.0, kwh_j - cible / 100.0 * kwh_j), 1),
        })

    # Échéances d'audits énergétiques (tous les 4 ans)
    audits: List[Dict[str, Any]] = []
    if concerne:
        regle = next((r for r in DERU2_ART11["audits_energetiques"] if eh >= r["seuil_eh"]),
                     DERU2_ART11["audits_energetiques"][-1])
        annee_premiere = _annee_echeance(regle["premiere_echeance"])
        periode = regle["periodicite_annees"]
        a = max(debut, annee_premiere)
        echeances = []
        while a <= annee_ech:
            echeances.append(a)
            a += periode
        audits.append({"regle": regle, "prochaines_echeances": echeances})

    warnings = [
        "L'obligation de neutralité énergétique de l'art. 11 DERU 2 s'évalue au niveau national "
        "(État membre) ; ce résultat est une aide à la trajectoire par station, pas une conformité réglementaire.",
        "L'énergie renouvelable comptabilisée est produite par/pour le compte de l'exploitant "
        "(sur site ou hors site) ; l'achat d'énergie renouvelable ne compte pas (sauf dérogation 2040/2045).",
        "Trajectoire linéaire indicative à consommation constante (niveau 3, non calée sur site).",
    ]

    return {
        "concerne_deru2_art11": concerne,
        "statut_perimetre": statut_perimetre,
        "charge_eh": round(eh, 0) if eh is not None else None,
        "charge_dco_kg_j": round(charge_kg_j, 3) if charge_kg_j else None,
        "kwh_j": kwh_j,
        "kwh_renouvelable_j": kwh_renouvelable_j,
        "couverture_enr_pct": round(couverture_pct, 2),
        "ecart_kwh_j": round(ecart_kwh_j, 2),
        "objectif": {"echeance": DERU2_ART11["echeance_neutralite"], "couverture_cible_pct": 100.0},
        "trajectoire": trajectoire,
        "audits_energetiques": audits,
        "referentiel_deru2": DERU2_ART11,
        "unites": {"kwh_j": "kWh/j", "ecart_kwh_j": "kWh/j", "couverture_enr_pct": "%",
                   "charge_eh": "EH", "charge_dco_kg_j": "kg DCO/j"},
        "sources": [DERU2_ART11["source"] + ", art. 11", ISO_50001_SOURCE],
        "warnings": warnings,
    }
