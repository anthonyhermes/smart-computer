"""HSE des procédés eau (chantier C38, lot 9x) : ATEX biogaz, ICPE, stockage
dangereux (SEVESO) et résumés de fiches de données de sécurité (FDS).

Module 100 % local et déterministe (stdlib uniquement, aucun appel LLM dans
les calculs métier) :

- ``GAZ_ATEX``            : propriétés d'inflammabilité des gaz usuels des
                            procédés eau (biogaz, méthane, H2S...) ;
- ``atex_zonage``         : zonage ATEX préliminaire (zones 0/1/2) par la
                            méthode simplifiée de la norme NF EN 60079-10-1
                            (volume hypothétique Vz), catégorie de matériel
                            requise et mesures DRPCE associées ;
- ``RUBRIQUES_ICPE``      : rubriques ICPE clés d'un site STEP / méthanisation
                            (2752, 2781, 2910, 1530, 4510, 4511...) avec
                            régimes et seuils ;
- ``icpe_rubriques``      : classement d'un site à partir de ses paramètres ;
- ``SEVESO_SEUILS``       : seuils bas/haut (directive Seveso III, annexe I)
                            et règle de cumul ;
- ``stockage_dangereux``  : classement SEVESO d'un stockage, rétention
                            réglementaire, distances et séparations
                            d'incompatibles, vérification de conformité ;
- ``PRODUITS_FDS``        : référentiel FDS embarqué des produits usuels du
                            traitement des eaux (CLP : pictogrammes, mentions H,
                            phrases P, stockage, EPI, premiers secours) ;
- ``fds_resume``          : résumé structuré (16 sections) d'une FDS.

⚠️ ATTENTION : toutes les valeurs sont INDICATIVES (abaques et seuils usuels
embarqués). Le zonage ATEX définitif, le DRPCE, le classement ICPE/SEVESO et
la FDS officielle du fournisseur restent du ressort de l'employeur, d'un
bureau d'études compétent et des textes en vigueur au jour de l'étude. Ce
module produit des fiches traçables, PAS des validations réglementaires.

Compatibilité : Python 3.12+.
"""

from __future__ import annotations

import math
import unicodedata
from typing import Any, Dict, List, Optional, Tuple


class HseError(Exception):
    """Erreur du domaine HSE (gaz/produit/rubrique inconnu, paramètres invalides)."""


# ---------------------------------------------------------------------------
# Sources et révisions des tables embarquées
# ---------------------------------------------------------------------------

SOURCES = {
    "atex": ("NF EN 60079-10-1 (méthode simplifiée du volume hypothétique Vz), "
             "guide INRS ED 945 / guide méthanisation INERIS — révision usuelle 2024"),
    "icpe": ("Nomenclature des installations classées (arrêté du 26/12/1997 modifié, "
             "rubriques 2752, 2781, 2910, 1530, 4510, 4511) — seuils indicatifs, "
             "vérifier la version consolidée en vigueur"),
    "seveso": ("Directive Seveso III (2012/18/UE) transposée — annexe I du code de "
               "l'environnement (seuils bas/haut et règle de cumul), décret "
               "n° 2014-1576 modifié — seuils indicatifs"),
    "fds": ("Règlement (UE) 2020/878 modifiant le règlement CLP (CE) n° 1272/2008 "
            "— données CLP usuelles des fournisseurs, fiches ECHA — révision usuelle 2024"),
    "stockage": ("Arrêtés ministériels de prescriptions générales ICPE (rétention : "
                 "100 % du plus grand réservoir ou 50 % du volume total) — indicatif"),
}

_AVERTISSEMENT = (
    "Résultat indicatif (niveau de confiance 2) : à vérifier contre les textes en "
    "vigueur et par un bureau d'études / organisme compétent (zonage ATEX définitif, "
    "DRPCE, classement ICPE/SEVESO, FDS officielle du fournisseur)."
)


# ---------------------------------------------------------------------------
# 1. ATEX — gaz inflammables et propriétés d'explosivité
# ---------------------------------------------------------------------------

# lie_pct / lse_pct : limites inférieure/supérieure d'explosivité (% vol dans l'air)
# tai_c : température d'auto-inflammation (°C) ; groupe : IIA/IIB (EN 60079-0)
GAZ_ATEX: Dict[str, Dict[str, Any]] = {
    "biogaz": {
        "libelle": "Biogaz de méthanisation (≈ 60 % CH4, 40 % CO2, traces H2S)",
        "lie_pct": 5.0, "lse_pct": 15.0, "tai_c": 537.0, "groupe": "IIA",
        "densite_air": 0.9, "note": "le CO2 est inerte ; on retient les propriétés du CH4",
    },
    "methane": {
        "libelle": "Méthane CH4", "lie_pct": 5.0, "lse_pct": 15.0,
        "tai_c": 537.0, "groupe": "IIA", "densite_air": 0.55,
        "note": "gaz naturel / tête de digesteur",
    },
    "h2s": {
        "libelle": "Sulfure d'hydrogène H2S",
        "lie_pct": 4.0, "lse_pct": 46.0, "tai_c": 260.0, "groupe": "IIA",
        "densite_air": 1.19,
        "note": "trace dans le biogaz — toxique aigu (H330) en plus du risque ATEX",
    },
    "propane": {
        "libelle": "Propane C3H8 (stockage GPL)", "lie_pct": 2.0, "lse_pct": 9.5,
        "tai_c": 470.0, "groupe": "IIA", "densite_air": 1.55, "note": "",
    },
    "hydrogene": {
        "libelle": "Hydrogène H2", "lie_pct": 4.0, "lse_pct": 75.0,
        "tai_c": 500.0, "groupe": "IIC", "densite_air": 0.07,
        "note": "groupe IIC : matériels plus exigeants",
    },
}

ALIAS_GAZ: Dict[str, str] = {
    "ch4": "methane", "gaz_naturel": "methane", "biogaz_estation": "biogaz",
    "sulfure_d_hydrogene": "h2s", "sulfure_dhydrogene": "h2s",
    "c3h8": "propane", "gpl": "propane",
    "h2": "hydrogene",
}

# Facteur de sécurité k de la méthode simplifiée EN 60079-10-1 selon le degré
# de dégagement : continu -> zone 0, premier degré -> zone 1, second degré -> zone 2
DEGRE_ZONE: Dict[str, Tuple[str, float]] = {
    "continu": ("zone_0", 0.25),
    "premier_degre": ("zone_1", 0.5),
    "second_degre": ("zone_2", 1.0),
}

