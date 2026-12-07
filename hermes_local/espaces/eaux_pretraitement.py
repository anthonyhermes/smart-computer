"""
Prétraitement industriel & convention de déversement (chantier C34, lot 9x).

Module déterministe (stdlib uniquement, 100 % local) couvrant :

- ``caracteriser_effluent`` : caractérisation d'un effluent industriel
  (charges polluantes kg/j, équivalent-habitants, rapport DCO/DBO5,
  équilibre C/N/P, prétraitements recommandés) ;
- ``convention_rejet`` : admissibilité au réseau collectif d'assainissement
  (seuils usuels de raccordement, surchargeables par la convention de
  déversement signée via ``lqs_par_parametre``) ;
- ``bac_a_graisse`` : dimensionnement selon débit de pointe × temps de
  séjour, avec taille nominale NF EN 1825-2 (NS = Qs × fd × ft × fr) ;
- ``deshuilage`` : déshuileur type API/CPI (vitesse de Stokes, surface,
  volume, dimensions, contrôle de la vitesse horizontale) ;
- ``tamisage`` : dégrilleur/tamis (surface utile, taux de vide, nombre de
  barreaux, perte de charge de Kirschmer).

Les seuils réglementaires embarqués sont des **valeurs usuelles indicatives**
(RSDT type, arrêté du 2 février 1998 modifié pour les métaux) : la convention
de déversement signée avec la collectivité prime toujours.

Handlers -> dicts JSON-sérialisables, unités dans les noms de clés, sources
et avertissements explicites. Niveaux de confiance 2-3 (voir skills).

Compatibilité : Python 3.12+
"""

import math
from typing import Any, Dict, List, Optional

from hermes_local.espaces.eaux import EauxError


class PretaitementError(EauxError):
    """Erreur de prétraitement (paramètres invalides, effluent incohérent)."""


# ------------------------------------------------------------------ constantes
GRAVITE_M_S2 = 9.81

# Équivalent-habitant : 60 g DBO5/j/EH (directive 91/271/CEE dite DERU)
DBO5_EH_G_J = 60.0

# Seuils usuels de raccordement au réseau collectif d'assainissement (indicatifs).
# source : règlement sanitaire départemental type + valeurs usuelles des
# conventions de déversement (rév. 2024) ; métaux : arrêté du 2 février 1998
# modifié (valeurs usuelles reprises par les règlements de service).
# La convention de déversement signée prime (paramètre lqs_par_parametre).
SEUILS_RACCORDEMENT: Dict[str, Dict[str, Any]] = {
    "ph":             {"min": 5.5,  "max": 9.5,   "unite": "-",     "libelle": "pH"},
    "temperature_c":  {"min": None, "max": 30.0,  "unite": "degC",  "libelle": "température"},
    "dco_mg_l":       {"min": None, "max": 2000.0, "unite": "mg/L", "libelle": "DCO"},
    "dbo5_mg_l":      {"min": None, "max": 800.0, "unite": "mg/L",  "libelle": "DBO5"},
    "mes_mg_l":       {"min": None, "max": 600.0, "unite": "mg/L",  "libelle": "MES"},
    "n_gl_mg_l":      {"min": None, "max": 150.0, "unite": "mg/L",  "libelle": "azote global (NGL)"},
    "ptot_mg_l":      {"min": None, "max": 50.0,  "unite": "mg/L",  "libelle": "phosphore total"},
    "graisses_mg_l":  {"min": None, "max": 100.0, "unite": "mg/L",  "libelle": "matières extractibles à l'hexane (graisses)"},
    "hct_mg_l":       {"min": None, "max": 10.0,  "unite": "mg/L",  "libelle": "hydrocarbures totaux"},
    "as_mg_l":        {"min": None, "max": 0.1,   "unite": "mg/L",  "libelle": "arsenic"},
    "cd_mg_l":        {"min": None, "max": 0.2,   "unite": "mg/L",  "libelle": "cadmium"},
    "cr_total_mg_l":  {"min": None, "max": 0.5,   "unite": "mg/L",  "libelle": "chrome total"},
    "cr_vi_mg_l":     {"min": None, "max": 0.1,   "unite": "mg/L",  "libelle": "chrome VI"},
    "cu_mg_l":        {"min": None, "max": 0.5,   "unite": "mg/L",  "libelle": "cuivre"},
    "hg_mg_l":        {"min": None, "max": 0.05,  "unite": "mg/L",  "libelle": "mercure"},
    "ni_mg_l":        {"min": None, "max": 0.5,   "unite": "mg/L",  "libelle": "nickel"},
    "pb_mg_l":        {"min": None, "max": 0.5,   "unite": "mg/L",  "libelle": "plomb"},
    "zn_mg_l":        {"min": None, "max": 2.0,   "unite": "mg/L",  "libelle": "zinc"},
}

