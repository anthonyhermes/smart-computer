"""
Maintenance avancée des membranes (RO/NF/UF/MF) — chantier C42, lot 9x.

Extension des skills existants `eaux_colmatage` (lois de Hermia, eaux_phase3)
et `eaux_membrane_uf` / `permeabilite` / `lsi_rsi` (eaux_dim) **par import** :
aucun de ces fichiers n'est modifié ici.

- normalisation des performances (débit/flux ramenés à 25 °C via le TCF,
  ΔP normalisée, passage de sels normalisé, perméabilité Lp normalisée) ;
- diagnostic du type de colmatage (meilleur modèle de Hermia par R², réutilisé
  via `eaux_phase3.colmatage`, + tendance de ΔP) ;
- protocole de nettoyage en place (CIP) adapté au type de colmatage et au type
  de membrane, avec prévention de l'entartrage (antiscalant) ;
- indicateur prédictif : régression linéaire de la tendance (flux ou ΔP
  normalisés) et estimation du nombre de jours avant lavage.

Pur Python (stdlib uniquement), 100 % local, déterministe, niveau de confiance 3
(corrélations empiriques usuelles, non calées sur site).

Sources usuelles (valeurs indicatives — valider avec la fiche constructeur) :
- TCF type FilmTec/DuPont : TCF = exp(K·(1/T_K − 1/298,15)), K ≈ 2640 (membranes BW) ;
- ASTM D4195 (pratique normalisée des performances) : lavage lorsque le débit
  normalisé baisse de 10-15 % ou lorsque le ΔP normalisé croît de 15 % ;
- guides de nettoyage en place (CIP) FilmTec/DuPont, Hydranautics, Toray ;
- Ksp à 25 °C (ordre de grandeur) pour CaSO4, BaSO4, SrSO4 ; solubilité de la
  silice amorphee ≈ 120 mg/L à 25 °C.

Compatibilité : Python 3.12+
"""

import math
from typing import Any, Dict, List

from hermes_local.espaces.eaux import EauxError
# Réutilisation par import (fichiers existants, NON modifiés) :
from hermes_local.espaces.eaux_dim import lsi_rsi, permeabilite
from hermes_local.espaces.eaux_phase3 import colmatage

__all__ = [
    "tcf_temperature", "normalisation", "diagnostic_colmatage",
    "antiscalant", "protocole_cip", "indicateur_predictif",
    "MODELES_HERMIA", "TYPES_MEMBRANE",
]

T_REF_K = 298.15          # température de référence 25 °C (K)
K_TCF_BW = 2640.0         # pente TCF FilmTec pour membranes BW (K)
KSP_25C = {               # produits de solubilité à 25 °C, mol²/L² (ordre de grandeur)
    "CaSO4": 2.4e-5,
    "BaSO4": 1.08e-10,
    "SrSO4": 3.2e-7,
}
MM_G_MOL = {"Ca": 40.078, "SO4": 96.06, "Ba": 137.327, "Sr": 87.62}
SOLUBILITE_SIO2_MG_L = 120.0   # silice amorphe à 25 °C, pH neutre (ordre de grandeur)

MODELES_HERMIA = ("gateau", "standard", "intermediaire", "complet")

INTERPRETATIONS = {
    "gateau": {
        "mecanisme": "dépôt de gâteau en surface (particules, colloïdes, biofilm)",
        "reversibilite": "bonne (lavage alcalin)",
        "cip_suggere": "organique",
    },
    "complet": {
        "mecanisme": "blocage complet des pores (particules plus fines que les pores)",
        "reversibilite": "partielle",
        "cip_suggere": "mixte",
    },
    "standard": {
        "mecanisme": "blocage standard : rétrécissement interne des pores (constriction)",
        "reversibilite": "partielle",
        "cip_suggere": "mixte",
    },
    "intermediaire": {
        "mecanisme": "blocage intermédiaire (pontage partiel des pores)",
        "reversibilite": "partielle",
        "cip_suggere": "mixte",
    },
}