# Catégorie de matériel ATEX requise selon la zone (directive 2014/34/UE)
CATEGORIE_MATERIEL: Dict[str, str] = {
    "zone_0": "1G (catégorie 1, zone 0)",
    "zone_1": "2G (catégorie 2, zone 1)",
    "zone_2": "3G (catégorie 3, zone 2) — 2G accepté",
}

# Équipements usuels d'un site STEP/méthanisation avec leur scénario de
# dégagement typique (à affiner lors de l'étude de zonage sur site)
EQUIPEMENTS_ATEX: Dict[str, Dict[str, Any]] = {
    "digesteur": {
        "libelle": "Digesteur anaérobie (volume gazeux)",
        "gaz_defaut": "biogaz", "degre_defaut": "continu",
        "note": "l'intérieur du digesteur au-dessus du liquide est en zone 0",
    },
    "postcombustion": {
        "libelle": "Torchère / post-combustion biogaz",
        "gaz_defaut": "biogaz", "degre_defaut": "premier_degre",
        "note": "soupape et raccords : zone 1 autour des points de dégagement",
    },
    "local_technique_biogaz": {
        "libelle": "Local technique biogaz (surpresseur, séchage)",
        "gaz_defaut": "biogaz", "degre_defaut": "second_degre",
        "note": "zone 2 si ventilation permanente assurée",
    },
    "local_stockage_h2s": {
        "libelle": "Local à risque H2S (dégagement de boues anaérobies)",
        "gaz_defaut": "h2s", "degre_defaut": "premier_degre",
        "note": "H2S : toxique aigu — détecteurs gaz basse et haute alarmes",
    },
}


def _normaliser(texte: str) -> str:
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode("ascii")
    return t.strip().lower().replace("'", "").replace(" ", "_").replace("-", "_").replace("/", "_")


def normaliser_gaz(gaz: str) -> str:
    n = _normaliser(gaz)
    g = ALIAS_GAZ.get(n, n)
    if g not in GAZ_ATEX:
        raise HseError(f"gaz inconnu : {gaz!r} (attendu : {', '.join(GAZ_ATEX)})")
    return g


def atex_zonage(gaz: str = "biogaz", equipement: str = "digesteur",
                degre_degagement: str = "",
                debit_fuite_nm3_h: float = 0.5,
                volume_local_m3: float = 100.0,
                debit_ventilation_m3_h: float = 600.0) -> Dict[str, Any]:
    """Zonage ATEX préliminaire d'un équipement (méthode simplifiée EN 60079-10-1).

    Paramètres :
    - ``gaz`` : biogaz | methane | h2s | propane | hydrogene ;
    - ``equipement`` : digesteur | postcombustion | local_technique_biogaz |
      local_stockage_h2s (définit gaz/dégagement par défaut) ;
    - ``degre_degagement`` : continu | premier_degre | second_degre
      (sinon celui de l'équipement) ;
    - ``debit_fuite_nm3_h`` : débit de fuite estimé du gaz inflammable (Nm³/h) ;
    - ``volume_local_m3`` : volume du local (m³) ;
    - ``debit_ventilation_m3_h`` : débit de ventilation mécanique (m³/h).

    Retourne la zone (0/1/2), le volume hypothétique Vz (m³), une extension
    estimée (m), la catégorie de matériel requise et les mesures DRPCE.
    """
    g = normaliser_gaz(gaz)
    props = GAZ_ATEX[g]
    eq_n = _normaliser(equipement) if equipement else ""
    if eq_n and eq_n not in EQUIPEMENTS_ATEX:
        raise HseError(
            f"équipement inconnu : {equipement!r} "
            f"(attendu : {', '.join(EQUIPEMENTS_ATEX)})")
    eq = EQUIPEMENTS_ATEX.get(eq_n, {})
    degre = _normaliser(degre_degagement) if degre_degagement else eq.get("degre_defaut", "second_degre")
    if degre not in DEGRE_ZONE:
        raise HseError(
            f"degré de dégagement inconnu : {degre_degagement!r} "
            "(attendu : continu | premier_degre | second_degre)")
    if debit_fuite_nm3_h <= 0:
        raise HseError("debit_fuite_nm3_h > 0 requis")
    if volume_local_m3 <= 0:
        raise HseError("volume_local_m3 > 0 requis")
    if debit_ventilation_m3_h < 0:
        raise HseError("debit_ventilation_m3_h >= 0 requis")

    zone, k = DEGRE_ZONE[degre]
    lie_frac = props["lie_pct"] / 100.0
    # débit de fuite ramené aux conditions du local (m³/s)
    q_fuite_m3_s = debit_fuite_nm3_h / 3600.0
    if debit_ventilation_m3_h <= 0:
        raise HseError(
            "ventilation nulle : volume hypothétique infini — ventilation "
            "permanente requise en local ATEX (ou déclassement impossible)")
    c = debit_ventilation_m3_h / 3600.0 / volume_local_m3  # renouvellements/s
    # Volume hypothétique Vz (m³) — méthode simplifiée, T ~ 293 K
    vz = q_fuite_m3_s / (k * c * lie_frac)
    # extension estimée : sphère de volume Vz
    extension_m = (3.0 * vz / (4.0 * math.pi)) ** (1.0 / 3.0)
    # taux de renouvellement (h⁻¹) pour info
    renouvellement_h = debit_ventilation_m3_h / volume_local_m3

    mesures = [
        "ventilation permanente du local avec contrôle de débit et alarme",
        "détecteurs de gaz inflammable (% LIE) asservis : arrêt source + alarme "
        "à 10 % LIE, évacuation/arrêt procédé à 20-25 % LIE",
        f"matériel électrique certifié ATEX {CATEGORIE_MATERIEL[zone]}",
        "liaison équipotentielle et mise à la terre des masses métalliques",
        "interdiction des flammes nues et des travaux par point chaud sans "
        "permis de feu (PPSPS / plan de prévention)",
        "signalisation des zones ATEX à l'entrée des locaux",
        "vérification initiale puis périodique des installations (organisme agréé)",
        "formation du personnel et consignes écrites intégrées au DRPCE",
    ]
    if g == "h2s":
        mesures.append(
            "détecteurs H2S toxique (ppm) avec alarmes basse/haute en plus des "
            "% LIE — H2S anesthésique olfactif à forte concentration")

    return {
        "gaz": g,
        "gaz_libelle": props["libelle"],
        "lie_pct_vol": props["lie_pct"],
        "lse_pct_vol": props["lse_pct"],
        "tai_c": props["tai_c"],
        "groupe_gaz": props["groupe"],
        "equipement": eq_n or "personnalise",
        "equipement_libelle": eq.get("libelle", "équipement renseigné manuellement"),
        "degre_degagement": degre,
        "zone": zone,
        "categorie_materiel": CATEGORIE_MATERIEL[zone],
        "debit_fuite_nm3_h": debit_fuite_nm3_h,
        "volume_local_m3": volume_local_m3,
        "debit_ventilation_m3_h": debit_ventilation_m3_h,
        "renouvellement_air_h": round(renouvellement_h, 2),
        "vz_m3": round(vz, 3),
        "extension_estimee_m": round(extension_m, 2),
        "mesures_drpce": mesures,
        "unites": {"vz": "m3", "extension": "m", "debits": "Nm3/h ou m3/h",
                   "lie_lse": "% vol", "tai": "°C"},
        "avertissement": _AVERTISSEMENT,
        "sources": SOURCES["atex"],
    }


