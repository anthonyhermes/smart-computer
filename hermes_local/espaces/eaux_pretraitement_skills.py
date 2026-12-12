"""Skills du domaine « eaux — prétraitement industriel » (chantier C34, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 2 : décision préliminaire basée sur des tables embarquées (caractérisation,
  admissibilité au réseau vs seuils usuels de raccordement) ;
- 3 : dimensionnement préliminaire déterministe (bac à graisse EN 1825,
  déshuilage Stokes/API 421, tamisage Kirschmer) — non calé sur site.

Les seuils réglementaires embarqués sont indicatifs : la convention de
 déversement signée prime (paramètre lqs_par_parametre du skill
eaux_convention_rejet).

Tous les noms de paramètres portent un suffixe d'unité reconnu par
core.fiche.unite_reconnue (ou figurent dans sa liste sans unité).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List, Optional

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_pretraitement as _pre


def _skill_eaux_caracteriser_effluent(debit_m3_j: float = 1000.0,
                                       concentrations: Optional[Dict[str, Any]] = None,
                                       temperature_c: float = 20.0,
                                       ph: float = 7.0) -> Dict[str, Any]:
    """Charges kg/j, EH, DCO/DBO5, C/N/P et prétraitements recommandés."""
    return _pre.caracteriser_effluent(debit_m3_j, concentrations or {},
                                      temperature_c=temperature_c, ph=ph)


def _skill_eaux_convention_rejet(debit_m3_j: float = 1000.0,
                                 concentrations: Optional[Dict[str, Any]] = None,
                                 ph: float = 7.0,
                                 temperature_c: float = 20.0,
                                 lqs_par_parametre: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Admissibilité au réseau : effluent vs seuils (convention signée via lqs_par_parametre)."""
    return _pre.convention_rejet(debit_m3_j, concentrations or {}, ph=ph,
                                 temperature_c=temperature_c,
                                 lqs_par_parametre=lqs_par_parametre)


def _skill_eaux_bac_a_graisse(debit_l_s: float = 10.0,
                              temps_sejour_s: float = 300.0,
                              densite_graisse_g_l: float = 920.0,
                              temperature_c: float = 20.0,
                              valeurs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Bac à graisse : V = Q x temps de séjour + taille nominale EN 1825-2 (NS)."""
    v = valeurs or {}
    return _pre.bac_a_graisse(debit_l_s, temps_sejour_s=temps_sejour_s,
                              densite_graisse_g_l=densite_graisse_g_l,
                              temperature_c=temperature_c,
                              fr=float(v.get("fr", 1.0)),
                              hauteur_m=float(v.get("hauteur_m", 1.0)),
                              largeur_m=float(v.get("largeur_m", 0.6)))


def _skill_eaux_deshuilage(debit_m3_h: float = 100.0,
                           diametre_goutte_m: float = 0.00015,
                           densite_huile_g_l: float = 850.0,
                           temperature_c: float = 20.0,
                           marge_pct: float = 50.0) -> Dict[str, Any]:
    """Déshuileur API/CPI : vitesse de Stokes, surface, volume, dimensions."""
    return _pre.deshuilage(debit_m3_h, diametre_goutte_m=diametre_goutte_m,
                           densite_huile_g_l=densite_huile_g_l,
                           temperature_c=temperature_c, marge_pct=marge_pct)


def _skill_eaux_tamisage(debit_m3_h: float = 100.0,
                         ouverture_m: float = 0.006,
                         epaisseur_barreau_m: float = 0.005,
                         vitesse_max_m_s: float = 0.9,
                         largeur_m: float = 0.5) -> Dict[str, Any]:
    """Dégrilleur/tamis : surface utile, taux de vide, perte de charge de Kirschmer."""
    return _pre.tamisage(debit_m3_h, ouverture_m=ouverture_m,
                         epaisseur_barreau_m=epaisseur_barreau_m,
                         vitesse_max_m_s=vitesse_max_m_s, largeur_m=largeur_m)


SKILLS_PRETRAITEMENT: List[Skill] = [
    Skill(
        nom="eaux_caracteriser_effluent",
        description="Caractérise un effluent industriel : charges polluantes (kg/j), équivalent-habitants "
                    "(60 g DBO5/j/EH), rapport DCO/DBO5 (biodégradabilité), équilibre C/N/P (100/5/1) et "
                    "prétraitements recommandés avant rejet au réseau collectif",
        params={"debit_m3_j": "float", "concentrations": "dict", "temperature_c": "float", "ph": "float"},
        write=False,
        handler=_skill_eaux_caracteriser_effluent,
        confiance=2,  # décision préliminaire sur tables embarquées
    ),
    Skill(
        nom="eaux_convention_rejet",
        description="Admissibilité d'un effluent industriel au réseau collectif : comparaison aux seuils usuels "
                    "de raccordement (RSDT type, métaux arrêté 02/02/1998 modifié), surchargeables par la "
                    "convention de déversement signée (lqs_par_parametre) ; verdict, dépassements %, flux kg/j, "
                    "facteur de dilution et actions requises",
        params={"debit_m3_j": "float", "concentrations": "dict", "ph": "float",
                "temperature_c": "float", "lqs_par_parametre": "dict"},
        write=False,
        handler=_skill_eaux_convention_rejet,
        confiance=2,  # seuils indicatifs, convention signée prime
    ),
    Skill(
        nom="eaux_bac_a_graisse",
        description="Dimensionne un bac à graisse selon débit de pointe x temps de séjour (V = Q x t) avec "
                    "taille nominale NF EN 1825-2 (NS = Qs x fd x ft x fr), volume du compartiment à boues et "
                    "géométrie proposée (hauteur/largeur/longueur)",
        params={"debit_l_s": "float", "temps_sejour_s": "float", "densite_graisse_g_l": "float",
                "temperature_c": "float", "valeurs": "dict"},
        write=False,
        handler=_skill_eaux_bac_a_graisse,
        confiance=3,  # dimensionnement préliminaire EN 1825 (non calé sur site)
    ),
    Skill(
        nom="eaux_deshuilage",
        description="Dimensionne un déshuileur eau-huile (API ou CPI) par la vitesse de montée de Stokes des "
                    "gouttelettes : surface requise, volume, dimensions, contrôle de la vitesse horizontale "
                    "(critères API 421)",
        params={"debit_m3_h": "float", "diametre_goutte_m": "float", "densite_huile_g_l": "float",
                "temperature_c": "float", "marge_pct": "float"},
        write=False,
        handler=_skill_eaux_deshuilage,
        confiance=3,  # dimensionnement préliminaire Stokes/API (non calé sur site)
    ),
    Skill(
        nom="eaux_tamisage",
        description="Dimensionne un dégrilleur/tamis fixe : surface utile (Q / (v_max x taux de vide)), nombre "
                    "de barreaux, hauteur d'eau et perte de charge de Kirschmer",
        params={"debit_m3_h": "float", "ouverture_m": "float", "epaisseur_barreau_m": "float",
                "vitesse_max_m_s": "float", "largeur_m": "float"},
        write=False,
        handler=_skill_eaux_tamisage,
        confiance=3,  # dimensionnement préliminaire Kirschmer (non calé sur site)
    ),
]

SKILLS_PRETRAITEMENT_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_PRETRAITEMENT}


def skills_pretraitement_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_PRETRAITEMENT
    ]