# Limites de nettoyage par type de membrane (guides constructeurs, indicatif)
TYPES_MEMBRANE = {
    "ro": {"t_max_c": 45.0, "ph_min": 2.0, "ph_max": 12.0, "p_max_bar": 4.0,
           "note": "RO (ex. BW30) : pH 2-12, T <= 45 °C, P de lavage < 4 bar"},
    "nf": {"t_max_c": 45.0, "ph_min": 2.0, "ph_max": 12.0, "p_max_bar": 4.0,
           "note": "NF : pH 2-12, T <= 45 °C, P de lavage < 4 bar"},
    "uf": {"t_max_c": 40.0, "ph_min": 2.0, "ph_max": 13.0, "p_max_bar": 3.0,
           "note": "UF : pH 2-13, T <= 40 °C, P de lavage < 3 bar"},
    "mf": {"t_max_c": 40.0, "ph_min": 2.0, "ph_max": 13.0, "p_max_bar": 3.0,
           "note": "MF : pH 2-13, T <= 40 °C, P de lavage < 3 bar"},
}

ALIAS_COLMATAGE = {
    "organique": "organique", "colloidal": "organique", "colloïdes": "organique",
    "biofilm": "biofilm", "microbiologique": "biofilm",
    "entartrage": "entartrage_carbonate", "carbonate": "entartrage_carbonate",
    "entartrage_carbonate": "entartrage_carbonate", "caco3": "entartrage_carbonate",
    "entartrage_sulfate": "entartrage_sulfate", "sulfate": "entartrage_sulfate", "caso4": "entartrage_sulfate",
    "silice": "silice", "sio2": "silice",
    "metaux": "metaux", "fer": "metaux", "manganese": "metaux", "oxydes": "metaux",
    "mixte": "mixte", "inconnu": "inconnu",
}


def _parse_serie(serie: str, nom: str) -> List[float]:
    """Parse une série CSV de nombres ('0,30,60') en liste de float."""
    try:
        vals = [float(x) for x in serie.split(",") if x.strip()]
    except ValueError as e:
        raise EauxError(f"{nom} : nombres séparés par des virgules") from e
    if len(vals) < 2:
        raise EauxError(f"{nom} : deux points minimum")
    return vals


def _regression(xs: List[float], ys: List[float]) -> Dict[str, Any]:
    """Régression linéaire simple y = a + b·x (pur Python) + R²."""
    n = len(xs)
    sx, sy = sum(xs), sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys))
    denom = n * sxx - sx * sx
    if denom == 0:
        raise EauxError("points confondus (abscisses identiques)")
    b = (n * sxy - sx * sy) / denom
    a = (sy - b * sx) / n
    y_moy = sy / n
    ss_tot = sum((y - y_moy) ** 2 for y in ys)
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else None
    return {"a": a, "b": b, "r2": r2}


# --------------------------------------------------------------- TCF 25 °C
def tcf_temperature(temperature_c: float, k: float = K_TCF_BW) -> Dict[str, Any]:
    """Facteur de correction de température TCF (réf 25 °C) : TCF = exp(k·(1/T_K − 1/298,15)).

    TCF = 1 à 25 °C ; TCF > 1 en dessous de 25 °C (eau plus visqueuse, flux plus faible).
    """
    if not -5.0 < temperature_c <= 50.0:
        raise EauxError("temperature_c dans ]-5, 50] °C requis")
    if k <= 0:
        raise EauxError("k > 0 requis")
    t_k = 273.15 + temperature_c
    tcf = math.exp(k * (1.0 / t_k - 1.0 / T_REF_K))
    return {"temperature_c": temperature_c, "tcf": round(tcf, 4), "k": k,
            "formule": "TCF = exp(k*(1/T_K - 1/298.15))",
            "source": "corrélation type FilmTec/DuPont (K=2640 pour membranes BW), réf 25 °C"}


