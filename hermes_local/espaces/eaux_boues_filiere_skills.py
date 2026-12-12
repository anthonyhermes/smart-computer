"""Skills du chantier C36 « boues : filières & réglementation » (lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS),
identique à hermes_local/espaces/materiaux_skills.py : elles seront enregistrées
dans le registre global à l'intégration (le câblage final cli.py + registre est
fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 2 : bilans de conservation exacts (siccité/tonnage) et screenings déterministes
  sur tables réglementaires embarquées (épandage, PFAS) ;
- 3 : bilan filière masse + coûts indicatifs non calés sur site.

Tous les handlers renvoient des dicts JSON-sérialisables avec unités et sources.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List, Optional

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_boues_filiere as _bf


def _to_bool(v: Any, defaut: bool = False) -> bool:
    """Normalise un paramètre booléen reçu en str ('true'/'1'/'oui') ou bool."""
    if v is None or v == "":
        return defaut
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "oui", "yes", "o"):
        return True
    if s in ("0", "false", "non", "no", "n"):
        return False
    return defaut


def _to_opt_bool(v: Any) -> Optional[bool]:
    """Normalise un paramètre booléen optionnel ('' -> None)."""
    if v is None or v == "":
        return None
    return _to_bool(v)


def _skill_eaux_boues_siccite(debit_m3_j: float = 1000.0, mes_in_g_m3: float = 300.0,
                              mes_out_g_m3: float = 20.0, dco_in_g_m3: float = 450.0,
                              dco_out_g_m3: float = 50.0, rendement_y: float = 0.45,
                              siccite_init_pct: float = 4.0, siccite_cible_pct: float = 20.0,
                              jours_an: int = 365) -> Dict[str, Any]:
    """Siccité & tonnage : production (kg MS/j), gâteau (t MB/an, m3/an), eau retirée."""
    return _bf.siccite_tonnage(debit_m3_j=debit_m3_j, mes_in_g_m3=mes_in_g_m3,
                               mes_out_g_m3=mes_out_g_m3, dco_in_g_m3=dco_in_g_m3,
                               dco_out_g_m3=dco_out_g_m3, rendement_y=rendement_y,
                               siccite_init_pct=siccite_init_pct,
                               siccite_cible_pct=siccite_cible_pct, jours_an=int(jours_an))


def _skill_eaux_filiere_boues(boues_ms_t_an: float = 1000.0, siccite_gateau_pct: float = 20.0,
                              filieres: str = "epandage_solide", repartition: str = "",
                              jours_an: int = 365, avec_adm1: Any = "false",
                              volume_digesteur_m3: float = 3400.0,
                              taux_degradation: float = 0.45,
                              prod_ch4_nm3_kg_dco: float = 0.35,
                              prix_elec_eur_kwh: float = 0.15) -> Dict[str, Any]:
    """Bilan masse + coût des filières (liste CSV), méthanisation avec lien ADM1 optionnel."""
    return _bf.filiere_boues(boues_ms_t_an=boues_ms_t_an, siccite_gateau_pct=siccite_gateau_pct,
                             filieres=filieres, repartition=repartition, jours_an=int(jours_an),
                             avec_adm1=_to_bool(avec_adm1),
                             volume_digesteur_m3=volume_digesteur_m3,
                             taux_degradation=taux_degradation,
                             prod_ch4_nm3_kg_dco=prod_ch4_nm3_kg_dco,
                             prix_elec_eur_kwh=prix_elec_eur_kwh)


def _skill_eaux_epandage_conforme(analyses_boues: str = "", analyses_sol: str = "",
                                  parcelle: str = "", periode: str = "",
                                  dose_t_ms_ha_3ans: float = 0.0,
                                  apport_n_kg_ha_an: float = 0.0,
                                  plan_epandage: Any = "false",
                                  pfas_conforme: Any = "") -> Dict[str, Any]:
    """Conformité épandage (arrêté 8/01/1998 modifié) : teneurs, distances, périodes, dose, N."""
    return _bf.epandage_conforme(analyses_boues=analyses_boues, analyses_sol=analyses_sol,
                                 parcelle=parcelle, periode=periode,
                                 dose_t_ms_ha_3ans=dose_t_ms_ha_3ans,
                                 apport_n_kg_ha_an=apport_n_kg_ha_an,
                                 plan_epandage=_to_bool(plan_epandage),
                                 pfas_conforme=_to_opt_bool(pfas_conforme))


def _skill_eaux_boues_pfas(analyses_pfas_ug_kg: str = "", seuil_ref: str = "danemark",
                           step_eh: int = 0) -> Dict[str, Any]:
    """Screening PFAS des boues (µg/kg MS) vs seuils de référence + surveillance STEP >= 10 000 EH."""
    return _bf.pfas_screening(analyses_pfas_ug_kg=analyses_pfas_ug_kg, seuil_ref=seuil_ref,
                              step_eh=int(step_eh))


SKILLS_EAUX_BOUES_FILIERE: List[Skill] = [
    Skill(
        nom="eaux_boues_siccite",
        description="Siccité & tonnage des boues de STEP : production (kg MS/j), masse et volume "
                    "de gâteau après déshydratation (t MB/an, m3/an), eau à retirer (kg/j) — bilan "
                    "de conservation exact (enchaîne eaux.production_boues + eaux.siccite_desydratation)",
        params={"debit_m3_j": "float", "mes_in_g_m3": "float", "mes_out_g_m3": "float",
                "dco_in_g_m3": "float", "dco_out_g_m3": "float", "rendement_y": "float",
                "siccite_init_pct": "float", "siccite_cible_pct": "float", "jours_an": "int"},
        write=False,
        handler=_skill_eaux_boues_siccite,
        confiance=2,  # bilan de masse exact (siccité cible = hypothèse procédé)
    ),
    Skill(
        nom="eaux_filiere_boues",
        description="Bilan masse + coût des filières de boues (épandage, compostage, méthanisation, "
                    "séchage, stockage, incinération, co-incinération, pyrolyse) : t MS/an et t MB/an "
                    "par filière, coût EUR/an (min/max), biogaz/énergie de la méthanisation (lien ADM1 "
                    "WaterTAP en import différé si avec_adm1=true, sinon estimation simplifiée 0,35 Nm3 "
                    "CH4/kg DCO dégradée) — coûts indicatifs non calés sur site",
        params={"boues_ms_t_an": "float", "siccite_gateau_pct": "float", "filieres": "str",
                "repartition": "str", "jours_an": "int", "avec_adm1": "bool",
                "volume_digesteur_m3": "float", "taux_degradation": "float",
                "prod_ch4_nm3_kg_dco": "float", "prix_elec_eur_kwh": "float"},
        write=False,
        handler=_skill_eaux_filiere_boues,
        confiance=3,  # coûts indicatifs + corrélations biogaz (non calés sur site)
    ),
    Skill(
        nom="eaux_epandage_conforme",
        description="Screening de conformité d'un épandage de boues (arrêté du 8/01/1998 modifié) : "
                    "teneurs limites ETM/CTO dans les boues et les sols, pH et pente du sol, distances "
                    "d'isolement (100 m points d'eau/habitations, 35 m berges, 200 m si pente > 7 %), "
                    "dose max 30 t MS/ha/3 ans, plafond 170 kg N/ha/an en zone vulnérable, périodes "
                    "d'interdiction (gel, neige, pluies, sol détrempé), plan d'épandage requis, lien PFAS",
        params={"analyses_boues": "str", "analyses_sol": "str", "parcelle": "str", "periode": "str",
                "dose_t_ms_ha_3ans": "float", "apport_n_kg_ha_an": "float",
                "plan_epandage": "bool", "pfas_conforme": "bool"},
        write=False,
        handler=_skill_eaux_epandage_conforme,
        confiance=2,  # tables réglementaires embarquées + vérification déterministe
    ),
    Skill(
        nom="eaux_boues_pfas",
        description="Screening PFAS des boues (µg/kg MS) : somme des 22 PFAS de surveillance (directive "
                    "UE 2020/2184 + 6:2 FTSA/FTAB), somme PFOA+PFOS+PFNA+PFHxS, PFOS seul ; comparaison "
                    "aux seuils de référence internationaux (Danemark, Canada — indicatifs, aucun seuil "
                    "FR à date) ; campagne de surveillance obligatoire si STEP >= 10 000 EH (arrêté du "
                    "3/09/2025 modifié) ; recommandation de suspension d'épandage si dépassement",
        params={"analyses_pfas_ug_kg": "str", "seuil_ref": "str", "step_eh": "int"},
        write=False,
        handler=_skill_eaux_boues_pfas,
        confiance=2,  # liste réglementaire + seuils de référence embarqués (screening)
    ),
]

SKILLS_EAUX_BOUES_FILIERE_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_EAUX_BOUES_FILIERE}


def skills_eaux_boues_filiere_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_EAUX_BOUES_FILIERE
    ]