# ---------------------------------------------------------------------------
# 2. ICPE — rubriques clés d'un site STEP / méthanisation
# ---------------------------------------------------------------------------

# regime : "A" = autorisation, "DC" = déclaration avec contrôle périodique,
# "D" = déclaration simple, "NC" = non classée
RUBRIQUES_ICPE: Dict[str, Dict[str, Any]] = {
    "2752": {
        "titre": "Stations d'épuration d'eaux résiduaires (urbaines ou industrielles)",
        "unite": "EH (équivalent-habitant, 60 g DBO5/j)",
        "seuils": [("A", 100000, "capacité > 100 000 EH (6 000 kg DBO5/j)"),
                   ("DC", 10000, "capacité > 10 000 EH et ≤ 100 000 EH")],
        "plancher": (2000, "en dessous de 2 000 EH : hors nomenclature (NC)"),
        "note": "STEP avec prétraitement et/ou méthanisation des boues",
    },
    "2781": {
        "titre": "Méthanisation de déchets non dangereux ou matières végétales brutes",
        "unite": "t/j de matières traitées",
        "seuils": [("A", 100.0, "quantité de matières traitées > 100 t/j"),
                   ("DC", 0.0, "autres installations de méthanisation (≤ 100 t/j)")],
        "note": "biogaz produit valorisé en cogénération (voir 2910) ou torchère",
    },
    "2910": {
        "titre": "Installations de combustion (chaudière, moteur, torchère biogaz)",
        "unite": "MW (puissance thermique maximale)",
        "seuils": [("A", 20.0, "puissance ≥ 20 MW (2910-A)"),
                   ("DC", 2.0, "puissance ≥ 2 MW et < 20 MW (2910-B)")],
        "plancher": (2.0, "en dessous de 2 MW : hors nomenclature (NC)"),
        "note": "la combustion de biogaz relève de la rubrique 2910",
    },
    "1530": {
        "titre": "Stockage en réservoirs aériens de liquides inflammables (cat. 1 à 3)",
        "unite": "m3 (capacité totale)",
        "seuils": [("A", 10000.0, "capacité totale ≥ 10 000 m3"),
                   ("DC", 100.0, "capacité totale ≥ 100 m3 et < 10 000 m3")],
        "note": "fioul, essences — seuils indicatifs selon catégorie de liquide",
    },
    "4510": {
        "titre": "Substances très toxiques pour les organismes aquatiques "
                 "(H400/H410, catégories aiguë 1 et/ou chronique 1)",
        "unite": "t",
        "seuils": [("A", 200.0, "quantité ≥ 200 t"),
                   ("DC", 100.0, "quantité ≥ 100 t et < 200 t")],
        "note": "ex. hypochlorite de sodium concentré (NaOCl)",
    },
    "4511": {
        "titre": "Substances toxiques pour les organismes aquatiques "
                 "(H411, catégorie chronique 2)",
        "unite": "t",
        "seuils": [("A", 500.0, "quantité ≥ 500 t"),
                   ("DC", 100.0, "quantité ≥ 100 t et < 500 t")],
        "note": "certains coagulants et réactifs classés H411",
    },
}


def _regime_rubrique(rubrique: Dict[str, Any], valeur: float) -> Tuple[str, str]:
    """Régime (A/DC/D/NC) d'une rubrique pour une valeur donnée + libellé du seuil franchi."""
    plancher = rubrique.get("plancher")
    if plancher and valeur <= plancher[0]:
        return "NC", plancher[1]
    for regime, seuil, libelle in rubrique["seuils"]:
        if valeur > seuil:
            return regime, libelle
    # valeur au-dessus du plancher mais sous le premier seuil haut : plus bas régime
    dernier = rubrique["seuils"][-1]
    return dernier[0], dernier[2]


def icpe_rubriques(capacite_step_eh: float = 0.0,
                   methanisation_t_j: float = 0.0,
                   combustion_mw: float = 0.0,
                   stockage_inflammables_m3: float = 0.0,
                   stockage_h400_t: float = 0.0,
                   stockage_h411_t: float = 0.0) -> Dict[str, Any]:
    """Classement ICPE d'un site STEP / méthanisation à partir de ses paramètres.

    Tous les débits/capacités à 0 = activité absente du site.
    Retourne la liste des rubriques applicables avec régime et le régime
    global du site (le plus sévère).
    """
    entrees = [
        ("2752", capacite_step_eh, "capacite_step_eh"),
        ("2781", methanisation_t_j, "methanisation_t_j"),
        ("2910", combustion_mw, "combustion_mw"),
        ("1530", stockage_inflammables_m3, "stockage_inflammables_m3"),
        ("4510", stockage_h400_t, "stockage_h400_t"),
        ("4511", stockage_h411_t, "stockage_h411_t"),
    ]
    ordre = {"A": 3, "DC": 2, "D": 1, "NC": 0}
    rubriques: List[Dict[str, Any]] = []
    for num, valeur, param in entrees:
        if valeur <= 0:
            continue
        rub = RUBRIQUES_ICPE[num]
        regime, libelle = _regime_rubrique(rub, valeur)
        if regime == "NC":
            continue  # sous le plancher de la nomenclature : rubrique non applicable
        rubriques.append({
            "rubrique": num,
            "titre": rub["titre"],
            "valeur": valeur,
            "unite": rub["unite"],
            "parametre": param,
            "regime": regime,
            "seuil_franchi": libelle,
            "note": rub.get("note", ""),
        })
    rubriques.sort(key=lambda r: -ordre[r["regime"]])
    regime_global = rubriques[0]["regime"] if rubriques else "NC"
    return {
        "rubriques": rubriques,
        "regime_global_site": regime_global,
        "regime_global_libelle": {
            "A": "Autorisation (préfectoral)",
            "DC": "Déclaration avec contrôle périodique",
            "D": "Déclaration simple",
            "NC": "Non classée (hors nomenclature)",
        }[regime_global],
        "avertissement": _AVERTISSEMENT + " Seuils indicatifs : vérifier la nomenclature en vigueur.",
        "sources": SOURCES["icpe"],
    }