# -------------------------------------------------- normalisation (ASTM D4195)
def normalisation(debit_permeat_m3_h: float, temperature_c: float, flux_lmh: float,
                  ptm_bar: float, dp_bar: float, c_feed_mg_l: float, c_permeat_mg_l: float,
                  debit_ref_m3_h: float = 0.0, pi_osm_bar: float = 0.0,
                  k_tcf: float = K_TCF_BW) -> Dict[str, Any]:
    """Normalisation des performances membrane à 25 °C (pratique ASTM D4195).

    - débit/flux normalisés : Q_n = Q·TCF, J_n = J·TCF (TCF à 25 °C) ;
    - ΔP normalisée (NDP) : correction viscosité (÷TCF) et débit (×Q_ref/Q) ;
    - passage de sels (%) = (1 − C_perméat/C_alim)·100, normalisé au débit de référence ;
    - perméabilité normalisée Lp_n = J_n / (NDP − π_osm) via `eaux_dim.permeabilite`.
    """
    if debit_permeat_m3_h <= 0 or flux_lmh <= 0:
        raise EauxError("debit_permeat_m3_h et flux_lmh > 0 requis")
    if not -5.0 < temperature_c <= 50.0:
        raise EauxError("temperature_c dans ]-5, 50] °C requis")
    if dp_bar < 0 or ptm_bar <= 0:
        raise EauxError("dp_bar >= 0 et ptm_bar > 0 requis")
    if c_feed_mg_l <= 0 or c_permeat_mg_l < 0:
        raise EauxError("c_feed_mg_l > 0 et c_permeat_mg_l >= 0 requis")
    if debit_ref_m3_h < 0 or pi_osm_bar < 0:
        raise EauxError("debit_ref_m3_h >= 0 et pi_osm_bar >= 0 requis")
    tcf = math.exp(k_tcf * (1.0 / (273.15 + temperature_c) - 1.0 / T_REF_K))
    debit_n = debit_permeat_m3_h * tcf
    flux_n = flux_lmh * tcf
    rapport = (debit_ref_m3_h / debit_permeat_m3_h) if debit_ref_m3_h > 0 else 1.0
    ndp_bar = dp_bar / tcf * rapport
    passage_sel_pct = (1.0 - c_permeat_mg_l / c_feed_mg_l) * 100.0
    passage_sel_norm_pct = passage_sel_pct * rapport
    if ndp_bar <= pi_osm_bar:
        raise EauxError("NDP normalisée <= pi_osm_bar : perméabilité normalisée indéfinie")
    lp_norm = permeabilite(flux_n, ndp_bar, pi_osm_bar)["lp_lmh_bar"]  # eaux_dim réutilisé
    return {
        "temperature_c": temperature_c,
        "tcf": round(tcf, 4),
        "debit_normalise_25c_m3_h": round(debit_n, 4),
        "flux_normalise_25c_lmh": round(flux_n, 3),
        "ndp_bar": round(ndp_bar, 4),
        "rapport_debit_ref": round(rapport, 4),
        "passage_sel_pct": round(passage_sel_pct, 3),
        "passage_sel_normalise_pct": round(passage_sel_norm_pct, 3),
        "lp_normalisee_lmh_bar": lp_norm,
        "ptm_bar": ptm_bar,
        "seuils_lavage": {"flux_ou_debit_normalise_baisse_pct": 10.0,
                          "ndp_croit_pct": 15.0,
                          "passage_sel_croit_pct": 10.0},
        "unites": {"debit": "m3/h", "flux": "LMH", "ndp": "bar", "lp": "LMH/bar",
                   "concentrations": "mg/L", "pression": "bar"},
        "source": "ASTM D4195 + TCF FilmTec (K=2640) ; Lp via eaux_dim.permeabilite",
    }


