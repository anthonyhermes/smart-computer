"""
Skills du domaine « tours de refroidissement & légionellose » (chantier C33, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 2 : décision préliminaire basée sur les tables réglementaires embarquées
  (seuils Legionella de l'arrêté du 14/12/2013, classement ICPE 2921, carnet de suivi)
- 3 : stratégie de traitement préliminaire (choix biocide/anti-tartre selon pH,
  doses indicatives à valider par essais sur site)

Toutes les données réglementaires sont sourcées ; les doses de produits sont
indicatives — valider avec la fiche de stratégie de traitement de l'installation
et les AMM ANSES (TP 11, règlement (UE) n° 528/2012).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_tar as _tar


def _skill_tar_legionelle(legionelles_ufc_l: float = 500.0, espece: str = "legionella_pneumophila",
                          puissance_kw: float = 3000.0, id_site: str = "", point_mesure: str = "") -> Dict[str, Any]:
    """Bande réglementaire (conforme/alerte/critique) d'une analyse Legionella (UFC/L) + actions requises."""
    return _tar.seuils_legionella(float(legionelles_ufc_l), espece=espece,
                                  puissance_kw=float(puissance_kw),
                                  id_site=id_site, point_mesure=point_mesure)


def _skill_tar_biocide(ph: float = 7.8, temperature_c: float = 30.0, cycles: float = 5.0,
                       debit_circulation_m3_h: float = 500.0, delta_t: float = 10.0,
                       pertes_evap_pct: float = 1.0, conductivite_us_cm: float = 1500.0,
                       durete_th: float = 3.0, traitement: str = "continu",
                       reactif: str = "") -> Dict[str, Any]:
    """Stratégie biocide/anti-tartre/anti-corrosion d'une TAR + consommations (kg/j) via le bilan eau (cycles)."""
    return _tar.strategie_biocide(ph=float(ph), temperature_c=float(temperature_c),
                                  cycles=float(cycles),
                                  debit_circulation_m3_h=float(debit_circulation_m3_h),
                                  delta_t=float(delta_t), pertes_evap_pct=float(pertes_evap_pct),
                                  conductivite_us_cm=float(conductivite_us_cm),
                                  durete_th_mmol=float(durete_th), traitement=traitement, reactif=reactif)


def _skill_tar_carnet_sanitaire(resultats_ufc_l: str = "850,900", puissance_kw: float = 3000.0,
                                delai_prelevement_j: float = 30.0, dernier_choc_j: float = 999.0,
                                n_echantillons: int = 0, n_non_conformes: int = 0,
                                id_site: str = "", point_mesure: str = "") -> Dict[str, Any]:
    """Carnet de suivi sanitaire TAR : entrées d'analyses, dérives, échéance de prélèvement, actions en cours."""
    return _tar.carnet_sanitaire(resultats_ufc_l, puissance_kw=float(puissance_kw),
                                 delai_prelevement_j=float(delai_prelevement_j),
                                 dernier_choc_j=float(dernier_choc_j),
                                 n_echantillons=int(n_echantillons),
                                 n_non_conformes=int(n_non_conformes),
                                 id_site=id_site, point_mesure=point_mesure)


SKILLS_TAR: List[Skill] = [
    Skill(
        nom="eaux_tar_legionelle",
        description="Évalue une concentration Legionella (UFC/L, NF T90-431) d'une TAR (ICPE 2921) "
                    "selon les seuils de l'arrêté du 14/12/2013 (< 1 000 UFC/L conforme ; "
                    "[1 000 ; 100 000[ actions curatives + re-analyse 48 h–1 sem ; >= 100 000 UFC/L "
                    "arrêt immédiat de la dispersion + information urgente inspection/préfet) et retourne "
                    "les actions réglementaires requises",
        params={"legionelles_ufc_l": "float", "espece": "str", "puissance_kw": "float",
                "id_site": "str", "point_mesure": "str"},
        write=False,
        handler=_skill_tar_legionelle,
        confiance=2,  # décision préliminaire basée sur les tables réglementaires embarquées
    ),
    Skill(
        nom="eaux_tar_biocide",
        description="Stratégie de traitement d'une TAR (ICPE 2921) : oxydant adapté au pH (HOCl/HOBr), "
                    "alternance non-oxydant, anti-tartre/anti-corrosion (TP 11 BPR, AMM ANSES) et "
                    "consommations (kg/j) calculées depuis le bilan eau (appoint = évaporation + purge, cycles)",
        params={"ph": "float", "temperature_c": "float", "cycles": "float",
                "debit_circulation_m3_h": "float", "delta_t": "float", "pertes_evap_pct": "float",
                "conductivite_us_cm": "float", "durete_th": "float", "traitement": "str", "reactif": "str"},
        write=False,
        handler=_skill_tar_biocide,
        confiance=3,  # stratégie préliminaire, doses indicatives à valider par essais sur site
    ),
    Skill(
        nom="eaux_tar_carnet_sanitaire",
        description="Carnet de suivi sanitaire d'une TAR (arrêté du 14/12/2013) : entrées d'analyses "
                    "Legionella avec bande réglementaire, tableau des dérives (3 consécutives -> information "
                    "de l'inspection), échéance du prochain prélèvement (mensuelle E / bimestrielle DC), "
                    "validité 48 h après choc biocide et actions en cours",
        params={"resultats_ufc_l": "str", "puissance_kw": "float", "delai_prelevement_j": "float",
                "dernier_choc_j": "float", "n_echantillons": "int", "n_non_conformes": "int",
                "id_site": "str", "point_mesure": "str"},
        write=False,
        handler=_skill_tar_carnet_sanitaire,
        confiance=2,  # suivi réglementaire basé sur les tables embarquées
    ),
]

SKILLS_TAR_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_TAR}


def skills_tar_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_TAR
    ]