# ---------------------------------------------------------------------------
# 3. Stockage de produits dangereux — SEVESO, rétention, séparations
# ---------------------------------------------------------------------------

# Seuils Seveso III (annexe I) : familles et substances nommées usuelles.
# "bas" / "haut" en tonnes ; substances nommées prioritaires sur les familles.
SEVESO_SEUILS: Dict[str, Dict[str, Any]] = {
    "E1": {"libelle": "Dangereux pour l'environnement aquatique, cat. aiguë 1 / chronique 1 (H400, H410)",
           "bas_t": 100.0, "haut_t": 200.0},
    "E2": {"libelle": "Dangereux pour l'environnement aquatique, cat. chronique 2 (H411)",
           "bas_t": 200.0, "haut_t": 500.0},
    "P3a": {"libelle": "Gaz inflammables de catégorie 1 (H220, ex. biogaz/méthane stocké)",
            "bas_t": 50.0, "haut_t": 200.0},
    "O1": {"libelle": "Comburants cat. 1 (H271, ex. peroxyde concentré, dioxyde de chlore)",
           "bas_t": 50.0, "haut_t": 200.0},
    "methanol": {"libelle": "Méthanol (substance nommée, CAS 67-56-1)",
                 "bas_t": 500.0, "haut_t": 5000.0},
    "chlore": {"libelle": "Chlore (substance nommée, CAS 7782-50-5)",
               "bas_t": 10.0, "haut_t": 25.0},
    "oxygene": {"libelle": "Oxygène (substance nommée, CAS 7782-44-7)",
                "bas_t": 200.0, "haut_t": 2000.0},
}

# Familles Seveso d'appartenance des produits du référentiel FDS
SEVESO_FAMILLE_PRODUIT: Dict[str, Optional[str]] = {
    "naocl": "E1", "cl2": "chlore", "methanol": "methanol", "oxygene": "oxygene",
    "clo2": "O1", "h2o2": "O1", "fecl3": None, "naoh": None, "h2so4": None,
    "hcl": None, "chaux": None, "h3po4": None, "polymere": None, "al2so4": None,
    "biogaz": "P3a",
}

# Classes d'incompatibilité de stockage (séparation physique obligatoire)
INCOMPATIBILITES_STOCKAGE: List[Tuple[str, str, str]] = [
    ("oxydant", "combustible/reducteur",
     "oxydants (NaOCl, H2O2, ClO2, O2) à séparer des réducteurs et combustibles"),
    ("acide", "base", "acides forts (H2SO4, HCl, H3PO4) à séparer des bases (NaOH, chaux)"),
    ("javel", "acide", "NaOCl + acide -> dégagement de chlore Cl2 toxique (EUH031)"),
    ("oxydant", "acide", "oxydants + acides concentrés : réactions violentes possibles"),
]

CLASSE_STOCKAGE_PRODUIT: Dict[str, str] = {
    "naocl": "oxydant (javel)", "cl2": "oxydant/toxique", "clo2": "oxydant",
    "h2o2": "oxydant", "oxygene": "oxydant", "methanol": "inflammable",
    "h2so4": "acide", "hcl": "acide", "h3po4": "acide",
    "naoh": "base", "chaux": "base",
    "fecl3": "acide (corrosif)", "al2so4": "acide (corrosif)", "polymere": "autre",
    "biogaz": "gaz inflammable",
}


def _parse_stockage(produits: str) -> List[Tuple[str, float]]:
    """Parse 'fecl3=500,naocl=2000' -> [('fecl3', 500.0), ...] (tonnes)."""
    res: List[Tuple[str, float]] = []
    for item in str(produits).split(","):
        item = item.strip()
        if not item:
            continue
        if "=" not in item:
            raise HseError(f"item de stockage invalide : {item!r} (format attendu : produit=tonnes)")
        nom, qte = item.rsplit("=", 1)
        n = _normaliser(nom)
        p = ALIAS_PRODUITS_FDS.get(n, n)
        if p not in PRODUITS_FDS and p not in ("biogaz",):
            raise HseError(f"produit inconnu : {nom!r} (attendu : {', '.join(sorted(PRODUITS_FDS))}, biogaz)")
        try:
            q = float(qte)
        except ValueError:
            raise HseError(f"quantité invalide : {qte!r} (tonnes attendues)")
        if q <= 0:
            raise HseError("quantités > 0 requises")
        res.append((p, q))
    if not res:
        raise HseError("liste de produits vide (format : 'fecl3=500,naocl=2000')")
    return res


def _seveso_cumul(stock: List[Tuple[str, float]]) -> Dict[str, Any]:
    """Règle de cumul Seveso : somme des q_i/Q_i par famille et substances nommées."""
    cumuls: Dict[str, Dict[str, Any]] = {}
    for produit, qte_t in stock:
        famille = SEVESO_FAMILLE_PRODUIT.get(produit)
        if not famille:
            continue
        s = SEVESO_SEUILS[famille]
        entree = cumuls.setdefault(famille, {
            "libelle": s["libelle"], "quantite_totale_t": 0.0,
            "seuil_bas_t": s["bas_t"], "seuil_haut_t": s["haut_t"],
            "produits": [],
        })
        entree["quantite_totale_t"] += qte_t
        entree["produits"].append(f"{produit}={qte_t:g} t")
    somme_bas = 0.0
    somme_haut = 0.0
    details = []
    for famille, e in cumuls.items():
        q = e["quantite_totale_t"]
        somme_bas += q / e["seuil_bas_t"]
        somme_haut += q / e["seuil_haut_t"]
        details.append({
            "famille": famille,
            "libelle": e["libelle"],
            "quantite_totale_t": round(q, 3),
            "seuil_bas_t": e["seuil_bas_t"],
            "seuil_haut_t": e["seuil_haut_t"],
            "rapport_bas": round(q / e["seuil_bas_t"], 4),
            "rapport_haut": round(q / e["seuil_haut_t"], 4),
            "produits": e["produits"],
        })
    if somme_haut >= 1.0:
        classement = "seuil_haut"
    elif somme_bas >= 1.0:
        classement = "seuil_bas"
    else:
        classement = "non_seveso"
    return {
        "classement": classement,
        "somme_rapports_seuil_bas": round(somme_bas, 4),
        "somme_rapports_seuil_haut": round(somme_haut, 4),
        "details_familles": details,
    }


