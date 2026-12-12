"""
Skills du domaine « eau ultrapure & EDI » (chantier C43, lot 9d) — SKILLS_ULTRAPURE.

Définitions de skills au format inspiré de espaces/materiaux_skills.py (dataclass
Skill de espaces/skills.py) : elles seront enregistrées dans le registre global
à l'intégration (le câblage final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 3 : dimensionnement préliminaire déterministe (EDI 0D, conversion
  résistivité/conductivité + correction thermique usuelle) ;
- 4 : orchestration de chaîne non calée sur site (bilan RO -> EDI -> UV ->
  lit mixte ; modèles WaterTAP eaux_osmose/eaux_echange_ions en option).

Toutes les données sont indicatives — valider avec les fiches fournisseurs
(Ovivo, Veolia, Suez...) et les normes applicables (ASTM D1193, ISO 3696,
USP <645>, SEMI F63).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List, Optional

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_ultrapure as _up


def _skill_eaux_edi(debit_m3_h: float = 100.0, tds_alim_mg_l: float = 10.0,
                    courant_densite_a_m2: float = 2.0, aire_membranes_m2: float = 200.0,
                    fraction_concentrat: float = 0.10, nombre_cellules: int = 100,
                    tension_cellule_v: float = 1.5) -> Dict[str, Any]:
    """EDI 0D : courant limite, TDS de sortie, rendement, concentrât, kW et kWh/m³."""
    return _up.edi(debit_m3_h=debit_m3_h, tds_alim_mg_l=tds_alim_mg_l,
                   courant_densite_a_m2=courant_densite_a_m2,
                   aire_membranes_m2=aire_membranes_m2,
                   fraction_concentrat=fraction_concentrat,
                   nombre_cellules=int(nombre_cellules),
                   tension_cellule_v=tension_cellule_v)


def _skill_eaux_chaine_ultrapure(debit_m3_h: float = 100.0, tds_alim_mg_l: float = 300.0,
                                 toc_alim_ug_l: float = 500.0, sio2_alim_ug_l: float = 500.0,
                                 spec: str = "semi_f63", avec_watertap: bool = False) -> Dict[str, Any]:
    """Bilan de chaîne ultrapure RO -> EDI -> UV 185 nm -> lit mixte, conformité vs spec."""
    return _up.chaine_ultrapure(debit_m3_h=debit_m3_h, tds_alim_mg_l=tds_alim_mg_l,
                                toc_alim_ug_l=toc_alim_ug_l, sio2_alim_ug_l=sio2_alim_ug_l,
                                spec=spec, avec_watertap=bool(avec_watertap))


def _skill_eaux_resistivite(conductivite_us_cm: Optional[float] = None,
                            resistivite_mohm_cm: Optional[float] = None,
                            temperature_mesure_c: float = 25.0,
                            temperature_reference_c: float = 25.0,
                            alpha_par_c: float = 0.02, spec: str = "semi_f63") -> Dict[str, Any]:
    """Conversion ρ (MΩ·cm) <-> κ (µS/cm), correction à T de référence, conformité vs spec."""
    return _up.resistivite(conductivite_us_cm=conductivite_us_cm,
                           resistivite_mohm_cm=resistivite_mohm_cm,
                           temperature_mesure_c=temperature_mesure_c,
                           temperature_reference_c=temperature_reference_c,
                           alpha_par_c=alpha_par_c, spec=spec)


SKILLS_ULTRAPURE: List[Skill] = [
    Skill(
        nom="eaux_edi",
        description="Électrodéionisation (EDI) 0D : courant limite (A/m²), TDS de sortie (mg/L), "
                    "rendement de dessalement (%), débit de concentrât (m³/h), puissance (kW) et "
                    "énergie spécifique (kWh/m³ de diluat) ; régime sous/sur-limite (dissociation de l'eau)",
        params={"debit_m3_h": "float", "tds_alim_mg_l": "float", "courant_densite_a_m2": "float",
                "aire_membranes_m2": "float", "fraction_concentrat": "float",
                "nombre_cellules": "int", "tension_cellule_v": "float"},
        write=False,
        handler=_skill_eaux_edi,
        confiance=3,  # dimensionnement préliminaire déterministe (non calé sur site)
    ),
    Skill(
        nom="eaux_chaine_ultrapure",
        description="Bilan de chaîne eau ultrapure RO -> EDI -> UV 185 nm -> lit mixte : qualité étage par "
                    "étape (sels mg/L, TOC µg/L, SiO2 µg/L), résistivité finale (MΩ·cm à 25 °C), conformité "
                    "vs spec (semi_f63, astm_type1, astm_type2, iso_grade1, usp_pw), bilan des débits de "
                    "rejet et énergie (kWh/m³ produit) ; avec_watertap=True réutilise en import différé les "
                    "skills WaterTAP eaux_osmose et eaux_echange_ions (repli déterministe si absents)",
        params={"debit_m3_h": "float", "tds_alim_mg_l": "float", "toc_alim_ug_l": "float",
                "sio2_alim_ug_l": "float", "spec": "str", "avec_watertap": "bool"},
        write=False,
        handler=_skill_eaux_chaine_ultrapure,
        confiance=4,  # orchestration de filière non calée sur site
    ),
    Skill(
        nom="eaux_resistivite",
        description="Résistivité de l'eau ultrapure : conversion exacte ρ (MΩ·cm) = 1/κ (µS/cm), correction "
                    "à la température de référence (α ≈ 2 %/°C), limite théorique de l'eau pure "
                    "(≈ 18,24 MΩ·cm à 25 °C via Kw) et conformité vs une spec (semi_f63, astm_type1, "
                    "astm_type2, iso_grade1, usp_pw)",
        params={"conductivite_us_cm": "float", "resistivite_mohm_cm": "float",
                "temperature_mesure_c": "float", "temperature_reference_c": "float",
                "alpha_par_c": "float", "spec": "str"},
        write=False,
        handler=_skill_eaux_resistivite,
        confiance=3,  # conversion exacte + corrélation thermique usuelle (non calée sur site)
    ),
]

SKILLS_ULTRAPURE_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_ULTRAPURE}


def skills_ultrapure_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_ULTRAPURE
    ]
