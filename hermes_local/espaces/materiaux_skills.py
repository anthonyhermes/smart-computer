"""Skills du domaine « matériaux » (chantier C22, lot 9).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 1 : tables embarquées / géométrie exacte (compatibilité, limites, poids)
- 2 : décision préliminaire basée sur ces tables (choix matériau filière)
- 3 : dimensionnement préliminaire (épaisseur tuyauterie, Barlow simplifié)

Toutes les données sont indicatives — valider avec les fiches fournisseurs.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import materiaux as _mat


def _skill_materiaux_compatibilite_chimique(materiau: str = "", produit: str = "",
                                            concentration_pct: float = 100.0,
                                            temperature_c: float = 20.0) -> Dict[str, Any]:
    """Note A-D matériau x produit, avec ajustements concentration/température."""
    return _mat.compatibilite(materiau, produit,
                              concentration_pct=concentration_pct,
                              temperature_c=temperature_c)


def _skill_materiaux_limites_materiau(materiau: str = "") -> Dict[str, Any]:
    """T_max (°C), P_max à 20 °C (bar), Rm (MPa), densité (kg/m3) d'un matériau."""
    return _mat.limites(materiau)


def _skill_materiaux_poids_materiaux(materiau: str = "", forme: str = "",
                                     longueur_m: float = None, diametre_exterieur_mm: float = None,
                                     epaisseur_mm: float = None, largeur_m: float = None,
                                     profil: str = None) -> Dict[str, Any]:
    """Poids (kg) d'un tuyau / tôle / profilé IPE-HEA-UPN."""
    dims: Dict[str, Any] = {}
    for cle, val in (("longueur_m", longueur_m), ("diametre_exterieur_mm", diametre_exterieur_mm),
                     ("epaisseur_mm", epaisseur_mm), ("largeur_m", largeur_m), ("profil", profil)):
        if val is not None:
            dims[cle] = val
    return _mat.poids(materiau, forme, dims)


def _skill_materiaux_epaisseur_tuyauterie(pn_bar: float = 10.0, dn: str = "100",
                                          materiau: str = "acier_carbone", fluide: str = "eau",
                                          coef_securite: float = 3.0) -> Dict[str, Any]:
    """Épaisseur minimale (Barlow simplifié), schedule et PN recommandés."""
    return _mat.epaisseur_tuyau(pn_bar, dn, materiau, fluide=fluide,
                                coef_securite=coef_securite)


def _skill_materiaux_choix_materiau_filiere(produits: str = "", pression_bar: float = 6.0) -> Dict[str, Any]:
    """Matériau optimal pour une filière multi-produits (ex. 'cl2=100=20,h2so4=98=40')."""
    return _mat.choix_materiau_filiere(_mat.parse_filiere(produits), pression_bar)


SKILLS_MATERIAUX: List[Skill] = [
    Skill(
        nom="materiaux_compatibilite_chimique",
        description="Compatibilité matériau x produit chimique (note A=excellent à D=à proscrire) "
                    "selon la table embarquée, avec ajustements déterministes de concentration et température",
        params={"materiau": "str", "produit": "str", "concentration_pct": "float", "temperature_c": "float"},
        write=False,
        handler=_skill_materiaux_compatibilite_chimique,
        confiance=1,  # table embarquée
    ),
    Skill(
        nom="materiaux_limites_materiau",
        description="Limites d'un matériau : T_max (°C), P_max à 20 °C (bar), Rm (MPa), masse volumique (kg/m3)",
        params={"materiau": "str"},
        write=False,
        handler=_skill_materiaux_limites_materiau,
        confiance=1,  # table embarquée
    ),
    Skill(
        nom="materiaux_poids_materiaux",
        description="Poids (kg) d'un tuyau, d'une tôle ou d'un profilé IPE/HEA/UPN (densités embarquées)",
        params={"materiau": "str", "forme": "str", "longueur_m": "float",
                "diametre_exterieur_mm": "float", "epaisseur_mm": "float",
                "largeur_m": "float", "profil": "str"},
        write=False,
        handler=_skill_materiaux_poids_materiaux,
        confiance=1,  # géométrie exacte + densités embarquées
    ),
    Skill(
        nom="materiaux_epaisseur_tuyauterie",
        description="Épaisseur minimale d'un tuyau (Barlow simplifié e = P*De/(2*(Rm/CS+P))), "
                    "schedule usuel (SCH10S/40/80) et PN recommandés",
        params={"pn_bar": "float", "dn": "str", "materiau": "str", "fluide": "str", "coef_securite": "float"},
        write=False,
        handler=_skill_materiaux_epaisseur_tuyauterie,
        confiance=3,  # dimensionnement préliminaire (non calé sur site)
    ),
    Skill(
        nom="materiaux_choix_materiau_filiere",
        description="Choix du matériau optimal pour une filière multi-produits (meilleure note de "
                    "compatibilité minimale respectant les limites T/P) avec justification et rejets",
        params={"produits": "str", "pression_bar": "float"},
        write=False,
        handler=_skill_materiaux_choix_materiau_filiere,
        confiance=2,  # décision préliminaire basée sur les tables embarquées
    ),
]

SKILLS_MATERIAUX_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_MATERIAUX}


def skills_materiaux_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_MATERIAUX
    ]