# ------------------------------------------- diagnostic colmatage (Hermia, R²)
def diagnostic_colmatage(temps_min: str, flux_lmh: str, dp_bar: str = "") -> Dict[str, Any]:
    """Diagnostic du type de colmatage : meilleur modèle de Hermia (R² max).

    Réutilise `eaux_phase3.colmatage` (skill `eaux_colmatage`) pour les 4 lois
    (complet/standard/intermédiaire/gâteau) ; si une série de ΔP (bar) est
    fournie, ajoute la tendance de ΔP (entartrage/compaction).
    """
    t = _parse_serie(temps_min, "temps_min")
    j = _parse_serie(flux_lmh, "flux_lmh")
    if len(t) != len(j):
        raise EauxError("temps_min et flux_lmh : même nombre de points")
    if any(x <= 0 for x in j):
        raise EauxError("flux_lmh > 0 requis")
    resultats: Dict[str, Any] = {}
    for m in MODELES_HERMIA:
        r = colmatage(temps_min, flux_lmh, m)  # skill eaux_colmatage réutilisé par import
        resultats[m] = {"r2": r["r2"], "pente_b": r["pente_b"], "ordonnee_a": r["ordonnee_a"]}
    meilleur = max(MODELES_HERMIA,
                   key=lambda m: resultats[m]["r2"] if resultats[m]["r2"] is not None else -1.0)
    interp = INTERPRETATIONS[meilleur]
    tendance_dp = None
    if dp_bar.strip():
        dp = _parse_serie(dp_bar, "dp_bar")
        if len(dp) != len(t):
            raise EauxError("dp_bar : même nombre de points que temps_min")
        reg = _regression(t, dp)
        tendance_dp = {
            "pente_bar_min": round(reg["b"], 6),
            "r2": round(reg["r2"], 4) if reg["r2"] is not None else None,
            "interpretation": ("ΔP croissante : entartrage/compaction en sus du colmatage"
                               if reg["b"] > 0 else "ΔP stable ou décroissante"),
        }
    r2_meilleur = resultats[meilleur]["r2"]
    return {
        "modele_dominant": meilleur,
        "r2": r2_meilleur,
        "diagnostic": (f"Colmatage de type « {meilleur} » (R²={r2_meilleur}) : "
                       f"{interp['mecanisme']}."),
        "mecanisme": interp["mecanisme"],
        "reversibilite": interp["reversibilite"],
        "type_colmatage_cip": interp["cip_suggere"],
        "tous_modeles": resultats,
        "tendance_dp": tendance_dp,
        "source": "lois de Hermia via eaux_colmatage (eaux_phase3.colmatage, réutilisé par import)",
    }


