"""Autosurveillance réglementaire STEP & télédéclaration SANDRE/DERU (chantier C27, lot 9x).

Calculs 100 % déterministes, stdlib uniquement, 100 % local. Niveaux de confiance 1-2
(voir hermes_local.core.fiche.NIVEAUX_CONFIANCE) :

- 1 : bilans de conservation exacts (bilan 24 h pondéré au débit, flux RSDE,
  conformité vs limites) ;
- 2 : tableaux réglementaires embarqués indicatifs (fréquences d'autosurveillance,
  seuils RSDE, échéances DERU 2) et assemblage déclaratif du rapport annuel.

Réutilise les briques amont existantes (import, jamais de modification) :
- ``eaux_ingestion`` (skill ``eaux_ingerer_labo``) : parsing des exports labo CSV/TSV
  Sandre, détection des valeurs censurées « < LQ », codes remarque Sandre ;
- ``eaux_metier.conformite_rejet`` (skill ``eaux_conforme``) : évaluation réglementaire
  concentrations vs limites + rendements + flux.

Tables embarquées (sourcées, indicatives) :
- arrêté du 21 juillet 2015 modifié (JORFTEXT000031052756), chapitre III + annexe II :
  bilan 24 h, classes de capacité et fréquences minimales d'autosurveillance ;
- arrêté du 31 janvier 2008 révisé (GEREP/RSDE) + note technique du 12 août 2016 :
  substances dangereuses recherchées dans les rejets de STEU >= 10 000 EH ;
- directive (UE) 2024/3019 (DERU 2, JOUE L 2024/3019 du 12/12/2024) : annexe I
  (concentrations/rendements), art. 8 (traitement quaternaire, 12 substances indicatrices,
  rendement >= 80 %), art. 11 (neutralité énergétique d'ici le 31/12/2045).

> ⚠️ Les seuils et fréquences embarqués sont indicatifs : l'**arrêté préfectoral du site**
> et le référentiel Sandre (www.sandre.eaufrance.fr) prévalent. Les résultats produits
> sont des fiches traçables, pas des validations réglementaires.

Compatibilité : Python 3.12+
"""

import csv
import io
import json
import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple

from hermes_local.espaces.eaux_ingestion import (
    _detecter_delimiteur,
    _lire_texte,
    _norm_float,
    _norm_point,
    _RE_CENSURE,
    parser_export_labo,
)
from hermes_local.espaces.eaux_metier import conformite_rejet


class ReglementaireError(Exception):
    """Erreur du module réglementaire (entrées invalides, fichier illisible)."""


# ---------------------------------------------------------------------------
# Constantes & tables embarquées (sourcées, indicatives)
# ---------------------------------------------------------------------------

#: 1 EH = 60 g de DBO5/j (définition usuelle, directive 91/271/CEE)
G_DBO5_PAR_EH_J = 60.0

SOURCES = {
    "arrete_2015": ("Arrêté du 21 juillet 2015 modifié relatif aux systèmes d'assainissement "
                    "collectif (JORFTEXT000031052756), chapitre III + annexe II — portail "
                    "assainissement.developpement-durable.gouv.fr"),
    "arrete_rsde": ("Arrêté du 31 janvier 2008 révisé (GEREP/RSDE), annexe 2 + note technique "
                    "du 12 août 2016 relative à la RSDE dans les rejets de STEU (circulaire "
                    "DEVL1610348C) — seuils indicatifs, référentiel Sandre : www.sandre.eaufrance.fr"),
    "deru2": ("Directive (UE) 2024/3019 du 27/11/2024 (DERU 2, JOUE L 2024/3019 du 12/12/2024) "
              "reprenant la directive 91/271/CEE : annexe I (tableaux 1-3), art. 8 quaternaire, "
              "art. 11 neutralité énergétique — eur-lex.europa.eu/eli/dir/2024/3019"),
}

#: Classes de capacité d'une STEP selon la charge brute de pollution organique (arrêté
#: 21/07/2015 modifié, annexe II). Fréquences indicatives (commentaire technique du
#: portail assainissement) — l'arrêté préfectoral du site prévaut.
CLASSES_CAPACITE: List[Dict[str, Any]] = [
    {"classe": "C1", "charge_min_kg_j": 0.0, "charge_max_kg_j": 12.0, "eh_max": 200,
     "type_prelevement": "mesure_ponctuelle", "debit_continu": False,
     "freq": {"dco": 1, "dbo5": 1, "mes": 1, "ntk": 1, "ptot": 1}},
    {"classe": "C2", "charge_min_kg_j": 12.0, "charge_max_kg_j": 120.0, "eh_max": 2000,
     "type_prelevement": "mesure_ponctuelle", "debit_continu": True,
     "freq": {"dco": 1, "dbo5": 1, "mes": 1, "ntk": 1, "ptot": 1}},
    {"classe": "C3", "charge_min_kg_j": 120.0, "charge_max_kg_j": 600.0, "eh_max": 10000,
     "type_prelevement": "mesure_ponctuelle", "debit_continu": True,
     "freq": {"dco": 2, "dbo5": 2, "mes": 2, "ntk": 1, "ptot": 1}},
    {"classe": "C4", "charge_min_kg_j": 600.0, "charge_max_kg_j": 6000.0, "eh_max": 100000,
     "type_prelevement": "bilan_24h", "debit_continu": True,
     "freq": {"dco": 12, "dbo5": 12, "mes": 12, "ntk": 4, "ptot": 4},
     "rsde": "campagne_initiale"},
    {"classe": "C5", "charge_min_kg_j": 6000.0, "charge_max_kg_j": None, "eh_max": None,
     "type_prelevement": "bilan_24h", "debit_continu": True,
     "freq": {"dco": 24, "dbo5": 24, "mes": 24, "ntk": 12, "ptot": 12},
     "rsde": "campagne_initiale"},
]

#: Paramètres suivis en autosurveillance réglementaire (point amont / rejet)
PARAMETRES_AUTOSURVEILLANCE = ("dco", "dbo5", "mes", "ntk", "ptot")