SOURCE_SEUILS = (
    "Seuils usuels indicatifs de raccordement au réseau collectif : RSDT type et "
    "conventions de déversement usuelles (rév. 2024) ; métaux selon l'arrêté du "
    "2 février 1998 modifié. La convention de déversement signée prime "
    "(paramètre lqs_par_parametre)."
)

# Facteurs NF EN 1825-2 pour la taille nominale d'un bac à graisse
SEUIL_DENSITE_FD_G_L = 940.0   # fd = 1 si rho <= 0,94 g/cm3, 2 sinon
SEUIL_TEMPERATURE_FT_C = 50.0  # ft = 1 si T < 50 degC, 1,3 sinon


def _viscosite_eau_pa_s(temperature_c: float) -> float:
    """Viscosité dynamique de l'eau (Pa.s), corrélation usuelle 0-100 degC."""
    return 2.414e-5 * 10.0 ** (247.8 / (temperature_c + 133.15))


def _masse_volumique_eau_kg_m3(temperature_c: float) -> float:
    """Masse volumique de l'eau (kg/m3), polynôme usuel valable ~0-50 degC."""
    return 1000.6 - 0.12 * temperature_c - 0.0024 * temperature_c ** 2


def _valide_concentrations(concentrations: Dict[str, Any]) -> Dict[str, float]:
    """Normalise le dict de concentrations (mg/L) : clés *_mg_l -> float >= 0."""
    if not isinstance(concentrations, dict) or not concentrations:
        raise PretaitementError("concentrations doit être un dict non vide (ex. {'dco_mg_l': 600})")
    res: Dict[str, float] = {}
    for cle, val in concentrations.items():
        if not cle.endswith("_mg_l"):
            raise PretaitementError(
                f"clé '{cle}' invalide : seules les concentrations en mg/L sont acceptées "
                "(suffixe _mg_l), ex. dco_mg_l, mes_mg_l, pb_mg_l")
        try:
            v = float(val)
        except (TypeError, ValueError) as e:
            raise PretaitementError(f"concentration '{cle}' non numérique : {val!r}") from e
        if v < 0:
            raise PretaitementError(f"concentration '{cle}' négative : {v}")
        res[cle] = v
    return res


