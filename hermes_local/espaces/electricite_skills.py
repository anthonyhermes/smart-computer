"""Skills du domaine électricité industrielle (lot 9, chantier C23) — SKILLS_ELECTRICITE.

Liste de définitions de skills au format inspiré de `espaces/skills.py` (BUILTIN_SKILLS,
dataclass Skill) : chaque entrée est un dict avec :
- "id"           : identifiant du skill (préfixe electricite_) ;
- "description"  : description pour le LLM ;
- "params"       : dict nom -> type ("float", "str", "bool", ...) ;
- "write"        : False (lecture / calcul pur, aucune écriture) ;
- "confiance"    : 3 = dimensionnement préliminaire déterministe (voir core/fiche.py
                   NIVEAUX_CONFIANCE) — à valider selon la NFC 15-100 en vigueur ;
- "fonction"     : chemin Python de la fonction cible dans
                   hermes_local.espaces.electricite.

L'enregistrement dans le registre global des skills est fait par le parent à
l'intégration (ne PAS modifier espaces/skills.py ni skills_registry.json ici).

Compatibilité : Python 3.12+.
"""

from typing import Any, Dict, List

__all__ = ["SKILLS_ELECTRICITE"]

SKILLS_ELECTRICITE: List[Dict[str, Any]] = [
    {
        "id": "electricite_section",
        "description": ("Section de câble standard minimale (mm2) pour une charge : courant "
                        "d'emploi, chute de tension max et intensité admissible selon le mode de "
                        "pose. Dimensionnement préliminaire (confiance 3), à valider NFC 15-100."),
        "params": {"puissance_w": "float", "tension_v": "float", "longueur_m": "float",
                   "cosphi": "float", "chute_max_pct": "float", "triphase": "bool",
                   "mode_pose": "str", "cuivre": "bool"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.section_minimale",
    },
    {
        "id": "electricite_chute",
        "description": ("Chute de tension (V et %) d'un câble : section, longueur, intensité, "
                        "mono 230 V ou triphasé 400 V, cosφ. Calcul déterministe (confiance 3)."),
        "params": {"section_mm2": "float", "longueur_m": "float", "intensite_a": "float",
                   "cuivre": "bool", "triphase": "bool", "cosphi": "float"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.chute_tension",
    },
    {
        "id": "electricite_disjoncteur",
        "description": ("Calibre (A), courbe (B/C/D) et pouvoir de coupure mini Icu (kA) d'un "
                        "disjoncteur selon le courant d'emploi, le type de récepteur "
                        "(moteur/chauffage/éclairage) et le courant de court-circuit Icc."),
        "params": {"courant_emploi_a": "float", "type_recepteur": "str", "icc_ka": "float"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.disjoncteur",
    },
    {
        "id": "electricite_moteur",
        "description": ("Courant nominal (A) et courant de démarrage direct (5-7 × In) d'un "
                        "moteur asynchrone triphasé : puissance mécanique, tension, rendement, "
                        "cosφ ; indique si le démarrage étoile-triangle est possible."),
        "params": {"puissance_meca_kw": "float", "tension_v": "float", "rendement": "float",
                   "cosphi": "float", "triphase": "bool"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.moteur",
    },
    {
        "id": "electricite_icc",
        "description": ("Courant de court-circuit simplifié Icc = U / Z (A et kA) à partir de la "
                        "tension au point de défaut et de l'impédance amont de la boucle."),
        "params": {"tension_v": "float", "impedance_amont_ohm": "float"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.court_circuit",
    },
    {
        "id": "electricite_neutre",
        "description": ("Description d'un régime de neutre (TT, TN-S, TN-C, TN-C-S, IT) et de la "
                        "protection différentielle associée (DDR 30 mA, CPI...)."),
        "params": {"choix": "str"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.regime_neutre",
    },
    {
        "id": "electricite_ip",
        "description": ("Indices IP et IK minimaux du matériel selon le type de local (sec, "
                        "humide, extérieur, poussiéreux, atelier)."),
        "params": {"local": "str"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.indice_protection",
    },
    {
        "id": "electricite_batterie",
        "description": ("Capacité (Ah) d'un banc de batteries pour une autonomie et une puissance "
                        "secourue données (tension du banc, rendement, profondeur de décharge)."),
        "params": {"autonomie_h": "float", "puissance_w": "float", "rendement": "float",
                   "dod": "float", "tension_v": "float"},
        "write": False,
        "confiance": 3,
        "fonction": "hermes_local.espaces.electricite.batterie",
    },
]
