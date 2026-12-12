"""Skills du domaine « réseau avancé AEP » (chantier C28, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent). Active le domaine futur
`reseau_avance` (WNTR/EPANET) de registry.DOMAINES_FUTURS.

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 3 : schéma directeur déterministe depuis un INP (inventaire + indicateurs)
- 4 : modèle hydraulique WNTR/EPANET non calé sur site (warning explicite)

WNTR est une dépendance optionnelle, importée de façon différée : sans WNTR,
le handler de `eaux_epanet_modele` lève une ReseauError explicite (skill
indisponible avec message d'installation).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_reseau as _res


def _skill_eaux_epanet_modele(chemin_fichier: str = "", duree_h: float = 24.0,
                              pas_h: float = 1.0) -> Dict[str, Any]:
    """Simulation hydraulique WNTR/EPANET d'un fichier INP AEP (pressions, débits)."""
    return _res.simuler_hydraulique(chemin_fichier, duree_h=duree_h, pas_h=pas_h)


def _skill_eaux_schema_directeur(chemin_fichier: str = "") -> Dict[str, Any]:
    """Schéma directeur synthétique (AEP ou assainissement) depuis un fichier INP."""
    return _res.schema_directeur(chemin_fichier)


SKILLS_RESEAU: List[Skill] = [
    Skill(
        nom="eaux_epanet_modele",
        description="Charge un fichier INP EPANET avec WNTR (import différé) et lance la "
                    "simulation hydraulique (moteur EPANET embarqué) : pressions (mCE) et "
                    "têtes (m) min/max par nœud, débits (m³/s) et vitesses (m/s) max par "
                    "tronçon, demande max (m³/h). Sans WNTR : erreur explicite "
                    "(skill indisponible, `pip install wntr`)",
        params={"chemin_fichier": "str", "duree_h": "float", "pas_h": "float"},
        write=False,
        handler=_skill_eaux_epanet_modele,
        confiance=4,  # modèle hydraulique non calé sur site
    ),
    Skill(
        nom="eaux_schema_directeur",
        description="Schéma directeur synthétique d'un réseau (AEP EPANET ou assainissement "
                    "SWMM, détecté depuis le fichier INP) : inventaire, indicateurs clés "
                    "(longueur, DN dominant, demande / surface, imperméabilité, conduits) "
                    "et actions recommandées (simulation, sectorisation DMA, pluie de projet). "
                    "Stdlib uniquement, toujours disponible",
        params={"chemin_fichier": "str"},
        write=False,
        handler=_skill_eaux_schema_directeur,
        confiance=3,  # synthèse préliminaire déterministe (non calée sur site)
    ),
]

SKILLS_RESEAU_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_RESEAU}


def skills_reseau_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_RESEAU
    ]