# ----------------------------------------------------- antiscalant (entartrage)
def antiscalant(ph: float, temperature_c: float = 20.0, calcium_mg_l: float = 0.0,
                tac_mg_l_caco3: float = 0.0, tds_mg_l: float = 0.0,
                sulfate_mg_l: float = 0.0, barium_mg_l: float = 0.0,
                strontium_mg_l: float = 0.0, silice_mg_l: float = 0.0) -> Dict[str, Any]:
    """Rapports de saturation (SR) des sels peu solubles et recommandation d'antiscalant.

    CaCO3 via l'index de Langelier (LSI, `eaux_dim.lsi_rsi` réutilisé, SR ≈ 10^LSI) ;
    CaSO4/BaSO4/SrSO4 via Ksp à 25 °C ; SiO2 vs solubilité ~120 mg/L.
    Dose d'antiscalant usuelle 2-8 mg/L (empirique, à valider fournisseur).
    """
    if not 0 < ph <= 14:
        raise EauxError("ph dans ]0, 14] requis")
    if min(calcium_mg_l, tac_mg_l_caco3, tds_mg_l, sulfate_mg_l, barium_mg_l,
           strontium_mg_l, silice_mg_l) < 0:
        raise EauxError("concentrations >= 0 requises")
    sels: Dict[str, Any] = {}
    if calcium_mg_l > 0 and tac_mg_l_caco3 > 0 and tds_mg_l > 0:
        lsi = lsi_rsi(ph, temperature_c, calcium_mg_l, tac_mg_l_caco3, tds_mg_l)  # eaux_dim
        sels["CaCO3"] = {"lsi": lsi["lsi"], "sr_estime": round(10.0 ** lsi["lsi"], 3),
                         "seuil_sr": 1.0, "depasse": lsi["lsi"] > 0.5, "tendance": lsi["tendance"]}
    if calcium_mg_l > 0 and sulfate_mg_l > 0:
        sr = ((calcium_mg_l / (MM_G_MOL["Ca"] * 1000.0))
              * (sulfate_mg_l / (MM_G_MOL["SO4"] * 1000.0)) / KSP_25C["CaSO4"])
        sels["CaSO4"] = {"sr": round(sr, 3), "seuil_sr": 1.0, "depasse": sr > 1.0,
                         "ksp_mol2_l2": KSP_25C["CaSO4"]}
    if barium_mg_l > 0 and sulfate_mg_l > 0:
        sr = ((barium_mg_l / (MM_G_MOL["Ba"] * 1000.0))
              * (sulfate_mg_l / (MM_G_MOL["SO4"] * 1000.0)) / KSP_25C["BaSO4"])
        sels["BaSO4"] = {"sr": round(sr, 3), "seuil_sr": 1.0, "depasse": sr > 1.0,
                         "ksp_mol2_l2": KSP_25C["BaSO4"]}
    if strontium_mg_l > 0 and sulfate_mg_l > 0:
        sr = ((strontium_mg_l / (MM_G_MOL["Sr"] * 1000.0))
              * (sulfate_mg_l / (MM_G_MOL["SO4"] * 1000.0)) / KSP_25C["SrSO4"])
        sels["SrSO4"] = {"sr": round(sr, 3), "seuil_sr": 1.0, "depasse": sr > 1.0,
                         "ksp_mol2_l2": KSP_25C["SrSO4"]}
    if silice_mg_l > 0:
        sr = silice_mg_l / SOLUBILITE_SIO2_MG_L
        sels["SiO2"] = {"sr": round(sr, 3), "seuil_sr": 1.0, "depasse": sr > 1.0,
                        "solubilite_mg_l": SOLUBILITE_SIO2_MG_L}
    depasses = [nom for nom, d in sels.items() if d.get("depasse")]
    if depasses:
        sr_max = max(d.get("sr", d.get("sr_estime", 0.0)) for d in sels.values() if d.get("depasse"))
        dose = min(8.0, 2.0 + 1.0 * max(0.0, sr_max - 1.0))  # empirique
        type_anti = ("phosphonate" if any(n in depasses for n in ("BaSO4", "SrSO4", "SiO2", "CaSO4"))
                     else "polyacrylate")
        lsi_caco3 = sels.get("CaCO3", {}).get("lsi", 0.0)
        reco = {
            "antiscalant_recommande": True,
            "type": type_anti,
            "dose_mg_l": round(dose, 2),
            "acidification_h2so4": lsi_caco3 > 2.0,
            "note": ("sels peu solubles sursaturés : antiscalant en amont de la membrane ; "
                     "acide inefficace sur sulfates/silice en lavage"),
        }
    else:
        reco = {"antiscalant_recommande": False, "type": None, "dose_mg_l": 0.0,
                "acidification_h2so4": False,
                "note": "aucun sel sursaturé détecté aux seuils usuels"}
    return {"sels": sels, "sels_depasses": depasses, "recommandation": reco,
            "unites": {"concentrations": "mg/L", "dose": "mg/L"},
            "source": "Ksp 25 °C (ordre de grandeur) ; LSI via eaux_dim.lsi_rsi ; doses usuelles 2-8 mg/L"}


# ------------------------------------------------------------- protocole CIP
def _etape(ordre: int, nom: str, produits: List[Dict[str, Any]], ph_cible: str,
           t_max_c: float, duree_min: float, volume_m3: float, consignes: str) -> Dict[str, Any]:
    """Une étape de CIP : produits (avec quantité kg pour ~volume_m3 de solution aqueuse)."""
    prods = []
    for p in produits:
        conc = p.get("concentration_pct", 0.0)
        prods.append({**p, "quantite_kg": round(conc / 100.0 * volume_m3 * 1000.0, 3)})
    return {"ordre": ordre, "etape": nom, "produits": prods, "ph_cible": ph_cible,
            "temperature_max_c": t_max_c, "duree_min": duree_min,
            "consignes": consignes}