#: RSDE — subset indicatif de substances dangereuses (arrêté 31/01/2008 révisé, annexe 2 ;
#: note technique du 12/08/2016). Codes Sandre indicatifs — vérifier dans le référentiel Sandre.
#: seuil_declaration_kg_an : seuil GEREP de déclaration dans l'eau (kg/an) ;
#: nqe_cma_ug_l : norme de qualité environnementale en concentration maximale admissible.
SUBSTANCES_RSDE: Dict[str, Dict[str, Any]] = {
    "1369": {"nom": "Arsenic (As)", "famille": "metaux", "seuil_declaration_kg_an": 10.0, "nqe_cma_ug_l": 4.2},
    "1388": {"nom": "Cadmium (Cd)", "famille": "metaux", "seuil_declaration_kg_an": 5.0, "nqe_cma_ug_l": 1.5},
    "1389": {"nom": "Chrome (Cr)", "famille": "metaux", "seuil_declaration_kg_an": 50.0, "nqe_cma_ug_l": None},
    "1392": {"nom": "Cuivre (Cu)", "famille": "metaux", "seuil_declaration_kg_an": 50.0, "nqe_cma_ug_l": None},
    "1383": {"nom": "Zinc (Zn)", "famille": "metaux", "seuil_declaration_kg_an": 100.0, "nqe_cma_ug_l": None},
    "1387": {"nom": "Mercure (Hg)", "famille": "metaux", "seuil_declaration_kg_an": 1.0, "nqe_cma_ug_l": 0.07},
    "1386": {"nom": "Nickel (Ni)", "famille": "metaux", "seuil_declaration_kg_an": 20.0, "nqe_cma_ug_l": 4.0},
    "1382": {"nom": "Plomb (Pb)", "famille": "metaux", "seuil_declaration_kg_an": 20.0, "nqe_cma_ug_l": 14.0},
    "1107": {"nom": "Atrazine", "famille": "pesticide", "seuil_declaration_kg_an": 1.0, "nqe_cma_ug_l": 2.0},
    "1263": {"nom": "Simazine", "famille": "pesticide", "seuil_declaration_kg_an": 1.0, "nqe_cma_ug_l": 4.0},
    "1490": {"nom": "Diuron", "famille": "pesticide", "seuil_declaration_kg_an": 1.0, "nqe_cma_ug_l": 1.8},
    "1662": {"nom": "Isoproturon", "famille": "pesticide", "seuil_declaration_kg_an": 1.0, "nqe_cma_ug_l": 1.0},
    "1506": {"nom": "Glyphosate", "famille": "pesticide", "seuil_declaration_kg_an": 5.0, "nqe_cma_ug_l": None},
    "1191": {"nom": "Fluoranthène", "famille": "HAP", "seuil_declaration_kg_an": 5.0, "nqe_cma_ug_l": 0.12},
    "1241": {"nom": "PCB (somme des 7 indicateurs)", "famille": "PCB", "seuil_declaration_kg_an": 1.0, "nqe_cma_ug_l": None},
    "6598": {"nom": "Nonylphénols", "famille": "alkylphénols", "seuil_declaration_kg_an": 10.0, "nqe_cma_ug_l": 2.0},
    "1461": {"nom": "DEHP (phtalate)", "famille": "phtalates", "seuil_declaration_kg_an": 10.0, "nqe_cma_ug_l": 1.3},
}

#: Directive (UE) 2024/3019, annexe I tableau 1 (traitement secondaire, repris de 91/271) :
#: conforme si concentration <= limite OU rendement >= minimum.
LIMITES_DERU_ANNEXE_I: Dict[str, Dict[str, float]] = {
    "dco": {"concentration_mg_l": 125.0, "rendement_min_pct": 70.0},
    "dbo5": {"concentration_mg_l": 25.0, "rendement_min_pct": 70.0},   # 70-90 % selon taille
    "mes": {"concentration_mg_l": 35.0, "rendement_min_pct": 90.0,       # >= 10 000 EH
            "concentration_mg_l_petite": 60.0, "rendement_min_pct_petite": 70.0},  # < 10 000 EH
}

#: Nutriments en zone sensible à l'eutrophisation (annexe I tableau 2, indicatif)
LIMITES_NUTRIENTS_ZONE_SENSIBLE: Dict[str, Dict[str, float]] = {
    "ntot": {"concentration_mg_l": 15.0, "concentration_mg_l_gde": 10.0, "eh_seuil_gde": 100000, "rendement_min_pct": 70.0},
    "ptot": {"concentration_mg_l": 2.0, "concentration_mg_l_gde": 1.0, "eh_seuil_gde": 100000, "rendement_min_pct": 80.0},
}

#: DERU 2 (directive (UE) 2024/3019) — 12 substances indicatrices du quaternaire
#: (annexe I, partie B, tableau 3) : rendement moyen >= 80 % calculé sur au moins
#: 6 substances réparties dans les 2 catégories.
SUBSTANCES_QUATERNAIRE_DERU2: List[Dict[str, Any]] = [
    {"nom": "amisulpride", "categorie": 1}, {"nom": "carbamazépine", "categorie": 1},
    {"nom": "citalopram", "categorie": 1}, {"nom": "clarithromycine", "categorie": 1},
    {"nom": "diclofénac", "categorie": 1}, {"nom": "hydrochlorothiazide", "categorie": 1},
    {"nom": "métoprolol", "categorie": 1}, {"nom": "venlafaxine", "categorie": 1},
    {"nom": "benzotriazole", "categorie": 2}, {"nom": "candésartan", "categorie": 2},
    {"nom": "irbésartan", "categorie": 2}, {"nom": "4-/5-méthyl-benzotriazole (mélange)", "categorie": 2},
]

DERU2_OBLIGATIONS: Dict[str, Any] = {
    "quaternaire": {
        "seuil_eh": 150000,
        "echeances_pct_stations": {"2033-12-31": 20, "2036-12-31": 50, "2039-12-31": 80, "2045-12-31": 100},
        "extension_10000_eh": {"condition": "zones sensibles (liste art. 8 §4) ou réutilisation", "echeance": "2045-12-31"},
        "rendement_min_pct": 80.0, "nb_min_substances": 6,
    },
    "neutralite_energetique": {"seuil_eh": 10000, "echeance": "2045-12-31", "objectif_pct": 100.0,
                               "base": "audit énergétique (art. 11 §1)"},
    "transposition": "31 juillet 2027",
}

#: Paramètres macros reconnus en bilan 24 h (code Sandre -> nom interne)
_PARAM_MACRO = {
    "1314": "dco", "1313": "dbo5", "1305": "mes",
    "1551": "ntk", "1319": "ntk", "1350": "ptot",
    "1335": "n_nh4", "1340": "no3", "1339": "no2", "1433": "po4",
    "1552": "debit", "1420": "debit",  # m3/h
}

_UNITES_VERS_MG_L = {"mg/l": 1.0, "g/m3": 1.0, "mg": 1.0, "g/m³": 1.0}
_UNITES_VERS_UG_L = {"µg/l": 1.0, "ug/l": 1.0, "µg": 1.0, "mg/l": 1000.0, "g/m3": 1000.0, "g/m³": 1000.0}


# ---------------------------------------------------------------------------
# Utilitaires internes
# ---------------------------------------------------------------------------

def _vers_json(valeurs: Any, what: str) -> Any:
    """Accepte une chaîne JSON ou un objet déjà parsé ; lève ReglementaireError sinon."""
    if valeurs is None or valeurs == "":
        raise ReglementaireError(f"paramètre '{what}' requis (JSON)")
    if isinstance(valeurs, str):
        try:
            return json.loads(valeurs)
        except json.JSONDecodeError as e:
            raise ReglementaireError(f"'{what}' n'est pas un JSON valide : {e}") from e
    return valeurs


def _vers_float(x: Any, what: str, positif: bool = False) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError) as e:
        raise ReglementaireError(f"'{what}' doit être un nombre (reçu : {x!r})") from e
    if positif and v <= 0:
        raise ReglementaireError(f"'{what}' doit être > 0 (reçu : {v})")
    return v


def _classe_capacite(charge_dbo5_kg_j: float) -> Dict[str, Any]:
    for c in CLASSES_CAPACITE:
        if charge_dbo5_kg_j < (c["charge_max_kg_j"] if c["charge_max_kg_j"] is not None else float("inf")):
            return c
    return CLASSES_CAPACITE[-1]


