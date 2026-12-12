"""Skills du domaine REUT — réutilisation des eaux usées traitées (chantier C39, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 2 : décision déterministe basée sur les tables réglementaires embarquées
  (classe qualité, barrières sanitaires) ;
- 3 : bilan de cascade de reuse (régime permanent, non calé sur site).

Toutes les données sont indicatives — valider avec les textes en vigueur
(règlement (UE) 2020/741, décret n° 2023-835, arrêtés des 14/18 décembre 2023,
décret n° 2024-769 + arrêté du 08/07/2024) et l'arrêté préfectoral du projet.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List, Optional

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_reut as _reut


def _skill_eaux_reut_classe_qualite(ecoli_ufc_100ml: Optional[float] = None,
                                    dbo5_mg_l: Optional[float] = None,
                                    mes_mg_l: Optional[float] = None,
                                    turbidite_ntu: Optional[float] = None,
                                    phages_arn_f_ufp_100ml: Optional[float] = None,
                                    spores_c_perfringens_ufp_100ml: Optional[float] = None,
                                    legionella_ufc_l: Optional[float] = None,
                                    nematodes_oeufs_l: Optional[float] = None,
                                    risque_aerosols: bool = False,
                                    usage: str = "") -> Dict[str, Any]:
    """Classe de qualité REUT atteinte (A > B > C > D, H = hors classe) et usages compatibles."""
    return _reut.classe_qualite(ecoli_ufc_100ml=ecoli_ufc_100ml, dbo5_mg_l=dbo5_mg_l,
                                mes_mg_l=mes_mg_l, turbidite_ntu=turbidite_ntu,
                                phages_arn_f_ufp_100ml=phages_arn_f_ufp_100ml,
                                spores_c_perfringens_ufp_100ml=spores_c_perfringens_ufp_100ml,
                                legionella_ufc_l=legionella_ufc_l,
                                nematodes_oeufs_l=nematodes_oeufs_l,
                                risque_aerosols=bool(risque_aerosols), usage=usage or "")


def _skill_eaux_reut_bilan(demandes_json: str = "", sources_json: str = "",
                           limite_reuse_mg_l: float = 0.0) -> Dict[str, Any]:
    """Bilan de reuse d'eau industrielle : sources (débit + classe) vs demandes par usage."""
    return _reut.bilan_reuse(demandes_json=demandes_json, sources_json=sources_json,
                             limite_reuse_mg_l=limite_reuse_mg_l)


def _skill_eaux_reut_barrieres(usage: str = "", classe: str = "A") -> Dict[str, Any]:
    """Barrières sanitaires et exigences d'exploitation pour un usage REUT et une classe d'eau."""
    return _reut.barrieres(usage=usage, classe=classe or "A")


SKILLS_REUT: List[Skill] = [
    Skill(
        nom="eaux_reut_classe_qualite",
        description="Classe de qualité REUT atteinte par une eau (A > B > C > D, H = hors classe) "
                    "selon les seuils embarqués (règlement UE 2020/741, arrêtés du 14/18 décembre 2023) "
                    "et usages compatibles ; paramètres non mesurés = None",
        params={"ecoli_ufc_100ml": "float", "dbo5_mg_l": "float", "mes_mg_l": "float",
                "turbidite_ntu": "float", "phages_arn_f_ufp_100ml": "float",
                "spores_c_perfringens_ufp_100ml": "float", "legionella_ufc_l": "float",
                "nematodes_oeufs_l": "float", "risque_aerosols": "bool", "usage": "str"},
        write=False,
        handler=_skill_eaux_reut_classe_qualite,
        confiance=2,  # décision déterministe sur tables réglementaires embarquées
    ),
    Skill(
        nom="eaux_reut_bilan",
        description="Bilan de reuse d'eau industrielle : appariement par classe de qualité entre "
                    "sources (débit m3/j + classe A-D) et demandes par usage, eau neuve, rejets, "
                    "taux de reuse ; complète eaux_pinch (cascade par concentration DCO si "
                    "limite_reuse_mg_l > 0 et dco_mg_l fournis sur les sources)",
        params={"demandes_json": "str", "sources_json": "str", "limite_reuse_mg_l": "float"},
        write=False,
        handler=_skill_eaux_reut_bilan,
        confiance=3,  # bilan de cascade, régime permanent, non calé sur site
    ),
    Skill(
        nom="eaux_reut_barrieres",
        description="Barrières sanitaires pour un usage REUT et une classe d'eau fournie : conformité, "
                    "barrières physiques (signalétique, disconnection AEP, distances), traitements "
                    "complémentaires si classe insuffisante, exigences d'exploitation (analyses, "
                    "carnet sanitaire, plan de gestion des risques)",
        params={"usage": "str", "classe": "str"},
        write=False,
        handler=_skill_eaux_reut_barrieres,
        confiance=2,  # tables réglementaires embarquées + règles déterministes
    ),
]

SKILLS_REUT_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_REUT}


def skills_reut_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_REUT
    ]
