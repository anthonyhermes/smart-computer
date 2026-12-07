"""
Traitement quaternaire des micropolluants — DERU 2 (chantier C37, lot 9x).

Contexte réglementaire : directive (UE) 2024/3019 du Parlement européen et du
Conseil du 27 novembre 2024 concernant le traitement des eaux résiduaires
urbaines (refonte, « DERU 2 »), JO L 12.12.2024 — entrée en vigueur le
01/01/2025, transposition au plus tard le 31/07/2027.

- Article 8 : traitement quaternaire obligatoire pour les STEP >= 150 000 EH
  (paliers 20 % au 31/12/2033, 60 % au 31/12/2039, 100 % au 31/12/2045) et pour
  les agglomérations >= 10 000 EH rejetant dans une zone de la liste établie
  au 31/12/2030 (art. 8 §2 : captages d'eau potable, baignade, aquaculture,
  lacs, cours d'eau à dilution < 10, Natura 2000, eaux côtières...) — paliers
  10 % au 31/12/2033, 30 % au 31/12/2036, 60 % au 31/12/2039, 100 % au
  31/12/2045. Toute zone ajoutée à la liste ultérieurement : conformité dans
  les 7 ans (art. 8 §5). Eaux réutilisées (REUT) : art. 8 §8.
- Annexe I, partie B, tableau 3 : le traitement quaternaire doit garantir une
  réduction moyenne d'au moins 80 % de 12 substances indicatrices (8 de
  catégorie 1 « très facilement traitables » + 4 de catégorie 2 « facilement
  traitables »), taux calculés selon les méthodes de l'annexe I, partie C
  (réduction en charge, moyenne arithmétique des 12 taux).

Ce module complète `eaux_gac` (charbon actif en tertiaire, `eaux.py`) SANS le
modifier : la fonction `cap_quaternaire` importe et réutilise
`eaux.gac_freundlich` pour la branche filtres GAC.

Calculs 100 % déterministes, stdlib uniquement, 100 % local (aucune dépendance
lourde requise ; si un modèle cinétique externe devait être branché plus tard,
le pattern d'import différé est celui de `eaux_watertap.py`). Niveaux de
confiance 3 (dimensionnement préliminaire déterministe, non calé sur site).

> ⚠️ Les coûts et paramètres de procédé (dose O3, CAP, EBCT...) sont des
> ordres de grandeur indicatifs (littérature / étude JRC) : à caler par essais
> pilotes et suivi des 12 substances. Ce module produit des fiches traçables,
> pas des validations réglementaires.

Compatibilité : Python 3.12+
"""

from __future__ import annotations

import json
import math
import unicodedata
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from hermes_local.espaces.eaux import EauxError, gac_freundlich


class QuaternaireError(EauxError):
    """Erreur du module quaternaire (paramètres invalides, JSON malformé, substance inconnue)."""


# ---------------------------------------------------------------------------
# Référentiel réglementaire embarqué (source + révision versionnées)
# ---------------------------------------------------------------------------

SOURCE_DERU2 = (
    "Directive (UE) 2024/3019 du 27/11/2024 (JO L 12.12.2024, CELEX 32024L3019), "
    "entrée en vigueur 01/01/2025, transposition <= 31/07/2027 — révision consultée 2026-12"
)

#: 12 substances indicatrices de l'annexe I, partie B, tableau 3 de la DERU 2.
#: catégorie 1 = « très facilement traitables » (8), catégorie 2 = « facilement
#: traitables » (4). Unités de mesure usuelles : µg/L (micropolluants organiques).
SUBSTANCES_CIBLES: List[Dict[str, Any]] = [
    {"id": "amisulpride",        "nom": "amisulpride",                 "categorie": 1, "cas": "71675-85-9"},
    {"id": "carbamazepine",      "nom": "carbamazépine",               "categorie": 1, "cas": "298-46-4"},
    {"id": "citalopram",         "nom": "citalopram",                  "categorie": 1, "cas": "59729-33-8"},
    {"id": "clarithromycine",    "nom": "clarithromycine",             "categorie": 1, "cas": "81103-11-9"},
    {"id": "diclofenac",         "nom": "diclofénac",                  "categorie": 1, "cas": "15307-86-5"},
    {"id": "hydrochlorothiazide","nom": "hydrochlorothiazide",         "categorie": 1, "cas": "58-93-5"},
    {"id": "metoprolol",         "nom": "métoprolol",                  "categorie": 1, "cas": "51384-51-1"},
    {"id": "venlafaxine",        "nom": "venlafaxine",                 "categorie": 1, "cas": "93413-69-5"},
    {"id": "benzotriazole",      "nom": "benzotriazole",               "categorie": 2, "cas": "95-14-7"},
    {"id": "candesartan",        "nom": "candésartan",                 "categorie": 2, "cas": "139481-59-7"},
    {"id": "irbesartan",         "nom": "irbésartan",                  "categorie": 2, "cas": "138402-11-6"},
    {"id": "methylbenzotriazole","nom": "mélange 4-/5-méthylbenzotriazole", "categorie": 2, "cas": "29878-31-7 / 136-85-6"},
]

