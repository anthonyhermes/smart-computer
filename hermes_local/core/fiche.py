"""
Fiche de calcul normalisée et niveaux de confiance (traçabilité, 100 % local).

Tout skill produisant un résultat numérique est enveloppé dans une
`fiche_calcul` : entrées, hypothèses, modèle, unités, résultat, marges,
avertissement et niveau de confiance. La fiche distingue « résultat calculé »
de « décision d'ingénierie » : le système recommande une plage, jamais une
prescription unique ni une conformité réglementaire.

Compatibilité : Python 3.12+
"""

import json
import logging
import os
import subprocess
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

_SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "fiche_calcul.schema.json")
_SCHEMA: Optional[Dict[str, Any]] = None
try:
    with open(_SCHEMA_PATH, encoding="utf-8") as _f:
        _SCHEMA = json.load(_f)
except OSError:
    logger.warning("Schéma fiche_calcul.schema.json introuvable : validation allégée")


def valider_fiche(fiche: Dict[str, Any]) -> Dict[str, Any]:
    """Valide une fiche_calcul contre le schéma (jsonschema si dispo, sinon champs requis)."""
    try:
        import jsonschema
        if _SCHEMA is not None:
            jsonschema.Draft202012Validator(_SCHEMA).validate(fiche)
            return fiche
    except ImportError:
        pass
    requis = {"id_fiche", "horodatage", "version_code", "entrees", "hypotheses", "modele",
              "unites", "resultat", "marges", "confiance", "confiance_definition",
              "verifications", "avertissement", "warnings"}
    manquants = requis - set(fiche)
    if manquants:
        raise ValueError(f"fiche_calcul incomplète, champs manquants : {sorted(manquants)}")
    if not 1 <= fiche["confiance"] <= 4:
        raise ValueError("confiance hors [1,4]")
    return fiche


def _version_code() -> str:
    """SHA git du commit courant (court), 'inconnu' hors dépôt git."""
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5,
            cwd=__file__.rsplit("/", 2)[0] if "/" in __file__ else None,
        ).stdout.strip()
        return sha or "inconnu"
    except Exception:
        return "inconnu"


def _versions_dependances() -> Dict[str, str]:
    """Versions des dépendances de calcul utilisées (import différé, optionnel)."""
    versions: Dict[str, str] = {}
    for mod in ("chempy", "rdkit", "watertap", "phreeqpy"):
        try:
            m = __import__(mod)
            versions[mod] = getattr(m, "__version__", "présente")
        except ImportError:
            pass
    return versions

AVERTISSEMENT = (
    "Pré-dimensionnement : résultat calculé à partir d'hypothèses d'ingénierie, "
    "à valider par jar-test / calage site. Ne constitue ni une prescription de dose "
    "finale, ni une garantie de conformité réglementaire."
)

NIVEAUX_CONFIANCE = {
    1: "Calcul stœchiométrique ou bilan de conservation exact (données complètes).",
    2: "Thermodynamique / équilibres aqueux (PHREEQC, formules validées, hypothèses standard).",
    3: ("Dimensionnement préliminaire déterministe : abaques, corrélations empiriques, "
        "formules de procédés, hypothèses de régime permanent (non calé sur site)."),
    4: ("Modèle physique/cinétique NON calé sur site (WaterTAP ASM1/ASM2d/ADM1, membranes 0D, "
        "orchestration de filière) — calibration ou jar-test nécessaire avant usage."),
}

_SUFFIXES_UNITES = (
    "_mg_l", "_g_m3", "_kg_j", "_m3_j", "_m3_h", "_m3_s", "_m2", "_m3", "_m",
    "_bar", "_pa", "_kw", "_kwh_j", "_eur_j", "_eur_m3", "_mg_min_l", "_mj_cm2",
    "_lmh", "_g_m2_j", "_mmol_l", "_c", "_s", "_min", "_h", "_j", "_pct", "_l",
    "_mol", "_g", "_t_h", "_ha", "_m_h", "_g_m3s", "_mce", "_nm3_h", "_kj_j", "_m_s",
    "_us_cm", "_mmol_l",
    # espèces chimiques explicites (lève l'ambiguïté N-NH4 vs NH4, P-PO4 vs PO4, CaCO3)
    "_mg_n_l", "_mg_p_l", "_mg_caco3_l", "_ug_l", "_g_l", "_l_s", "_g_mol",
    "_mol_l", "_meq_l", "_ms_cm", "_ntu", "_kwh_m3",
)

