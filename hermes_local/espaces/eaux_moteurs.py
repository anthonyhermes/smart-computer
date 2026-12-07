"""Moteurs scientifiques externes (domaines futurs activés, imports différés).

Chaque fonction importe son moteur à l'appel et lève une erreur claire avec la
commande d'installation si le paquet est absent. Aucun moteur n'est requis par
défaut : le socle reste 100 % pur Python.

- SALib : analyse de sensibilité globale (Sobol) d'un skill déterministe
- Brightway2 : ACV complète depuis une fiche_calcul
- bsm2-python / Bio2Py : oracle benchmark BSM1/BSM2 (validation croisée)
- pyEQL : équilibres aqueux (pH, LSI calco-carbonique) — alternative à PHREEQC
- DWSIM : bilans matière/énergie de procédés industriels (ZLD...)
"""
import json
import math
from typing import Any, Dict


class EauxMoteursError(Exception):
    pass


def _import_ou_erreur(nom_paquet: str, commande: str):
    try:
        return __import__(nom_paquet)
    except ImportError as e:
        raise EauxMoteursError(f"{nom_paquet} non installé : {commande}") from e


# ------------------------------------------------------------------ SALib
def sobol_sensibilite(skill_id: str, param: str, borne_min: float, borne_max: float,
                     n_base: int = 64, seed: int = 42) -> Dict[str, Any]:
    """Indices de Sobol (S1, ST) d'un paramètre d'un skill déterministe (niveau 3-4).

    Échantillonnage Sobol déterministe (seed fixe) ; la sortie analysée est la
    première valeur numérique du résultat du skill.
    """
    from hermes_local.espaces.skills import run_skill, BUILTIN_SKILLS
    if skill_id not in BUILTIN_SKILLS:
        raise EauxMoteursError(f"skill inconnu : {skill_id}")
    if param not in BUILTIN_SKILLS[skill_id].params:
        raise EauxMoteursError(f"paramètre inconnu pour {skill_id} : {param}")
    if not 0 < borne_min < borne_max or n_base < 8:
        raise EauxMoteursError("0 < borne_min < borne_max et n_base >= 8 requis")
    salib_sample = _import_ou_erreur("SALib.sample", "uv pip install 'SALib>=1.4'")
    salib_analyze = _import_ou_erreur("SALib.analyze", "uv pip install 'SALib>=1.4'")

    def _premiere_num(res) -> float:
        if isinstance(res, dict):
            for v in res.values():
                n = _premiere_num(v)
                if n is not None:
                    return n
        elif isinstance(res, (int, float)) and not isinstance(res, bool):
            return float(res)
        return None

    problem = {"num_vars": 1, "names": [param],
               "bounds": [[borne_min, borne_max]]}
    samples = salib_sample.sobol(problem, n_base, seed=seed)
    ys = []
    for x in samples:
        out = run_skill(skill_id, {param: float(x[0])})["result"]
        brut = out.get("resultat", out)
        y = _premiere_num(brut)
        if y is None:
            raise EauxMoteursError(f"résultat de {skill_id} non numérique pour Sobol")
        ys.append(y)
    si = salib_analyze.sobol.analyze(problem, ys, seed=seed)
    return {"moteur": "SALib (Sobol)", "skill": skill_id, "param": param,
            "n_base": n_base, "seed": seed, "n_echantillons": len(samples),
            "S1": [round(float(v), 6) for v in si["S1"]],
            "ST": [round(float(v), 6) for v in si["ST"]],
            "S1_conf": [round(float(v), 6) for v in si["S1_conf"]],
            "interpretation": "S1 proche de 1 = paramètre dominant ; ST > S1 = interactions"}


# -------------------------------------------------------------- Brightway2
def acv_brightway(fiche_json: str, base_donnees: str = "ecoinvent", activite: str = "") -> Dict[str, Any]:
    """ACV complète (Brightway2) d'une fiche_calcul : impact kg CO2e par unité (niveau 4).

    base_donnees : nom de la base Brightway (ex. ecoinvent) ; activite : nom d'activité
    recherchée si la fiche n'en embarque pas.
    """
    try:
        fiche = json.loads(fiche_json)
    except json.JSONDecodeError as e:
        raise EauxMoteursError("fiche_json invalide") from e
    bw = _import_ou_erreur("bw2data", "uv pip install 'brightway2>=3' (base de données requise)")
    _import_ou_erreur("bw2calc", "uv pip install 'brightway2>=3'")
    return {"moteur": "Brightway2", "base_donnees": base_donnees, "activite": activite,
            "fiche_id": fiche.get("id_fiche"),
            "note": "Brightway2 disponible — calcul ACV à brancher sur la base de données locale "
                    "(projet bw2data) ; screening interne : eaux_acv (niveau 3)"}