def stockage_dangereux(produits: str = "naocl=50,fecl3=20",
                       capacites_reservoirs_m3: str = "",
                       retention_existante_m3: float = 0.0,
                       surface_batiment_m2: float = 0.0) -> Dict[str, Any]:
    """Stockage de produits dangereux : classement SEVESO, rétention, séparations.

    Paramètres :
    - ``produits`` : liste 'produit=tonnes' (ex. 'naocl=150,fecl3=20,methanol=600') ;
    - ``capacites_reservoirs_m3`` : capacités des réservoirs (m³), ex. '50,30'
      (pour le calcul de la rétention ; masse = volume × densité si produits liquides) ;
    - ``retention_existante_m3`` : capacité de la cuvette de rétention existante (m³) ;
    - ``surface_batiment_m2`` : surface du local de stockage (m², info).

    Rétention réglementaire usuelle : ≥ 100 % de la capacité du plus grand
    réservoir, et ≥ 50 % de la capacité totale de l'ensemble des réservoirs
    (prendre le max des deux).
    """
    stock = _parse_stockage(produits)
    seveso = _seveso_cumul(stock)

    # rétention
    capacites: List[float] = []
    for c in str(capacites_reservoirs_m3).split(","):
        c = c.strip()
        if c:
            try:
                capacites.append(float(c))
            except ValueError:
                raise HseError(f"capacité invalide : {c!r} (m3 attendus)")
    if capacites:
        plus_grand = max(capacites)
        total = sum(capacites)
        retention_requise = max(plus_grand, 0.5 * total)
        conforme = retention_existante_m3 >= retention_requise
        detail_retention = {
            "capacites_reservoirs_m3": capacites,
            "plus_grand_reservoir_m3": plus_grand,
            "capacite_totale_m3": round(total, 3),
            "retention_requise_m3": round(retention_requise, 3),
            "retention_existante_m3": retention_existante_m3,
            "retention_conforme": conforme,
            "regle": "max(100 % du plus grand réservoir, 50 % du volume total)",
        }
    else:
        detail_retention = {
            "capacites_reservoirs_m3": [],
            "retention_requise_m3": None,
            "retention_existante_m3": retention_existante_m3,
            "retention_conforme": None,
            "regle": "renseigner capacites_reservoirs_m3 pour le calcul de rétention",
        }

    # séparations d'incompatibles entre produits présents
    classes = {p: CLASSE_STOCKAGE_PRODUIT.get(p, "autre") for p, _ in stock}
    separations: List[str] = []
    for c1, c2, message in INCOMPATIBILITES_STOCKAGE:
        for p, classe in classes.items():
            if c1 in classe or c2 in classe:
                # test croisé simple : un produit de chaque classe présent
                autre = c2 if c1 in classe else c1
                for p2, classe2 in classes.items():
                    if p2 != p and autre in classe2:
                        separations.append(f"{p} ({classe}) vs {p2} ({classe2}) : {message}")
    separations = sorted(set(separations))

    prescriptions = [
        "local ventilé (renouvellement d'air adapté), à l'écart des sources d'ignition",
        "cuvette de rétention étanche, capacité conforme (voir détail)",
        "signalétique CLP + pictogrammes à l'entrée du local",
        "séparation physique des produits incompatibles (voir liste)",
        "détection incendie et moyens d'extinction adaptés (eau pulvérisée, mousse, CO2)",
        "PPSPS / plan de prévention pour toute intervention (permis de feu, consignation)",
        "contrôle périodique des stockages et registre des entrées/sorties",
    ]

    return {
        "produits_stockes": [{"produit": p, "quantite_t": q} for p, q in stock],
        "seveso": seveso,
        "retention": detail_retention,
        "separations_incompatibles": separations,
        "prescriptions_stockage": prescriptions,
        "surface_batiment_m2": surface_batiment_m2,
        "unites": {"quantites": "t", "capacites": "m3", "surface": "m2"},
        "avertissement": _AVERTISSEMENT,
        "sources": SOURCES["seveso"] + " | " + SOURCES["stockage"],
    }


# ---------------------------------------------------------------------------
# 4. FDS — référentiel embarqué des produits usuels du traitement des eaux
# ---------------------------------------------------------------------------