# ------------------------------------------------------- caractérisation
def caracteriser_effluent(debit_m3_j: float = 1000.0,
                          concentrations: Optional[Dict[str, Any]] = None,
                          temperature_c: float = 20.0,
                          ph: float = 7.0) -> Dict[str, Any]:
    """
    Caractérise un effluent industriel : charges polluantes (kg/j), équivalent-
    habitants (EH = 60 g DBO5/j), rapport DCO/DBO5 (biodégradabilité), équilibre
    C/N/P (100/5/1) et prétraitements recommandés avant rejet au réseau.

    concentrations : dict param -> mg/L, ex. {"dco_mg_l": 600, "dbo5_mg_l": 300,
    "mes_mg_l": 250, "n_gl_mg_l": 40, "ptot_mg_l": 10, "graisses_mg_l": 80}.
    """
    if debit_m3_j <= 0:
        raise PretaitementError("debit_m3_j > 0 requis")
    if not 0.0 <= ph <= 14.0:
        raise PretaitementError("ph dans [0, 14] requis")
    if not -10.0 <= temperature_c <= 100.0:
        raise PretaitementError("temperature_c dans [-10, 100] degC requis")
    conc = _valide_concentrations(concentrations or {})

    charges_kg_j = {p: round(debit_m3_j * c / 1000.0, 4) for p, c in conc.items()}

    dco = conc.get("dco_mg_l")
    dbo5 = conc.get("dbo5_mg_l")
    ratio_dco_dbo5 = None
    biodegradabilite = None
    if dco is not None and dbo5 is not None:
        if dbo5 <= 0:
            raise PretaitementError("dbo5_mg_l doit être > 0 pour le rapport DCO/DBO5")
        ratio_dco_dbo5 = round(dco / dbo5, 3)
        if ratio_dco_dbo5 <= 2.5:
            biodegradabilite = "facilement biodégradable (profil proche domestique, ratio <= 2,5)"
        elif ratio_dco_dbo5 <= 4.0:
            biodegradabilite = "moyennement biodégradable (ratio 2,5-4)"
        else:
            biodegradabilite = "difficilement biodégradable (ratio > 4, typique industriel)"

    equivalent_habitant_eh = None
    if dbo5 is not None:
        equivalent_habitant_eh = round(charges_kg_j["dbo5_mg_l"] * 1000.0 / DBO5_EH_G_J, 1)

    ratio_cnp = None
    equilibre_cnp = None
    n_gl = conc.get("n_gl_mg_l")
    ptot = conc.get("ptot_mg_l")
    if dbo5 is not None and dbo5 > 0 and n_gl is not None and ptot is not None:
        # rapport massique DBO5:N:P comparé au besoin biologique 100:5:1
        ratio_cnp = {"dbo5": 100.0,
                     "n": round(100.0 * n_gl / dbo5, 2),
                     "p": round(100.0 * ptot / dbo5, 2)}
        ok_n = n_gl / dbo5 >= 0.05
        ok_p = ptot / dbo5 >= 0.01
        equilibre_cnp = "suffisant (>= 100:5:1)" if (ok_n and ok_p) else (
            "insuffisant en azote (besoin 5)" if not ok_n else "insuffisant en phosphore (besoin 1)")

    pretraitements: List[str] = []
    mes = conc.get("mes_mg_l")
    graisses = conc.get("graisses_mg_l")
    hct = conc.get("hct_mg_l")
    if mes is not None and mes > 200.0:
        pretraitements.append("tamisage/dégrillage (MES > 200 mg/L) — skill eaux_tamisage")
    if graisses is not None and graisses > SEUILS_RACCORDEMENT["graisses_mg_l"]["max"]:
        pretraitements.append("bac à graisse (graisses > 100 mg/L) — skill eaux_bac_a_graisse")
    if hct is not None and hct > SEUILS_RACCORDEMENT["hct_mg_l"]["max"]:
        pretraitements.append("déshuilage (hydrocarbures > 10 mg/L) — skill eaux_deshuilage")
    metaux_depasses = [p for p in conc
                       if p in SEUILS_RACCORDEMENT and p.endswith("_mg_l")
                       and conc[p] > SEUILS_RACCORDEMENT[p]["max"]]
    if metaux_depasses:
        pretraitements.append(
            "précipitation des métaux (" + ", ".join(sorted(metaux_depasses)) + ") — skill eaux_precipitation")
    if biodegradabilite and ratio_dco_dbo5 and ratio_dco_dbo5 > 4.0:
        pretraitements.append("traitement physico-chimique amont (effluent peu biodégradable)")
    if not pretraitements:
        pretraitements.append("aucun prétraitement spécifique requis selon les seuils usuels")

    warnings: List[str] = []
    if ph < 5.5 or ph > 9.5:
        warnings.append(f"pH {ph} hors plage usuelle de raccordement [5,5 ; 9,5] : neutralisation requise")
    if temperature_c > 30.0:
        warnings.append(f"température {temperature_c} degC > 30 degC : refroidissement requis avant rejet")

    return {
        "debit_m3_j": debit_m3_j,
        "ph": ph,
        "temperature_c": temperature_c,
        "concentrations_mg_l": conc,
        "charges_kg_j": charges_kg_j,
        "equivalent_habitant_eh": equivalent_habitant_eh,
        "ratio_dco_dbo5": ratio_dco_dbo5,
        "biodegradabilite": biodegradabilite,
        "ratio_cnp_100": ratio_cnp,
        "equilibre_cnp": equilibre_cnp,
        "pretraitements_recommandes": pretraitements,
        "warnings": warnings,
        "sources": [
            "EH = 60 g DBO5/j (directive 91/271/CEE dite DERU)",
            "Rapport DCO/DBO5 : abaque usuel de biodégradabilité (indicatif)",
            "Besoin biologique C/N/P = 100/5/1 en masse (boues activées)",
            SOURCE_SEUILS,
        ],
    }


