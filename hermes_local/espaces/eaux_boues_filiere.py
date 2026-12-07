"""
Gestion des boues de STEP : filières & réglementation (chantier C36, lot 9x).

Module 100 % déterministe, stdlib uniquement, sans appel LLM dans les calculs :
- siccité / tonnage des boues (bilan de masse, enchaîne `eaux.production_boues`
  et `eaux.siccite_desydratation` par import) ;
- bilan masse + coût des filières de destination (épandage, compostage,
  méthanisation, séchage, stockage, incinération, co-incinération, pyrolyse) ;
  la méthanisation peut s'appuyer sur le modèle ADM1 de `eaux_watertap`
  (import différé, repli explicite sur une estimation simplifiée) ;
- conformité réglementaire de l'épandage (arrêté du 8 janvier 1998 modifié :
  teneurs limites ETM/CTO dans les boues et les sols, distances d'isolement,
  pH et pente du sol, dose maximale, périodes d'interdiction, plan d'épandage,
  plafond d'azote en zone vulnérable) ;
- screening PFAS des boues (liste de surveillance directive (UE) 2020/2184 +
  6:2 FTSA/FTAB, seuils de référence internationaux indicatifs — aucun seuil
  réglementaire FR dans les boues à date).

Toutes les tables sont embarquées, sourcées et versionnées (voir SOURCES).
Les coûts de filières et masses volumiques sont INDICATIFS : à caler sur les
contrats et mesures du site.

Compatibilité : Python 3.12+. Aucune dépendance lourde par défaut.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from hermes_local.espaces.eaux import EauxError, production_boues, siccite_desydratation


class BouesFiliereError(EauxError):
    """Erreur du domaine boues (paramètres invalides, filière inconnue, analyses mal formées)."""


# ---------------------------------------------------------------------------
# Sources réglementaires et documentaires (versionnées)
# ---------------------------------------------------------------------------

SOURCES: Dict[str, str] = {
    "arrete_epandage": (
        "Arrêté du 8 janvier 1998 modifié (décret n° 97-1133 du 8/12/1997) fixant les "
        "prescriptions techniques applicables aux épandages de boues sur les sols agricoles "
        "— annexes I (teneurs limites), II (distances d'isolement et délais), III "
        "(valeur agronomique) ; JORF 31/01/1998, NOR ATEE9760538A ; mod. arrêtés 03/06/1998, "
        "17/07/2009, 08/02/2011, 15/09/2020 (version consolidée 2026)"
    ),
    "directive_nitrates": (
        "Directive 91/676/CEE « nitrates » et code de bonnes pratiques agricoles "
        "(arrêté du 22/11/1993 modifié) : plafond 170 kg N total/ha/an en zone vulnérable, "
        "dose maximale de boues 30 t MS/ha sur 3 ans"
    ),
    "pfas_surveillance": (
        "Arrêté du 3 septembre 2025 (modifié par l'arrêté du 20 avril 2026) : campagne de "
        "surveillance PFAS des STEP >= 10 000 EH (IOTA 2.1.1.0) ; directive (UE) 2020/2184 "
        "(20 PFAS EDCH) ; directive (UE) 2024/3019 (DERU 2) — surveillance des boues. "
        "Aucun seuil réglementaire FR dans les boues à date (2026-12) ; des arrêtés "
        "préfectoraux peuvent suspendre l'épandage en cas de dépassement"
    ),
    "seuils_pfas_reference": (
        "Seuils de référence internationaux INDICATIFS (hors FR) : Danemark 2023 — somme 22 "
        "PFAS <= 400 µg/kg MS et PFOA+PFOS+PFNA+PFHxS <= 10 µg/kg MS ; Canada (oct. 2024) — "
        "PFOS <= 50 µg/kg MS"
    ),
    "couts_filieres": (
        "Coûts indicatifs de traitement des boues (ADEME, guides de filières boues, "
        "Recy.net 2024-2026) — en EUR/t de matière brute (MB) ; à caler sur contrat"
    ),
    "masse_volumique": "Masse volumique apparente des boues de STEP (abaque usuel, indicatif)",
    "biogaz": (
        "Méthanisation : 0,35 Nm3 CH4/kg DCO dégradée (valeur usuelle ADM1, 0 °C, 1 atm), "
        "PCI CH4 = 9,94 kWh/Nm3, teneur en CH4 du biogaz ~ 62 % (estimation simplifiée ; "
        "modèle ADM1 WaterTAP en import différé si disponible)"
    ),
}

# ---------------------------------------------------------------------------
# Tables embarquées — arrêté du 8 janvier 1998 modifié
# ---------------------------------------------------------------------------

# Teneurs limites dans les BOUES (annexe I, tableau 1b), mg/kg MS
TENEURS_LIMITES_BOUUES_MG_KG: Dict[str, float] = {
    "cd": 10.0, "cr": 1000.0, "cu": 1000.0, "hg": 10.0,
    "ni": 200.0, "pb": 800.0, "zn": 3000.0,
    "somme_cr_cu_ni_zn": 4000.0,                      # somme ETM
    "pcb_somme_7_congeneres": 0.8,                    # PCB (7 congénères) mg/kg MS
    "fluoranthene": 5.0, "benzo_b_fluoranthene": 2.5, "benzo_k_fluoranthene": 2.5,
    "benzo_a_pyrene": 2.0, "indeno_123cd_pyrene": 1.5,  # HAP mg/kg MS
}

# Teneurs limites dans les SOLS récepteurs (annexe I, tableau 2), mg/kg sol sec
TENEURS_LIMITES_SOLS_MG_KG: Dict[str, float] = {
    "cd": 2.0, "cr": 150.0, "cu": 100.0, "hg": 1.0,
    "ni": 50.0, "pb": 100.0, "zn": 300.0,
}

# Distances d'isolement (annexe II), en mètres
DISTANCES_ISOLEMENT_M: Dict[str, float] = {
    "points_eau_puits_forages_sources": 100.0,        # captages AEP : interdiction en PPR
    "cours_eau_plans_eau_berges": 35.0,
    "cours_eau_berges_pente_superieure_7pct": 200.0,  # si pente de la parcelle > 7 %
    "cours_eau_berges_perimetre_captage_eloigne": 100.0,
    "habitations_erp_zones_loisirs": 100.0,           # immeubles habités ou occupés par des tiers
}

PENTE_MAX_PCT: float = 7.0          # épandage interdit au-delà (sauf aménagements anti-érosion)
PH_MIN_SOL: float = 6.0             # épandage interdit si pH du sol < 6 (sauf 3 conditions cumulées)
DOSE_MAX_T_MS_HA_3ANS: float = 30.0  # dose maximale de boues : 30 t MS/ha sur 3 ans
N_MAX_KG_HA_AN_ZONE_VULNERABLE: float = 170.0  # plafond d'azote total en zone vulnérable (directive nitrates)

# ---------------------------------------------------------------------------
# Tables embarquées — PFAS
# ---------------------------------------------------------------------------

# 20 PFAS de la directive (UE) 2020/2184 (EDCH) + 2 substances liées aux mousses
# anti-incendie (6:2 FTSA, 6:2 FTAB) : liste de la campagne de surveillance
# des STEP >= 10 000 EH (arrêté du 3 septembre 2025 modifié)
PFAS_LISTE_22: List[str] = [
    "pfba", "pfpea", "pfhxa", "pfhpa", "pfoa", "pfna", "pfda", "pfunda", "pfdoda", "pftrda",
    "pfbs", "pfpes", "pfhxs", "pfhps", "pfos", "pfns", "pfds", "pfunds", "pfdods", "pftrds",
    "62ftsa", "62ftab",
]

# Somme des 4 PFAS soumis à seuil au Danemark
PFAS_SOMME_4: List[str] = ["pfoa", "pfos", "pfna", "pfhxs"]

# Seuils de référence internationaux (µg/kg MS = ng/g MS) — INDICATIFS, hors FR
SEUILS_PFAS_REFERENCE_UG_KG: Dict[str, Dict[str, float]] = {
    "danemark": {"somme_22_pfas": 400.0, "somme_pfoa_pfos_pfna_pfhxs": 10.0},
    "canada": {"pfos": 50.0},
}

SEUIL_PFAS_STEP_EH_SURVEILLANCE: int = 10000  # campagne de surveillance obligatoire au-delà

# ---------------------------------------------------------------------------
# Tables embarquées — filières (coûts indicatifs EUR/t MB, masse volumique)
# ---------------------------------------------------------------------------

FILIERES_COUTS_EUR_T_MB: Dict[str, Dict[str, Any]] = {
    "epandage_liquide": {"min": 5.0, "max": 15.0,
                         "description": "Épandage de boues liquides (transport + épandage)"},
    "epandage_solide": {"min": 25.0, "max": 40.0,
                        "description": "Épandage de boues déshydratées (gâteau)"},
    "compostage": {"min": 60.0, "max": 100.0,
                   "description": "Compostage (avec structurant), norme NF U 44-095 visée"},
    "methanisation": {"min": 30.0, "max": 60.0,
                      "description": "Méthanisation (coût de traitement, hors investissement ; "
                                     "recette biogaz valorisée à part)"},
    "sechage": {"min": 100.0, "max": 200.0,
                "description": "Séchage thermique (fort coût énergétique)"},
    "stockage": {"min": 10.0, "max": 20.0,
                 "description": "Stockage intermédiaire sur aire (hors transport ultérieur)"},
    "incineration": {"min": 80.0, "max": 150.0,
                     "description": "Incinération dédiée (détruit les PFAS à haute température)"},
    "co_incineration": {"min": 50.0, "max": 90.0,
                        "description": "Co-incinération (cimenterie, UIOM)"},
    "pyrolyse": {"min": 80.0, "max": 120.0,
                 "description": "Pyrolyse / pyrocarbonisation (ex. PYREG, procédé Suez)"},
}

Filiere = str  # alias de lisibilité

# Masse volumique apparente (t/m3) selon la siccité (% MS) — indicatif
def masse_volumique_boues(siccitie_pct: float) -> float:
    """Masse volumique apparente des boues (t/m3) selon la siccité (% MS)."""
    if not 0.0 < siccitie_pct <= 100.0:
        raise BouesFiliereError(f"siccité hors ]0, 100] : {siccitie_pct}")
    if siccitie_pct < 10.0:
        return 1.00   # boues liquides
    if siccitie_pct < 20.0:
        return 1.02   # boues épaissies / pâteuses
    return 1.05       # gâteau déshydraté (siccité >= 20 % MS)


# ---------------------------------------------------------------------------
# Utilitaires de parsing (params skills en chaînes "cle=valeur;cle=valeur")
# ---------------------------------------------------------------------------

_BOOL_VRAI = {"1", "true", "oui", "yes", "o"}
_BOOL_FAUX = {"0", "false", "non", "no", "n", ""}


def _parse_clefs_valeurs(texte: str) -> Dict[str, str]:
    """Parse 'cd=5;zn=1200' -> {'cd': '5', 'zn': '1200'}. Vide -> {}."""
    if not texte or not texte.strip():
        return {}
    out: Dict[str, str] = {}
    for bloc in texte.split(";"):
        bloc = bloc.strip()
        if not bloc:
            continue
        if "=" not in bloc:
            raise BouesFiliereError(f"bloc mal formé (attendu cle=valeur) : {bloc!r}")
        cle, val = bloc.split("=", 1)
        cle = cle.strip().lower().replace(" ", "_").replace("-", "_")
        val = val.strip()
        if not cle:
            raise BouesFiliereError(f"clé vide dans le bloc {bloc!r}")
        out[cle] = val
    return out


def _parse_float(d: Dict[str, str], cle: str, defaut: Optional[float] = None) -> float:
    if cle not in d:
        if defaut is None:
            raise BouesFiliereError(f"clé manquante : {cle!r}")
        return defaut
    try:
        return float(d[cle])
    except ValueError as e:
        raise BouesFiliereError(f"valeur non numérique pour {cle!r} : {d[cle]!r}") from e


def _parse_bool(d: Dict[str, str], cle: str, defaut: bool = False) -> bool:
    if cle not in d:
        return defaut
    v = d[cle].strip().lower()
    if v in _BOOL_VRAI:
        return True
    if v in _BOOL_FAUX:
        return False
    raise BouesFiliereError(f"valeur booléenne attendue pour {cle!r} : {d[cle]!r}")


def _parse_analyses(texte: str, limites: Dict[str, float], contexte: str) -> Dict[str, float]:
    """Parse des analyses chimiques et ne garde que les clés reconnues (limites connues)."""
    bruts = _parse_clefs_valeurs(texte)
    out: Dict[str, float] = {}
    for cle, val in bruts.items():
        if cle not in limites:
            raise BouesFiliereError(f"{contexte} : paramètre inconnu {cle!r} "
                                    f"(attendus : {sorted(limites)})")
        out[cle] = _parse_float({cle: val}, cle)
    return out


def _parse_filiere_liste(texte: str) -> List[str]:
    """Parse 'epandage_solide,compostage' -> liste normalisée de filières connues."""
    if not texte or not texte.strip():
        raise BouesFiliereError("liste de filières vide")
    filieres = [f.strip().lower().replace(" ", "_").replace("-", "_")
                for f in texte.split(",") if f.strip()]
    inconnues = [f for f in filieres if f not in FILIERES_COUTS_EUR_T_MB]
    if inconnues:
        raise BouesFiliereError(f"filières inconnues : {inconnues} "
                                f"(disponibles : {sorted(FILIERES_COUTS_EUR_T_MB)})")
    if len(set(filieres)) != len(filieres):
        raise BouesFiliereError(f"filières en double : {filieres}")
    return filieres


def _parse_repartition(texte: str, filieres: List[str]) -> List[float]:
    """Parse '0.7,0.2,0.1' -> fractions normalisées sommant à 1 (égale si vide)."""
    if not texte or not texte.strip():
        return [1.0 / len(filieres)] * len(filieres)
    vals = [float(x) for x in texte.split(",") if x.strip()]
    if len(vals) != len(filieres):
        raise BouesFiliereError(f"répartition : {len(vals)} valeurs pour {len(filieres)} filières")
    if any(v < 0 for v in vals) or sum(vals) <= 0:
        raise BouesFiliereError(f"répartition invalide (fractions >= 0, somme > 0) : {vals}")
    total = sum(vals)
    return [v / total for v in vals]


# ---------------------------------------------------------------------------
# 1. Siccité & tonnage (skill eaux_boues_siccite)
# ---------------------------------------------------------------------------

def siccite_tonnage(debit_m3_j: float = 1000.0, mes_in_g_m3: float = 300.0,
                    mes_out_g_m3: float = 20.0, dco_in_g_m3: float = 450.0,
                    dco_out_g_m3: float = 50.0, rendement_y: float = 0.45,
                    siccite_init_pct: float = 4.0, siccite_cible_pct: float = 20.0,
                    jours_an: int = 365) -> Dict[str, Any]:
    """
    Production de boues + déshydratation : tonnage de gâteau (t MB/an), volume
    (m3/an), eau à retirer (kg/j) et matière sèche (t MS/an).

    Enchaîne `eaux.production_boues` (kg MS/j) et `eaux.siccite_desydratation`.
    Bilan de conservation exact (confiance 2) ; la siccité cible dépend du
    procédé de déshydratation (centrifugeuse, filtre-presse, lit de séchage...).
    """
    if not 0.0 < siccite_init_pct < 100.0:
        raise BouesFiliereError(f"siccite_init_pct dans ]0, 100[ requis : {siccite_init_pct}")
    if not siccite_init_pct < siccite_cible_pct <= 100.0:
        raise BouesFiliereError(
            f"siccite_cible_pct doit être > siccite_init_pct et <= 100 : {siccite_cible_pct}")
    if jours_an <= 0:
        raise BouesFiliereError(f"jours_an > 0 requis : {jours_an}")

    prod = production_boues(debit_m3_j, mes_in_g_m3, mes_out_g_m3,
                            dco_in_g_m3, dco_out_g_m3, rendement_y=rendement_y)
    ms_kg_j = prod["boues_ms_kg_j"]
    if ms_kg_j <= 0:
        raise BouesFiliereError("production de boues nulle (MES/DCO à vérifier)")
    masse_boues_kg_j = ms_kg_j / (siccite_init_pct / 100.0)
    des = siccite_desydratation(masse_boues_kg_j, siccite_init_pct, siccite_cible_pct)
    mv = masse_volumique_boues(siccite_cible_pct)

    gateau_kg_j = des["masse_gateau_kg"]
    return {
        "debit_m3_j": debit_m3_j,
        "boues_ms_kg_j": ms_kg_j,
        "boues_ms_t_an": round(ms_kg_j * jours_an / 1000.0, 3),
        "masse_boues_liquides_kg_j": round(masse_boues_kg_j, 3),
        "siccite_init_pct": siccite_init_pct,
        "siccite_cible_pct": siccite_cible_pct,
        "eau_a_retirer_kg_j": des["eau_a_retirer_kg"],
        "masse_gateau_kg_j": round(gateau_kg_j, 3),
        "masse_gateau_t_an": round(gateau_kg_j * jours_an / 1000.0, 3),
        "masse_volumique_gateau_t_m3": mv,
        "volume_gateau_m3_an": round(gateau_kg_j * jours_an / 1000.0 / mv, 2),
        "jours_an": jours_an,
        "unites": {"boues_ms_kg_j": "kg MS/j", "boues_ms_t_an": "t MS/an",
                   "masse_gateau_t_an": "t MB/an", "volume_gateau_m3_an": "m3/an",
                   "eau_a_retirer_kg_j": "kg eau/j", "masse_volumique_gateau_t_m3": "t/m3",
                   "siccite_init_pct": "% MS", "siccite_cible_pct": "% MS"},
        "sources": [SOURCES["arrete_epandage"], "hermes_local.espaces.eaux (production_boues, "
                    "siccite_desydratation)", SOURCES["masse_volumique"]],
    }


# ---------------------------------------------------------------------------
# 2. Bilan masse + coût des filières (skill eaux_filiere_boues)
# ---------------------------------------------------------------------------

def _bilan_methanisation(t_ms_an: float, siccite_pct: float, jours_an: int,
                         dco_par_ms_kg: float, taux_degradation: float,
                         prod_ch4_nm3_kg_dco: float, teneur_ch4: float,
                         pci_ch4_kwh_nm3: float, rendement_cogen: float,
                         prix_elec_eur_kwh: float, avec_adm1: bool,
                         volume_digesteur_m3: float) -> Dict[str, Any]:
    """Bilan méthanisation : biogaz/énergie (estimation simplifiée) + lien ADM1 optionnel."""
    dco_kg_an = t_ms_an * 1000.0 * dco_par_ms_kg
    dco_degradee_kg_an = dco_kg_an * taux_degradation
    ch4_nm3_an = dco_degradee_kg_an * prod_ch4_nm3_kg_dco
    biogaz_nm3_an = ch4_nm3_an / teneur_ch4 if teneur_ch4 > 0 else 0.0
    kwh_ch4_an = ch4_nm3_an * pci_ch4_kwh_nm3
    kwh_elec_an = kwh_ch4_an * rendement_cogen
    recette_eur_an = kwh_elec_an * prix_elec_eur_kwh

    res: Dict[str, Any] = {
        "t_ms_an": round(t_ms_an, 3),
        "dco_boues_kg_an": round(dco_kg_an, 1),
        "dco_degradee_kg_an": round(dco_degradee_kg_an, 1),
        "taux_degradation": taux_degradation,
        "ch4_nm3_an": round(ch4_nm3_an, 1),
        "biogaz_nm3_an": round(biogaz_nm3_an, 1),
        "teneur_ch4_biogaz": teneur_ch4,
        "energie_ch4_kwh_an": round(kwh_ch4_an, 1),
        "energie_elec_cogen_kwh_an": round(kwh_elec_an, 1),
        "recette_cogen_eur_an": round(recette_eur_an, 2),
        "modele": "estimation simplifiée (0,35 Nm3 CH4/kg DCO dégradée)",
        "lien_adm1": None,
    }
    if avec_adm1:
        # Lien ADM1/eaux_digestion en import différé (pattern WaterTAP) :
        # si WaterTAP/Pyomo absent, repli explicite sur l'estimation simplifiée.
        mv = masse_volumique_boues(siccite_pct)
        debit_m3_j = (t_ms_an * 1000.0 / (siccite_pct / 100.0)) / mv / jours_an
        try:
            from hermes_local.espaces.eaux_watertap import digestion_anaerobie
            adm1 = digestion_anaerobie(debit_m3_j=debit_m3_j,
                                       volume_liquide_m3=volume_digesteur_m3)
            res["modele"] = "ADM1 (WaterTAP) + estimation simplifiée"
            res["lien_adm1"] = {
                "module": "hermes_local.espaces.eaux_watertap.digestion_anaerobie",
                "debit_digesteur_m3_j": round(debit_m3_j, 4),
                "biogaz_ch4_m3_j_adm1": adm1["biogaz_ch4_m3_j"],
                "biogaz_ch4_m3_an_adm1": round(adm1["biogaz_ch4_m3_j"] * jours_an, 1),
                "dco_soluble_sortie_kg_m3_adm1": adm1["dco_soluble_sortie_kg_m3"],
                "solveur": adm1["solveur"],
            }
        except EauxError as e:
            res["lien_adm1"] = {
                "module": "hermes_local.espaces.eaux_watertap.digestion_anaerobie",
                "disponible": False,
                "motif": str(e),
                "repli": "estimation simplifiée retenue (0,35 Nm3 CH4/kg DCO dégradée)",
            }
    return res


def filiere_boues(boues_ms_t_an: float = 1000.0, siccite_gateau_pct: float = 20.0,
                  filieres: str = "epandage_solide", repartition: str = "",
                  jours_an: int = 365,
                  dco_par_ms_kg: float = 1.3, taux_degradation: float = 0.45,
                  prod_ch4_nm3_kg_dco: float = 0.35, teneur_ch4_biogaz: float = 0.62,
                  pci_ch4_kwh_nm3: float = 9.94, rendement_cogen: float = 0.38,
                  prix_elec_eur_kwh: float = 0.15,
                  avec_adm1: bool = False, volume_digesteur_m3: float = 3400.0) -> Dict[str, Any]:
    """
    Bilan masse + coût des filières de destination des boues (skill eaux_filiere_boues).

    `filieres` : liste CSV parmi les clés de FILIERES_COUTS_EUR_T_MB
    (epandage_liquide, epandage_solide, compostage, methanisation, sechage,
    stockage, incineration, co_incineration, pyrolyse).
    `repartition` : fractions CSV (ex. '0.7,0.2,0.1'), réparties à parts égales si vide.
    Retourne par filière : t MS/an, t MB/an, volume m3/an, coût EUR/an (min/max/moyen) ;
    si méthanisation : bilan biogaz/énergie (+ ADM1 en import différé si avec_adm1).
    Coûts indicatifs (confiance 3) : à caler sur les contrats du site.
    """
    if boues_ms_t_an <= 0:
        raise BouesFiliereError(f"boues_ms_t_an > 0 requis : {boues_ms_t_an}")
    if not 0.0 < siccite_gateau_pct <= 100.0:
        raise BouesFiliereError(f"siccite_gateau_pct dans ]0, 100] requis : {siccite_gateau_pct}")
    if jours_an <= 0:
        raise BouesFiliereError(f"jours_an > 0 requis : {jours_an}")
    if not 0.0 < taux_degradation <= 1.0:
        raise BouesFiliereError(f"taux_degradation dans ]0, 1] requis : {taux_degradation}")
    if not 0.0 < teneur_ch4_biogaz <= 1.0:
        raise BouesFiliereError(f"teneur_ch4_biogaz dans ]0, 1] requis : {teneur_ch4_biogaz}")

    liste_filieres = _parse_filiere_liste(filieres)
    fractions = _parse_repartition(repartition, liste_filieres)
    mv = masse_volumique_boues(siccite_gateau_pct)
    masse_mb_t_an = boues_ms_t_an / (siccite_gateau_pct / 100.0)
    volume_m3_an = masse_mb_t_an / mv

    detail: List[Dict[str, Any]] = []
    for filiere, frac in zip(liste_filieres, fractions):
        t_ms = boues_ms_t_an * frac
        t_mb = masse_mb_t_an * frac
        couts = FILIERES_COUTS_EUR_T_MB[filiere]
        detail.append({
            "filiere": filiere,
            "description": couts["description"],
            "fraction": round(frac, 6),
            "t_ms_an": round(t_ms, 3),
            "t_mb_an": round(t_mb, 3),
            "volume_m3_an": round(t_mb / mv, 2),
            "cout_eur_an_min": round(t_mb * couts["min"], 2),
            "cout_eur_an_max": round(t_mb * couts["max"], 2),
            "cout_eur_an_moyen": round(t_mb * (couts["min"] + couts["max"]) / 2.0, 2),
            "cout_eur_t_ms_moyen": round((couts["min"] + couts["max"]) / 2.0 / (siccite_gateau_pct / 100.0), 2),
        })

    methano: Optional[Dict[str, Any]] = None
    recette = 0.0
    if "methanisation" in liste_filieres:
        frac_m = dict(zip(liste_filieres, fractions))["methanisation"]
        methano = _bilan_methanisation(
            boues_ms_t_an * frac_m, siccite_gateau_pct, jours_an,
            dco_par_ms_kg, taux_degradation, prod_ch4_nm3_kg_dco, teneur_ch4_biogaz,
            pci_ch4_kwh_nm3, rendement_cogen, prix_elec_eur_kwh, avec_adm1, volume_digesteur_m3)
        recette = methano["recette_cogen_eur_an"]

    tot_min = sum(f["cout_eur_an_min"] for f in detail)
    tot_max = sum(f["cout_eur_an_max"] for f in detail)
    tot_moy = sum(f["cout_eur_an_moyen"] for f in detail)

    warnings: List[str] = [
        "Coûts indicatifs (EUR/t MB) non calés sur site — à remplacer par les prix du contrat.",
        "Bilan méthanisation : estimation simplifiée déterministe" +
        (" avec modèle ADM1 (WaterTAP) si disponible." if avec_adm1 else
         " ; activer avec_adm1=true pour tenter le modèle ADM1 (WaterTAP, import différé)."),
        "La méthanisation ne détruit ni les métaux lourds ni les PFAS : le digestat "
        "retombe sous le même régime réglementaire (arrêté du 8/01/1998).",
    ]
    if "epandage_solide" in liste_filieres or "epandage_liquide" in liste_filieres:
        warnings.append("L'épandage est soumis à eaux_epandage_conforme (teneurs, distances, "
                        "périodes, dose) et au screening PFAS (eaux_boues_pfas).")

    return {
        "entree": {
            "boues_ms_t_an": round(boues_ms_t_an, 3),
            "siccite_gateau_pct": siccite_gateau_pct,
            "masse_mb_t_an": round(masse_mb_t_an, 3),
            "volume_m3_an": round(volume_m3_an, 2),
            "masse_volumique_t_m3": mv,
            "jours_an": jours_an,
        },
        "filieres": detail,
        "methanisation": methano,
        "totaux": {
            "t_ms_an": round(boues_ms_t_an, 3),
            "t_mb_an": round(masse_mb_t_an, 3),
            "cout_eur_an_min": round(tot_min, 2),
            "cout_eur_an_max": round(tot_max, 2),
            "cout_eur_an_moyen": round(tot_moy, 2),
            "cout_eur_t_ms_moyen": round(tot_moy / boues_ms_t_an, 2),
            "recette_methanisation_eur_an": round(recette, 2),
            "cout_net_moyen_eur_an": round(tot_moy - recette, 2),
        },
        "unites": {"t_ms_an": "t MS/an", "t_mb_an": "t MB/an", "volume_m3_an": "m3/an",
                   "cout_eur_an_min": "EUR/an (borne min)", "cout_eur_an_max": "EUR/an (borne max)",
                   "cout_eur_an_moyen": "EUR/an", "ch4_nm3_an": "Nm3 CH4/an",
                   "biogaz_nm3_an": "Nm3 biogaz/an", "energie_elec_cogen_kwh_an": "kWh elec/an",
                   "recette_methanisation_eur_an": "EUR/an"},
        "warnings": warnings,
        "sources": [SOURCES["couts_filieres"], SOURCES["biogaz"], SOURCES["masse_volumique"],
                    SOURCES["arrete_epandage"], SOURCES["pfas_surveillance"]],
    }


# ---------------------------------------------------------------------------
# 3. Conformité réglementaire de l'épandage (skill eaux_epandage_conforme)
# ---------------------------------------------------------------------------

def epandage_conforme(analyses_boues: str = "", analyses_sol: str = "", parcelle: str = "",
                      periode: str = "", dose_t_ms_ha_3ans: float = 0.0,
                      apport_n_kg_ha_an: float = 0.0, plan_epandage: bool = False,
                      pfas_conforme: Optional[bool] = None) -> Dict[str, Any]:
    """
    Screening de conformité d'un épandage de boues (skill eaux_epandage_conforme).

    - analyses_boues : 'cd=5;zn=1200;pcb_somme_7_congeneres=0.2' (mg/kg MS, clés de
      TENEURS_LIMITES_BOUUES_MG_KG)
    - analyses_sol   : 'cd=1;zn=200' (mg/kg sol sec, clés de TENEURS_LIMITES_SOLS_MG_KG)
    - parcelle       : 'surface_ha=20;dist_pt_eau_m=150;dist_cours_eau_m=40;dist_habitation_m=120;
      pente_pct=3;ph_sol=6.5;perimetre_captage_eloigne=0'
    - periode        : 'sol_gele=0;neige=0;pluie_forte=0;sol_detrempe=0;zone_vulnerable=1'
    - dose_t_ms_ha_3ans : dose prévue (t MS/ha sur 3 ans, plafond 30)
    - apport_n_kg_ha_an : azote total apporté (kg N/ha/an ; plafond 170 en zone vulnérable)
    - plan_epandage  : True si étude préalable + programme prévisionnel en place (R.211-33/39)
    - pfas_conforme  : résultat du screening PFAS (None = non évalué)

    Retourne conforme (bool), la liste des non-conformités et les distances minimales
    exigées (arrêté du 8/01/1998 modifié, annexes I et II). Screening déterministe :
    la conformité définitive reste du ressort de l'étude préalable et du préfet.
    """
    if dose_t_ms_ha_3ans < 0:
        raise BouesFiliereError(f"dose_t_ms_ha_3ans >= 0 requis : {dose_t_ms_ha_3ans}")
    if apport_n_kg_ha_an < 0:
        raise BouesFiliereError(f"apport_n_kg_ha_an >= 0 requis : {apport_n_kg_ha_an}")

    ana_b = _parse_analyses(analyses_boues, TENEURS_LIMITES_BOUUES_MG_KG, "analyses_boues")
    ana_s = _parse_analyses(analyses_sol, TENEURS_LIMITES_SOLS_MG_KG, "analyses_sol")
    par = _parse_clefs_valeurs(parcelle)
    per = _parse_clefs_valeurs(periode)

    surface_ha = _parse_float(par, "surface_ha", 0.0)
    if surface_ha < 0:
        raise BouesFiliereError(f"surface_ha >= 0 requis : {surface_ha}")
    dist_pt_eau = _parse_float(par, "dist_pt_eau_m", None)
    dist_cours_eau = _parse_float(par, "dist_cours_eau_m", None)
    dist_hab = _parse_float(par, "dist_habitation_m", None)
    pente_pct = _parse_float(par, "pente_pct", 0.0)
    ph_sol = _parse_float(par, "ph_sol", None)
    perimetre_captage = _parse_bool(par, "perimetre_captage_eloigne", False)

    sol_gele = _parse_bool(per, "sol_gele", False)
    neige = _parse_bool(per, "neige", False)
    pluie_forte = _parse_bool(per, "pluie_forte", False)
    sol_detrempe = _parse_bool(per, "sol_detrempe", False)
    zone_vulnerable = _parse_bool(per, "zone_vulnerable", False)

    non_conformites: List[str] = []

    # 1. Teneurs limites dans les boues (annexe I, tableau 1b)
    for cle, limite in TENEURS_LIMITES_BOUUES_MG_KG.items():
        if cle == "somme_cr_cu_ni_zn":
            continue  # calculée ci-dessous
        if cle in ana_b and ana_b[cle] > limite:
            non_conformites.append(
                f"teneur boue {cle} = {ana_b[cle]} mg/kg MS > limite {limite} mg/kg MS "
                f"(arrêté 8/01/1998, annexe I tab. 1b)")
    if all(c in ana_b for c in ("cr", "cu", "ni", "zn")):
        somme = ana_b["cr"] + ana_b["cu"] + ana_b["ni"] + ana_b["zn"]
        if somme > TENEURS_LIMITES_BOUUES_MG_KG["somme_cr_cu_ni_zn"]:
            non_conformites.append(
                f"somme Cr+Cu+Ni+Zn = {somme} mg/kg MS > limite "
                f"{TENEURS_LIMITES_BOUUES_MG_KG['somme_cr_cu_ni_zn']} mg/kg MS (annexe I tab. 1b)")

    # 2. Teneurs limites dans le sol récepteur (annexe I, tableau 2)
    for cle, limite in TENEURS_LIMITES_SOLS_MG_KG.items():
        if cle in ana_s and ana_s[cle] > limite:
            non_conformites.append(
                f"teneur sol {cle} = {ana_s[cle]} mg/kg sol > limite {limite} mg/kg sol "
                f"(arrêté 8/01/1998, annexe I tab. 2)")

    # 3. pH du sol
    if ph_sol is not None and ph_sol < PH_MIN_SOL:
        non_conformites.append(
            f"pH du sol = {ph_sol} < {PH_MIN_SOL} : épandage interdit (sauf 3 conditions "
            f"cumulées de l'arrêté 8/01/1998)")

    # 4. Pente de la parcelle
    dist_berges_exigee = DISTANCES_ISOLEMENT_M["cours_eau_plans_eau_berges"]
    if perimetre_captage:
        dist_berges_exigee = max(dist_berges_exigee,
                                 DISTANCES_ISOLEMENT_M["cours_eau_berges_perimetre_captage_eloigne"])
    if pente_pct > PENTE_MAX_PCT:
        non_conformites.append(
            f"pente de la parcelle = {pente_pct} % > {PENTE_MAX_PCT} % : épandage interdit "
            f"(sauf aménagements anti-érosion)")
        dist_berges_exigee = max(dist_berges_exigee,
                                 DISTANCES_ISOLEMENT_M["cours_eau_berges_pente_superieure_7pct"])

    # 5. Distances d'isolement (annexe II)
    if dist_pt_eau is not None and dist_pt_eau < DISTANCES_ISOLEMENT_M["points_eau_puits_forages_sources"]:
        non_conformites.append(
            f"distance point d'eau = {dist_pt_eau} m < "
            f"{DISTANCES_ISOLEMENT_M['points_eau_puits_forages_sources']} m exigés (annexe II)")
    if dist_cours_eau is not None and dist_cours_eau < dist_berges_exigee:
        detail = f"(annexe II ; pente {pente_pct} %"
        if perimetre_captage:
            detail += ", périmètre captage éloigné"
        detail += ")"
        non_conformites.append(
            f"distance cours d'eau = {dist_cours_eau} m < {dist_berges_exigee} m exigés {detail}")
    if dist_hab is not None and dist_hab < DISTANCES_ISOLEMENT_M["habitations_erp_zones_loisirs"]:
        non_conformites.append(
            f"distance habitation/ERP = {dist_hab} m < "
            f"{DISTANCES_ISOLEMENT_M['habitations_erp_zones_loisirs']} m exigés (annexe II)")

    # 6. Dose maximale : 30 t MS/ha sur 3 ans
    if dose_t_ms_ha_3ans > DOSE_MAX_T_MS_HA_3ANS:
        non_conformites.append(
            f"dose = {dose_t_ms_ha_3ans} t MS/ha/3 ans > plafond {DOSE_MAX_T_MS_HA_3ANS} "
            f"t MS/ha/3 ans (code de bonnes pratiques agricoles)")

    # 7. Plafond d'azote en zone vulnérable (directive nitrates)
    if zone_vulnerable and apport_n_kg_ha_an > N_MAX_KG_HA_AN_ZONE_VULNERABLE:
        non_conformites.append(
            f"apport N = {apport_n_kg_ha_an} kg N/ha/an > plafond "
            f"{N_MAX_KG_HA_AN_ZONE_VULNERABLE} kg N/ha/an en zone vulnérable (directive 91/676/CEE)")

    # 8. Périodes d'interdiction (sol gelé, enneigé, détrempé, fortes pluies)
    for cle, lib in (("sol_gele", "sol gelé"), ("neige", "sol enneigé"),
                     ("pluie_forte", "fortes pluies"), ("sol_detrempe", "sol détrempé")):
        if _parse_bool(per, cle, False):
            non_conformites.append(f"épandage interdit : {lib} (arrêté 8/01/1998, art. 11)")

    # 9. Plan d'épandage / étude préalable (R.211-33 et R.211-39 du code de l'environnement)
    if not plan_epandage:
        non_conformites.append("étude préalable + programme prévisionnel d'épandage requis "
                               "(art. R.211-33 et R.211-39 du code de l'environnement)")

    # 10. PFAS (résultat du screening eaux_boues_pfas)
    if pfas_conforme is False:
        non_conformites.append("PFAS hors seuils de référence : épandage suspendu, notifier le "
                               "préfet (arrêtés préfectoraux PFAS) et orienter vers une filière "
                               "thermique (incinération/pyrolyse)")

    conforme = not non_conformites
    return {
        "conforme": conforme,
        "non_conformites": non_conformites,
        "analyses_boues_mg_kg_ms": ana_b,
        "analyses_sol_mg_kg": ana_s,
        "parcelle": {"surface_ha": surface_ha, "pente_pct": pente_pct, "ph_sol": ph_sol,
                     "dist_pt_eau_m": dist_pt_eau, "dist_cours_eau_m": dist_cours_eau,
                     "dist_habitation_m": dist_hab, "perimetre_captage_eloigne": perimetre_captage},
        "periode": {"sol_gele": sol_gele, "neige": neige, "pluie_forte": pluie_forte,
                    "sol_detrempe": sol_detrempe, "zone_vulnerable": zone_vulnerable},
        "dose_t_ms_ha_3ans": dose_t_ms_ha_3ans,
        "apport_n_kg_ha_an": apport_n_kg_ha_an,
        "distances_minimales_m": {
            "points_eau_puits_forages_sources": DISTANCES_ISOLEMENT_M["points_eau_puits_forages_sources"],
            "cours_eau_berges": dist_berges_exigee,
            "habitations_erp_zones_loisirs": DISTANCES_ISOLEMENT_M["habitations_erp_zones_loisirs"],
        },
        "plafonds": {"pente_max_pct": PENTE_MAX_PCT, "ph_min_sol": PH_MIN_SOL,
                     "dose_max_t_ms_ha_3ans": DOSE_MAX_T_MS_HA_3ANS,
                     "n_max_kg_ha_an_zone_vulnerable": N_MAX_KG_HA_AN_ZONE_VULNERABLE},
        "unites": {"analyses_boues_mg_kg_ms": "mg/kg MS", "analyses_sol_mg_kg": "mg/kg sol sec",
                   "dose_t_ms_ha_3ans": "t MS/ha/3 ans", "apport_n_kg_ha_an": "kg N/ha/an",
                   "distances_minimales_m": "m", "surface_ha": "ha"},
        "sources": [SOURCES["arrete_epandage"], SOURCES["directive_nitrates"],
                    SOURCES["pfas_surveillance"]],
    }


# ---------------------------------------------------------------------------
# 4. Screening PFAS des boues (skill eaux_boues_pfas)
# ---------------------------------------------------------------------------

def pfas_screening(analyses_pfas_ug_kg: str = "", seuil_ref: str = "danemark",
                   step_eh: int = 0) -> Dict[str, Any]:
    """
    Screening PFAS des boues (skill eaux_boues_pfas), en µg/kg MS (= ng/g MS).

    - analyses_pfas_ug_kg : 'pfos=8.5;pfoa=6.2;...' (clés de PFAS_LISTE_22, minuscules)
    - seuil_ref : 'danemark' (somme 22 PFAS <= 400 et PFOA+PFOS+PFNA+PFHxS <= 10 µg/kg MS),
      'canada' (PFOS <= 50 µg/kg MS), ou 'aucun' (pas de comparaison, surveillance seule)
    - step_eh   : capacité nominale de la STEP (EH) ; >= 10 000 EH -> campagne de
      surveillance PFAS obligatoire (arrêté du 3/09/2025 modifié)

    Aucun seuil réglementaire FR dans les boues à date (2026-12) : les seuils
    comparés sont des références internationales INDICATIVES ; en cas de
    dépassement, suspendre l'épandage et notifier le préfet.
    """
    bruts = _parse_clefs_valeurs(analyses_pfas_ug_kg)
    analyses: Dict[str, float] = {}
    for cle, val in bruts.items():
        if cle not in PFAS_LISTE_22:
            raise BouesFiliereError(f"PFAS inconnu {cle!r} (liste de surveillance : {PFAS_LISTE_22})")
        analyses[cle] = _parse_float({cle: val}, cle)
        if analyses[cle] < 0:
            raise BouesFiliereError(f"concentration PFAS >= 0 requise pour {cle!r}")

    seuil_ref = (seuil_ref or "danemark").strip().lower()
    if seuil_ref not in (*SEUILS_PFAS_REFERENCE_UG_KG, "aucun", "france"):
        raise BouesFiliereError(f"seuil_ref inconnu : {seuil_ref!r} "
                                f"(attendus : {sorted(SEUILS_PFAS_REFERENCE_UG_KG)}, 'aucun')")
    if step_eh < 0:
        raise BouesFiliereError(f"step_eh >= 0 requis : {step_eh}")

    non_mesurees = [p for p in PFAS_LISTE_22 if p not in analyses]
    somme_22 = sum(analyses.get(p, 0.0) for p in PFAS_LISTE_22)
    somme_4 = sum(analyses.get(p, 0.0) for p in PFAS_SOMME_4)
    pfos = analyses.get("pfos", 0.0)

    depassements: List[str] = []
    seuils_utilises: Dict[str, float] = {}
    if seuil_ref in SEUILS_PFAS_REFERENCE_UG_KG:
        for cle, seuil in SEUILS_PFAS_REFERENCE_UG_KG[seuil_ref].items():
            seuils_utilises[cle] = seuil
            valeur = somme_22 if cle == "somme_22_pfas" else \
                (somme_4 if cle == "somme_pfoa_pfos_pfna_pfhxs" else pfos)
            if valeur > seuil:
                depassements.append(f"{cle} = {round(valeur, 3)} µg/kg MS > seuil {seuil} "
                                    f"µg/kg MS (référence {seuil_ref})")
    conforme: Optional[bool] = None if seuil_ref in ("aucun", "france") else not depassements

    surveillance = step_eh >= SEUIL_PFAS_STEP_EH_SURVEILLANCE
    if depassements:
        recommandation = ("Dépassement des seuils de référence PFAS : suspendre l'épandage, "
                          "notifier le préfet (arrêtés préfectoraux PFAS) et orienter les boues "
                          "vers une filière thermique (incinération / pyrolyse) qui détruit les PFAS.")
    elif surveillance:
        recommandation = ("Campagne de surveillance PFAS obligatoire (STEP >= 10 000 EH, arrêté "
                          "du 3/09/2025 modifié) : poursuivre le suivi et conserver les résultats "
                          "dans le registre ; réexécuter ce screening à chaque campagne.")
    else:
        recommandation = ("Aucune obligation de surveillance réglementaire (STEP < 10 000 EH) ; "
                          "screening indicatif par rapport aux seuils de référence internationaux.")

    return {
        "analyses_pfas_ug_kg_ms": analyses,
        "substances_non_mesurees": non_mesurees,
        "somme_22_pfas_ug_kg_ms": round(somme_22, 4),
        "somme_pfoa_pfos_pfna_pfhxs_ug_kg_ms": round(somme_4, 4),
        "pfos_ug_kg_ms": round(pfos, 4),
        "seuil_ref": seuil_ref,
        "seuils_reference_ug_kg_ms": seuils_utilises,
        "conforme": conforme,
        "depassements": depassements,
        "step_eh": step_eh,
        "surveillance_obligatoire": surveillance,
        "recommandation": recommandation,
        "unites": {"analyses_pfas_ug_kg_ms": "µg/kg MS (= ng/g MS)",
                   "somme_22_pfas_ug_kg_ms": "µg/kg MS", "seuils_reference_ug_kg_ms": "µg/kg MS",
                   "step_eh": "EH"},
        "sources": [SOURCES["pfas_surveillance"], SOURCES["seuils_pfas_reference"]],
    }