def protocole_cip(type_colmatage: str = "organique", type_membrane: str = "ro",
                  volume_circuit_m3: float = 10.0, debit_circulation_m3_h: float = 50.0,
                  ph_alim: float = 7.5, temperature_alim_c: float = 20.0,
                  calcium_mg_l: float = 100.0, tac_mg_l_caco3: float = 200.0,
                  tds_mg_l: float = 400.0, sulfate_mg_l: float = 50.0,
                  barium_mg_l: float = 0.0, strontium_mg_l: float = 0.0,
                  silice_mg_l: float = 10.0) -> Dict[str, Any]:
    """Protocole de nettoyage en place (CIP) adapté au type de colmatage et à la membrane.

    Séquence : rinçage → lavage alcalin (organique/biofilm/sulfates/silice) → rinçage →
    lavage acide (carbonates/métaux) → rinçage final → contrôle d'acceptation.
    Inclut la prévention de l'entartrage (antiscalant) à partir de la qualité d'alimentation.
    Valeurs indicatives (guides constructeurs) : à valider selon la fiche membrane.
    """
    tm = type_membrane.strip().lower()
    if tm not in TYPES_MEMBRANE:
        raise EauxError(f"type_membrane : {sorted(TYPES_MEMBRANE)}")
    tc = ALIAS_COLMATAGE.get(type_colmatage.strip().lower())
    if tc is None:
        raise EauxError(f"type_colmatage : {sorted(ALIAS_COLMATAGE)}")
    if volume_circuit_m3 <= 0 or debit_circulation_m3_h <= 0:
        raise EauxError("volume_circuit_m3 et debit_circulation_m3_h > 0 requis")
    lim = TYPES_MEMBRANE[tm]
    v = volume_circuit_m3
    etapes: List[Dict[str, Any]] = []
    ordre = 1
    etapes.append(_etape(ordre, "rinçage_initial",
                         [{"produit": "eau de perméat (ou adoucie)", "concentration_pct": 0.0}],
                         "neutre", min(lim["t_max_c"], 35.0), 20.0, v,
                         f"purger le concentré (vanne ouverte), P < {lim['p_max_bar']} bar, "
                         f"débit de circulation {debit_circulation_m3_h} m3/h"))
    ordre += 1
    if tc in ("organique", "biofilm", "mixte", "inconnu", "entartrage_sulfate", "silice"):
        alcalins = [
            {"produit": "NaOH (soude)", "concentration_pct": 0.1},
            {"produit": "EDTA (chélatant)", "concentration_pct": 0.1},
            {"produit": "SDS (tensioactif)", "concentration_pct": 0.1},
        ]
        duree = 45.0
        consignes = (f"recirculation {duree:.0f} min à T <= {lim['t_max_c']:.0f} °C, P < {lim['p_max_bar']} bar")
        if tc == "biofilm":
            alcalins.append({"produit": "DBNPA (biocide)", "concentration_pct": 0.003})
            duree = 45.0
            consignes += " ; puis trempage 240 min (biofilm)"
        elif tc in ("entartrage_sulfate", "silice"):
            consignes += (" ; lavage acide peu efficace sur sulfates/silice : "
                          "privilégier alcalin + chélatant, T la plus haute admise")
        etapes.append(_etape(ordre, "lavage_alcalin", alcalins, "11-12",
                             lim["t_max_c"], duree, v, consignes))
        ordre += 1
        if tc == "biofilm":
            etapes.append(_etape(ordre, "trempage_biocide",
                                 [{"produit": "DBNPA (biocide)", "concentration_pct": 0.003}],
                                 "11-12", lim["t_max_c"], 240.0, v,
                                 "arrêt de la recirculation, trempage statique"))
            ordre += 1
        etapes.append(_etape(ordre, "rinçage_intermediaire",
                             [{"produit": "eau de perméat", "concentration_pct": 0.0}],
                             "neutre", min(lim["t_max_c"], 35.0), 15.0, v,
                             "évacuer la solution alcaline"))
        ordre += 1
    if tc in ("entartrage_carbonate", "metaux", "mixte", "inconnu"):
        acide = ([{"produit": "acide citrique", "concentration_pct": 2.0}]
                 if tc in ("entartrage_carbonate", "metaux")
                 else [{"produit": "acide citrique", "concentration_pct": 2.0},
                       {"produit": "HCl dilué", "concentration_pct": 0.2}])
        etapes.append(_etape(ordre, "lavage_acide", acide, "2-3",
                             min(lim["t_max_c"], 35.0), 45.0, v,
                             "carbonates (CaCO3) et oxydes métalliques (Fe/Mn) ; "
                             "ne jamais mélanger acide et chlore"))
        ordre += 1
    etapes.append(_etape(ordre, "rinçage_final",
                         [{"produit": "eau de perméat", "concentration_pct": 0.0}],
                         "6-8", min(lim["t_max_c"], 35.0), 20.0, v,
                         "jusqu'à pH neutre et conductivité < 1,2x celle de l'alimentation"))
    return {
        "type_colmatage": tc,
        "type_membrane": tm,
        "limites_membrane": lim,
        "volume_circuit_m3": volume_circuit_m3,
        "debit_circulation_m3_h": debit_circulation_m3_h,
        "etapes": etapes,
        "duree_totale_min": sum(e["duree_min"] for e in etapes),
        "critere_acceptation": {
            "flux_normalise_recupere_pct_min": 95.0,
            "ndp_max_rapport_reference": 1.15,
            "sinon": "répéter la séquence (max 2 fois) puis envisager le remplacement des éléments",
        },
        "prevention_entartrage": antiscalant(ph_alim, temperature_alim_c, calcium_mg_l,
                                             tac_mg_l_caco3, tds_mg_l, sulfate_mg_l,
                                             barium_mg_l, strontium_mg_l, silice_mg_l),
        "unites": {"volume": "m3", "debit": "m3/h", "pression": "bar", "temperature": "°C",
                   "duree": "min", "concentration": "% massique", "quantite": "kg"},
        "source": "guides CIP FilmTec/DuPont, Hydranautics, Toray — valeurs indicatives à valider selon la fiche membrane",
    }


