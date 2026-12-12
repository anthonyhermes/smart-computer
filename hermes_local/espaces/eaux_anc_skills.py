"""Skills du domaine « assainissement non collectif » (chantier C35, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- tous les skills ANC sont niveau 3 : dimensionnement préliminaire déterministe
  (abaques de l'arrêté du 7 septembre 2009 modifié et du guide technique ANC),
  non calé sur site — à valider par le bureau d'études et le SPANC.

Les handlers renvoient des dicts JSON-sérialisables avec unités et sources.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List, Optional

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_anc as _anc


def _skill_eaux_anc_dimensionner(eh: int = 5, filiere: str = "fosse_epandage",
                                 permeabilite_mm_h: Optional[float] = None,
                                 debit_eh_l_j: float = _anc.DEBIT_EH_L_J) -> Dict[str, Any]:
    """Dimensionne une installation ANC ≤ 20 EH (fosse toutes eaux + traitement de la filière)."""
    return _anc.dimensionner_anc(eh, filiere, k_mm_h=permeabilite_mm_h, debit_eh_l_j=debit_eh_l_j)


def _skill_eaux_anc_filiere(eh: int = 5, permeabilite_mm_h: Optional[float] = None,
                            nappe_haute: bool = False, pente_pct: float = 0.0,
                            surface_disponible_m2: Optional[float] = None) -> Dict[str, Any]:
    """Choisit la filière ANC ≤ 20 EH adaptée au site (K Porchet, nappe, pente, surface) + alternatives."""
    return _anc.choisir_filiere(eh, k_mm_h=permeabilite_mm_h, nappe_haute=nappe_haute,
                                pente_pct=pente_pct, surface_disponible_m2=surface_disponible_m2)


def _skill_eaux_spanc_controle(eh: int = 5, date_dernier_controle: str = "",
                               age_installation_ans: int = 0, vente_prevue: bool = False,
                               niveau_boue_pct: Optional[float] = None,
                               travaux_prevus: bool = False,
                               periodicite_max_ans: int = _anc.CONTROLE_PERIODICITE_MAX_ANS) -> Dict[str, Any]:
    """Obligations et fréquences de contrôle SPANC (périodicité ≤ 10 ans, diagnostic vente < 3 ans, vidange 50 %)."""
    return _anc.controle_spanc(eh, date_dernier_controle=date_dernier_controle,
                               age_installation_ans=age_installation_ans, vente_prevue=vente_prevue,
                               niveau_boue_pct=niveau_boue_pct, travaux_prevus=travaux_prevus,
                               periodicite_max_ans=periodicite_max_ans)


SKILLS_ANC: List[Skill] = [
    Skill(
        nom="eaux_anc_dimensionner",
        description="Dimensionne une installation d'assainissement non collectif ≤ 20 EH : fosse toutes eaux "
                    "(3 m3 pour 5 EH + 1 m3/EH au-delà) + ouvrage de traitement de la filière choisie "
                    "(épandage selon K, filtre à sable, tertre, micro-station agréée, filtre planté)",
        params={"eh": "int", "filiere": "str", "permeabilite_mm_h": "float", "debit_eh_l_j": "float"},
        write=False,
        handler=_skill_eaux_anc_dimensionner,
        confiance=3,  # dimensionnement préliminaire (abaques réglementaires), non calé sur site
    ),
    Skill(
        nom="eaux_anc_filiere",
        description="Choisit la filière ANC ≤ 20 EH la plus adaptée au site (perméabilité K en mm/h méthode "
                    "Porchet, nappe haute, pente, surface disponible) avec alternatives et justifications ; "
                    "signale l'agrément ministériel requis pour micro-stations et filtres plantés",
        params={"eh": "int", "permeabilite_mm_h": "float", "nappe_haute": "bool",
                "pente_pct": "float", "surface_disponible_m2": "float"},
        write=False,
        handler=_skill_eaux_anc_filiere,
        confiance=3,  # choix préliminaire fondé sur des abaques, à valider par le SPANC
    ),
    Skill(
        nom="eaux_spanc_controle",
        description="Obligations et fréquences de contrôle SPANC d'une installation ANC ≤ 20 EH : contrôle de "
                    "conception avant travaux, contrôle périodique ≤ 10 ans (échéance calculée), diagnostic "
                    "vente < 3 ans, vidange de fosse au seuil de 50 % du volume utile, redevance",
        params={"eh": "int", "date_dernier_controle": "str", "age_installation_ans": "int",
                "vente_prevue": "bool", "niveau_boue_pct": "float", "travaux_prevus": "bool",
                "periodicite_max_ans": "int"},
        write=False,
        handler=_skill_eaux_spanc_controle,
        confiance=3,  # fréquences indicatives (règlement de service local ≤ 10 ans)
    ),
]

SKILLS_ANC_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_ANC}


def skills_anc_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_ANC
    ]