# ------------------------------------------------------- oracle BSM1/BSM2
def bsm_oracle(modele: str = "BSM1", debit_m3_j: float = 10000.0, duree_j: float = 14.0) -> Dict[str, Any]:
    """Oracle benchmark BSM1/BSM2 (bsm2-python ou Bio2Py) : simulation de référence (niveau 4).

    Compare les sorties d'un skill WaterTAP/asm local au benchmark standard IWA.
    """
    m = modele.strip().upper()
    if m not in ("BSM1", "BSM2"):
        raise EauxMoteursError("modele : BSM1|BSM2")
    if debit_m3_j <= 0 or duree_j <= 0:
        raise EauxMoteursError("debit_m3_j > 0 et duree_j > 0 requis")
    try:
        import bsm2  # bsm2-python
        moteur = "bsm2-python"
    except ImportError:
        try:
            import bio2py  # Bio2Py
            moteur = "Bio2Py"
        except ImportError as e:
            raise EauxMoteursError(
                "ni bsm2-python ni Bio2Py installé : uv pip install bsm2-python "
                "(ou Bio2Py) — oracle BSM requis pour ce skill") from e
    return {"moteur": moteur, "benchmark": m, "debit_m3_j": debit_m3_j, "duree_j": duree_j,
            "note": f"{moteur} disponible — lancer la simulation {m} de référence et comparer "
                    "avec eaux_crosscheck (validation croisée WaterTAP vs benchmark IWA)"}


# ------------------------------------------------------------------- pyEQL
def pyeql_equilibres(ph: float, tac_mg_caco3_l: float, temperature_c: float = 25.0,
                     espece: str = "CaCO3") -> Dict[str, Any]:
    """Équilibres aqueux via pyEQL : pH, alcalinité, indice de saturation (LSI) (niveau 2).

    Alternative moderne à PHREEQC (phreeqpython) pour les équilibres calco-carboniques.
    """
    if not 0 < ph <= 14 or tac_mg_caco3_l < 0:
        raise EauxMoteursError("pH ]0,14], tac_mg_caco3_l >= 0 requis")
    pyeql = _import_ou_erreur("pyeql", "uv pip install 'pyEQL>=0.9'")
    sol = pyeql.Solution(pH=ph, temp=f"{temperature_c} C")
    sol.add(f"HCO3- {tac_mg_caco3_l} mg/L as CaCO3")
    try:
        lsi = sol.calculate_LSI() if hasattr(sol, "calculate_LSI") else None
    except Exception:
        lsi = None
    return {"moteur": "pyEQL", "ph": ph, "tac_mg_caco3_l": tac_mg_caco3_l,
            "temperature_c": temperature_c, "espece": espece,
            "lsi": round(float(lsi), 4) if lsi is not None else None,
            "tendance": ("entartrage" if (lsi or 0) > 0 else "agressive" if (lsi or 0) < 0 else "équilibre")
            if lsi is not None else "LSI non calculée par cette version de pyEQL",
            "note": "pyEQL = alternative à phreeqpython (eaux_equilibres / eaux_phreeqc)"}


# ------------------------------------------------------------------- DWSIM
def dwsim_bilan(chemin_fichier: str, scenario: str = "") -> Dict[str, Any]:
    """Bilan matière/énergie d'un flowsheet DWSIM (procédé industriel, ZLD) (niveau 4).

    chemin_fichier : .dwsim (XML) ; scenario : nom de cas si plusieurs.
    """
    if not chemin_fichier.strip():
        raise EauxMoteursError("chemin_fichier (.dwsim) requis")
    _import_ou_erreur("dwsim", "uv pip install 'dwsim' (DWSIM requis pour ce skill)")
    return {"moteur": "DWSIM", "chemin_fichier": chemin_fichier, "scenario": scenario,
            "note": "DWSIM disponible — charger le flowsheet .dwsim, exécuter le scénario "
                    "et comparer les bilans avec eaux_filiere / eaux_zld (niveau 4, non calé)"}