# ------------------------------------------------------- indicateur prédictif
def indicateur_predictif(temps_j: str, valeurs: str, parametre: str = "flux",
                         reference: float = 0.0, seuil_pct: float = 10.0) -> Dict[str, Any]:
    """Indicateur prédictif : tendance linéaire d'un indicateur normalisé (flux LMH ou NDP bar).

    Régression y = a + b·t ; estime les jours avant le seuil de lavage usuel
    (baisse de 10-15 % du flux normalisé, ou hausse de 15 % du NDP — ASTM D4195).
    Niveaux : ok / surveillance (<= 30 j) / alerte (<= 7 j) / cip_requise.
    """
    t = _parse_serie(temps_j, "temps_j")
    y = _parse_serie(valeurs, "valeurs")
    if len(t) != len(y):
        raise EauxError("temps_j et valeurs : même nombre de points")
    p = parametre.strip().lower()
    if p not in ("flux", "dp"):
        raise EauxError("parametre : flux|dp")
    if not 1.0 <= seuil_pct <= 50.0:
        raise EauxError("seuil_pct dans [1, 50] requis")
    if reference < 0:
        raise EauxError("reference >= 0 requise")
    if p == "flux" and any(v <= 0 for v in y):
        raise EauxError("valeurs de flux > 0 requises")
    if p == "dp" and any(v < 0 for v in y):
        raise EauxError("valeurs de dp >= 0 requises")
    reg = _regression(t, y)
    b = reg["b"]
    ref = reference if reference > 0 else y[0]
    y_last = y[-1]
    if p == "flux":
        seuil = ref * (1.0 - seuil_pct / 100.0)
        depasse = y_last <= seuil
        jours = None if b >= 0 else ((seuil - y_last) / b if y_last > seuil else 0.0)
    else:
        seuil = ref * (1.0 + seuil_pct / 100.0)
        depasse = y_last >= seuil
        jours = None if b <= 0 else ((seuil - y_last) / b if y_last < seuil else 0.0)
    if depasse:
        niveau = "cip_requise"
    elif jours is not None and jours <= 7.0:
        niveau = "alerte"
    elif jours is not None and jours <= 30.0:
        niveau = "surveillance"
    else:
        niveau = "ok"
    return {
        "parametre": p,
        "reference": round(ref, 4),
        "seuil": round(seuil, 4),
        "valeur_actuelle": round(y_last, 4),
        "pente_par_jour": round(b, 6),
        "r2": round(reg["r2"], 4) if reg["r2"] is not None else None,
        "jours_avant_cip": round(jours, 1) if jours is not None else None,
        "niveau": niveau,
        "seuil_pct": seuil_pct,
        "unites": {"temps": "j", "flux": "LMH", "dp": "bar", "pente": "unité/j"},
        "source": "régression linéaire ; seuils de lavage usuels 10-15 % (ASTM D4195)",
    }