def _eh_estimee(charge_dbo5_kg_j: float) -> float:
    """Capacité estimée en EH (1 EH = 60 g DBO5/j)."""
    return round(charge_dbo5_kg_j * 1000.0 / G_DBO5_PAR_EH_J, 1)


def _dates_suggerees(annee: int, nb: int) -> List[str]:
    """Répartit `nb` prélèvements sur l'année (jour 15 du mois réparti), déterministe."""
    if nb <= 0:
        return []
    return [f"{annee}-{(i * 12 // nb) + 1:02d}-15" for i in range(nb)]


def _unite_vers_mg_l(unite: str) -> Optional[float]:
    return _UNITES_VERS_MG_L.get((unite or "").strip().lower())


def _unite_vers_ug_l(unite: str) -> Optional[float]:
    return _UNITES_VERS_UG_L.get((unite or "").strip().lower())


def parser_mesures_csv(chemin: str) -> List[Dict[str, Any]]:
    """Parse un export CSV/TSV de mesures (télémesures horaires ou labo Sandre, format long).

    Colonnes tolérantes : date, heure, point de prelevement, code parametre / code sandre,
    resultat, unite, code remarque. Retourne des lignes normalisées :
    ``{date, heure, point_mesure, code_sandre, param, valeur, unite, censored, lq}``.
    - macro-polluants (codes 1314, 1313, 1305, 1551, 1350, ...) normalisés en mg/L,
      débit (1552/1420) en m3/h ;
    - substances RSDE (codes de SUBSTANCES_RSDE) normalisées en µg/L, param ``rsde_<code>`` ;
    - valeurs censurées « < LQ » (préfixe cellule ou code remarque Sandre 10).
    """
    if not chemin:
        raise ReglementaireError("chemin_fichier requis")
    try:
        texte = _lire_texte(chemin)
    except OSError as e:
        raise ReglementaireError(f"fichier illisible : {chemin} ({e})") from e
    lignes = [l for l in texte.splitlines() if l.strip()]
    if not lignes:
        raise ReglementaireError("fichier vide")
    delim = _detecter_delimiteur(lignes[0])
    reader = csv.DictReader(io.StringIO(texte), delimiter=delim)
    if reader.fieldnames is None:
        raise ReglementaireError("pas d'en-tête CSV détecté")
    champs = {unicodedata.normalize("NFKD", f).encode("ascii", "ignore").decode().lower().strip(): f
              for f in reader.fieldnames}

    def col(*noms: str) -> Optional[str]:
        for n in noms:
            if n in champs:
                return champs[n]
        return None

    c_date = col("date", "date prelevement", "date de prelevement")
    c_heure = col("heure", "heure de prelevement")
    c_point = col("point de prelevement", "point", "lieu")
    c_code = col("code parametre", "code sandre", "codeparametre", "code")
    c_res = col("resultat", "valeur", "resultat brut")
    c_unite = col("unite", "unit")
    c_rem = col("code remarque", "coderemarque", "remarque")
    if not c_code or not c_res:
        raise ReglementaireError(f"colonnes code/résultat introuvables dans {reader.fieldnames}")

    out: List[Dict[str, Any]] = []
    for row in reader:
        code = (row.get(c_code) or "").strip()
        brut = (row.get(c_res) or "").strip()
        if not code or not brut:
            continue
        unite = (row.get(c_unite) or "").strip()
        censored, lq, valeur = False, None, None
        m = _RE_CENSURE.match(brut)
        if m:
            censored = True
            lq = _norm_float(m.group(1))
            valeur = lq
        else:
            valeur = _norm_float(brut)
            if (row.get(c_rem) or "").strip() == "10" and valeur is not None:
                censored = True
                lq = valeur
        if valeur is None:
            continue
        heure = None
        if c_heure:
            hm = re.match(r"^\s*(\d{1,2})", row.get(c_heure) or "")
            if hm:
                heure = int(hm.group(1))
        if code in _PARAM_MACRO:
            param = _PARAM_MACRO[code]
            f = _unite_vers_mg_l(unite)
            if f is None:
                f_ug = _unite_vers_ug_l(unite)
                f = (f_ug / 1000.0) if f_ug is not None else 1.0  # µg/L -> mg/L
            if param == "debit" and unite.strip().lower() in ("m3/j", "m3/jour"):
                f = 1.0 / 24.0  # m3/j -> m3/h
            out.append({"date": (row.get(c_date) or "").strip() if c_date else "",
                        "heure": heure,
                        "point_mesure": _norm_point(row.get(c_point) or "") if c_point else "rejet",
                        "code_sandre": code, "param": param,
                        "valeur": valeur * f, "unite": "mg/L" if param != "debit" else "m3/h",
                        "censored": censored, "lq": (lq * f) if lq is not None else None})
        elif code in SUBSTANCES_RSDE:
            f = _unite_vers_ug_l(unite)
            if f is None:
                f = 1.0
            out.append({"date": (row.get(c_date) or "").strip() if c_date else "",
                        "heure": heure,
                        "point_mesure": _norm_point(row.get(c_point) or "") if c_point else "rejet",
                        "code_sandre": code, "param": f"rsde_{code}",
                        "valeur": valeur * f, "unite": "µg/L",
                        "censored": censored, "lq": (lq * f) if lq is not None else None})
    if not out:
        raise ReglementaireError("aucun paramètre reconnu dans le fichier")
    return out


def _mesures_horaires_depuis_csv(chemin: str) -> Tuple[str, List[Dict[str, Any]]]:
    """Depuis un CSV, construit la liste des mesures horaires (format large) pour bilan_24h.

    Retourne (date, mesures) avec mesures = [{heure, debit_m3_h, dco_mg_l, ...}].
    Si le fichier n'a pas de colonne heure : export labo Sandre (une valeur par paramètre
    et par point) -> délègue à parser_export_labo (brique eaux_ingerer_labo) et retourne
    une mesure ponctuelle (heure None).
    """
    lignes = parser_mesures_csv(chemin)
    if all(l["heure"] is not None for l in lignes):
        dates = {l["date"] for l in lignes}
        if len(dates) > 1:
            raise ReglementaireError("le CSV horaire contient plusieurs dates : une seule journée par bilan 24 h")
        par_heure: Dict[int, Dict[str, Any]] = {}
        for l in lignes:
            h = l["heure"]
            m = par_heure.setdefault(h, {"heure": h})
            if l["param"] == "debit":
                m["debit_m3_h"] = l["valeur"]
            else:
                m[f"{l['param']}_mg_l"] = (l["lq"] / 2.0) if (l["censored"] and l["lq"]) else l["valeur"]
                if l["censored"]:
                    m.setdefault("_censures", []).append(f"{l['param']}<{l['lq']}")
        return (lignes[0]["date"] or ""), [par_heure[h] for h in sorted(par_heure)]
    # pas d'heure : export labo Sandre classique -> réutilise le parser d'eaux_ingerer_labo
    labo = parser_export_labo(chemin)
    mesure: Dict[str, Any] = {"heure": None}
    for l in labo:
        if l["param"] == "debit_m3_j":
            mesure["debit_m3_h"] = l["valeur"] / 24.0
        else:
            mesure[l["param"]] = (l["lq"] / 2.0) if (l["censored"] and l["lq"]) else l["valeur"]
    return (labo[0]["date"] if labo else ""), [mesure]


