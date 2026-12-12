"""Skills du domaine « assainissement avancé » (chantier C28, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent). Active le domaine futur
`assainissement` (PySWMM) de registry.DOMAINES_FUTURS.

Niveau de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 4 : modèle SWMM non calé sur site (warning explicite)

PySWMM est une dépendance optionnelle, importée de façon différée : sans
PySWMM, le handler de `eaux_pyswmm_modele` lève une AssainissementError
explicite (skill indisponible avec message d'installation).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_assainissement as _ass


def _skill_eaux_pyswmm_modele(chemin_fichier: str = "", pluie_mm_h: float = 0.0,
                              duree_h: float = 6.0) -> Dict[str, Any]:
    """Simulation PySWMM d'un réseau d'assainissement (INP SWMM) : ruissellement, débits, débordements."""
    return _ass.simuler_pyswmm(chemin_fichier, pluie_mm_h=pluie_mm_h, duree_h=duree_h)


SKILLS_ASSAINISSEMENT: List[Skill] = [
    Skill(
        nom="eaux_pyswmm_modele",
        description="Charge un réseau d'assainissement (fichier INP SWMM) avec PySWMM "
                    "(import différé) et lance la simulation : volumes rejetés aux exutoires "
                    "(m³), ruissellement total (m³), débordements aux nœuds (m³, top 10) et "
                    "débits max des conduits (m³/s). Si pluie_mm_h > 0, une averse "
                    "rectangulaire de projet est injectée dans un INP dérivé. Sans PySWMM : "
                    "erreur explicite (skill indisponible, `pip install pyswmm`)",
        params={"chemin_fichier": "str", "pluie_mm_h": "float", "duree_h": "float"},
        write=False,
        handler=_skill_eaux_pyswmm_modele,
        confiance=4,  # modèle SWMM non calé sur site
    ),
]

SKILLS_ASSAINISSEMENT_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_ASSAINISSEMENT}


def skills_assainissement_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_ASSAINISSEMENT
    ]