_SANS_UNITE_AUTORISES = {
    "equation", "smiles", "formule", "parametre", "reactif", "cible", "metal",
    "poids", "quantites", "concentrations", "text", "texte", "question", "query",
    "titre", "statut", "top", "top_k", "jours", "niveau", "consigne", "selection",
    "lang", "unite", "categorie", "importance", "debut", "fin", "lieu", "tags",
    "echeance", "priorite", "modele",
    # noms historiques (dépréciés, conservés pour compatibilité CLI/API) :
    "nombre_colonnes", "mes_in", "mes_out", "dco_in", "dco_out", "rendement_y",
    "c0", "ce", "k", "n", "delta_t", "cycles", "durete_th", "v_hazen", "rendement",
    "ph", "dose_uv_mj", "dco_tot", "dbo5", "mes", "ntk", "ptot", "dco_entree",
    "dco_limite", "fraction_soluble", "fraction_particulaire",
    # futurs skills (métrologie, conformité, nutriments, restitution) :
    "fiche_json", "ratio_cible", "n_echantillons", "n_non_conformes",
    "ca_mg_l", "mg_mg_l", "na_mg_l", "k_mg_l", "hco3_mg_l", "so4_mg_l", "cl_mg_l",
    "no3_mg_l", "conduc_mes_us_cm", "conduc_theo_us_cm",
    # phase 2 (exploitation) :
    "ouvrage", "pente", "ks", "ph_cible", "ph_in", "dco_methanol_g_g",
    "dose_fe_mg_mg", "prix_reactif_eur_kg", "skill_id", "param", "valeur",
    "use_phreeqc", "ksp", "espece", "traitement", "max_iter",
    # phase 3 (domaines d'extension) :
    "id_fiche", "rugosite", "nb_coudes", "filieres", "format_sortie", "modele_alt",
    "id_site", "point_mesure", "convention_lq", "lqs_par_parametre", "base_thermo",
    "valeurs", "archiver", "limit", "skill_nom", "confiance_max", "domaine", "cas_usage",
    "chemin_fichier", "forcer",
    # moteurs externes (domaines futurs activés) :
    "borne_max", "n_base", "seed", "base_donnees", "activite", "scenario",
}


def unite_reconnue(nom_param: str) -> bool:
    """True si le nom de paramètre porte un suffixe d'unité reconnu ou est sans unité autorisé."""
    if nom_param in _SANS_UNITE_AUTORISES:
        return True
    return any(nom_param.endswith(s) for s in _SUFFIXES_UNITES)


def fiche_calcul(entrees: Dict[str, Any], modele: str, resultat: Any, confiance: int,
                 hypotheses: Optional[Dict[str, Any]] = None,
                 unites: Optional[Dict[str, str]] = None,
                 marges: Optional[Dict[str, Any]] = None,
                 avertissement: str = AVERTISSEMENT,
                 references: Optional[List[str]] = None,
                 tracabilite_amont: Optional[List[str]] = None,
                 base_donnees_thermo: Optional[str] = None,
                 verifications: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Enveloppe normalisée d'un résultat de calcul (auditable et rejouable)."""
    if confiance not in NIVEAUX_CONFIANCE:
        raise ValueError(f"niveau de confiance inconnu : {confiance} (attendu 1-4)")
    fiche = {
        "id_fiche": str(uuid.uuid4()),
        "horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "version_code": _version_code(),
        "version_dependances": _versions_dependances(),
        "entrees": entrees,
        "hypotheses": hypotheses or {},
        "modele": modele,
        "base_donnees_thermo": base_donnees_thermo,
        "references": references or [],
        "tracabilite_amont": tracabilite_amont or [],
        "unites": unites or {},
        "resultat": resultat,
        "marges": marges or {},
        "confiance": confiance,
        "confiance_definition": NIVEAUX_CONFIANCE[confiance],
        "verifications": verifications or {},
        "avertissement": avertissement,
        "warnings": [avertissement] if avertissement else [],
    }
    return valider_fiche(fiche)


def desarmorcer(res: Any) -> Any:
    """Extrait le résultat brut d'une fiche_calcul (ou renvoie la valeur telle quelle)."""
    if isinstance(res, dict) and "resultat" in res and "confiance" in res:
        return res["resultat"]
    return res