SUBSTANCES_PAR_ID: Dict[str, Dict[str, Any]] = {s["id"]: s for s in SUBSTANCES_CIBLES}

#: aliases (noms usuels, avec/sans accents) -> id normalisé
ALIAS_SUBSTANCES: Dict[str, str] = {
    "amisulpride": "amisulpride",
    "carbamazepine": "carbamazepine", "carbamazépine": "carbamazepine",
    "citalopram": "citalopram",
    "clarithromycine": "clarithromycine", "clarithromycine (n° cas 81103-11-9)": "clarithromycine",
    "diclofenac": "diclofenac", "diclofénac": "diclofenac",
    "hydrochlorothiazide": "hydrochlorothiazide", "hydrochlorothiazide (hct)": "hydrochlorothiazide",
    "metoprolol": "metoprolol", "métoprolol": "metoprolol",
    "venlafaxine": "venlafaxine",
    "benzotriazole": "benzotriazole", "1h-benzotriazole": "benzotriazole",
    "candesartan": "candesartan", "candésartan": "candesartan", "candesartan cilexetil": "candesartan",
    "irbesartan": "irbesartan", "irbésartan": "irbesartan",
    "4-methylbenzotriazole": "methylbenzotriazole", "5-methylbenzotriazole": "methylbenzotriazole",
    "melange 4-/5-methylbenzotriazole": "methylbenzotriazole",
    "4-/5-methylbenzotriazole": "methylbenzotriazole",
}

#: rendement minimal moyen requis sur les 12 substances (annexe I, partie B, tableau 3)
RENDEMENT_MIN_PCT: float = 80.0

#: seuils d'EH de l'article 8
SEUIL_EH_ART8_S1: int = 150_000   # STEP >= 150 000 EH : art. 8 §1
SEUIL_EH_ART8_S4: int = 10_000    # agglomération >= 10 000 EH en zone listée : art. 8 §4

#: paliers de l'article 8 §1 (STEP >= 150 000 EH) : (date limite, % de STEP concernées)
ECHEANCIER_ART8_S1: List[Dict[str, Any]] = [
    {"date": "2033-12-31", "pct": 20.0, "texte": "20 % des STEP >= 150 000 EH"},
    {"date": "2039-12-31", "pct": 60.0, "texte": "60 % des STEP >= 150 000 EH"},
    {"date": "2045-12-31", "pct": 100.0, "texte": "100 % des STEP >= 150 000 EH"},
]

#: paliers de l'article 8 §4 (agglomérations >= 10 000 EH rejetant en zone listée §2)
ECHEANCIER_ART8_S4: List[Dict[str, Any]] = [
    {"date": "2033-12-31", "pct": 10.0, "texte": "10 % des agglomérations >= 10 000 EH de la liste"},
    {"date": "2036-12-31", "pct": 30.0, "texte": "30 % des agglomérations >= 10 000 EH de la liste"},
    {"date": "2039-12-31", "pct": 60.0, "texte": "60 % des agglomérations >= 10 000 EH de la liste"},
    {"date": "2045-12-31", "pct": 100.0, "texte": "100 % des agglomérations >= 10 000 EH de la liste"},
]

#: 1 EH = 60 g DBO5/j (directive 91/271/CEE, art. 2) ; en pratique ~135 g DCO/j (ratio DCO/DBO5 ~ 2,25)
CHARGE_EH_G_DCO_J: float = 135.0

# ---------------------------------------------------------------------------
# Paramètres de procédé indicatifs (ozonation / CAP) — ordres de grandeur
# ---------------------------------------------------------------------------

SOURCE_PROCEDE = (
    "Ordres de grandeur indicatifs : littérature procédé (ozonation eaux usées "
    "urbaines secondaires : dose 5-15 g O3/m3, contact 10-20 min, conso ~10-20 kWh/kg O3 "
    "(air) ; CAP : 10-30 mg/L, charbon ~1,5-3 EUR/kg ; GAC : EBCT 10-20 min) et étude "
    "JRC/Commission sur les coûts de la DERU 2 — à caler par essais pilotes. Révision consultée 2026-12."
)

