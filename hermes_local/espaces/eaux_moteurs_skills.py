"""Skills des moteurs externes (domaines futurs activés) — SKILLS_MOTEURS.

Mêmes conventions que les modules lot9x : Skill importé depuis skills.py,
enregistrement dans le registre global par le câblage central.
Tous les moteurs sont des imports différés : sans le paquet, le skill lève une
erreur explicite avec la commande d'installation.
"""
from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_moteurs as _mot


def _skill_eaux_sobol(skill_id: str = "eaux_bilan", param: str = "debit_m3_j",
                      borne_min: float = 100.0, borne_max: float = 2000.0,
                      n_base: int = 64, seed: int = 42) -> Dict[str, Any]:
    return _mot.sobol_sensibilite(skill_id, param, float(borne_min), float(borne_max),
                                  n_base=int(n_base), seed=int(seed))


def _skill_eaux_acv_brightway(fiche_json: str = "", base_donnees: str = "ecoinvent",
                              activite: str = "") -> Dict[str, Any]:
    return _mot.acv_brightway(fiche_json, base_donnees=base_donnees, activite=activite)


def _skill_eaux_bsm_oracle(modele: str = "BSM1", debit_m3_j: float = 10000.0,
                           duree_j: float = 14.0) -> Dict[str, Any]:
    return _mot.bsm_oracle(modele, float(debit_m3_j), float(duree_j))


def _skill_eaux_pyeql(ph: float = 7.5, tac_mg_caco3_l: float = 200.0,
                      temperature_c: float = 25.0, espece: str = "CaCO3") -> Dict[str, Any]:
    return _mot.pyeql_equilibres(float(ph), float(tac_mg_caco3_l),
                                 temperature_c=float(temperature_c), espece=espece)


def _skill_eaux_dwsim(chemin_fichier: str = "", scenario: str = "") -> Dict[str, Any]:
    return _mot.dwsim_bilan(chemin_fichier, scenario=scenario)


SKILLS_MOTEURS: List[Skill] = [
    Skill("eaux_sobol", "Analyse de sensibilité globale (Sobol, SALib, seed fixe) d'un paramètre d'un skill déterministe : S1/ST dans la fiche",
          {"skill_id": "str", "param": "str", "borne_min": "float", "borne_max": "float",
           "n_base": "int", "seed": "int"}, False, _skill_eaux_sobol, confiance=3),
    Skill("eaux_acv_brightway", "ACV complète Brightway2 depuis une fiche_calcul (base de données locale requise) — complète eaux_acv (screening)",
          {"fiche_json": "str", "base_donnees": "str", "activite": "str"}, False, _skill_eaux_acv_brightway, confiance=4),
    Skill("eaux_bsm_oracle", "Oracle benchmark BSM1/BSM2 (bsm2-python ou Bio2Py) pour validation croisée avec eaux_crosscheck",
          {"modele": "str", "debit_m3_j": "float", "duree_j": "float"}, False, _skill_eaux_bsm_oracle, confiance=4),
    Skill("eaux_pyeql", "Équilibres aqueux pyEQL (pH, TAC, LSI calco-carbonique) — alternative à phreeqpython",
          {"ph": "float", "tac_mg_caco3_l": "float", "temperature_c": "float", "espece": "str"}, False, _skill_eaux_pyeql, confiance=2),
    Skill("eaux_dwsim", "Bilan matière/énergie d'un flowsheet DWSIM (.dwsim) — procédés industriels et ZLD",
          {"chemin_fichier": "str", "scenario": "str"}, False, _skill_eaux_dwsim, confiance=4),
]

SKILLS_MOTEURS_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_MOTEURS}
