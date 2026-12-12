"""Skills du domaine « HSE procédés eau » (chantier C38, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) : tous les skills de
ce chantier sont en confiance 2 — heuristiques et tables réglementaires
embarquées (zonage ATEX simplifié, seuils ICPE/SEVESO indicatifs, résumés FDS
CLP) : support documentaire local, PAS une validation réglementaire (le zonage
ATEX définitif, le DRPCE, le classement ICPE/SEVESO et la FDS fournisseur
restent du ressort de l'employeur / bureau d'études compétent).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_hse as _hse


def _skill_eaux_atex_zonage(gaz: str = "biogaz", equipement: str = "digesteur",
                            degre_degagement: str = "",
                            debit_fuite_nm3_h: float = 0.5,
                            volume_local_m3: float = 100.0,
                            debit_ventilation_m3_h: float = 600.0) -> Dict[str, Any]:
    """Zonage ATEX préliminaire (zones 0/1/2, volume Vz, catégorie matériel, mesures DRPCE)."""
    return _hse.atex_zonage(gaz, equipement, degre_degagement,
                            debit_fuite_nm3_h=debit_fuite_nm3_h,
                            volume_local_m3=volume_local_m3,
                            debit_ventilation_m3_h=debit_ventilation_m3_h)


def _skill_eaux_icpe_rubriques(capacite_step_eh: float = 0.0,
                               methanisation_t_j: float = 0.0,
                               combustion_mw: float = 0.0,
                               stockage_inflammables_m3: float = 0.0,
                               stockage_h400_t: float = 0.0,
                               stockage_h411_t: float = 0.0) -> Dict[str, Any]:
    """Rubriques ICPE applicables à un site STEP/méthanisation (2752, 2781, 2910, 1530, 4510, 4511)."""
    return _hse.icpe_rubriques(capacite_step_eh=capacite_step_eh,
                               methanisation_t_j=methanisation_t_j,
                               combustion_mw=combustion_mw,
                               stockage_inflammables_m3=stockage_inflammables_m3,
                               stockage_h400_t=stockage_h400_t,
                               stockage_h411_t=stockage_h411_t)


def _skill_eaux_stockage_dangereux(produits: str = "naocl=50,fecl3=20",
                                   capacites_reservoirs_m3: str = "",
                                   retention_existante_m3: float = 0.0,
                                   surface_batiment_m2: float = 0.0) -> Dict[str, Any]:
    """Stockage produits dangereux : classement SEVESO (cumul), rétention, séparations incompatibles."""
    return _hse.stockage_dangereux(produits,
                                   capacites_reservoirs_m3=capacites_reservoirs_m3,
                                   retention_existante_m3=retention_existante_m3,
                                   surface_batiment_m2=surface_batiment_m2)


def _skill_eaux_fds_resume(produit: str = "fecl3") -> Dict[str, Any]:
    """Résumé structuré (16 sections) de la FDS d'un produit usuel du traitement des eaux."""
    return _hse.fds_resume(produit)


SKILLS_HSE: List[Skill] = [
    Skill(
        nom="eaux_atex_zonage",
        description="Zonage ATEX préliminaire d'un équipement biogaz/méthanisation (zones 0/1/2, "
                    "volume hypothétique Vz selon méthode simplifiée EN 60079-10-1, catégorie de "
                    "matériel requise, mesures DRPCE) — indicatif, zonage définitif par bureau d'études",
        params={"gaz": "str", "equipement": "str", "degre_degagement": "str",
                "debit_fuite_nm3_h": "float", "volume_local_m3": "float",
                "debit_ventilation_m3_h": "float"},
        write=False,
        handler=_skill_eaux_atex_zonage,
        confiance=2,  # méthode simplifiée + tables embarquées, non calé sur site
    ),
    Skill(
        nom="eaux_icpe_rubriques",
        description="Rubriques ICPE applicables à un site STEP/méthanisation (2752 STEP, 2781 "
                    "méthanisation, 2910 combustion, 1530 liquides inflammables, 4510/4511 produits "
                    "dangereux pour l'environnement) avec régimes et seuils indicatifs",
        params={"capacite_step_eh": "float", "methanisation_t_j": "float",
                "combustion_mw": "float", "stockage_inflammables_m3": "float",
                "stockage_h400_t": "float", "stockage_h411_t": "float"},
        write=False,
        handler=_skill_eaux_icpe_rubriques,
        confiance=2,  # seuils indicatifs embarqués, à vérifier sur la nomenclature en vigueur
    ),
    Skill(
        nom="eaux_stockage_dangereux",
        description="Stockage de produits dangereux : classement SEVESO (règle de cumul seuils "
                    "bas/haut), rétention réglementaire (100 % plus grand réservoir / 50 % total), "
                    "séparations des incompatibles et prescriptions de stockage",
        params={"produits": "str", "capacites_reservoirs_m3": "str",
                "retention_existante_m3": "float", "surface_batiment_m2": "float"},
        write=False,
        handler=_skill_eaux_stockage_dangereux,
        confiance=2,  # seuils Seveso indicatifs embarqués
    ),
    Skill(
        nom="eaux_fds_resume",
        description="Résumé structuré (16 sections) de la fiche de données de sécurité d'un produit "
                    "usuel du traitement des eaux (FeCl3, NaOCl, NaOH, H2SO4, HCl, méthanol, H2O2, Cl2, "
                    "biogaz...) : pictogrammes SGH, mentions H, phrases P, stockage, EPI, premiers secours",
        params={"produit": "str"},
        write=False,
        handler=_skill_eaux_fds_resume,
        confiance=2,  # référentiel CLP embarqué — la FDS officielle du fournisseur fait foi
    ),
]

SKILLS_HSE_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_HSE}


def skills_hse_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_HSE
    ]