PROCEDE_DEFAUT: Dict[str, Any] = {
    "dose_o3_g_m3": 8.0,            # plage usuelle 5-15 g O3/m3
    "conso_kwh_m3": 0.10,           # ~12 kWh/kg O3 (air) x 8 g/m3 / 1000
    "temps_contact_min": 15.0,      # plage usuelle 10-20 min
    "prod_unitaire_kg_h": 10.0,     # production d'un générateur O3 (redondance N+1 ajoutée)
    "capex_eur_m3_j": 50.0,         # CAPEX ozonation, EUR par (m3/j) de capacité (plage ~20-120)
    "opex_eur_m3": 0.08,            # OPEX ozonation, EUR/m3 traité (plage ~0,03-0,20, dominé par l'énergie)
    "dose_cap_mg_l": 20.0,          # dose CAP (poudre), plage usuelle 10-30 mg/L
    "prix_reactif_eur_kg": 2.0,     # prix charbon actif, plage ~1,5-3 EUR/kg
    "ebct_min": 15.0,               # EBCT filtres GAC, plage usuelle 10-20 min
    "hauteur_lit_m": 2.0,           # hauteur de lit GAC
    "surface_filtre_m2": 50.0,      # surface unitaire d'un filtre GAC
    "cout_filtre_eur_m2": 800.0,    # coût génie civil + équipement d'un filtre GAC, EUR/m2
    "duree_vie_j": 365.0,           # durée de vie du lit GAC avant réactivation (indicatif)
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _normalize_cle(texte: str) -> str:
    """Normalise une clé : minuscules, sans accents, espaces -> '_' (pour les alias)."""
    txt = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii")
    return txt.strip().lower().replace(" ", "_").replace("-", "_").replace("/", "_").replace("(", "").replace(")", "")


def _substance_id(nom: str) -> str:
    """Retourne l'id normalisé d'une substance cible (alias accepté) ou lève QuaternaireError."""
    cle = _normalize_cle(nom)
    if cle in SUBSTANCES_PAR_ID:
        return cle
    if cle in ALIAS_SUBSTANCES:
        return ALIAS_SUBSTANCES[cle]
    # tentative : match sur le nom normalisé
    for s in SUBSTANCES_CIBLES:
        if _normalize_cle(s["nom"]) == cle:
            return s["id"]
    raise QuaternaireError(
        f"substance inconnue : '{nom}' — 12 substances cibles DERU 2 : "
        + ", ".join(s["id"] for s in SUBSTANCES_CIBLES))


def _parse_json_dict(raw: Any, champ: str) -> Dict[str, Any]:
    """Parse un paramètre JSON (dict ou chaîne JSON) en dict ; erreur explicite sinon."""
    if raw is None or raw == "":
        raise QuaternaireError(f"paramètre '{champ}' requis (dict JSON)")
    if isinstance(raw, dict):
        return dict(raw)
    if isinstance(raw, str):
        try:
            val = json.loads(raw)
        except json.JSONDecodeError as e:
            raise QuaternaireError(f"paramètre '{champ}' : JSON invalide ({e})") from e
        if not isinstance(val, dict):
            raise QuaternaireError(f"paramètre '{champ}' : objet JSON attendu")
        return val
    raise QuaternaireError(f"paramètre '{champ}' : dict ou chaîne JSON attendu")


def liste_substances_cibles() -> Dict[str, Any]:
    """Retourne les 12 substances cibles DERU 2 (annexe I, partie B, tableau 3) avec source."""
    return {
        "nb_substances": len(SUBSTANCES_CIBLES),
        "categorie_1_nb": sum(1 for s in SUBSTANCES_CIBLES if s["categorie"] == 1),
        "categorie_2_nb": sum(1 for s in SUBSTANCES_CIBLES if s["categorie"] == 2),
        "rendement_min_moyen_pct": RENDEMENT_MIN_PCT,
        "substances": [
            {**s, "unite_mesure_usuelle": "µg/L",
             "source": SOURCE_DERU2 + " — annexe I, partie B, tableau 3"}
            for s in SUBSTANCES_CIBLES
        ],
        "sources": [SOURCE_DERU2],
    }


# ---------------------------------------------------------------------------
# 1) Rendement quaternaire (80 % moyen sur les 12 substances cibles)
# ---------------------------------------------------------------------------

def rendement_quaternaire(debit_m3_j: float = 0.0, concentrations: Any = "",
                          seuil_pct: float = RENDEMENT_MIN_PCT) -> Dict[str, Any]:
    """
    Rendement du traitement quaternaire selon la DERU 2 (annexe I, partie B,
    tableau 3 + méthodes partie C) : taux de réduction par substance et moyenne
    arithmétique sur les 12 substances cibles ; conformité si moyenne >= seuil
    (80 % réglementaire) ET les 12 substances sont renseignées.

    Paramètres
    ----------
    debit_m3_j : débit moyen journalier (m3/j) — optionnel ; si > 0, les taux
        sont calculés en charge (kg/j), conforme aux méthodes de l'annexe I
        partie C (à débit constant, identique au calcul en concentration).
    concentrations : dict JSON {substance: {"entree_ug_l": x, "sortie_ug_l": y}}
        (alias de noms acceptés, ex. "carbamazépine", "Diclofenac").
    seuil_pct : seuil de conformité (%, défaut 80 % réglementaire).

    Retourne un dict JSON-sérialisable (unités en clair, sources, warnings).
    """
    if seuil_pct <= 0 or seuil_pct > 100:
        raise QuaternaireError("seuil_pct dans ]0, 100] requis")
    if debit_m3_j < 0:
        raise QuaternaireError("debit_m3_j >= 0 requis")
    data = _parse_json_dict(concentrations, "concentrations")
    if not data:
        raise QuaternaireError("concentrations : au moins une substance requise")

    details: List[Dict[str, Any]] = []
    rendements: List[float] = []
    manquantes: List[str] = []
    warnings: List[str] = []

    vus = set()
    for nom, vals in data.items():
        sid = _substance_id(nom)
        if sid in vus:
            raise QuaternaireError(f"substance '{nom}' renseignée deux fois (alias de '{sid}')")
        vus.add(sid)
        if not isinstance(vals, dict) or "entree_ug_l" not in vals or "sortie_ug_l" not in vals:
            raise QuaternaireError(
                f"substance '{nom}' : objet {{\"entree_ug_l\": x, \"sortie_ug_l\": y}} attendu (µg/L)")
        c_in = float(vals["entree_ug_l"])
        c_out = float(vals["sortie_ug_l"])
        if c_in <= 0:
            raise QuaternaireError(f"substance '{nom}' : entree_ug_l > 0 requis (mesure amont)")
        if c_out < 0:
            raise QuaternaireError(f"substance '{nom}' : sortie_ug_l >= 0 requis")
        # taux en charge si débit fourni, sinon en concentration (ratio identique à débit constant)
        if debit_m3_j > 0:
            charge_in_kg_j = debit_m3_j * c_in / 1e6   # µg/L = mg/m3 = g/1000 m3 -> kg : /1e6
            charge_out_kg_j = debit_m3_j * c_out / 1e6
            r = (1.0 - charge_out_kg_j / charge_in_kg_j) * 100.0 if charge_in_kg_j > 0 else 0.0
        else:
            charge_in_kg_j = charge_out_kg_j = None
            r = (1.0 - c_out / c_in) * 100.0
        rendements.append(r)
        details.append({
            "id": sid,
            "nom": SUBSTANCES_PAR_ID[sid]["nom"],
            "categorie": SUBSTANCES_PAR_ID[sid]["categorie"],
            "cas": SUBSTANCES_PAR_ID[sid]["cas"],
            "entree_ug_l": c_in,
            "sortie_ug_l": c_out,
            "charge_entree_kg_j": round(charge_in_kg_j, 6) if charge_in_kg_j is not None else None,
            "charge_sortie_kg_j": round(charge_out_kg_j, 6) if charge_out_kg_j is not None else None,
            "rendement_pct": round(r, 3),
        })

    for s in SUBSTANCES_CIBLES:
        if s["id"] not in vus:
            manquantes.append(s["id"])
    if manquantes:
        warnings.append(
            f"{len(manquantes)} substance(s) cible(s) non renseignée(s) : "
            + ", ".join(manquantes)
            + " — la DERU 2 exige le suivi des 12 substances (annexe I, partie C)")

    moyenne = sum(rendements) / len(rendements)
    complet = not manquantes
    conforme = (moyenne >= seuil_pct) and complet
    if not complet:
        warnings.append(
            "moyenne calculée sur les seules substances mesurées ; conformité DERU 2 "
            "non atteignable tant que les 12 substances ne sont pas suivies")
    if moyenne < seuil_pct:
        warnings.append(
            f"moyenne {moyenne:.1f} % < seuil {seuil_pct:.1f} % : traitement quaternaire "
            "insuffisant (augmenter la dose O3 / CAP, ou vérifier le suivi analytique)")

    return {
        "modele": "rendement quaternaire DERU 2 (annexe I, partie B, tableau 3 + partie C)",
        "debit_m3_j": debit_m3_j,
        "calcul": "charge_kg_j" if debit_m3_j > 0 else "concentration_ug_l",
        "seuil_pct": seuil_pct,
        "nb_substances_mesurees": len(rendements),
        "nb_substances_cibles": len(SUBSTANCES_CIBLES),
        "rendement_moyen_pct": round(moyenne, 3),
        "rendement_min_pct": round(min(rendements), 3),
        "rendement_max_pct": round(max(rendements), 3),
        "substances_manquantes": manquantes,
        "complet_12_substances": complet,
        "conforme": conforme,
        "detail_par_substance": details,
        "unites": {"concentrations": "µg/L", "charges": "kg/j", "rendement": "%",
                   "debit": "m3/j", "seuil": "%"},
        "warnings": warnings,
        "sources": [SOURCE_DERU2,
                    "Annexe I, partie B, tableau 3 (12 substances, moyenne >= 80 %) et partie C (méthodes de suivi)"],
    }


# ---------------------------------------------------------------------------
# 2) Dimensionnement ozonation (quaternaire)
# ---------------------------------------------------------------------------

def ozonation_dim(debit_m3_j: float, dose_o3_g_m3: float = PROCEDE_DEFAUT["dose_o3_g_m3"],
                  conso_kwh_m3: float = PROCEDE_DEFAUT["conso_kwh_m3"],
                  temps_contact_min: float = PROCEDE_DEFAUT["temps_contact_min"],
                  prod_unitaire_kg_h: float = PROCEDE_DEFAUT["prod_unitaire_kg_h"],
                  capex_eur_m3_j: float = PROCEDE_DEFAUT["capex_eur_m3_j"],
                  opex_eur_m3: float = PROCEDE_DEFAUT["opex_eur_m3"]) -> Dict[str, Any]:
    """
    Pré-dimensionnement d'une ozonation quaternaire (niveau 3, non calé sur site) :
    production d'ozone, consommation électrique, volume du contacteur, nombre de
    générateurs (redondance N+1), CAPEX et OPEX indicatifs.

    - debit_m3_j : débit moyen à traiter (m3/j)
    - dose_o3_g_m3 : dose d'ozone (g O3/m3, plage usuelle 5-15)
    - conso_kwh_m3 : consommation électrique spécifique (kWh/m3 traité)
    - temps_contact_min : temps de contact dans le réacteur (min, 10-20)
    - prod_unitaire_kg_h : production d'un générateur (kg O3/h)
    - capex_eur_m3_j : CAPEX spécifique (EUR par (m3/j) de capacité)
    - opex_eur_m3 : OPEX spécifique (EUR/m3 traité, énergie + maintenance)
    """
    if debit_m3_j <= 0:
        raise QuaternaireError("debit_m3_j > 0 requis")
    if not 0 < dose_o3_g_m3 <= 30:
        raise QuaternaireError("dose_o3_g_m3 dans ]0, 30] g/m3 requis (plage usuelle 5-15)")
    if conso_kwh_m3 < 0:
        raise QuaternaireError("conso_kwh_m3 >= 0 requis")
    if not 1 <= temps_contact_min <= 60:
        raise QuaternaireError("temps_contact_min dans [1, 60] min requis (plage usuelle 10-20)")
    if prod_unitaire_kg_h <= 0:
        raise QuaternaireError("prod_unitaire_kg_h > 0 requis")
    if capex_eur_m3_j < 0 or opex_eur_m3 < 0:
        raise QuaternaireError("capex_eur_m3_j et opex_eur_m3 >= 0 requis")

    prod_o3_kg_j = dose_o3_g_m3 * debit_m3_j / 1000.0          # g/m3 * m3/j = g/j -> kg/j
    prod_o3_kg_h = prod_o3_kg_j / 24.0
    conso_kwh_j = conso_kwh_m3 * debit_m3_j
    puissance_kw = conso_kwh_j / 24.0
    kwh_kg_o3_implicite = (conso_kwh_m3 * 1000.0 / dose_o3_g_m3) if dose_o3_g_m3 > 0 else None
    volume_contacteur_m3 = debit_m3_j * temps_contact_min / 1440.0   # m3/j * min / (min/j)
    nb_gen = max(1, math.ceil(prod_o3_kg_h / prod_unitaire_kg_h)) + 1  # N+1
    capex_total_eur = capex_eur_m3_j * debit_m3_j
    opex_eur_j = opex_eur_m3 * debit_m3_j

    return {
        "modele": "ozonation quaternaire (pré-dimensionnement, dose fixe)",
        "debit_m3_j": debit_m3_j,
        "dose_o3_g_m3": dose_o3_g_m3,
        "production_o3_kg_j": round(prod_o3_kg_j, 3),
        "production_o3_kg_h": round(prod_o3_kg_h, 4),
        "conso_elec_kwh_j": round(conso_kwh_j, 2),
        "conso_elec_kwh_m3": conso_kwh_m3,
        "puissance_elec_kw": round(puissance_kw, 2),
        "kwh_par_kg_o3_implicite": round(kwh_kg_o3_implicite, 3) if kwh_kg_o3_implicite else None,
        "temps_contact_min": temps_contact_min,
        "volume_contacteur_m3": round(volume_contacteur_m3, 2),
        "nb_generateurs_o3_n_plus_1": nb_gen,
        "production_unitaire_kg_h": prod_unitaire_kg_h,
        "capex_total_eur": round(capex_total_eur, 0),
        "capex_eur_m3_j": capex_eur_m3_j,
        "opex_eur_j": round(opex_eur_j, 2),
        "opex_eur_m3": opex_eur_m3,
        "unites": {"debit": "m3/j", "dose_o3": "g/m3", "production_o3": "kg/j et kg/h",
                   "conso_elec": "kWh/j, kWh/m3, kW", "volume": "m3",
                   "capex": "EUR total et EUR/(m3/j)", "opex": "EUR/j et EUR/m3"},
        "warnings": [
            "Pré-dimensionnement indicatif (niveau 3, non calé sur site) : la dose O3 "
            "visant >= 80 % sur les 12 substances se cale par essais pilotes + suivi analytique.",
            "Prévoir la destruction de l'ozone résiduel dans les gaz de tête (off-gas) "
            "et le refroidissement des générateurs.",
        ],
        "sources": [SOURCE_PROCEDE, SOURCE_DERU2 + " — art. 8 et annexe I, partie B, tableau 3"],
    }


# ---------------------------------------------------------------------------
# 3) Charbon actif quaternaire (CAP en poudre ou filtres GAC) — complète eaux_gac
# ---------------------------------------------------------------------------

def cap_quaternaire(debit_m3_j: float, traitement: str = "pac",
                    dose_cap_mg_l: float = PROCEDE_DEFAUT["dose_cap_mg_l"],
                    prix_reactif_eur_kg: float = PROCEDE_DEFAUT["prix_reactif_eur_kg"],
                    c0: float = 0.4, ce: float = 0.05,
                    k: float = 5.0, n: float = 2.5,
                    ebct_min: float = PROCEDE_DEFAUT["ebct_min"],
                    hauteur_lit_m: float = PROCEDE_DEFAUT["hauteur_lit_m"],
                    surface_filtre_m2: float = PROCEDE_DEFAUT["surface_filtre_m2"],
                    cout_filtre_eur_m2: float = PROCEDE_DEFAUT["cout_filtre_eur_m2"],
                    duree_vie_j: float = PROCEDE_DEFAUT["duree_vie_j"]) -> Dict[str, Any]:
    """
    Pré-dimensionnement d'un quaternaire au charbon actif (niveau 3) :
    - traitement = "pac"  : charbon actif en poudre (dose mg/L injectée en amont,
      retenu par décantation/filtration) -> conso et coût.
    - traitement = "gac"  : filtres à charbon actif en grains — réutilise
      `eaux.gac_freundlich` (isotherme de Freundlich, SANS modifier eaux.py) pour
      la masse/volume de charbon, puis nombre de filtres, EBCT réel, CAPEX et
      coût de renouvellement.

    c0 / ce : concentrations amont / aval (µg/L cible agrégée, ex. somme des 12
    substances ou traceur) pour la branche GAC.
    """
    if debit_m3_j <= 0:
        raise QuaternaireError("debit_m3_j > 0 requis")
    tr = (traitement or "").strip().lower()
    if tr not in ("pac", "gac"):
        raise QuaternaireError("traitement : 'pac' (poudre) ou 'gac' (filtres à grains) requis")
    if prix_reactif_eur_kg <= 0:
        raise QuaternaireError("prix_reactif_eur_kg > 0 requis")
    if dose_cap_mg_l < 0:
        raise QuaternaireError("dose_cap_mg_l >= 0 requis (plage usuelle 10-30 mg/L)")
    if hauteur_lit_m <= 0 or surface_filtre_m2 <= 0 or cout_filtre_eur_m2 < 0:
        raise QuaternaireError("hauteur_lit_m, surface_filtre_m2 > 0 et cout_filtre_eur_m2 >= 0 requis")
    if duree_vie_j <= 0:
        raise QuaternaireError("duree_vie_j > 0 requis")

    base: Dict[str, Any] = {
        "modele": f"charbon actif quaternaire ({'CAP poudre' if tr == 'pac' else 'filtres GAC'})",
        "debit_m3_j": debit_m3_j,
        "traitement": tr,
        "prix_charbon_eur_kg": prix_reactif_eur_kg,
        "unites": {"debit": "m3/j", "dose_cap": "mg/L", "conso": "kg/j", "cout": "EUR/j, EUR/m3",
                   "volume_gac": "m3", "ebct": "min", "capex": "EUR"},
        "sources": [SOURCE_PROCEDE, SOURCE_DERU2,
                    "branche GAC : eaux.gac_freundlich (eaux.py, isotherme de Freundlich) — réutilisée sans modification"],
    }

    if tr == "pac":
        conso_cap_kg_j = dose_cap_mg_l * debit_m3_j / 1000.0   # mg/L = g/m3 ; g/j -> kg/j
        cout_eur_j = conso_cap_kg_j * prix_reactif_eur_kg
        base.update({
            "dose_cap_mg_l": dose_cap_mg_l,
            "conso_cap_kg_j": round(conso_cap_kg_j, 3),
            "cout_charbon_eur_j": round(cout_eur_j, 2),
            "cout_eur_m3": round(cout_eur_j / debit_m3_j, 4),
            "warnings": [
                "Pré-dimensionnement indicatif (niveau 3) : la dose CAP visant >= 80 % sur "
                "les 12 substances se cale par essais (jar-test CAP) + suivi analytique.",
                "Prévoir la filière de traitement des boues chargées en CAP ( déshydratation, "
                "voire régénération thermique si filières GAC voisines).",
            ],
        })
        return base

    # --- branche GAC : réutilise eaux_gac (gac_freundlich) sans modifier eaux.py ---
    if c0 <= 0 or not 0 <= ce < c0:
        raise QuaternaireError("branche GAC : 0 <= ce < c0 requis (µg/L)")
    if k <= 0 or n <= 0:
        raise QuaternaireError("branche GAC : k > 0 et n > 0 requis (isotherme de Freundlich)")
    gac = gac_freundlich(debit_m3_j, c0, ce, k=k, n=n, ebct_min=ebct_min)
    volume_m3 = gac["volume_lit_m3"]
    masse_kg = gac["masse_gac_kg"]
    surface_sol_m2 = volume_m3 / hauteur_lit_m
    nb_filtres = max(1, math.ceil(surface_sol_m2 / surface_filtre_m2))
    ebct_reel_min = volume_m3 / (debit_m3_j / 1440.0)   # m3 / (m3/min)
    conso_renouvellement_kg_j = masse_kg / duree_vie_j
    cout_renouvellement_eur_j = conso_renouvellement_kg_j * prix_reactif_eur_kg
    capex_filtres_eur = nb_filtres * surface_filtre_m2 * cout_filtre_eur_m2
    base.update({
        "c0_ug_l": c0, "ce_ug_l": ce, "k": k, "n": n,
        "qe_g_kg": gac["qe_g_kg"],
        "masse_gac_kg": masse_kg,
        "volume_lit_m3": volume_m3,
        "hauteur_lit_m": hauteur_lit_m,
        "surface_sol_m2": round(surface_sol_m2, 3),
        "surface_filtre_m2": surface_filtre_m2,
        "nb_filtres": nb_filtres,
        "ebct_min_consigne": ebct_min,
        "ebct_reel_min": round(ebct_reel_min, 2),
        "duree_vie_j": duree_vie_j,
        "conso_renouvellement_kg_j": round(conso_renouvellement_kg_j, 3),
        "cout_renouvellement_eur_j": round(cout_renouvellement_eur_j, 2),
        "cout_eur_m3": round(cout_renouvellement_eur_j / debit_m3_j, 4),
        "capex_filtres_eur": round(capex_filtres_eur, 0),
        "cout_filtre_eur_m2": cout_filtre_eur_m2,
        "warnings": [
            "Pré-dimensionnement indicatif (niveau 3, non calé sur site) : isotherme de "
            "Freundlich + durée de vie à caler par essais pilotes et suivi des 12 substances.",
            f"EBCT réel calculé {ebct_reel_min:.1f} min (consigne {ebct_min} min) : ajuster "
            "le volume de lit si l'EBCT réel s'écarte trop de la consigne.",
        ],
    })
    return base


# ---------------------------------------------------------------------------
# 4) Échéancier DERU 2 (article 8) pour une STEP / agglomération donnée
# ---------------------------------------------------------------------------

def deru2_echeancier(debit_m3_j: float = 0.0, dco_entree_mg_l: float = 0.0,
                     cas_usage: str = "standard", quantites: Any = "") -> Dict[str, Any]:
    """
    Échéancier réglementaire DERU 2 (directive (UE) 2024/3019, article 8) pour
    une station / agglomération, à la date du jour.

    - charge EH : fournie explicitement via `quantites` (JSON {"charge_eh": N}),
      sinon calculée depuis debit_m3_j x dco_entree_mg_l / 135 g DCO/j/EH.
    - debit_m3_j : débit moyen journalier (m3/j) ; dco_entree_mg_l : DCO brute
      en entrée (mg/L = g/m3).
    - cas_usage : "standard" (rejet en milieu récepteur hors liste §2),
      "zone_risque" (rejet dans une zone de la liste art. 8 §2), "reut"
      (réutilisation des eaux traitées — art. 8 §8).

    Retourne : concerné ou non, base juridique, paliers applicables, prochaine
    échéance à la date du jour, et les échéances transverses (liste §2 au
    31/12/2030, transposition 31/07/2027, rendement 80 % / 12 substances).
    """
    cas = (cas_usage or "standard").strip().lower()
    if cas not in ("standard", "zone_risque", "reut"):
        raise QuaternaireError("cas_usage : 'standard', 'zone_risque' ou 'reut' requis")
    if debit_m3_j < 0 or dco_entree_mg_l < 0:
        raise QuaternaireError("debit_m3_j et dco_entree_mg_l >= 0 requis")

    charge_eh: Optional[float] = None
    if quantites not in ("", None):
        q = _parse_json_dict(quantites, "quantites")
        if "charge_eh" in q:
            charge_eh = float(q["charge_eh"])
    if charge_eh is None:
        if debit_m3_j <= 0 or dco_entree_mg_l <= 0:
            raise QuaternaireError(
                "fournir soit quantites={\"charge_eh\": N}, soit debit_m3_j > 0 ET dco_entree_mg_l > 0")
        charge_eh = debit_m3_j * dco_entree_mg_l / CHARGE_EH_G_DCO_J   # g/j / (g/j/EH) = EH
    if charge_eh <= 0:
        raise QuaternaireError("charge_eh > 0 requis")

    aujourdhui = datetime.now(timezone.utc).date().isoformat()
    warnings: List[str] = []
    obligations: List[Dict[str, Any]] = []
    concerne = False
    base_juridique = ""

    if charge_eh >= SEUIL_EH_ART8_S1:
        concerne = True
        base_juridique = "article 8 §1 — STEP >= 150 000 EH (quaternaire obligatoire)"
        paliers = ECHEANCIER_ART8_S1
    elif charge_eh >= SEUIL_EH_ART8_S4 and cas == "zone_risque":
        concerne = True
        base_juridique = ("article 8 §4 — agglomération >= 10 000 EH rejetant dans une zone "
                          "de la liste établie au 31/12/2030 (art. 8 §2)")
        paliers = ECHEANCIER_ART8_S4
    elif charge_eh >= SEUIL_EH_ART8_S4:
        concerne = False
        base_juridique = ("hors art. 8 §4 tant que la STEP ne rejette pas dans une zone de la "
                          "liste §2 — mais la liste est révisée en 2033 puis tous les 6 ans ; "
                          "toute inclusion vaut conformité dans les 7 ans (art. 8 §5)")
        paliers = []
        warnings.append(
            "agglomération >= 10 000 EH hors zone listée à ce jour : surveiller la révision "
            "de la liste (2033, puis tous les 6 ans) et l'arrêté national de liste des zones")
    else:
        concerne = False
        base_juridique = "< 10 000 EH : hors champ du quaternaire obligatoire (art. 8)"
        paliers = []

    if cas == "reut":
        obligations.append({
            "base": "article 8 §8 — réutilisation (REUT) : traitement quaternaire requis "
                    "lorsque l'évaluation des risques (règlement (UE) 2020/741) l'exige",
            "echeance": "dès la mise en service de la filière de réutilisation",
        })
        if not concerne:
            concerne = True
            base_juridique += " + art. 8 §8 (REUT)"

    prochaine = None
    for p in paliers:
        if p["date"] > aujourdhui:
            prochaine = {"date": p["date"], "pct": p["pct"], "texte": p["texte"]}
            break
    if paliers and prochaine is None:
        warnings.append("toutes les échéances de l'article 8 pour ce profil sont dépassées à la date du jour")

    return {
        "modele": "échéancier DERU 2 (directive (UE) 2024/3019, article 8)",
        "aujourdhui": aujourdhui,
        "charge_eh": round(charge_eh, 1),
        "charge_eh_depuis": ("quantites.charge_eh" if quantites not in ("", None) and "charge_eh" in _parse_json_dict(quantites, "quantites")
                             else f"debit_m3_j x dco_entree_mg_l / {CHARGE_EH_G_DCO_J:g} g DCO/j/EH"),
        "debit_m3_j": debit_m3_j,
        "dco_entree_mg_l": dco_entree_mg_l,
        "cas_usage": cas,
        "concerne_quaternaire": concerne,
        "base_juridique": base_juridique,
        "paliers": paliers,
        "prochaine_echeance": prochaine,
        "obligations_complementaires": obligations,
        "echeances_transverses": [
            {"date": "2025-01-01", "fait": "entrée en vigueur de la directive (UE) 2024/3019"},
            {"date": "2027-07-31", "fait": "transposition en droit national au plus tard"},
            {"date": "2030-12-31", "fait": "liste nationale des zones à risque micropolluants (art. 8 §2), "
                                         "révisée en 2033 puis tous les 6 ans"},
            {"fait": "rendement moyen >= 80 % sur les 12 substances de l'annexe I, partie B, tableau 3 "
                     "(méthodes de suivi : annexe I, partie C)"},
        ],
        "unites": {"charge": "EH (habitants équivalents)", "debit": "m3/j", "dco": "mg/L"},
        "warnings": warnings + [
            "Échéancier indicatif (niveau 3) : le droit national de transposition (décrets/arrêtés "
            "français en cours d'élaboration) peut préciser les modalités (liste des zones, "
            "pourcentages arrondis, EPR).",
        ],
        "sources": [SOURCE_DERU2 + " — article 8 (quaternaire) et annexe I (tableau 3, partie C)"],
    }


__all__ = [
    "QuaternaireError",
    "SUBSTANCES_CIBLES", "SUBSTANCES_PAR_ID", "RENDEMENT_MIN_PCT",
    "SEUIL_EH_ART8_S1", "SEUIL_EH_ART8_S4", "ECHEANCIER_ART8_S1", "ECHEANCIER_ART8_S4",
    "CHARGE_EH_G_DCO_J", "PROCEDE_DEFAUT", "SOURCE_DERU2", "SOURCE_PROCEDE",
    "liste_substances_cibles", "rendement_quaternaire", "ozonation_dim",
    "cap_quaternaire", "deru2_echeancier",
]