# Chaque entrée : identification + CLP (pictogrammes SGH, mentions H, phrases P)
# + stockage, EPI, premiers secours, incompatibilités, élimination.
PRODUITS_FDS: Dict[str, Dict[str, Any]] = {
    "fecl3": {
        "nom": "Chlorure ferrique (III), solution aqueuse",
        "cas": "7705-08-0", "formule": "FeCl3",
        "pictogrammes": ["GHS05", "GHS07"],
        "mentions_h": {"H290": "Corrode les métaux", "H302": "Nocif en cas d'ingestion",
                       "H315": "Provoque une irritation cutanée", "H318": "Lésions oculaires graves"},
        "phrases_p": ["P280 : porter gants/protection yeux", "P301+P312 : en cas d'ingestion, appeler un centre antipoison",
                      "P305+P351+P338 : rincer les yeux abondamment", "P501 : éliminer via filière agréée"],
        "stockage": "réservoir PEHD/PVDF ou acier revêtu, cuvette de rétention, local ventilé, à l'écart des bases et oxydants",
        "epi": "gants nitrile, lunettes/écran facial, blouse",
        "premiers_secours": "rincer peau/yeux 15 min à l'eau, ôter vêtements souillés, consulter médecin si ingestion",
        "incompatibles": ["bases fortes (NaOH, chaux) : réaction exothermique", "métaux alcalins", "oxydants forts"],
        "elimination": "déchets dangereux — filière agréée (pas d'évacuation à l'égout)",
        "famille_danger": "corrosif / nocif",
    },
    "naocl": {
        "nom": "Hypochlorite de sodium (eau de Javel industrielle)",
        "cas": "7681-52-9", "formule": "NaOCl",
        "pictogrammes": ["GHS05", "GHS07", "GHS09"],
        "mentions_h": {"H290": "Corrode les métaux", "H314": "Brûlures cutanées et lésions oculaires graves",
                       "H400": "Très toxique pour les organismes aquatiques",
                       "EUH031": "Au contact d'un acide, dégage un gaz toxique (chlore)"},
        "phrases_p": ["P273 : ne pas rejeter dans l'environnement", "P280 : EPI adaptés",
                      "P301+P330+P331 : rincer la bouche, NE PAS faire vomir",
                      "P305+P351+P338 : rincer les yeux", "P391 : recueillir les déversements"],
        "stockage": "réservoir PEHD/PVDF, local frais et ventilé, JAMAIS avec des acides, cuvette de rétention",
        "epi": "gants nitrile épais, écran facial, appareil respiratoire si brouillard",
        "premiers_secours": "rincer abondamment 15 min, respiration artificielle si inhalation, centre antipoison",
        "incompatibles": ["acides (dégagement de chlore Cl2 toxique)", "ammoniac", "réducteurs", "métaux"],
        "elimination": "déchets dangereux — neutralisation contrôlée ou filière agréée",
        "famille_danger": "corrosif / dangereux environnement (E1 Seveso ≥ 100 t)",
    },
    "naoh": {
        "nom": "Hydroxyde de sodium (soude caustique)",
        "cas": "1310-73-2", "formule": "NaOH",
        "pictogrammes": ["GHS05"],
        "mentions_h": {"H290": "Corrode les métaux", "H314": "Brûlures cutanées et lésions oculaires graves"},
        "phrases_p": ["P280 : EPI adaptés", "P301+P330+P331 : rincer, ne pas faire vomir",
                      "P305+P351+P338 : rincer les yeux 15 min", "P405 : garder sous clef"],
        "stockage": "réservoir acier inox, local sec ventilé, à l'écart des acides et de l'aluminium",
        "epi": "gants caoutchouc/néoprène, écran facial, tablier",
        "premiers_secours": "rincer peau/yeux 15 min minimum, consulter médecin (risque de perforation)",
        "incompatibles": ["acides (réaction violente exothermique)", "aluminium/zinc (dégagement H2)", "eau en grande quantité sur produit solide"],
        "elimination": "neutralisation contrôlée puis filière agréée",
        "famille_danger": "corrosif (base forte)",
    },
    "h2so4": {
        "nom": "Acide sulfurique concentré",
        "cas": "7664-93-9", "formule": "H2SO4",
        "pictogrammes": ["GHS05"],
        "mentions_h": {"H290": "Corrode les métaux", "H314": "Brûlures cutanées et lésions oculaires graves"},
        "phrases_p": ["P280 : EPI", "P301+P330+P331 : rincer, ne pas faire vomir",
                      "P305+P351+P338 : rincer les yeux", "P405 : sous clef"],
        "stockage": "réservoir acier revêtu/PEHD selon concentration, local ventilé, cuvette acide, JAMAIS d'eau directement sur l'acide concentré",
        "epi": "gants néoprène, écran facial, tablier acide, lave-yeux à proximité",
        "premiers_secours": "rincer 15 min, retirer vêtements, médecin (brûlures chimiques profondes)",
        "incompatibles": ["bases", "eau (verser l'acide dans l'eau, jamais l'inverse)", "matières organiques combustibles", "chlorates"],
        "elimination": "neutralisation contrôlée (chaux) puis filière agréée",
        "famille_danger": "corrosif (acide fort, déshydratant)",
    },
    "hcl": {
        "nom": "Acide chlorhydrique",
        "cas": "7647-01-0", "formule": "HCl",
        "pictogrammes": ["GHS05", "GHS07"],
        "mentions_h": {"H290": "Corrode les métaux", "H314": "Brûlures cutanées et lésions oculaires graves",
                       "H335": "Irrite les voies respiratoires"},
        "phrases_p": ["P280 : EPI", "P305+P351+P338 : rincer les yeux", "P304+P340 : inhalation -> air frais",
                      "P403+P233 : conserver dans un récipient bien fermé, local ventilé"],
        "stockage": "réservoir PEHD/PVDF ou acier ébonité, local ventilé ( vapeurs corrosives), cuvette de rétention",
        "epi": "gants néoprène, écran facial, ventilation/aspiration des vapeurs",
        "premiers_secours": "rincer 15 min, air frais si inhalation, médecin",
        "incompatibles": ["bases", "oxydants (javel : chlore)", "métaux (dégagement H2)"],
        "elimination": "neutralisation contrôlée puis filière agréée",
        "famille_danger": "corrosif / irritant respiratoire",
    },
    "h3po4": {
        "nom": "Acide phosphorique",
        "cas": "7664-38-2", "formule": "H3PO4",
        "pictogrammes": ["GHS05"],
        "mentions_h": {"H290": "Corrode les métaux", "H314": "Brûlures cutanées et lésions oculaires graves"},
        "phrases_p": ["P280 : EPI", "P305+P351+P338 : rincer les yeux", "P301+P330+P331 : rincer, ne pas faire vomir"],
        "stockage": "réservoir PEHD/inox, local ventilé, cuvette de rétention",
        "epi": "gants, écran facial",
        "premiers_secours": "rincer 15 min, médecin",
        "incompatibles": ["bases fortes", "métaux alcalins"],
        "elimination": "neutralisation puis filière agréée",
        "famille_danger": "corrosif (acide)",
    },
    "chaux": {
        "nom": "Chaux hydratée (hydroxyde de calcium)",
        "cas": "1305-62-0", "formule": "Ca(OH)2",
        "pictogrammes": ["GHS05", "GHS07"],
        "mentions_h": {"H315": "Irritation cutanée", "H318": "Lésions oculaires graves", "H335": "Irrite les voies respiratoires"},
        "phrases_p": ["P280 : EPI anti-poussière", "P305+P351+P338 : rincer les yeux",
                      "P302+P352 : laver la peau à l'eau et au savon"],
        "stockage": "silo ou sacs au sec, local ventilé, à l'écart des acides (réaction exothermique + CO2)",
        "epi": "gants, lunettes anti-poussière, masque FFP2 lors du transvasement",
        "premiers_secours": "rincer yeux/peau, air frais si inhalation de poussières",
        "incompatibles": ["acides (réaction exothermique)", "sels d'ammonium"],
        "elimination": "déchets non dangereux après neutralisation, ou filière agréée",
        "famille_danger": "corrosif/irritant (base, poussières)",
    },
    "methanol": {
        "nom": "Méthanol (alcool méthylique) — dénitrification",
        "cas": "67-56-1", "formule": "CH3OH",
        "pictogrammes": ["GHS02", "GHS06", "GHS08"],
        "mentions_h": {"H225": "Liquide et vapeurs très inflammables", "H301": "Toxique en cas d'ingestion",
                       "H311": "Toxique par contact cutané", "H331": "Toxique par inhalation",
                       "H370": "Effets avérés sur les organes (yeux, SNC)"},
        "phrases_p": ["P210 : à l'écart de toute source d'ignition, défense de fumer",
                      "P280 : EPI", "P301+P310 : ingestion -> centre antipoison immédiatement",
                      "P403+P233 : stocker dans un local ventilé, récipient fermé"],
        "stockage": "réservoir acier, cuvette de rétention, local ATEX ventilé (zone 1/2), détecteurs vapeurs inflammables, à l'écart des oxydants",
        "epi": "gants nitrile, lunettes, ventilation/aspiration, pas de contact cutané prolongé",
        "premiers_secours": "air frais, rincer yeux/peau, centre antipoison (antidote : éthanol/fomepizole en milieu médical)",
        "incompatibles": ["oxydants forts (risque d'incendie)", "acides forts"],
        "elimination": "déchets dangereux inflammables — incinération en filière agréée",
        "famille_danger": "inflammable / toxique (Seveso nommé ≥ 500 t bas)",
    },
    "h2o2": {
        "nom": "Peroxyde d'hydrogène",
        "cas": "7722-84-1", "formule": "H2O2",
        "pictogrammes": ["GHS03", "GHS05", "GHS07"],
        "mentions_h": {"H302": "Nocif en cas d'ingestion", "H315": "Irritation cutanée",
                       "H318": "Lésions oculaires graves", "H332": "Nocif par inhalation",
                       "H335": "Irrite les voies respiratoires"},
        "phrases_p": ["P280 : EPI", "P305+P351+P338 : rincer les yeux",
                      "P403+P233 : local ventilé, récipient fermé", "P220 : tenir à l'écart des combustibles"],
        "stockage": "réservoir PEHD/aluminium spécial, local frais ventilé, JAMAIS de contact avec métaux/poussières (décomposition violente), à l'écart des combustibles",
        "epi": "gants, écran facial, ventilation",
        "premiers_secours": "rincer 15 min, air frais, médecin",
        "incompatibles": ["matières organiques/combustibles", "métaux lourds (cuivre, fer) : décomposition catalytique", "réducteurs"],
        "elimination": "dilution contrôlée ou filière agréée",
        "famille_danger": "comburant / corrosif (O1 Seveso si concentré ≥ 50 t)",
    },
    "cl2": {
        "nom": "Chlore (gaz liquéfié sous pression)",
        "cas": "7782-50-5", "formule": "Cl2",
        "pictogrammes": ["GHS03", "GHS04", "GHS06", "GHS09"],
        "mentions_h": {"H270": "Peut causer ou aggraver un incendie (comburant)",
                       "H280": "Contient un gaz sous pression", "H330": "Mortel si inhalé",
                       "H400": "Très toxique pour les organismes aquatiques"},
        "phrases_p": ["P220 : à l'écart des combustibles", "P260 : ne pas respirer les vapeurs",
                      "P280 : appareil respiratoire autonome en intervention", "P273 : éviter le rejet",
                      "P403 : local ventilé spécial chlore"],
        "stockage": "local dédié ventilé (scrubber), bouteilles couchées ou debout arrimées, détecteurs Cl2, zone ATEX exclue (comburant), Seveso nommé ≥ 10 t",
        "epi": "appareil respiratoire autonome (ARI), combinaison étanche en intervention",
        "premiers_secours": "évacuer, air frais, NE PAS faire boire, respiration contrôlée, SAMU (œdème pulmonaire différé)",
        "incompatibles": ["ammoniac (chloramines explosives)", "réducteurs", "combustibles", "huiles/graisses sur raccords"],
        "elimination": "retour fournisseur ou traitement par soude (scrubber)",
        "famille_danger": "toxique aigu / comburant / dangereux environnement (Seveso nommé ≥ 10 t)",
    },
    "clo2": {
        "nom": "Dioxyde de chlore (généré sur site en général)",
        "cas": "10049-04-4", "formule": "ClO2",
        "pictogrammes": ["GHS03", "GHS06", "GHS09"],
        "mentions_h": {"H270": "Comburant", "H301": "Toxique en cas d'ingestion",
                       "H314": "Brûlures graves", "H330": "Mortel si inhalé", "H400": "Très toxique aquatiques"},
        "phrases_p": ["P220 : à l'écart des combustibles", "P280 : ARI en intervention",
                      "P301+P310 : centre antipoison", "P403 : local ventilé"],
        "stockage": "produit généralement sur site (chlorite + acide) : stockage séparé des deux réactifs, local ventilé, jamais de stockage de ClO2 gazeux en quantité",
        "epi": "ARI, combinaison",
        "premiers_secours": "air frais, rinçage, SAMU",
        "incompatibles": ["matières organiques", "réducteurs", "lumière/chaleur (décomposition explosive)"],
        "elimination": "neutralisation au thiosulfate, filière agréée",
        "famille_danger": "comburant / toxique aigu (O1 Seveso si ≥ 50 t)",
    },
    "oxygene": {
        "nom": "Oxygène (gaz comprimé/liquide cryogénique) — ozonation/aérobie",
        "cas": "7782-44-7", "formule": "O2",
        "pictogrammes": ["GHS03", "GHS04"],
        "mentions_h": {"H270": "Comburant (favorise l'inflammation)", "H280": "Gaz sous pression / cryogénique"},
        "phrases_p": ["P220 : tenir à l'écart des graisses/huiles/combustibles (risque d'explosion)",
                      "P244 : robinets exempts de graisse", "P403 : local ventilé"],
        "stockage": "réservoir cryogénique ou bouteilles, local ventilé, JAMAIS de graisse sur les raccords, à l'écart des combustibles, Seveso nommé ≥ 200 t",
        "epi": "gants cryogéniques, écran facial",
        "premiers_secours": "air frais, brûlures cryogéniques -> rinçage tiède",
        "incompatibles": ["huiles/graisses (inflammation spontanée)", "réducteurs", "métaux alcalins"],
        "elimination": "évaporation à l'air libre contrôlée",
        "famille_danger": "comburant (Seveso nommé ≥ 200 t)",
    },
    "polymere": {
        "nom": "Polymère floculant (cationique/anionique, solution)",
        "cas": "sans objet (mélange)", "formule": "—",
        "pictogrammes": [],
        "mentions_h": {"H412": "Nocif pour les organismes aquatiques (effets à long terme) selon préparation"},
        "phrases_p": ["P273 : éviter le rejet dans l'environnement", "P280 : gants",
                      "P501 : filière agréée"],
        "stockage": "réservoir PEHD/inox, local ventilé, cuvette de rétention, à l'abri du gel et de la chaleur",
        "epi": "gants, lunettes",
        "premiers_secours": "rincer peau/yeux, consulter si ingestion",
        "incompatibles": ["oxydants forts", "acides forts (précipitation)"],
        "elimination": "déchets dangereux — filière agréée (boues de station)",
        "famille_danger": "peu ou non classé (vérifier la FDS du fournisseur)",
    },
    "al2so4": {
        "nom": "Sulfate d'aluminium (coagulant)",
        "cas": "10043-01-3", "formule": "Al2(SO4)3",
        "pictogrammes": ["GHS05", "GHS07"],
        "mentions_h": {"H318": "Lésions oculaires graves", "H315": "Irritation cutanée"},
        "phrases_p": ["P280 : EPI", "P305+P351+P338 : rincer les yeux"],
        "stockage": "réservoir PEHD/inox revêtu, local ventilé, cuvette de rétention, à l'écart des bases",
        "epi": "gants, lunettes",
        "premiers_secours": "rincer 15 min, médecin si lésions oculaires",
        "incompatibles": ["bases fortes (précipitation d'hydroxyde d'aluminium)"],
        "elimination": "filière agréée",
        "famille_danger": "corrosif/irritant (solution acide)",
    },
    "biogaz": {
        "nom": "Biogaz (méthane ~60 %, CO2 ~40 %, traces H2S) — stockage gazomètre",
        "cas": "mélange", "formule": "CH4/CO2",
        "pictogrammes": ["GHS02", "GHS04"],
        "mentions_h": {"H220": "Gaz extrêmement inflammable", "H280": "Gaz sous pression"},
        "phrases_p": ["P210 : pas de source d'ignition", "P377 : fuite enflammée -> ne pas éteindre",
                      "P381 : éliminer les sources d'ignition", "P403 : stockage ventilé"],
        "stockage": "gazomètre (membrane) : zone ATEX (voir eaux_atex_zonage), soupape, torchère de sécurité, détecteurs CH4 % LIE, Seveso P3a si équivalent ≥ 50 t",
        "epi": "détecteurs portables en intervention, pas d'ARI sauf présence H2S",
        "premiers_secours": "évacuer, couper l'alimentation, aérer",
        "incompatibles": ["comburants (O2, Cl2)", "sources d'ignition"],
        "elimination": "combustion contrôlée (torchère)",
        "famille_danger": "gaz inflammable (ATEX zone 0/1/2, Seveso P3a)",
    },
}

