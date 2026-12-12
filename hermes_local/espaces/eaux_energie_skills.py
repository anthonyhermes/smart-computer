"""Skills du domaine « énergie des STEP / ISO 50001 » (chantier C31, lot 9x) — SKILLS_ENERGIE.

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS,
dataclass Skill), identiques au format de materiaux_skills.py :
- "nom"         : identifiant du skill (préfixe eaux_) ;
- "description" : description pour le LLM ;
- "params"      : dict nom -> type ("float", "str", "int") — chaque nom de
                  paramètre porte un suffixe d'unité reconnu par
                  core.fiche.unite_reconnue (ex. _m3_j, _kwh_j, _kg_j, _bar,
                  _pct, _mg_l, _m) ou figure dans la liste blanche ;
- "write"       : False (calcul pur, aucune écriture) ;
- "handler"     : fonction cible (renvoie un dict JSON-sérialisable avec
                  unités et sources) ;
- "confiance"   : 3 = dimensionnement préliminaire / aide au pilotage
                  déterministe, non calé sur site (voir core.fiche.NIVEAUX_CONFIANCE).

Briques amont réutilisées par import : eaux_dim.pompage (skill eaux_pompage)
et eaux_dim.sor_depuis_aor (skill eaux_oxygene_opex).

L'enregistrement dans le registre global (BUILTIN_SKILLS, CONFIANCE_PAR_SKILL,
DOMAINES, skills_registry.json) et le câblage cli.py sont faits par le parent
à l'intégration — ne PAS modifier ces fichiers ici.

Compatibilité : Python 3.12+.
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill


def _skill_eaux_bilan_energetique(debit_m3_j: float = 1000.0, kwh_total_j: float = 0.0,
                                   hmt_m: float = 0.0, rendement: float = 0.7,
                                   aor_kg_j: float = 0.0, pression_bar: float = 0.5,
                                   sOTE_pct: float = 25.0, kwh_autres_j: float = 0.0,
                                   dco_eliminee_kg_j: float = 0.0) -> Dict[str, Any]:
    """Bilan élec STEP (kWh/j, kWh/m3, kWh/kg DCO) : pompage HMT + aération AOR->SOR + autres."""
    from hermes_local.espaces.eaux_energie import bilan_energetique
    return bilan_energetique(debit_m3_j, kwh_total_j=kwh_total_j, hmt_m=hmt_m,
                             rendement=rendement, aor_kg_j=aor_kg_j,
                             pression_bar=pression_bar, sOTE_pct=sOTE_pct,
                             kwh_autres_j=kwh_autres_j, dco_eliminee_kg_j=dco_eliminee_kg_j)


def _skill_eaux_kpi_energie(debit_m3_j: float = 1000.0, kwh_j: float = 300.0,
                            kwh_renouvelable_j: float = 0.0, dco_entree_mg_l: float = 0.0,
                            dco_sortie_mg_l: float = 0.0, dco_eliminee_kg_j: float = 0.0,
                            enb_kwh_m3: float = 0.0, jours: int = 1) -> Dict[str, Any]:
    """KPI énergie STEP : kWh/m3, kWh/kg DCO éliminée, part ENR %, position vs benchmarks, évolution vs EnB."""
    from hermes_local.espaces.eaux_energie import kpi_energie
    return kpi_energie(debit_m3_j, kwh_j, kwh_renouvelable_j=kwh_renouvelable_j,
                       dco_entree_mg_l=dco_entree_mg_l, dco_sortie_mg_l=dco_sortie_mg_l,
                       dco_eliminee_kg_j=dco_eliminee_kg_j, enb_kwh_m3=enb_kwh_m3, jours=jours)


def _skill_eaux_iso50001_suivi(kwh_j: float = 300.0, debit_m3_j: float = 1000.0,
                               enb_kwh_m3: float = 0.4, dco_eliminee_kg_j: float = 0.0,
                               ratio_cible: float = 0.0, seuil_alerte_pct: float = 10.0,
                               jours: int = 365) -> Dict[str, Any]:
    """Suivi ISO 50001:2018 : EnPI kWh/m3 vs EnB, objectif chiffré, alertes, checklist des exigences."""
    from hermes_local.espaces.eaux_energie import iso50001_suivi
    return iso50001_suivi(kwh_j, debit_m3_j, enb_kwh_m3, dco_eliminee_kg_j=dco_eliminee_kg_j,
                          ratio_cible=ratio_cible, seuil_alerte_pct=seuil_alerte_pct, jours=jours)


def _skill_eaux_neutralite_deru2(kwh_j: float = 300.0, kwh_renouvelable_j: float = 0.0,
                                 dco_charge_kg_j: float = 0.0, debit_m3_j: float = 0.0,
                                 dco_entree_mg_l: float = 0.0, debut: int = 2025,
                                 echeance: str = "2045-12-31") -> Dict[str, Any]:
    """Trajectoire neutralité énergétique DERU 2 art. 11 (directive (UE) 2024/3019) : couverture ENR, paliers 2045, audits 4 ans."""
    from hermes_local.espaces.eaux_energie import neutralite_deru2
    return neutralite_deru2(kwh_j, kwh_renouvelable_j=kwh_renouvelable_j,
                            dco_charge_kg_j=dco_charge_kg_j, debit_m3_j=debit_m3_j,
                            dco_entree_mg_l=dco_entree_mg_l, debut=debut, echeance=echeance)


SKILLS_ENERGIE: List[Skill] = [
    Skill(
        nom="eaux_bilan_energetique",
        description="Bilan électrique d'une STEP (kWh/j) par poste — pompage (HMT, rendement, "
                    "réutilise eaux_pompage), aération (AOR -> SOR -> débit d'air -> surpresseur "
                    "isentropique, réutilise eaux_oxygene_opex), autres — puis kWh/m3 traité et "
                    "kWh/kg DCO éliminée. Mode mesuré (kwh_total_j > 0) ou estimé (HMT + AOR).",
        params={"debit_m3_j": "float", "kwh_total_j": "float", "hmt_m": "float",
                "rendement": "float", "aor_kg_j": "float", "pression_bar": "float",
                "sOTE_pct": "float", "kwh_autres_j": "float", "dco_eliminee_kg_j": "float"},
        write=False,
        handler=_skill_eaux_bilan_energetique,
        confiance=3,  # dimensionnement préliminaire déterministe, non calé sur site
    ),
    Skill(
        nom="eaux_kpi_energie",
        description="KPI énergétiques d'une STEP : kWh/m3 traité, kWh/kg DCO éliminée (bilan "
                    "entrée-sortie ou saisie directe), part d'énergie renouvelable (%), position "
                    "vs plages de référence embarquées selon la taille (EH), évolution vs EnB (enb_kwh_m3).",
        params={"debit_m3_j": "float", "kwh_j": "float", "kwh_renouvelable_j": "float",
                "dco_entree_mg_l": "float", "dco_sortie_mg_l": "float", "dco_eliminee_kg_j": "float",
                "enb_kwh_m3": "float", "jours": "int"},
        write=False,
        handler=_skill_eaux_kpi_energie,
        confiance=3,  # benchmarks indicatifs embarqués, non calés sur site
    ),
    Skill(
        nom="eaux_iso50001_suivi",
        description="Suivi ISO 50001:2018 d'une STEP : EnPI kWh/m3 (et kWh/kg DCO) vs ligne de "
                    "situation énergétique EnB (enb_kwh_m3), objectif chiffré (ratio_cible en %, "
                    "ex. -10), alerte si |variation| > seuil_alerte_pct, checklist des clauses "
                    "ISO 50001 couvertes par le calcul vs à documenter.",
        params={"kwh_j": "float", "debit_m3_j": "float", "enb_kwh_m3": "float",
                "dco_eliminee_kg_j": "float", "ratio_cible": "float",
                "seuil_alerte_pct": "float", "jours": "int"},
        write=False,
        handler=_skill_eaux_iso50001_suivi,
        confiance=3,  # suivi indicatif, processus SMEn documentaires hors calcul
    ),
    Skill(
        nom="eaux_neutralite_deru2",
        description="Trajectoire de neutralité énergétique d'une STEP selon DERU 2 art. 11 "
                    "(directive (UE) 2024/3019) : périmètre (>= 10 000 EH), couverture ENR actuelle "
                    "(% kWh renouvelable / kWh total), écart à combler, paliers linéaires jusqu'au "
                    "31/12/2045 (100 %), prochaines échéances d'audits énergétiques (tous les 4 ans : "
                    "2028 si >= 100 000 EH, 2032 sinon). Aide à la planification, obligation évaluée "
                    "au niveau national.",
        params={"kwh_j": "float", "kwh_renouvelable_j": "float", "dco_charge_kg_j": "float",
                "debit_m3_j": "float", "dco_entree_mg_l": "float", "debut": "int", "echeance": "str"},
        write=False,
        handler=_skill_eaux_neutralite_deru2,
        confiance=3,  # trajectoire linéaire indicative, non calée sur site
    ),
]

SKILLS_ENERGIE_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_ENERGIE}


def skills_energie_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_ENERGIE
    ]