# ---------------------------------------------------------------------------
# Skill 1 : bilan 24 h (arrêté 21/07/2015 modifié)
# ---------------------------------------------------------------------------

def bilan_24h(valeurs: Any = "", chemin_fichier: str = "", debut: str = "",
             id_site: str = "", point_mesure: str = "rejet",
             limite_dco_mg_l: float = 0.0, limite_dbo5_mg_l: float = 0.0,
             limite_mes_mg_l: float = 0.0,
             dco_in_mg_l: float = 0.0, dbo5_in_mg_l: float = 0.0, mes_in_mg_l: float = 0.0,
             rendement_min_pct: float = 0.0) -> Dict[str, Any]:
    """Bilan 24 h d'une STEP à partir de mesures horaires + débits (niveau 1).

    Arrêté du 21/07/2015 modifié (art. 19/20, annexe II) : le bilan 24 h est un
    prélèvement asservi au débit sur 24 h ; en l'absence de prélèvement asservi,
    il est calculé ici à partir des télémesures horaires (volume = somme des débits
    horaires, concentration moyenne pondérée par le débit, flux = volume x concentration).

    Entrées :
    - ``valeurs`` : JSON liste de mesures horaires ``[{"heure": 0, "debit_m3_h": 80.0,
      "dco_mg_l": 35.0, ...}, ...]`` (clés polluants : ``dco_mg_l``, ``dbo5_mg_l``,
      ``mes_mg_l``, ``ntk_mg_l``, ``ptot_mg_l``, ``n_nh4_mg_l``, ``no3_mg_l``...) ;
    - ou ``chemin_fichier`` : CSV horaire (colonnes date, heure, code parametre Sandre,
      resultat, unite) ou export labo Sandre (délégué à ``eaux_ingerer_labo``) ;
    - ``limite_*_mg_l`` : limites de rejet applicables (arrêté préfectoral du site) ;
    - ``*_in_mg_l`` + ``rendement_min_pct`` : entrée STEP pour les rendements
      (évaluation déléguée au skill ``eaux_conforme``).

    Valeurs censurées « < LQ » : convention LQ/2 (comme ``eaux_coherence_analyse``).
    """
    warnings: List[str] = []
    mesures: List[Dict[str, Any]] = []
    date_jour = debut or ""
    if valeurs:
        data = _vers_json(valeurs, "valeurs")
        if not isinstance(data, list) or not data:
            raise ReglementaireError("'valeurs' doit être une liste JSON non vide de mesures horaires")
        for m in data:
            if not isinstance(m, dict) or "heure" not in m:
                raise ReglementaireError("chaque mesure doit être un objet avec au moins 'heure'")
            mesures.append(m)
        date_jour = date_jour or str(mesures[0].get("date", "")) or ""
    elif chemin_fichier:
        date_jour, mesures = _mesures_horaires_depuis_csv(chemin_fichier)
        date_jour = date_jour or debut
    else:
        raise ReglementaireError("fournir 'valeurs' (JSON) ou 'chemin_fichier' (CSV)")

    heures = sorted({int(m["heure"]) for m in mesures if m.get("heure") is not None})
    n_present = len(heures) if heures else len(mesures)
    heures_manquantes = [h for h in range(24) if h not in heures] if heures else []
    if heures and heures_manquantes:
        warnings.append(f"bilan incomplet : {len(heures_manquantes)} heure(s) manquante(s) "
                        f"{heures_manquantes} — volume extrapolé (x24/{n_present})")

    # volume journalier (m3) et débit moyen
    q_h = [float(m.get("debit_m3_h", 0.0) or 0.0) for m in mesures]
    volume_m3 = sum(q_h)
    if not heures:
        # mesure ponctuelle (export labo) : volume journalier estimé = débit (m3/h) x 24 h
        volume_m3 = volume_m3 * 24.0
        warnings.append("mesure ponctuelle (pas de télémesures horaires) : volume estimé = débit x 24 h")
    elif heures_manquantes:
        volume_m3 = volume_m3 * 24.0 / n_present
    debit_moyen_m3_j = round(volume_m3, 3)
    debit_moyen_m3_h = round(debit_moyen_m3_j / 24.0, 4)

    # polluants présents (clés *_mg_l autres que debit)
    params = sorted({k for m in mesures for k in m
                     if k.endswith("_mg_l") and k != "debit_m3_h"})
    polluants: Dict[str, Any] = {}
    for p in params:
        vals = [(float(m.get("debit_m3_h", 0.0) or 0.0), float(m[p]))
                for m in mesures if m.get(p) is not None]
        if not vals:
            continue
        nom = p.removesuffix("_mg_l")
        somme_q = sum(q for q, _ in vals)
        if somme_q > 0:
            c_moy = sum(q * c for q, c in vals) / somme_q
            methode = "pondérée au débit"
        else:
            c_moy = sum(c for _, c in vals) / len(vals)
            methode = "arithmétique (pas de débit)"
        flux_kg_j = volume_m3 * c_moy / 1000.0
        polluants[nom] = {"concentration_moyenne_mg_l": round(c_moy, 3),
                          "flux_kg_j": round(flux_kg_j, 4),
                          "n_mesures": len(vals), "moyennage": methode}

    # conformité vs limites (si fournies) + rendements (délégué à eaux_conforme)
    conformite: Optional[Dict[str, Any]] = None
    limites = {"dco": limite_dco_mg_l, "dbo5": limite_dbo5_mg_l, "mes": limite_mes_mg_l}
    if any(_vers_float(v, "limite") > 0 for v in limites.values()):
        if debit_moyen_m3_j <= 0:
            raise ReglementaireError("débit moyen nul : fournir debit_m3_h dans les mesures horaires")
        r = conformite_rejet(
            debit_m3_j=debit_moyen_m3_j,
            dco_in_mg_l=dco_in_mg_l or polluants.get("dco", {}).get("concentration_moyenne_mg_l", 0.0),
            dco_out_mg_l=polluants.get("dco", {}).get("concentration_moyenne_mg_l", 0.0),
            dbo5_in_mg_l=dbo5_in_mg_l or polluants.get("dbo5", {}).get("concentration_moyenne_mg_l", 0.0),
            dbo5_out_mg_l=polluants.get("dbo5", {}).get("concentration_moyenne_mg_l", 0.0),
            mes_in_mg_l=mes_in_mg_l or polluants.get("mes", {}).get("concentration_moyenne_mg_l", 0.0),
            mes_out_mg_l=polluants.get("mes", {}).get("concentration_moyenne_mg_l", 0.0),
            limite_dco_mg_l=_vers_float(limite_dco_mg_l if limite_dco_mg_l > 0 else 1e12, "limite_dco_mg_l"),
            limite_dbo5_mg_l=_vers_float(limite_dbo5_mg_l if limite_dbo5_mg_l > 0 else 1e12, "limite_dbo5_mg_l"),
            limite_mes_mg_l=_vers_float(limite_mes_mg_l if limite_mes_mg_l > 0 else 1e12, "limite_mes_mg_l"),
            rendement_min_pct=_vers_float(rendement_min_pct, "rendement_min_pct"))
        conformite = {"source_skill": "eaux_conforme", **r}

    return {
        "date": date_jour or None, "id_site": id_site or None, "point_mesure": point_mesure,
        "n_heures_mesurees": n_present, "heures_manquantes": heures_manquantes,
        "volume_m3": round(volume_m3, 3), "debit_moyen_m3_j": debit_moyen_m3_j,
        "debit_moyen_m3_h": debit_moyen_m3_h,
        "polluants": polluants,
        "conformite": conformite,
        "unites": {"volume": "m3", "debit_moyen": "m3/j et m3/h",
                   "concentration": "mg/L", "flux": "kg/j"},
        "sources": [SOURCES["arrete_2015"]],
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# Skill 2 : RSDE (arrêté 31/01/2008 révisé + note technique 12/08/2016)
# ---------------------------------------------------------------------------

def rsde(valeurs: Any = "", chemin_fichier: str = "", debit_m3_j: float = 0.0,
         id_site: str = "", point_mesure: str = "rejet") -> Dict[str, Any]:
    """Recherche de substances dangereuses dans le rejet (RSDE, niveau 2).

    Arrêté du 31/01/2008 révisé + note technique du 12/08/2016 : campagne de recherche
    pour les STEU >= 10 000 EH (série de 6 mesures sur 12 mois), puis surveillance
    pérenne des substances retrouvées. Une substance est « retrouvée » si quantifiée
    (>= LQ) ; un diagnostic complémentaire est requis si la concentration max mesurée
    dépasse 5 x NQE-CMA ou si le flux annuel estimé dépasse le seuil de déclaration
    GEREP (kg/an).

    Entrées :
    - ``valeurs`` : JSON liste ``[{"code_sandre": "1387", "valeur": 0.05, "unite": "µg/L",
      "lq": 0.01, "censored": false}, ...]`` (ou nom de substance à la place du code) ;
    - ou ``chemin_fichier`` : export CSV Sandre (codes RSDE) ;
    - ``debit_m3_j`` : débit moyen journalier du rejet (m3/j), requis pour les flux.

    Valeurs censurées « < LQ » : non quantifiées, flux estimé à LQ/2 (convention LQ/2).
    """
    debit_m3_j = _vers_float(debit_m3_j, "debit_m3_j", positif=True)
    warnings: List[str] = []
    substances_in: List[Dict[str, Any]] = []
    if valeurs:
        data = _vers_json(valeurs, "valeurs")
        if not isinstance(data, list) or not data:
            raise ReglementaireError("'valeurs' doit être une liste JSON non vide de substances")
        substances_in = data
    elif chemin_fichier:
        for l in parser_mesures_csv(chemin_fichier):
            if l["param"].startswith("rsde_"):
                substances_in.append({"code_sandre": l["code_sandre"], "valeur": l["valeur"],
                                      "unite": l["unite"], "lq": l["lq"], "censored": l["censored"]})
        if not substances_in:
            raise ReglementaireError("aucune substance RSDE reconnue dans le fichier")
    else:
        raise ReglementaireError("fournir 'valeurs' (JSON) ou 'chemin_fichier' (CSV)")

    # index nom -> code pour accepter les noms de substances
    par_nom = {unicodedata.normalize("NFKD", v["nom"]).encode("ascii", "ignore").decode().lower(): k
               for k, v in SUBSTANCES_RSDE.items()}
    results: List[Dict[str, Any]] = []
    for s in substances_in:
        code = str(s.get("code_sandre", "")).strip()
        if not code:
            nom_in = unicodedata.normalize("NFKD", str(s.get("nom", ""))).encode("ascii", "ignore").decode().lower()
            code = par_nom.get(nom_in, "")
        if code not in SUBSTANCES_RSDE:
            warnings.append(f"substance inconnue du référentiel RSDE embarqué : "
                            f"{s.get('code_sandre') or s.get('nom')} (traitee sans seuil)")
            ref = {"nom": str(s.get("nom", code)), "famille": "inconnu",
                   "seuil_declaration_kg_an": None, "nqe_cma_ug_l": None}
        else:
            ref = SUBSTANCES_RSDE[code]
        unite = str(s.get("unite", "µg/L"))
        f = _unite_vers_ug_l(unite)
        if f is None:
            warnings.append(f"unité '{unite}' non reconnue pour {code} : hypothèse µg/L")
            f = 1.0
        brut = s.get("valeur")
        censored = bool(s.get("censored"))
        m_lq = _RE_CENSURE.match(str(brut).strip()) if isinstance(brut, str) else None
        if m_lq:
            censored = True
            valeur = _norm_float(m_lq.group(1))
            if s.get("lq") in (None, ""):
                s = {**s, "lq": valeur}
        else:
            valeur = _vers_float(brut, "valeur")
        lq = s.get("lq")
        lq = _vers_float(lq, "lq") if lq not in (None, "") else None
        if censored and lq is None:
            lq = valeur
        # convention LQ/2 pour les non quantifiées (cohérent avec eaux_coherence_analyse)
        valeur_flux = (lq / 2.0) if (censored and lq) else valeur
        valeur_ug_l = valeur * f
        lq_ug_l = (lq * f) if lq is not None else None
        # flux : m3/j * µg/L = 1000 L * µg/L = µg/j ; en g/j : /1e6
        flux_g_j = debit_m3_j * 1000.0 * (valeur_flux * f) / 1e6
        flux_kg_an = flux_g_j * 365.0 / 1000.0
        quantifiee = (not censored) and (lq_ug_l is None or valeur_ug_l >= lq_ug_l) and valeur_ug_l > 0
        entry: Dict[str, Any] = {
            "code_sandre": code or None, "nom": ref["nom"], "famille": ref["famille"],
            "valeur_ug_l": round(valeur_ug_l, 4),
            "lq_ug_l": round(lq_ug_l, 4) if lq_ug_l is not None else None,
            "quantifiee": quantifiee, "censored": censored,
            "flux_g_j": round(flux_g_j, 6), "flux_kg_an": round(flux_kg_an, 4),
            "seuil_declaration_kg_an": ref["seuil_declaration_kg_an"],
            "nqe_cma_ug_l": ref["nqe_cma_ug_l"],
        }
        if ref["seuil_declaration_kg_an"]:
            entry["depasse_seuil_declaration"] = flux_kg_an > ref["seuil_declaration_kg_an"]
        else:
            entry["depasse_seuil_declaration"] = None
        if ref["nqe_cma_ug_l"]:
            entry["diagnostic_complementaire_5x_nqe"] = valeur_ug_l > 5.0 * ref["nqe_cma_ug_l"]
        else:
            entry["diagnostic_complementaire_5x_nqe"] = None
        results.append(entry)

    quantifiees = [r for r in results if r["quantifiee"]]
    return {
        "id_site": id_site or None, "point_mesure": point_mesure, "debit_m3_j": debit_m3_j,
        "n_substances_recherchees": len(results), "n_quantifiees": len(quantifiees),
        "substances": results,
        "substances_retenues_surveillance_perenne": [r["nom"] for r in quantifiees],
        "flux_total_g_j": round(sum(r["flux_g_j"] for r in results), 6),
        "rappel_campagne": ("STEU >= 10 000 EH : série de 6 mesures sur 12 mois (campagne initiale), "
                            "puis surveillance pérenne (1 mesure/trimestre) des substances retrouvées"),
        "unites": {"concentration": "µg/L", "lq": "µg/L", "flux_jour": "g/j", "flux_an": "kg/an",
                   "debit": "m3/j"},
        "sources": [SOURCES["arrete_rsde"]],
        "warnings": warnings + ["Seuils GEREP et NQE embarqués indicatifs — référentiel Sandre et "
                                "arrêté préfectoral du site prévalent"],
    }


# ---------------------------------------------------------------------------
# Skill 3 : calendrier d'autosurveillance (arrêté 21/07/2015 modifié, annexe II)
# ---------------------------------------------------------------------------

def calendrier_autosurveillance(charge_dbo5_kg_j: float = 0.0, debit_m3_j: float = 0.0,
                                valeurs: Any = "", id_site: str = "", point_mesure: str = "rejet") -> Dict[str, Any]:
    """Calendrier d'autosurveillance réglementaire d'une STEP (niveau 2).

    Arrêté du 21/07/2015 modifié (chapitre III + annexe II) : fréquences minimales selon
    la charge brute (kg DBO5/j) — bilan 24 h au-delà de 600 kg/j (10 000 EH), mesures
    ponctuelles en dessous ; mesure de débit en continu au-delà de 12 kg/j (2 000 EH) ;
    RSDE si >= 10 000 EH.

    ``valeurs`` : JSON ``{"annee": 2026, "polluants": "dco,dbo5,mes,ntk,ptot"}``
    (polluants optionnel, défaut = paramètres usuels).
    """
    charge_dbo5_kg_j = _vers_float(charge_dbo5_kg_j, "charge_dbo5_kg_j")
    if charge_dbo5_kg_j < 0:
        raise ReglementaireError("charge_dbo5_kg_j >= 0 requis")
    debit_m3_j = _vers_float(debit_m3_j, "debit_m3_j")
    cfg = _vers_json(valeurs, "valeurs") if valeurs else {}
    if not isinstance(cfg, dict):
        raise ReglementaireError("'valeurs' doit être un objet JSON {annee, polluants}")
    annee = cfg.get("annee")
    if annee is None:
        raise ReglementaireError("'valeurs' doit contenir 'annee' (ex. 2026)")
    annee = int(annee)
    if not 2000 <= annee <= 2100:
        raise ReglementaireError(f"annee hors plage raisonnable : {annee}")
    polluants = [p.strip().lower() for p in str(cfg.get("polluants", ",".join(PARAMETRES_AUTOSURVEILLANCE))).split(",") if p.strip()]
    for p in polluants:
        if p not in PARAMETRES_AUTOSURVEILLANCE:
            raise ReglementaireError(f"polluant inconnu : {p} (attendu parmi {PARAMETRES_AUTOSURVEILLANCE})")

    classe = _classe_capacite(charge_dbo5_kg_j)
    eh = _eh_estimee(charge_dbo5_kg_j)
    freq: Dict[str, Any] = {}
    dates: Dict[str, List[str]] = {}
    for p in polluants:
        nb = classe["freq"].get(p, 0)
        freq[p] = {"nb_par_an": nb, "type_prelevement": classe["type_prelevement"] if nb else None}
        dates[p] = _dates_suggerees(annee, nb)

    rsde_info = None
    if classe.get("rsde"):
        rsde_info = {"applicable": True, "seuil_eh": 10000, "eh_estimee": eh,
                     "campagne_initiale": "6 mesures (bilans 24 h) réparties sur 12 mois",
                     "surveillance_perenne": "1 mesure/trimestre par substance retrouvée",
                     "dates_suggerees": _dates_suggerees(annee, 6)}

    return {
        "id_site": id_site or None, "point_mesure": point_mesure, "annee": annee,
        "charge_dbo5_kg_j": charge_dbo5_kg_j, "capacite_eh_estimee": eh,
        "classe_capacite": classe["classe"],
        "type_prelevement": classe["type_prelevement"],
        "debit_continu_requis": classe["debit_continu"],
        "debit_m3_j_fourni": debit_m3_j or None,
        "frequences_par_an": freq, "dates_suggerees": dates,
        "rsde": rsde_info,
        "unites": {"charge": "kg DBO5/j", "capacite": "EH", "debit": "m3/j"},
        "sources": [SOURCES["arrete_2015"]],
        "warnings": ["Fréquences indicatives (arrêté 21/07/2015 modifié, annexe II ; commentaire "
                     "technique du portail assainissement) — l'arrêté préfectoral du site prévaut"],
    }


# ---------------------------------------------------------------------------
# Skill 4 : rapport annuel du délégataire (RAD assainissement)
# ---------------------------------------------------------------------------

def rapport_annuel(valeurs: Any = "", id_site: str = "", point_mesure: str = "rejet") -> Dict[str, Any]:
    """Rapport annuel de l'exploitant/délégataire (RAD assainissement, niveau 2).

    Assemble de façon déterministe les indicateurs annuels de la STEP à partir des
    bilans 24 h réalisés : autosurveillance (réalisé vs requis), conformité des rejets
    (déléguée à ``eaux_conforme``), rendements et flux annuels, RSDE, boues, incidents.

    ``valeurs`` : JSON ``{"annee": 2026, "nom_exploitant": "...", "maitre_ouvrage": "...",
    "capacite_eh": 50000, "charge_dbo5_kg_j": 3000, "volume_traite_m3": 1500000,
    "bilans": [{"date": "2026-01-15", "debit_m3_j": 4200, "dco_in_mg_l": 450, "dco_out_mg_l": 30,
    "dbo5_in_mg_l": 200, "dbo5_out_mg_l": 5, "mes_in_mg_l": 300, "mes_out_mg_l": 8}],
    "limites": {"dco": 90, "dbo5": 25, "mes": 30}, "rendement_min_pct": 80,
    "rsde_substances_retenues": [], "boues_t_ms": 120, "incidents": [], "travaux": []}``.
    """
    cfg = _vers_json(valeurs, "valeurs")
    if not isinstance(cfg, dict):
        raise ReglementaireError("'valeurs' doit être un objet JSON (voir docstring)")
    annee = cfg.get("annee")
    if annee is None:
        raise ReglementaireError("'valeurs' doit contenir 'annee'")
    annee = int(annee)
    charge = _vers_float(cfg.get("charge_dbo5_kg_j", 0.0), "charge_dbo5_kg_j")
    bilans = cfg.get("bilans") or []
    if not isinstance(bilans, list) or not bilans:
        raise ReglementaireError("'valeurs' doit contenir une liste 'bilans' non vide")
    limites = cfg.get("limites") or {}
    rend_min = _vers_float(cfg.get("rendement_min_pct", 0.0), "rendement_min_pct")

    # calendrier requis (réutilise le calcul interne)
    cal = calendrier_autosurveillance(charge_dbo5_kg_j=charge, debit_m3_j=0.0,
                                       valeurs=json.dumps({"annee": annee}), id_site=id_site,
                                       point_mesure=point_mesure)
    nb_requis = cal["frequences_par_an"]["dco"]["nb_par_an"]
    nb_realises = len(bilans)
    taux_realisation = round(100.0 * nb_realises / nb_requis, 1) if nb_requis else None

    # conformité bilan par bilan (délégué à eaux_conforme)
    conformites = []
    for b in bilans:
        try:
            r = conformite_rejet(
                debit_m3_j=_vers_float(b.get("debit_m3_j", 0), "debit_m3_j", positif=True),
                dco_in_mg_l=_vers_float(b.get("dco_in_mg_l", 0), "dco_in_mg_l"),
                dco_out_mg_l=_vers_float(b.get("dco_out_mg_l", 0), "dco_out_mg_l"),
                dbo5_in_mg_l=_vers_float(b.get("dbo5_in_mg_l", 0), "dbo5_in_mg_l"),
                dbo5_out_mg_l=_vers_float(b.get("dbo5_out_mg_l", 0), "dbo5_out_mg_l"),
                mes_in_mg_l=_vers_float(b.get("mes_in_mg_l", 0), "mes_in_mg_l"),
                mes_out_mg_l=_vers_float(b.get("mes_out_mg_l", 0), "mes_out_mg_l"),
                limite_dco_mg_l=_vers_float(limites.get("dco", 0) or 1e12, "limite dco"),
                limite_dbo5_mg_l=_vers_float(limites.get("dbo5", 0) or 1e12, "limite dbo5"),
                limite_mes_mg_l=_vers_float(limites.get("mes", 0) or 1e12, "limite mes"),
                rendement_min_pct=rend_min)
            conformites.append({"date": b.get("date"), "conforme": r["conforme"],
                                "rendements_pct": r["rendements_pct"],
                                "depassements": r["depassements"]})
        except ReglementaireError as e:
            raise ReglementaireError(f"bilan {b.get('date')} invalide : {e}") from e
    n_conformes = sum(1 for c in conformites if c["conforme"])
    taux_conformite = round(100.0 * n_conformes / len(conformites), 1) if conformites else None

    # rendements moyens et flux moyens
    rend_moyens: Dict[str, Optional[float]] = {}
    for p in ("dco", "dbo5", "mes"):
        vals = [c["rendements_pct"].get(p) for c in conformites if c["rendements_pct"].get(p) is not None]
        rend_moyens[p] = round(sum(vals) / len(vals), 2) if vals else None
    volume_traite = _vers_float(cfg.get("volume_traite_m3", 0.0), "volume_traite_m3")
    flux_moyens_kg_j: Dict[str, Optional[float]] = {}
    for p in ("dco", "dbo5", "mes"):
        vals = [float(b.get("debit_m3_j", 0)) * float(b.get(f"{p}_out_mg_l", 0)) / 1000.0 for b in bilans]
        flux_moyens_kg_j[p] = round(sum(vals) / len(vals), 3) if vals else None

    return {
        "annee": annee, "id_site": id_site or None, "point_mesure": point_mesure,
        "identification": {"nom_exploitant": cfg.get("nom_exploitant"),
                           "maitre_ouvrage": cfg.get("maitre_ouvrage"),
                           "capacite_eh": cfg.get("capacite_eh"), "charge_dbo5_kg_j": charge},
        "sections": {
            "autosurveillance": {"bilans_requis_an": nb_requis, "bilans_realises": nb_realises,
                                 "taux_realisation_pct": taux_realisation,
                                 "type_prelevement": cal["type_prelevement"],
                                 "rsde_applicable": bool(cal["rsde"])},
            "conformite_rejets": {"bilans": conformites, "n_conformes": n_conformes,
                                  "taux_conformite_pct": taux_conformite},
            "rendements_moyens_pct": rend_moyens,
            "rejets_annuels": {"volume_traite_m3": volume_traite,
                               "flux_moyens_kg_j": flux_moyens_kg_j,
                               "flux_moyens_kg_an": {p: (round(v * 365, 1) if v is not None else None)
                                                     for p, v in flux_moyens_kg_j.items()}},
            "rsde": {"substances_retenues_surveillance_perenne": cfg.get("rsde_substances_retenues") or []},
            "boues": {"tonnes_ms_an": cfg.get("boues_t_ms")},
            "incidents": cfg.get("incidents") or [],
            "travaux": cfg.get("travaux") or [],
        },
        "indicateurs": {"taux_conformite_pct": taux_conformite,
                        "taux_realisation_autosurveillance_pct": taux_realisation,
                        "conforme_global": (taux_conformite == 100.0) if taux_conformite is not None else None},
        "unites": {"volume": "m3/an", "flux": "kg/j et kg/an", "boues": "t MS/an", "rendements": "%"},
        "sources": [SOURCES["arrete_2015"], SOURCES["deru2"]],
        "warnings": ["Rapport assemblé localement à partir des données fournies ; la télédéclaration "
                     "SANDRE/OSUR reste à effectuer via le portail officiel (vérification croisée "
                     "recommandée)"],
    }


# ---------------------------------------------------------------------------
# Skill 5 : conformité DERU (directive 91/271/CEE reprise par (UE) 2024/3019)
# ---------------------------------------------------------------------------

def conformite_deru(charge_dbo5_kg_j: float = 0.0, debit_m3_j: float = 0.0,
                    valeurs: Any = "", id_site: str = "", point_mesure: str = "rejet") -> Dict[str, Any]:
    """Évaluation de conformité DERU d'une STEP (niveau 1 pour les bilans, 2 pour les échéances).

    Directive 91/271/CEE reprise par la directive (UE) 2024/3019 (DERU 2) :
    - annexe I tableau 1 : conforme si concentration <= limite OU rendement >= minimum
      (évaluation déléguée au skill ``eaux_conforme``) ;
    - annexe I tableau 2 : azote/phosphore en zone sensible à l'eutrophisation ;
    - art. 8 DERU 2 : traitement quaternaire (rendement moyen >= 80 % sur >= 6 des 12
      substances indicatrices) pour les STEP >= 150 000 EH (échéances 2033/2036/2039/2045)
      et >= 10 000 EH en zones sensibles d'ici le 31/12/2045 ;
    - art. 11 DERU 2 : neutralité énergétique des STEP >= 10 000 EH d'ici le 31/12/2045.

    ``valeurs`` : JSON ``{"dco_in_mg_l": 450, "dco_out_mg_l": 30, "dbo5_in_mg_l": 200,
    "dbo5_out_mg_l": 5, "mes_in_mg_l": 300, "mes_out_mg_l": 8, "ntot_out_mg_l": 12,
    "ptot_out_mg_l": 1.5, "annee": 2026, "zone_sensible": false,
    "substances_quaternaire": [{"nom": "carbamazépine", "entree_ug_l": 1.2, "sortie_ug_l": 0.1}],
    "energie_renouvelable_produite_pct": 30}``.
    """
    charge_dbo5_kg_j = _vers_float(charge_dbo5_kg_j, "charge_dbo5_kg_j")
    debit_m3_j = _vers_float(debit_m3_j, "debit_m3_j")
    cfg = _vers_json(valeurs, "valeurs")
    if not isinstance(cfg, dict):
        raise ReglementaireError("'valeurs' doit être un objet JSON (voir docstring)")
    annee = int(cfg.get("annee", 0)) or None
    eh = _eh_estimee(charge_dbo5_kg_j)
    grande = eh >= 10000

    # --- annexe I tableau 1 : DCO/DBO5/MES (concentration OU rendement) ---
    lim = LIMITES_DERU_ANNEXE_I
    mes_lim = lim["mes"]["concentration_mg_l"] if grande else lim["mes"]["concentration_mg_l_petite"]
    mes_rend = lim["mes"]["rendement_min_pct"] if grande else lim["mes"]["rendement_min_pct_petite"]
    dco_in = _vers_float(cfg.get("dco_in_mg_l", 0), "dco_in_mg_l")
    dco_out = _vers_float(cfg.get("dco_out_mg_l", 0), "dco_out_mg_l")
    dbo5_in = _vers_float(cfg.get("dbo5_in_mg_l", 0), "dbo5_in_mg_l")
    dbo5_out = _vers_float(cfg.get("dbo5_out_mg_l", 0), "dbo5_out_mg_l")
    mes_in = _vers_float(cfg.get("mes_in_mg_l", 0), "mes_in_mg_l")
    mes_out = _vers_float(cfg.get("mes_out_mg_l", 0), "mes_out_mg_l")
    if debit_m3_j > 0 and dco_in and dco_out and dbo5_in and dbo5_out and mes_in and mes_out:
        r = conformite_rejet(debit_m3_j=debit_m3_j, dco_in_mg_l=dco_in, dco_out_mg_l=dco_out,
                             dbo5_in_mg_l=dbo5_in, dbo5_out_mg_l=dbo5_out,
                             mes_in_mg_l=mes_in, mes_out_mg_l=mes_out,
                             limite_dco_mg_l=lim["dco"]["concentration_mg_l"],
                             limite_dbo5_mg_l=lim["dbo5"]["concentration_mg_l"],
                             limite_mes_mg_l=mes_lim,
                             rendement_min_pct=min(lim["dco"]["rendement_min_pct"],
                                                   lim["dbo5"]["rendement_min_pct"], mes_rend))
        annexe1: Dict[str, Any] = {"source_skill": "eaux_conforme", "depassements": r["depassements"],
                                   "rendements_pct": r["rendements_pct"],
                                   "conforme_concentrations": r["conforme"],
                                   "note": "conforme si concentration <= limite OU rendement >= minimum (annexe I)"}
    else:
        annexe1 = {"conforme_concentrations": None,
                   "note": "fournir dco/dbo5/mes in+out et debit_m3_j pour l'évaluation complète"}

    # --- annexe I tableau 2 : nutriments en zone sensible ---
    nutriments = None
    if cfg.get("zone_sensible"):
        res = {}
        for p, lims in LIMITES_NUTRIENTS_ZONE_SENSIBLE.items():
            c_out = _vers_float(cfg.get(f"{p}_out_mg_l", 0), f"{p}_out_mg_l")
            c_lim = lims["concentration_mg_l"] if eh < lims["eh_seuil_gde"] else lims["concentration_mg_l_gde"]
            res[p] = {"concentration_sortie_mg_l": c_out, "limite_mg_l": c_lim,
                      "conforme": (c_out <= c_lim) if c_out else None}
        nutriments = {"zone_sensible": True, "parametres": res}

    # --- DERU 2 art. 8 : quaternaire ---
    quat = DERU2_OBLIGATIONS["quaternaire"]
    quaternaire_requis = eh >= quat["seuil_eh"] or (eh >= 10000 and bool(cfg.get("zone_sensible")))
    echeance = None
    if annee is not None:
        for date_ech in sorted(quat["echeances_pct_stations"]):
            if annee <= int(date_ech[:4]):
                echeance = date_ech
                break
        if echeance is None:
            echeance = "2045-12-31 (100 % des stations >= 150 000 EH)"
    substances_q = cfg.get("substances_quaternaire") or []
    rend_q = None
    if substances_q:
        rendements = []
        cats = set()
        for s in substances_q:
            cin = _vers_float(s.get("entree_ug_l", 0), "entree_ug_l")
            cout = _vers_float(s.get("sortie_ug_l", 0), "sortie_ug_l")
            nom = str(s.get("nom", ""))
            cle = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().lower()
            cat = next((x["categorie"] for x in SUBSTANCES_QUATERNAIRE_DERU2
                        if unicodedata.normalize("NFKD", x["nom"]).encode("ascii", "ignore").decode().lower() == cle), None)
            if cin > 0:
                rendements.append(100.0 * (cin - cout) / cin)
                if cat:
                    cats.add(cat)
        moy = sum(rendements) / len(rendements) if rendements else None
        rend_q = {"nb_substances_mesurees": len(rendements),
                  "categories_couvertes": sorted(cats),
                  "rendement_moyen_pct": round(moy, 2) if moy is not None else None,
                  "rendement_min_pct": quat["rendement_min_pct"],
                  "nb_min_substances": quat["nb_min_substances"],
                  "conforme": (moy is not None and moy >= quat["rendement_min_pct"]
                               and len(rendements) >= quat["nb_min_substances"] and cats == {1, 2})}

    # --- DERU 2 art. 11 : neutralité énergétique ---
    neut = DERU2_OBLIGATIONS["neutralite_energetique"]
    neutralite = None
    if eh >= neut["seuil_eh"]:
        pct = cfg.get("energie_renouvelable_produite_pct")
        neutralite = {"concernee": True, "seuil_eh": neut["seuil_eh"], "echeance": neut["echeance"],
                      "objectif_pct": neut["objectif_pct"],
                      "taux_fourni_pct": pct,
                      "atteint": (float(pct) >= neut["objectif_pct"]) if pct is not None else None}

    conforme_global = None
    if annexe1["conforme_concentrations"] is not None:
        ok_nut = (nutriments is None) or all(v["conforme"] for v in nutriments["parametres"].values()
                                             if v["conforme"] is not None)
        conforme_global = bool(annexe1["conforme_concentrations"]) and ok_nut

    return {
        "id_site": id_site or None, "point_mesure": point_mesure, "annee": annee,
        "charge_dbo5_kg_j": charge_dbo5_kg_j, "capacite_eh_estimee": eh,
        "annexe_I_secondaire": annexe1, "nutriments_zone_sensible": nutriments,
        "deru2": {
            "quaternaire": {"requis": quaternaire_requis, "echeance": echeance,
                             "rendement": rend_q,
                             "substances_indicatrices_nb": len(SUBSTANCES_QUATERNAIRE_DERU2)},
            "neutralite_energetique": neutralite,
            "transposition_nationale": DERU2_OBLIGATIONS["transposition"],
        },
        "conforme_global": conforme_global,
        "unites": {"concentration": "mg/L", "substances_quaternaire": "µg/L",
                   "rendement": "%", "capacite": "EH"},
        "sources": [SOURCES["deru2"]],
        "warnings": ["Échéances DERU 2 indicatives (directive (UE) 2024/3019, transposition au plus tard "
                     "le 31/07/2027) — vérifier la transposition nationale et l'arrêté préfectoral du site"],
    }
