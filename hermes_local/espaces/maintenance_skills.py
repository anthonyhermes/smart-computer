"""
Skills du domaine « maintenance industrielle » (lot 9, C25/GMAO).

Définitions exposées sous forme de liste SKILLS_MAINTENANCE, au format inspiré
des entrées de BUILTIN_SKILLS (hermes_local/espaces/skills.py) : chaque entrée
porte un id, une description, des paramètres (nom -> type), la fonction cible
(dans hermes_local/espaces/maintenance.py), un niveau de confiance (1-3) et un
indicateur write. Elles seront enregistrées dans le registre global à
l'intégration (mapping : Skill(nom=id, description=..., params=..., write=...,
handler=fonction, confiance=...)).

Niveaux de confiance (cf. core.fiche NIVEAUX_CONFIANCE) :
- niveau 1 : formules exactes / bilans (MTBF-MTTR, relubrification, plan, structure OT) ;
- niveau 2 : seuils et modèles statistiques usuels (ISO 10816-1, Weibull à paramètres estimés) ;
- niveau 3 : modèle de décision préliminaire non calé sur site (remplacement préventif optimal).

Compatibilité : Python 3.12+.
"""

from typing import Any, Dict, List

from hermes_local.espaces.maintenance import (
    lubrification_roulement,
    mtbf_mttr,
    plan_preventif,
    remplacement_preventif_optimal,
    structure_gmao,
    vibration,
    weibull,
)

SKILLS_MAINTENANCE: List[Dict[str, Any]] = [
    {
        "id": "maintenance_mtbf",
        "description": "MTBF (h), MTTR (h) et disponibilité (%) à partir d'un historique de pannes",
        "params": {
            "temps_fonctionnement_h": "float",
            "nb_pannes": "int",
            "temps_reparation_total_h": "float",
        },
        "fonction": mtbf_mttr,
        "confiance": 1,
        "write": False,
    },
    {
        "id": "maintenance_weibull",
        "description": "Loi de Weibull à 2 paramètres : densité f(t) (1/h), proba de panne F(t), survie R(t), MTTF (h)",
        "params": {
            "beta": "float",
            "eta_h": "float",
            "t_h": "float",
        },
        "fonction": weibull,
        "confiance": 2,
        "write": False,
    },
    {
        "id": "maintenance_preventif_optimal",
        "description": "Âge optimal de remplacement préventif (h) et coût moyen (EUR/h) — modèle de renouvellement, Weibull",
        "params": {
            "cout_panne_eur": "float",
            "cout_preventif_eur": "float",
            "beta": "float",
            "eta_h": "float",
            "horizon_h": "float",
        },
        "fonction": remplacement_preventif_optimal,
        "confiance": 3,
        "write": False,
    },
    {
        "id": "maintenance_vibration",
        "description": "Zone vibratoire A/B/C/D (ISO 10816-1, classes I-IV) et conduite à tenir",
        "params": {
            "classe_machine": "str",
            "vitesse_mm_s_rms": "float",
        },
        "fonction": vibration,
        "confiance": 2,
        "write": False,
    },
    {
        "id": "maintenance_lubrification",
        "description": "Relubrification d'un roulement : quantité de graisse (g, Q = D x B x 0.005) et intervalle (h)",
        "params": {
            "diametre_alésage_mm": "float",
            "largeur_mm": "float",
            "vitesse_tr_min": "float",
            "graisse": "str",
        },
        "fonction": lubrification_roulement,
        "confiance": 1,
        "write": False,
    },
    {
        "id": "maintenance_plan_preventif",
        "description": "Échéances de maintenance préventive d'un équipement, triées, + prochaine échéance",
        "params": {
            "equipement": "str",
            "composants": "list[dict]",
        },
        "fonction": plan_preventif,
        "confiance": 1,
        "write": False,
    },
    {
        "id": "maintenance_structure_gmao",
        "description": "Structure des champs d'un ordre de travail (OT) GMAO : équipement, type, symptômes, causes, remèdes, pièces, temps, coût",
        "params": {
            "equipement_id": "str",
        },
        "fonction": structure_gmao,
        "confiance": 1,
        "write": False,
    },
]