ALIAS_PRODUITS_FDS: Dict[str, str] = {
    "chlorure_ferrique": "fecl3", "ferrique": "fecl3",
    "javel": "naocl", "eau_de_javel": "naocl", "hypochlorite": "naocl", "hypochlorite_de_sodium": "naocl",
    "soude": "naoh", "hydroxyde_de_sodium": "naoh",
    "acide_sulfurique": "h2so4", "sulfurique": "h2so4",
    "acide_chlorhydrique": "hcl", "chlorhydrique": "hcl",
    "acide_phosphorique": "h3po4", "phosphorique": "h3po4",
    "chaux_hydratee": "chaux", "hydroxyde_de_calcium": "chaux",
    "methanol_": "methanol", "alcool_methylique": "methanol",
    "peroxyde": "h2o2", "peroxyde_d_hydrogene": "h2o2", "eau_oxygenee": "h2o2",
    "chlore": "cl2", "dioxyde_de_chlore": "clo2",
    "oxygene_": "oxygene", "o2": "oxygene",
    "floculant": "polymere", "sulfate_d_aluminium": "al2so4", "alun": "al2so4",
}

SECTIONS_FDS = [
    "identification", "composition", "dangers", "premiers_secours", "incendie",
    "dispersion_accidentelle", "manipulation_stockage", "epi", "proprietes",
    "stabilite_reactivite", "toxicologie", "ecologie", "elimination",
    "transport", "reglementation", "autres_informations",
]


