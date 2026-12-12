"""Skills du chantier C30 « supervision / télégestion 100 % local » (lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) : **1** partout —
calculs déterministes exacts (lecture/normalisation, bilans de conservation,
statistiques descriptives, comparaison à seuils). Aucun niveau 4.

Complète `eaux_consignes_automate` (eaux_exploitation, importé par le module,
jamais modifié) : les seuils d'alerte sont exportables en consignes automate.

Compatibilité : Python 3.12+, stdlib uniquement, 100 % local.
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_supervision as _sup


def _skill_eaux_ingerer_telemesure(chemin_fichier: str = "", id_site: str = "",
                                    format: str = "auto") -> Dict[str, Any]:
    """Ingère un export de télérelève (CSV/TSV/JSON : compteurs, sondes)."""
    return _sup.ingerer_telemesure(chemin_fichier, id_site=id_site, format=format)


def _skill_eaux_indicateurs_supervision(telemesures_json: str = "", parametres: str = "",
                                        fenetre_h: float = 24.0) -> Dict[str, Any]:
    """Calcule les indicateurs temps réel (débits, niveaux, qualité) par point."""
    return _sup.indicateurs_supervision(telemesures_json, parametres=parametres,
                                        fenetre_h=fenetre_h)


def _skill_eaux_alarmes(indicateurs_json: str = "", seuils_json: str = "",
                        acquitter: str = "", delai_alerte_absence_h: float = 24.0,
                        maintenant: str = "") -> Dict[str, Any]:
    """Évalue les alarmes (seuils haut/bas, hystérésis, absence de données)."""
    return _sup.alarmes(indicateurs_json, seuils_json=seuils_json, acquitter=acquitter,
                        delai_alerte_absence_h=delai_alerte_absence_h, maintenant=maintenant)


def _skill_eaux_tableau_bord_site(id_site: str = "", telemesures_json: str = "",
                                  seuils_json: str = "", fenetre_h: float = 24.0,
                                  delai_alerte_absence_h: float = 24.0,
                                  acquitter: str = "") -> Dict[str, Any]:
    """Tableau de bord d'un site supervisé (indicateurs + alarmes + consignes)."""
    return _sup.tableau_bord_site(id_site=id_site, telemesures_json=telemesures_json,
                                  seuils_json=seuils_json, fenetre_h=fenetre_h,
                                  delai_alerte_absence_h=delai_alerte_absence_h,
                                  acquitter=acquitter)


SKILLS_SUPERVISION: List[Skill] = [
    Skill(
        nom="eaux_ingerer_telemesure",
        description="Ingère un fichier local de télérelève (CSV/TSV/JSON : compteurs, sondes) : "
                    "mesures normalisées (horodatage ISO UTC, paramètre canonique, unité), "
                    "dédupliquées et triées, avec empreinte SHA-256 et statistiques de lecture",
        params={"chemin_fichier": "str", "id_site": "str", "format": "str"},
        write=False,
        handler=_skill_eaux_ingerer_telemesure,
        confiance=1,  # lecture + normalisation exactes
    ),
    Skill(
        nom="eaux_indicateurs_supervision",
        description="Calcule les indicateurs temps réel par point et paramètre (débits, niveaux, "
                    "qualité) : dernier/min/max/moyenne/écart-type/tendance ; pour les compteurs m3 : "
                    "volume_m3, debit_m3_h, debit_m3_j avec gestion des remises à zéro",
        params={"telemesures_json": "str", "parametres": "str", "fenetre_h": "float"},
        write=False,
        handler=_skill_eaux_indicateurs_supervision,
        confiance=1,  # bilans de conservation + statistiques exacts
    ),
    Skill(
        nom="eaux_alarmes",
        description="Évalue les alarmes d'un jeu d'indicateurs contre des seuils haut/bas avec "
                    "hystérésis et gravité (info/alerte/critique), acquittement possible, et alarme "
                    "'absence_donnees' en cas de silence d'une voie télérelevée",
        params={"indicateurs_json": "str", "seuils_json": "str", "acquitter": "str",
                "delai_alerte_absence_h": "float", "maintenant": "str"},
        write=False,
        handler=_skill_eaux_alarmes,
        confiance=1,  # comparaison déterministe à seuils
    ),
    Skill(
        nom="eaux_tableau_bord_site",
        description="Tableau de bord d'un site supervisé : état global (ok/info/alerte/critique), "
                    "résumé par point, séries d'indicateurs, alarmes actives/acquittées et consignes "
                    "exportables vers l'automate (complète eaux_consignes_automate)",
        params={"id_site": "str", "telemesures_json": "str", "seuils_json": "str",
                "fenetre_h": "float", "delai_alerte_absence_h": "float", "acquitter": "str"},
        write=False,
        handler=_skill_eaux_tableau_bord_site,
        confiance=1,  # composition déterministe des calculs ci-dessus
    ),
]

SKILLS_SUPERVISION_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_SUPERVISION}


def skills_supervision_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_SUPERVISION
    ]