# ------------------------------------------------- convention de déversement
def convention_rejet(debit_m3_j: float = 1000.0,
                     concentrations: Optional[Dict[str, Any]] = None,
                     ph: float = 7.0,
                     temperature_c: float = 20.0,
                     lqs_par_parametre: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Admissibilité d'un effluent industriel au réseau collectif : comparaison
    concentration par concentration aux seuils usuels de raccordement
    (SEUILS_RACCORDEMENT), surchargeables par la convention signée via
    ``lqs_par_parametre`` (ex. {"dco_mg_l": 5000} ou {"ph": [6.0, 10.0]}).

    Renvoie le verdict par paramètre, les dépassements (%), les flux (kg/j)
    vs flux limites, le verdict global et le facteur de dilution minimal.
    """
    if debit_m3_j <= 0:
        raise PretaitementError("debit_m3_j > 0 requis")
    if not 0.0 <= ph <= 14.0:
        raise PretaitementError("ph dans [0, 14] requis")
    conc = _valide_concentrations(concentrations or {})

    seuils: Dict[str, Dict[str, Any]] = {
        p: dict(s) for p, s in SEUILS_RACCORDEMENT.items()
    }
    for p, v in (lqs_par_parametre or {}).items():
        if isinstance(v, (list, tuple)) and len(v) == 2:
            seuils[p] = {"min": float(v[0]), "max": float(v[1]), "unite": seuils.get(p, {}).get("unite", "mg/L"),
                         "libelle": seuils.get(p, {}).get("libelle", p)}
        else:
            s = dict(seuils.get(p, {"unite": "mg/L", "libelle": p}))
            s["min"] = None
            s["max"] = float(v)
            seuils[p] = s

    # évalue pH et température même s'ils ne figurent pas dans concentrations
    evaluations: Dict[str, Dict[str, Any]] = {}
    valeurs = dict(conc)
    valeurs["ph"] = ph
    valeurs["temperature_c"] = temperature_c

    depassements: List[str] = []
    facteur_dilution_max = 1.0
    for p, s in seuils.items():
        if p not in valeurs:
            continue
        val = valeurs[p]
        entree: Dict[str, Any] = {"valeur": val, "unite": s["unite"], "libelle": s["libelle"]}
        statut = "ok"
        dep_pct = 0.0
        if s["max"] is not None and val > s["max"]:
            statut = "depassement_haut"
            dep_pct = round(100.0 * (val - s["max"]) / s["max"], 2)
            depassements.append(p)
            if p not in ("ph", "temperature_c"):
                facteur_dilution_max = max(facteur_dilution_max, val / s["max"])
        if s["min"] is not None and val < s["min"]:
            statut = "depassement_bas"
            dep_pct = round(100.0 * (s["min"] - val) / s["min"], 2)
            depassements.append(p)
        entree["seuil_min"] = s["min"]
        entree["seuil_max"] = s["max"]
        entree["statut"] = statut
        entree["depassement_pct"] = dep_pct
        if p.endswith("_mg_l") and s["max"] is not None:
            entree["charge_kg_j"] = round(debit_m3_j * val / 1000.0, 4)
            entree["flux_limite_kg_j"] = round(debit_m3_j * s["max"] / 1000.0, 4)
        evaluations[p] = entree

    sans_seuil = sorted(p for p in conc if p not in seuils)

    verdict = "admissible" if not depassements else "non_admissible"
    debit_dilution_m3_j = round(debit_m3_j * (facteur_dilution_max - 1.0), 2) if facteur_dilution_max > 1.0 else 0.0

    actions: List[str] = []
    if "ph" in depassements:
        actions.append("neutralisation (pH hors plage) — skill eaux_neutralisation")
    if "temperature_c" in depassements:
        actions.append("refroidissement (T > 30 degC)")
    if any(p in depassements for p in ("graisses_mg_l", "hct_mg_l")):
        actions.append("bac à graisse / déshuilage — skills eaux_bac_a_graisse, eaux_deshuilage")
    if any(p in depassements for p in ("dco_mg_l", "dbo5_mg_l", "mes_mg_l")):
        actions.append("traitement amont (physico-chimique et/ou biologique) avant rejet")
    if any(p.endswith("_mg_l") and p in depassements and p in SEUILS_RACCORDEMENT
           and SEUILS_RACCORDEMENT[p]["libelle"] in ("arsenic", "cadmium", "chrome total", "chrome VI",
                                                     "cuivre", "mercure", "nickel", "plomb", "zinc")
           for p in conc):
        actions.append("précipitation des métaux — skill eaux_precipitation")
    if facteur_dilution_max > 1.0:
        actions.append(f"dilution par eau claire : facteur {round(facteur_dilution_max, 3)} "
                       f"(soit {debit_dilution_m3_j} m3/j supplémentaires) ou prétraitement amont")

    return {
        "debit_m3_j": debit_m3_j,
        "ph": ph,
        "temperature_c": temperature_c,
        "seuils_appliques": {p: {"min": s["min"], "max": s["max"], "unite": s["unite"]}
                             for p, s in seuils.items() if p in valeurs or p in conc},
        "evaluations": evaluations,
        "parametres_sans_seuil": sans_seuil,
        "liste_depassements": sorted(set(depassements)),
        "verdict": verdict,
        "facteur_dilution_max": round(facteur_dilution_max, 4),
        "debit_dilution_m3_j": debit_dilution_m3_j,
        "actions_requises": actions or ["aucune — rejet admissible selon les seuils appliqués"],
        "sources": [SOURCE_SEUILS,
                    "Flux limite = seuil (mg/L) x débit (m3/j) / 1000 (kg/j)"],
        "warnings": ["Seuils indicatifs : la convention de déversement signée prime "
                     "(paramètre lqs_par_parametre)."],
    }


# ------------------------------------------------------------- bac à graisse
def bac_a_graisse(debit_l_s: float = 10.0,
                  temps_sejour_s: float = 300.0,
                  densite_graisse_g_l: float = 920.0,
                  temperature_c: float = 20.0,
                  fr: float = 1.0,
                  hauteur_m: float = 1.0,
                  largeur_m: float = 0.6) -> Dict[str, Any]:
    """
    Dimensionne un bac à graisse selon débit de pointe × temps de séjour
    (V = Q x t), complété par la taille nominale NF EN 1825-2
    (NS = Qs x fd x ft x fr ; fd selon densité des graisses, ft selon
    température, fr selon présence de détergents).

    Chambre de séparation >= max(Q x t, 40 x NS) L ; compartiment à boues
    >= 100 x NS L (EN 1825-1, indicatif). Dimensions proposées pour une
    hauteur et une largeur données.
    """
    if debit_l_s <= 0:
        raise PretaitementError("debit_l_s > 0 requis (débit de pointe en L/s)")
    if temps_sejour_s <= 0:
        raise PretaitementError("temps_sejour_s > 0 requis")
    if not 500.0 <= densite_graisse_g_l <= 1100.0:
        raise PretaitementError("densite_graisse_g_l dans [500, 1100] g/L requis")
    if fr <= 0:
        raise PretaitementError("fr (facteur détergents EN 1825-2) > 0 requis")
    if hauteur_m <= 0 or largeur_m <= 0:
        raise PretaitementError("hauteur_m et largeur_m > 0 requis")

    fd = 1.0 if densite_graisse_g_l <= SEUIL_DENSITE_FD_G_L else 2.0
    ft = 1.0 if temperature_c < SEUIL_TEMPERATURE_FT_C else 1.3
    ns = debit_l_s * fd * ft * fr  # taille nominale EN 1825-2

    volume_utile_l = debit_l_s * temps_sejour_s          # Q x t
    volume_min_en1825_l = 40.0 * ns                      # EN 1825-1 (indicatif)
    volume_chambre_l = max(volume_utile_l, volume_min_en1825_l)
    volume_boues_l = 100.0 * ns                          # compartiment à boues (indicatif)
    volume_total_l = volume_chambre_l + volume_boues_l

    surface_m2 = volume_chambre_l / 1000.0 / hauteur_m
    longueur_m = surface_m2 / largeur_m

    warnings: List[str] = []
    if temps_sejour_s < 180.0:
        warnings.append("temps de séjour < 180 s : insuffisant pour la séparation des graisses (usuel >= 180-300 s)")
    if largeur_m < 0.6:
        warnings.append("largeur < 0,6 m : accès entretien difficile")
    if longueur_m / hauteur_m < 2.0:
        warnings.append("rapport longueur/hauteur < 2 : écoulement court-circuité, augmenter la longueur")
    if temperature_c >= SEUIL_TEMPERATURE_FT_C:
        warnings.append("eaux >= 50 degC : facteur ft = 1,3 appliqué (EN 1825-2), prévoir refroidissement amont")

    return {
        "debit_l_s": debit_l_s,
        "debit_m3_h": round(debit_l_s * 3.6, 3),
        "temps_sejour_s": temps_sejour_s,
        "facteurs_en1825": {"fd": fd, "ft": ft, "fr": fr},
        "taille_nominale_ns": round(ns, 3),
        "volume_chambre_l": round(volume_chambre_l, 1),
        "volume_chambre_m3": round(volume_chambre_l / 1000.0, 4),
        "volume_utile_qt_l": round(volume_utile_l, 1),
        "volume_min_en1825_l": round(volume_min_en1825_l, 1),
        "volume_boues_l": round(volume_boues_l, 1),
        "volume_total_l": round(volume_total_l, 1),
        "volume_total_m3": round(volume_total_l / 1000.0, 4),
        "geometrie": {"hauteur_m": hauteur_m, "largeur_m": largeur_m,
                      "surface_m2": round(surface_m2, 3), "longueur_m": round(longueur_m, 3),
                      "rapport_longueur_hauteur": round(longueur_m / hauteur_m, 2)},
        "frequence_vidange_indicative_j": 30,
        "warnings": warnings,
        "sources": ["NF EN 1825-1/-2 (bac à graisse : NS = Qs x fd x ft x fr ; volume utile >= 40 x NS L, "
                     "compartiment à boues >= 100 x NS L — indicatif)",
                     "Dimensionnement principal : V = Q(L/s) x temps de séjour (s)"],
    }


# -------------------------------------------------------------- déshuilage
def deshuilage(debit_m3_h: float = 100.0,
               diametre_goutte_m: float = 0.00015,
               densite_huile_g_l: float = 850.0,
               temperature_c: float = 20.0,
               hauteur_m: float = 1.8,
               marge_pct: float = 50.0,
               largeur_m: float = 2.4,
               type_deshuilage: str = "api") -> Dict[str, Any]:
    """
    Dimensionne un déshuileur (séparateur eau-huile) par la vitesse de montée
    de Stokes des gouttelettes d'huile : v = g (rho_eau - rho_huile) d^2 / (18 mu).

    Surface requise S = Q / v_design avec v_design = v_stokes / (1 + marge/100).
    Type 'api' : cuve simple (critères API 421 : vitesse horizontale <= 0,0152 m/s
    et <= 15 x v_stokes, profondeur 0,9-2,4 m). Type 'cpi' : plaques inclinées à
    60 deg, surface de cuve = S x cos(60 deg) (indicatif, valider constructeur).
    """
    if debit_m3_h <= 0:
        raise PretaitementError("debit_m3_h > 0 requis")
    if not 1e-6 <= diametre_goutte_m <= 1e-3:
        raise PretaitementError("diametre_goutte_m dans [1e-6, 1e-3] m requis (1 µm - 1 mm)")
    if not 500.0 <= densite_huile_g_l <= 995.0:
        raise PretaitementError("densite_huile_g_l dans [500, 995] g/L requis (huile < eau)")
    if not -10.0 <= temperature_c <= 60.0:
        raise PretaitementError("temperature_c dans [-10, 60] degC requis")
    if hauteur_m <= 0 or largeur_m <= 0:
        raise PretaitementError("hauteur_m et largeur_m > 0 requis")
    if marge_pct < 0:
        raise PretaitementError("marge_pct >= 0 requis")
    t = type_deshuilage.strip().lower()
    if t not in ("api", "cpi"):
        raise PretaitementError("type_deshuilage dans {'api', 'cpi'}")

    mu = _viscosite_eau_pa_s(temperature_c)
    rho_eau = _masse_volumique_eau_kg_m3(temperature_c)
    rho_huile = densite_huile_g_l  # 1 g/L = 1 kg/m3

    v_stokes = GRAVITE_M_S2 * (rho_eau - rho_huile) * diametre_goutte_m ** 2 / (18.0 * mu)
    reynolds = rho_eau * v_stokes * diametre_goutte_m / mu
    v_design = v_stokes / (1.0 + marge_pct / 100.0)
    q_m3_s = debit_m3_h / 3600.0

    surface_requise_m2 = q_m3_s / v_design
    if t == "cpi":
        surface_cuve_m2 = surface_requise_m2 * math.cos(math.radians(60.0))
    else:
        surface_cuve_m2 = surface_requise_m2

    volume_m3 = surface_cuve_m2 * hauteur_m

    # critère API 421 : vitesse horizontale <= 0,0152 m/s (3 ft/min) et <= 15 x v_stokes
    v_h_max = min(0.0152, 15.0 * v_stokes)
    largeur_min_m = q_m3_s / (hauteur_m * v_h_max)
    largeur_eff_m = max(largeur_m, largeur_min_m)
    longueur_m = surface_cuve_m2 / largeur_eff_m
    v_h = q_m3_s / (largeur_eff_m * hauteur_m)

    warnings: List[str] = []
    if reynolds >= 1.0:
        warnings.append(f"Re = {reynolds:.2f} >= 1 : loi de Stokes hors validité, résultat indicatif")
    if v_h > v_h_max:
        warnings.append("vitesse horizontale > critère API 421")
    if longueur_m / hauteur_m < 3.0:
        warnings.append("rapport longueur/hauteur < 3 (API 421 recommande L/h >= 3)")
    if t == "cpi":
        warnings.append("CPI : surface de cuve = S x cos(60 deg), indicatif — valider avec le constructeur")
    if not 0.9 <= hauteur_m <= 2.4:
        warnings.append("hauteur hors plage usuelle API 421 [0,9 ; 2,4] m")

    return {
        "type_deshuilage": t,
        "debit_m3_h": debit_m3_h,
        "diametre_goutte_m": diametre_goutte_m,
        "densite_huile_g_l": densite_huile_g_l,
        "temperature_c": temperature_c,
        "viscosite_eau_pa_s": round(mu, 8),
        "masse_volumique_eau_kg_m3": round(rho_eau, 3),
        "vitesse_stokes_m_s": round(v_stokes, 8),
        "reynolds_goutte": round(reynolds, 4),
        "marge_pct": marge_pct,
        "vitesse_design_m_s": round(v_design, 8),
        "surface_requise_m2": round(surface_requise_m2, 3),
        "volume_m3": round(volume_m3, 3),
        "geometrie": {"hauteur_m": hauteur_m, "largeur_m": round(largeur_eff_m, 3),
                      "longueur_m": round(longueur_m, 3), "surface_cuve_m2": round(surface_cuve_m2, 3),
                      "rapport_longueur_hauteur": round(longueur_m / hauteur_m, 2)},
        "vitesse_horizontale_m_s": round(v_h, 5),
        "vitesse_horizontale_max_m_s": round(v_h_max, 5),
        "ok_vitesse_horizontale": v_h <= v_h_max,
        "warnings": warnings,
        "sources": ["Loi de Stokes : v = g (rho_eau - rho_huile) d^2 / (18 mu)",
                     "API 421 (séparateur eau-huile) : v_horiz <= 0,0152 m/s et <= 15 x v_stokes, "
                     "profondeur 0,9-2,4 m, L/h >= 3",
                     "CPI : plaques inclinées 60 deg, surface projetée = surface cuve / cos(60 deg)"],
    }


# ---------------------------------------------------------------- tamisage
def tamisage(debit_m3_h: float = 100.0,
             ouverture_m: float = 0.006,
             epaisseur_barreau_m: float = 0.005,
             vitesse_max_m_s: float = 0.9,
             largeur_m: float = 0.5,
             inclinaison_deg: float = 90.0,
             beta: float = 2.42) -> Dict[str, Any]:
    """
    Dimensionne un dégrilleur/tamis fixe : surface utile S = Q / (v_max x taux de
    vide), taux de vide = ouverture / (ouverture + épaisseur barreau), nombre de
    barreaux, hauteur d'eau et perte de charge de Kirschmer :
    dh = beta x (e/b)^(4/3) x sin(inclinaison) x v^2 / (2 g).

    Ouvertures usuelles : 20-40 mm (dégrillage grossier), 1-6 mm (tamisage fin).
    """
    if debit_m3_h <= 0:
        raise PretaitementError("debit_m3_h > 0 requis")
    if not 1e-4 <= ouverture_m <= 0.1:
        raise PretaitementError("ouverture_m dans [0,1 mm ; 100 mm] requis")
    if epaisseur_barreau_m <= 0:
        raise PretaitementError("epaisseur_barreau_m > 0 requis")
    if not 0.1 <= vitesse_max_m_s <= 3.0:
        raise PretaitementError("vitesse_max_m_s dans [0,1 ; 3] m/s requis (usuel <= 0,9-1,2 m/s)")
    if largeur_m <= 0:
        raise PretaitementError("largeur_m > 0 requis")
    if not 0.0 < inclinaison_deg <= 90.0:
        raise PretaitementError("inclinaison_deg dans ]0, 90] requis")
    if beta <= 0:
        raise PretaitementError("beta (forme des barreaux, Kirschmer) > 0 requis")

    q_m3_s = debit_m3_h / 3600.0
    taux_vide = ouverture_m / (ouverture_m + epaisseur_barreau_m)
    surface_m2 = q_m3_s / (vitesse_max_m_s * taux_vide)   # surface géométrique (à l'eau)
    hauteur_eau_m = surface_m2 / largeur_m
    pas_m = ouverture_m + epaisseur_barreau_m
    nombre_barreaux = int(largeur_m / pas_m)

    dh = (beta * (epaisseur_barreau_m / ouverture_m) ** (4.0 / 3.0)
          * math.sin(math.radians(inclinaison_deg))
          * vitesse_max_m_s ** 2 / (2.0 * GRAVITE_M_S2))

    warnings: List[str] = []
    if hauteur_eau_m > 1.5:
        warnings.append(f"hauteur d'eau {hauteur_eau_m:.2f} m > 1,5 m : augmenter la largeur du chenal")
    if nombre_barreaux < 3:
        warnings.append("peu de barreaux : vérifier la largeur du chenal vs le pas")
    if ouverture_m > 0.04:
        warnings.append("ouverture > 40 mm : dégrillage très grossier, compléter par un tamisage fin si besoin")

    return {
        "debit_m3_h": debit_m3_h,
        "ouverture_m": ouverture_m,
        "ouverture_mm": round(ouverture_m * 1000.0, 2),
        "epaisseur_barreau_m": epaisseur_barreau_m,
        "taux_vide": round(taux_vide, 4),
        "vitesse_max_m_s": vitesse_max_m_s,
        "surface_utile_m2": round(surface_m2, 4),
        "largeur_m": largeur_m,
        "hauteur_eau_m": round(hauteur_eau_m, 4),
        "pas_barreaux_m": round(pas_m, 5),
        "nombre_barreaux": nombre_barreaux,
        "perte_charge_m": round(dh, 5),
        "perte_charge_mm": round(dh * 1000.0, 2),
        "inclinaison_deg": inclinaison_deg,
        "beta_kirschmer": beta,
        "warnings": warnings,
        "sources": ["Kirschmer : dh = beta x (e/b)^(4/3) x sin(alpha) x v^2/(2g) "
                    "(beta = 2,42 barreaux rectangulaires)",
                    "Surface utile : S = Q / (v_max x taux de vide), taux de vide = b/(b+e)"],
    }