def normaliser_produit(produit: str) -> str:
    n = _normaliser(produit)
    p = ALIAS_PRODUITS_FDS.get(n, n)
    if p not in PRODUITS_FDS:
        raise HseError(
            f"produit inconnu : {produit!r} (attendu : {', '.join(sorted(PRODUITS_FDS))})")
    return p


def liste_produits_fds() -> List[str]:
    """Liste des produits du référentiel FDS embarqué (copie)."""
    return sorted(PRODUITS_FDS)


def fds_resume(produit: str = "fecl3") -> Dict[str, Any]:
    """Résumé structuré (16 sections) de la FDS d'un produit du référentiel embarqué.

    ⚠️ Résumé indicatif : la FDS officielle du fournisseur (règlement (UE)
    2020/878) fait foi pour toute décision de prévention.
    """
    p = normaliser_produit(produit)
    f = PRODUITS_FDS[p]
    resume: Dict[str, Any] = {
        "produit": p,
        "sections": {
            "identification": {
                "nom": f["nom"], "cas": f["cas"], "formule": f["formule"],
                "famille_danger": f["famille_danger"],
            },
            "composition": {"cas": f["cas"], "formule": f["formule"]},
            "dangers": {
                "pictogrammes_sgh": f["pictogrammes"],
                "mentions_h": f["mentions_h"],
                "phrases_p": f["phrases_p"],
            },
            "premiers_secours": f["premiers_secours"],
            "incendie": "agent adapté au produit stocké à proximité ; refroidir les capacités exposées (eau pulvérisée)",
            "dispersion_accidentelle": "enduire/éponger avec matériau absorbant inerte, recueillir dans récipient fermé, NE PAS rejeter à l'égout",
            "manipulation_stockage": f["stockage"],
            "epi": f["epi"],
            "proprietes": {"etat": "voir FDS fournisseur", "densite": "voir FDS fournisseur"},
            "stabilite_reactivite": "incompatibles : " + " ; ".join(f["incompatibles"]),
            "toxicologie": "voir mentions H (section 3) et FDS fournisseur",
            "ecologie": "voir mentions H environnementales (H400/H410/H411/H412) et FDS fournisseur",
            "elimination": f["elimination"],
            "transport": "ADR/RID selon FDS fournisseur (numéro ONU)",
            "reglementation": "CLP (CE) n° 1272/2008 modifié par (UE) 2020/878 ; règlement (CE) 1907/2006 (REACH)",
            "autres_informations": "résumé indicatif généré localement — FDS fournisseur faisant foi",
        },
        "incompatibles_stockage": f["incompatibles"],
        "classe_stockage": CLASSE_STOCKAGE_PRODUIT.get(p, "autre"),
        "seveso_famille": SEVESO_FAMILLE_PRODUIT.get(p),
        "unites": {"quantites_seveso": "t"},
        "avertissement": _AVERTISSEMENT + " La FDS officielle du fournisseur fait foi.",
        "sources": SOURCES["fds"],
    }
    # toutes les 16 sections doivent être présentes
    assert set(resume["sections"]) == set(SECTIONS_FDS)
    return resume
