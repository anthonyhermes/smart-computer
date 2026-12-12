"""Skills du chantier C29 — Bilan eau de réseau & détection de fuites (lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 1 : bilan de conservation IWA exact (VMD/VCA/VNC, rendement) et formules
  normées ILP/ILV avec tables de seuils embarquées ;
- 2 : sectorisation DMA (indicateurs par secteur, cohérence, Pareto) — décision
  préliminaire basée sur les bilans ;
- 3 : hiérarchisation des secteurs fuyards par consommation nocturne minimale
  (CNM) — corrélation empirique NON calée sur site, avertissement explicite.

Toutes les sorties sont des dicts JSON-sérialisables avec unités et sources.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_reseau_bilan as _rb


def _skill_eaux_bilan_reseau(volume_mis_en_distribution_m3: float = 0.0,
                              volume_consomme_autorise_m3: float = 0.0,
                              periode_jours: float = 365.0,
                              pertes_apparentes_m3: float = 0.0,
                              longueur_reseau_km: float = 0.0,
                              type_reseau: str = "urbain",
                              rendement_cible_pct: float = 80.0) -> Dict[str, Any]:
    """Bilan eau IWA du réseau : VNC, pertes réelles, rendement %, ILP/ILV (m³/j/km) + classes."""
    return _rb.bilan_reseau(
        volume_mis_en_distribution_m3=volume_mis_en_distribution_m3,
        volume_consomme_autorise_m3=volume_consomme_autorise_m3,
        periode_jours=periode_jours,
        pertes_apparentes_m3=pertes_apparentes_m3,
        longueur_reseau_km=longueur_reseau_km,
        type_reseau=type_reseau,
        rendement_cible_pct=rendement_cible_pct,
    )


def _skill_eaux_ilp_ilv(pertes_m3: float = 0.0,
                         volume_non_compté_m3: float = 0.0,
                         longueur_km: float = 0.0,
                         periode_jours: float = 365.0,
                         type_reseau: str = "urbain") -> Dict[str, Any]:
    """ILP et ILV (m³/j/km) + classes selon les seuils embarqués (urbain/rural)."""
    return _rb.ilp_ilv(
        pertes_m3=pertes_m3,
        volume_non_compté_m3=volume_non_compté_m3,
        longueur_km=longueur_km,
        periode_jours=periode_jours,
        type_reseau=type_reseau,
    )


def _skill_eaux_sectorisation_dma(secteurs: str = "",
                                   volume_total_m3_j: float = 0.0,
                                   periode_jours: float = 365.0,
                                   type_reseau: str = "urbain") -> Dict[str, Any]:
    """Sectorisation DMA : indicateurs par secteur (JSON), cohérence vs global, Pareto 80 %."""
    return _rb.sectorisation_dma(
        secteurs=secteurs,
        volume_total_m3_j=volume_total_m3_j,
        periode_jours=periode_jours,
        type_reseau=type_reseau,
    )


def _skill_eaux_fuites_priorisation(secteurs: str = "",
                                     conso_nuit_legitime_pct: float = _rb.CONSO_NUIT_LEGITIME_PCT_DEFAUT,
                                     seuil_part_nuit_pct: float = _rb.SEUIL_PART_NUIT_FUYARD_PCT,
                                     periode_jours: float = 365.0,
                                     type_reseau: str = "urbain") -> Dict[str, Any]:
    """Hiérarchisation des secteurs fuyards par conso de nuit minimale (CNM, m³/j et m³/j/km)."""
    return _rb.fuites_priorisation(
        secteurs=secteurs,
        conso_nuit_legitime_pct=conso_nuit_legitime_pct,
        seuil_part_nuit_pct=seuil_part_nuit_pct,
        periode_jours=periode_jours,
        type_reseau=type_reseau,
    )


SKILLS_RESEAU_BILAN: List[Skill] = [
    Skill(
        nom="eaux_bilan_reseau",
        description="Bilan eau IWA d'un réseau de distribution : volume non compté, pertes réelles, "
                    "rendement réseau (%), ILP et ILV (m³/j/km) avec classes, écart à l'objectif de rendement",
        params={"volume_mis_en_distribution_m3": "float", "volume_consomme_autorise_m3": "float",
                "periode_jours": "float", "pertes_apparentes_m3": "float",
                "longueur_reseau_km": "float", "type_reseau": "str", "rendement_cible_pct": "float"},
        write=False,
        handler=_skill_eaux_bilan_reseau,
        confiance=1,  # bilan de conservation exact + formules normées
    ),
    Skill(
        nom="eaux_ilp_ilv",
        description="Indice linéaire de pertes (ILP) et indice linéaire des volumes non comptés (ILV) "
                    "en m³/j/km, avec classes selon les seuils embarqués (circulaire 12/DE, indicatif)",
        params={"pertes_m3": "float", "volume_non_compté_m3": "float", "longueur_km": "float",
                "periode_jours": "float", "type_reseau": "str"},
        write=False,
        handler=_skill_eaux_ilp_ilv,
        confiance=1,  # formule normée + table de seuils embarquée
    ),
    Skill(
        nom="eaux_sectorisation_dma",
        description="Sectorisation en DMA (District Metered Areas) : indicateurs par secteur "
                    "(rendement, ILP/ILV, part des pertes), contrôle de cohérence somme vs global, "
                    "secteurs concentrant 80 % des pertes (Pareto)",
        params={"secteurs": "str", "volume_total_m3_j": "float",
                "periode_jours": "float", "type_reseau": "str"},
        write=False,
        handler=_skill_eaux_sectorisation_dma,
        confiance=2,  # décision préliminaire basée sur les bilans par secteur
    ),
    Skill(
        nom="eaux_fuites_priorisation",
        description="Hiérarchisation des secteurs fuyards par consommation nocturne minimale (CNM) : "
                    "fuites estimées m³/j et m³/j/km par secteur, part de la nuit, score de priorité, "
                    "action suggérée (recherche active / surveillance) — NON calé sur site",
        params={"secteurs": "str", "conso_nuit_legitime_pct": "float",
                "seuil_part_nuit_pct": "float", "periode_jours": "float", "type_reseau": "str"},
        write=False,
        handler=_skill_eaux_fuites_priorisation,
        confiance=3,  # corrélation empirique (CNM) non calée sur site
    ),
]

SKILLS_RESEAU_BILAN_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_RESEAU_BILAN}


def skills_reseau_bilan_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_RESEAU_BILAN
    ]
