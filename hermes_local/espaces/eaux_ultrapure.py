"""
Eau ultrapure & EDI — électrodéionisation et chaînes UPW (chantier C43, lot 9d).

Domaines cibles : semi-conducteurs (SEMI F63), pharmacie (USP <645> / EP 2.2.20,
eau purifiée PW / WFI), power (ASTM D1193 type I). Pur Python stdlib, 100 % local
et déterministe :

- résistivité / conductivité : conversion exacte ρ [MΩ·cm] = 1 / κ [µS/cm],
  correction de température (α ≈ 2 %/°C) et limite théorique de l'eau pure
  (≈ 18,24 MΩ·cm à 25 °C) calculée depuis Kw(T) et les conductances ioniques
  limites de H+ et OH- ;
- conformité aux spécifications usuelles (table embarquée, valeurs indicatives) ;
- modèle 0D déterministe d'électrodéionisation (EDI) : courant limite
  (couche limite de Nernst), taux de dessalement, débit de concentrât,
  puissance électrique et énergie spécifique (kWh/m³ de diluat) ;
- oxydation UV 185 nm du COT (cinétique du 1er ordre) ;
- bilan de chaîne ultrapure RO -> EDI -> UV -> lit mixte : qualité étage par
  étage (sels, TOC, silice), débits de rejet, énergie, conformité finale ;
- réutilisation, en import différé, des skills WaterTAP existants
  (`eaux_osmose`, `eaux_echange_ions`) quand `avec_watertap=True` — repli
  déterministe avec note explicite si WaterTAP/IPOPT est absent.

ATTENTION : dimensionnement préliminaire (niveaux 3-4, non calé sur site).
Les rendements de rejet et corrélations sont des hypothèses usuelles à valider
avec les fiches fournisseurs (Ovivo, Veolia, Suez...) et des essais pilote.

Compatibilité : Python 3.12+. Aucun appel LLM dans les calculs métier.
"""

import math
from typing import Any, Dict, List, Optional

from hermes_local.espaces.eaux import EauxError

__all__ = [
    "SPECS_ULTRAPURE",
    "RESISTIVITE_LIMITE_UPW_MOHM_CM",
    "resistivite_theorique_eau_pure",
    "conversion_resistivite",
    "resistivite",
    "conformite_ultrapure",
    "edi",
    "uv_oxydation_toc",
    "chaine_ultrapure",
]

# ---------------------------------------------------------------------------
# Constantes physiques (tables usuelles, 25 °C)
# ---------------------------------------------------------------------------

FARADAY_C_MOL = 96485.0  # constante de Faraday, C/mol
MASSE_MOLAIRE_NACL_G_MOL = 58.44  # équivalent sel, g/mol
LAMBDA_H_25C = 349.8    # conductance ionique limite H+, S·cm²/mol
LAMBDA_OH_25C = 198.3   # conductance ionique limite OH-, S·cm²/mol
LAMBDA_NACL_EQUIV_25C = 126.4  # λ(Na+) 50,1 + λ(Cl-) 76,3 : sels résiduels en équivalent NaCl

RESISTIVITE_LIMITE_UPW_MOHM_CM = 18.2  # spec UPW à 25 °C (ASTM type I / SEMI F63 / power)
CONDUCTIVITE_LIMITE_UPW_US_CM = 0.055  # 1 / 18,2 µS/cm
KAPPA_EAU_PURE_25C_US_CM = 0.0548      # limite théorique eau pure à 25 °C -> ρ = 18,24 MΩ·cm

# Spécifications usuelles (valeurs indicatives, à 25 °C sauf mention)
SPECS_ULTRAPURE: Dict[str, Dict[str, Any]] = {
    "semi_f63": {
        "libelle": "UPW semi-conducteurs (SEMI F63)",
        "resistivite_min_mohm_cm": 18.2,
        "conductivite_max_us_cm": 0.055,
        "toc_max_ug_l": 1.0,
        "sio2_max_ug_l": 0.5,
        "source": "SEMI F63 (valeurs indicatives usuelles)",
    },
    "astm_type1": {
        "libelle": "ASTM D1193 Type I (ultrapure, laboratoire)",
        "resistivite_min_mohm_cm": 18.0,
        "conductivite_max_us_cm": 0.056,
        "toc_max_ug_l": 50.0,
        "sio2_max_ug_l": 3.0,
        "na_max_ug_l": 1.0,
        "cl_max_ug_l": 1.0,
        "source": "ASTM D1193, table usuelle (valeurs indicatives)",
    },
    "astm_type2": {
        "libelle": "ASTM D1193 Type II (usage général haut de gamme)",
        "resistivite_min_mohm_cm": 1.0,
        "conductivite_max_us_cm": 1.0,
        "toc_max_ug_l": 50.0,
        "sio2_max_ug_l": 3.0,
        "source": "ASTM D1193, table usuelle (valeurs indicatives)",
    },
    "iso_grade1": {
        "libelle": "ISO 3696 grade 1 (analyse sensible)",
        "resistivite_min_mohm_cm": 10.0,
        "conductivite_max_us_cm": 0.1,
        "toc_max_ug_l": 50.0,
        "sio2_max_ug_l": 10.0,
        "source": "ISO 3696:1987, grade 1 (valeurs indicatives)",
    },
    "usp_pw": {
        "libelle": "Eau purifiée pharmacopea (USP <645> / EP 2.2.20, PW ; WFI : endotoxines)",
        "conductivite_max_us_cm": 1.3,  # limite à 25 °C (étape 1, hors compensation)
        "resistivite_min_mohm_cm": None,
        "toc_max_ug_l": 500.0,
        "endotoxines_max_eu_ml": 0.25,
        "source": "USP <645> / EP 2.2.20 (valeurs indicatives)",
    },
}

ALIAS_SPECS: Dict[str, str] = {
    "semi": "semi_f63", "f63": "semi_f63", "upw": "semi_f63", "semiconducteur": "semi_f63",
    "astm1": "astm_type1", "type1": "astm_type1", "astm_i": "astm_type1",
    "astm2": "astm_type2", "type2": "astm_type2", "astm_ii": "astm_type2",
    "iso1": "iso_grade1", "grade1": "iso_grade1", "iso_grade_1": "iso_grade1",
    "usp": "usp_pw", "pw": "usp_pw", "wfi": "usp_pw", "pharma": "usp_pw", "eau_purifiee": "usp_pw",
}


def _normaliser_spec(spec: str) -> str:
    """Retourne la clé canonique d'une spec (lève les alias usuels)."""
    cle = str(spec).strip().lower().replace(" ", "_").replace("-", "_")
    cle = ALIAS_SPECS.get(cle, cle)
    if cle not in SPECS_ULTRAPURE:
        raise EauxError(
            f"spec inconnue : {spec!r} (attendu : {', '.join(sorted(SPECS_ULTRAPURE))})")
    return cle


def _kw_eau(temperature_c: float) -> float:
    """Produit ionique de l'eau Kw (mol²/L²) — corrélation usuelle en T (K)."""
    t_k = 273.15 + temperature_c
    return 10.0 ** (-4470.99 / t_k + 6.0875 - 0.01706 * t_k)


# ---------------------------------------------------------------------------
# Résistivité / conductivité
# ---------------------------------------------------------------------------

def resistivite_theorique_eau_pure(temperature_c: float = 25.0) -> Dict[str, Any]:
    """
    Limite théorique de résistivité de l'eau pure : seuls H+ et OH- issus de
    l'autoprotolyse (Kw) conduisent le courant. ≈ 18,24 MΩ·cm à 25 °C.
    """
    if not 0.0 < temperature_c < 100.0:
        raise EauxError("température dans ]0, 100[ °C requise (eau liquide)")
    kw = _kw_eau(temperature_c)
    kw_25 = _kw_eau(25.0)
    # ancré sur la limite usuelle à 25 °C : κ = 0,0548 µS/cm -> ρ = 18,24 MΩ·cm
    # (Kw(25 °C) = 1e-14, λ(H+) = 349,8 + λ(OH-) = 198,3 S·cm²/mol) ; la dépendance
    # en température vient de Kw(T) : κ(T) = κ(25 °C)·sqrt(Kw(T)/Kw(25 °C))
    kappa_us_cm = KAPPA_EAU_PURE_25C_US_CM * math.sqrt(kw / kw_25)
    rho_mohm_cm = 1.0 / kappa_us_cm         # MΩ·cm (ρ[MΩ·cm] = 1/κ[µS/cm])
    return {
        "modele": "eau pure : H+/OH- issus de Kw(T), ancré à 18,24 MΩ·cm à 25 °C (κ = 0,0548 µS/cm)",
        "temperature_c": temperature_c,
        "kw_mol2_l2": kw,
        "h_conc_mol_l": math.sqrt(kw),
        "conductivite_us_cm": round(kappa_us_cm, 6),
        "resistivite_mohm_cm": round(rho_mohm_cm, 4),
        "unites": {"temperature_c": "°C", "kw_mol2_l2": "mol²/L²",
                   "h_conc_mol_l": "mol/L", "conductivite_us_cm": "µS/cm",
                   "resistivite_mohm_cm": "MΩ·cm"},
        "sources": [
            "ancre 25 °C : Kw = 1e-14, λ(H+) = 349,8 ; λ(OH-) = 198,3 S·cm²/mol -> κ = 0,0548 µS/cm, ρ = 18,24 MΩ·cm",
            "dépendance en température : Kw(T), corrélation log10(Kw) = -4470,99/T(K) + 6,0875 - 0,01706·T(K), κ ∝ sqrt(Kw)",
        ],
    }


def conversion_resistivite(conductivite_us_cm: Optional[float] = None,
                           resistivite_mohm_cm: Optional[float] = None) -> Dict[str, Any]:
    """Conversion exacte ρ [MΩ·cm] = 1 / κ [µS/cm] (exactement une des deux entrées)."""
    if (conductivite_us_cm is None) == (resistivite_mohm_cm is None):
        raise EauxError("fournir exactement une entrée : conductivite_us_cm OU resistivite_mohm_cm")
    if conductivite_us_cm is not None:
        if conductivite_us_cm <= 0:
            raise EauxError("conductivite_us_cm > 0 requise")
        return {
            "modele": "conversion exacte ρ [MΩ·cm] = 1 / κ [µS/cm]",
            "conductivite_us_cm": conductivite_us_cm,
            "resistivite_mohm_cm": round(1.0 / conductivite_us_cm, 6),
            "unites": {"conductivite_us_cm": "µS/cm", "resistivite_mohm_cm": "MΩ·cm"},
            "sources": ["définition : ρ = 1/κ"],
        }
    if resistivite_mohm_cm <= 0:
        raise EauxError("resistivite_mohm_cm > 0 requise")
    return {
        "modele": "conversion exacte κ [µS/cm] = 1 / ρ [MΩ·cm]",
        "resistivite_mohm_cm": resistivite_mohm_cm,
        "conductivite_us_cm": round(1.0 / resistivite_mohm_cm, 8),
        "unites": {"resistivite_mohm_cm": "MΩ·cm", "conductivite_us_cm": "µS/cm"},
        "sources": ["définition : κ = 1/ρ"],
    }


def conformite_ultrapure(spec: str = "semi_f63",
                         conductivite_us_cm: Optional[float] = None,
                         resistivite_mohm_cm: Optional[float] = None,
                         toc_ug_l: Optional[float] = None,
                         sio2_ug_l: Optional[float] = None,
                         na_ug_l: Optional[float] = None,
                         cl_ug_l: Optional[float] = None,
                         endotoxines_eu_ml: Optional[float] = None) -> Dict[str, Any]:
    """
    Vérifie des mesures (à 25 °C) contre une spécification embarquée.
    `conforme` est global : True si toutes les mesures fournies passent.
    """
    cle = _normaliser_spec(spec)
    s = SPECS_ULTRAPURE[cle]
    mesures = {
        "conductivite_us_cm": conductivite_us_cm,
        "resistivite_mohm_cm": resistivite_mohm_cm,
        "toc_ug_l": toc_ug_l,
        "sio2_ug_l": sio2_ug_l,
        "na_ug_l": na_ug_l,
        "cl_ug_l": cl_ug_l,
        "endotoxines_eu_ml": endotoxines_eu_ml,
    }
    if all(v is None for v in mesures.values()):
        raise EauxError("au moins une mesure requise (conductivité, résistivité, TOC, SiO2, Na, Cl, endotoxines)")
    for k, v in mesures.items():
        if v is not None and v < 0:
            raise EauxError(f"{k} >= 0 requis")
    # si une seule des deux est fournie, l'autre est déduite (conversion exacte)
    if mesures["conductivite_us_cm"] is None and mesures["resistivite_mohm_cm"] is not None:
        mesures["conductivite_us_cm"] = 1.0 / mesures["resistivite_mohm_cm"]
    if mesures["resistivite_mohm_cm"] is None and mesures["conductivite_us_cm"] is not None:
        mesures["resistivite_mohm_cm"] = 1.0 / mesures["conductivite_us_cm"]

    verifications: Dict[str, Any] = {}
    depassements: List[str] = []
    paires = (
        ("conductivite_us_cm", "conductivite_max_us_cm"),
        ("resistivite_mohm_cm", "resistivite_min_mohm_cm"),
        ("toc_ug_l", "toc_max_ug_l"),
        ("sio2_ug_l", "sio2_max_ug_l"),
        ("na_ug_l", "na_max_ug_l"),
        ("cl_ug_l", "cl_max_ug_l"),
        ("endotoxines_eu_ml", "endotoxines_max_eu_ml"),
    )
    for cle_mes, cle_spec in paires:
        limite = s.get(cle_spec)
        mesure = mesures[cle_mes]
        if limite is None or mesure is None:
            continue
        if cle_spec.startswith(("conductivite", "toc", "sio2", "na", "cl", "endotoxines")):
            ok = mesure <= limite + 1e-12
        else:  # résistivité : minimum requis
            ok = mesure >= limite - 1e-9
        verifications[cle_mes] = {
            "mesure": round(mesure, 8),
            "limite_spec": limite,
            "conforme": ok,
        }
        if not ok:
            depassements.append(
                f"{cle_mes} = {mesure:.6g} hors spec {cle_spec} = {limite:g} ({s['libelle']})")
    return {
        "spec": cle,
        "libelle": s["libelle"],
        "verifications": verifications,
        "conforme": all(v["conforme"] for v in verifications.values()),
        "depassements": depassements,
        "source": s["source"],
    }


def resistivite(conductivite_us_cm: Optional[float] = None,
                resistivite_mohm_cm: Optional[float] = None,
                temperature_mesure_c: float = 25.0,
                temperature_reference_c: float = 25.0,
                alpha_par_c: float = 0.02,
                spec: str = "semi_f63") -> Dict[str, Any]:
    """
    Convertit résistivité <-> conductivité, corrige à la température de référence
    (κ(T) ≈ κ(Tref)·[1 + α·(T − Tref)], α ≈ 0,02 /°C par défaut) et vérifie la
    conformité à une spec ultrapure (évaluée à la température de référence).
    """
    conv = conversion_resistivite(conductivite_us_cm, resistivite_mohm_cm)
    if not 0.0 < temperature_mesure_c < 100.0 or not 0.0 < temperature_reference_c < 100.0:
        raise EauxError("températures de mesure et de référence dans ]0, 100[ °C requises")
    if alpha_par_c < 0:
        raise EauxError("alpha_par_c >= 0 requis")
    kappa_mes = conv["conductivite_us_cm"]
    rho_mes = conv["resistivite_mohm_cm"]
    facteur = 1.0 + alpha_par_c * (temperature_mesure_c - temperature_reference_c)
    if facteur <= 0:
        raise EauxError("correction thermique incohérente (facteur <= 0) : alpha ou températures invalides")
    kappa_ref = kappa_mes / facteur
    rho_ref = 1.0 / kappa_ref
    conf = conformite_ultrapure(spec=spec, conductivite_us_cm=kappa_ref, resistivite_mohm_cm=rho_ref)
    return {
        "modele": "conversion ρ = 1/κ + correction thermique linéaire κ(Tref) = κ(T)/[1 + α·(T − Tref)]",
        "conductivite_mesuree_us_cm": round(kappa_mes, 8),
        "resistivite_mesuree_mohm_cm": round(rho_mes, 6),
        "temperature_mesure_c": temperature_mesure_c,
        "temperature_reference_c": temperature_reference_c,
        "alpha_par_c": alpha_par_c,
        "conductivite_reference_us_cm": round(kappa_ref, 8),
        "resistivite_reference_mohm_cm": round(rho_ref, 6),
        "conforme": conf["conforme"],
        "spec": conf["spec"],
        "libelle_spec": conf["libelle"],
        "depassements": conf["depassements"],
        "unites": {"conductivite_mesuree_us_cm": "µS/cm", "resistivite_mesuree_mohm_cm": "MΩ·cm",
                   "temperature_mesure_c": "°C", "temperature_reference_c": "°C",
                   "alpha_par_c": "1/°C", "conductivite_reference_us_cm": "µS/cm",
                   "resistivite_reference_mohm_cm": "MΩ·cm"},
        "sources": [
            "conversion exacte ρ [MΩ·cm] = 1 / κ [µS/cm]",
            "correction thermique usuelle : α ≈ 2 %/°C pour l'eau (ultrapure ~ 5-6 %/°C près de 0,055 µS/cm, non modélisé)",
            f"spec : {conf['source']}",
        ],
    }


# ---------------------------------------------------------------------------
# EDI (électrodéionisation) — modèle 0D déterministe
# ---------------------------------------------------------------------------

def edi(debit_m3_h: float = 100.0, tds_alim_mg_l: float = 10.0,
        courant_densite_a_m2: float = 2.0, aire_membranes_m2: float = 200.0,
        fraction_concentrat: float = 0.10, nombre_cellules: int = 100,
        tension_cellule_v: float = 1.5, rendement_dessalement_max_pct: float = 99.9,
        diffusivite_m2_s: float = 1.5e-9, epaisseur_couche_limite_m: float = 20e-6) -> Dict[str, Any]:
    """
    EDI 0D déterministe. Hypothèses : sel en équivalent NaCl (M = 58,44 g/mol),
    transport limite par la couche limite de Nernst (k_m = D/δ) :
      - courant limite i_lim = F·k_m·C_alim  (A/m²) ;
      - sels retirés = I/(F·z) avec I = i·A (z = 1), d'où le taux de dessalement
        η = min(I/(F·Q·C), η_max) et TDS_sortie = TDS_alim·(1 − η) ;
      - au-delà de i_lim : dissociation de l'eau (H+/OH- régénèrent les résines
        in situ,favorable au retrait silice/bore, mais risque de précipitation
        côté concentrât) ;
      - puissance P = U·I avec U = tension_cellule × nombre de cellules.
    """
    if debit_m3_h <= 0 or tds_alim_mg_l <= 0:
        raise EauxError("debit_m3_h > 0 et tds_alim_mg_l > 0 requis")
    if courant_densite_a_m2 <= 0 or aire_membranes_m2 <= 0:
        raise EauxError("courant_densite_a_m2 > 0 et aire_membranes_m2 > 0 requis")
    if not 0.0 < fraction_concentrat < 1.0:
        raise EauxError("fraction_concentrat dans ]0, 1[ requise")
    if nombre_cellules <= 0 or tension_cellule_v <= 0:
        raise EauxError("nombre_cellules > 0 et tension_cellule_v > 0 requis")
    if not 0.0 < rendement_dessalement_max_pct <= 100.0:
        raise EauxError("rendement_dessalement_max_pct dans ]0, 100] requis")
    if diffusivite_m2_s <= 0 or epaisseur_couche_limite_m <= 0:
        raise EauxError("diffusivite_m2_s > 0 et epaisseur_couche_limite_m > 0 requis")

    q_m3_s = debit_m3_h / 3600.0
    c_mol_m3 = tds_alim_mg_l / MASSE_MOLAIRE_NACL_G_MOL  # mg/L = g/m³ ; /M -> mol/m³
    k_m = diffusivite_m2_s / epaisseur_couche_limite_m   # m/s
    i_lim = FARADAY_C_MOL * k_m * c_mol_m3               # A/m²
    courant_total_a = courant_densite_a_m2 * aire_membranes_m2
    sel_retire_mol_s = courant_total_a / FARADAY_C_MOL   # z = 1
    sel_alim_mol_s = q_m3_s * c_mol_m3
    eta = min(sel_retire_mol_s / sel_alim_mol_s, rendement_dessalement_max_pct / 100.0)
    eta = max(eta, 0.0)
    tds_sortie_mg_l = tds_alim_mg_l * (1.0 - eta)
    if courant_densite_a_m2 <= i_lim:
        regime = "sous-limite (transport membranaire suffisant)"
    else:
        regime = "sur-limite (dissociation de l'eau : régénération in situ H+/OH-)"
    debit_concentrat_m3_h = debit_m3_h * fraction_concentrat
    debit_diluat_m3_h = debit_m3_h - debit_concentrat_m3_h
    tension_stack_v = tension_cellule_v * nombre_cellules
    puissance_kw = tension_stack_v * courant_total_a / 1000.0
    energie_kwh_m3 = puissance_kw / debit_diluat_m3_h if debit_diluat_m3_h > 0 else 0.0
    return {
        "modele": "EDI 0D : i_lim = F·(D/δ)·C ; η = min(I/(F·Q·C), η_max) ; P = U·I",
        "debit_m3_h": debit_m3_h,
        "tds_alim_mg_l": tds_alim_mg_l,
        "courant_densite_a_m2": courant_densite_a_m2,
        "aire_membranes_m2": aire_membranes_m2,
        "courant_limite_a_m2": round(i_lim, 6),
        "regime": regime,
        "courant_total_a": round(courant_total_a, 4),
        "rendement_dessalement_pct": round(eta * 100.0, 4),
        "tds_sortie_mg_l": round(tds_sortie_mg_l, 6),
        "fraction_concentrat": fraction_concentrat,
        "debit_diluat_m3_h": round(debit_diluat_m3_h, 6),
        "debit_concentrat_m3_h": round(debit_concentrat_m3_h, 6),
        "nombre_cellules": nombre_cellules,
        "tension_stack_v": round(tension_stack_v, 4),
        "puissance_kw": round(puissance_kw, 6),
        "energie_kwh_m3": round(energie_kwh_m3, 6),
        "unites": {"debit_m3_h": "m³/h", "tds_alim_mg_l": "mg/L", "tds_sortie_mg_l": "mg/L",
                   "courant_densite_a_m2": "A/m²", "aire_membranes_m2": "m²",
                   "courant_limite_a_m2": "A/m²", "courant_total_a": "A",
                   "rendement_dessalement_pct": "%", "debit_diluat_m3_h": "m³/h",
                   "debit_concentrat_m3_h": "m³/h", "tension_stack_v": "V",
                   "puissance_kw": "kW", "energie_kwh_m3": "kWh/m³ de diluat"},
        "sources": [
            "courant limite : i_lim = F·k_m·C_b, k_m = D/δ (couche limite de Nernst), D(NaCl) ≈ 1,5e-9 m²/s, δ hypothèse 20 µm",
            "bilan de charge : sels retirés = I/(F·z), z = 1 (équivalent NaCl)",
            "P = U·I, U = tension_cellule × nombre de cellules (hypothèses constructeur usuelles)",
        ],
        "avertissement": "modèle 0D préliminaire (niveau 3) : à caler sur la courbe I-V du stack et le bilan du fournisseur (Ovivo, Veolia...)",
    }


# ---------------------------------------------------------------------------
# UV 185 nm (oxydation du COT)
# ---------------------------------------------------------------------------

def uv_oxydation_toc(toc_entree_ug_l: float = 50.0, dose_mj_cm2: float = 200.0,
                     k_cm2_mj: float = 0.03) -> Dict[str, Any]:
    """Oxydation UV 185 nm du COT : cinétique du 1er ordre C = C0·exp(−k·D)."""
    if toc_entree_ug_l < 0:
        raise EauxError("toc_entree_ug_l >= 0 requis")
    if dose_mj_cm2 <= 0 or k_cm2_mj <= 0:
        raise EauxError("dose_mj_cm2 > 0 et k_cm2_mj > 0 requis")
    facteur = math.exp(-k_cm2_mj * dose_mj_cm2)
    toc_sortie_ug_l = toc_entree_ug_l * facteur
    return {
        "modele": "UV 185 nm (basse pression Hg) : C = C0·exp(−k·D), CO2 ensuite retiré par dégazage/RO/lit mixte",
        "toc_entree_ug_l": toc_entree_ug_l,
        "dose_mj_cm2": dose_mj_cm2,
        "k_cm2_mj": k_cm2_mj,
        "toc_sortie_ug_l": round(toc_sortie_ug_l, 6),
        "rendement_toc_pct": round((1.0 - facteur) * 100.0, 4),
        "unites": {"toc_entree_ug_l": "µg/L", "toc_sortie_ug_l": "µg/L",
                   "dose_mj_cm2": "mJ/cm²", "k_cm2_mj": "cm²/mJ", "rendement_toc_pct": "%"},
        "sources": ["cinétique 1er ordre usuelle, k ≈ 0,03 cm²/mJ (lampe Hg basse pression 185 nm, hypothèse)"],
    }


# ---------------------------------------------------------------------------
# Bilan de chaîne ultrapure
# ---------------------------------------------------------------------------

def chaine_ultrapure(debit_m3_h: float = 100.0, tds_alim_mg_l: float = 300.0,
                     toc_alim_ug_l: float = 500.0, sio2_alim_ug_l: float = 500.0,
                     spec: str = "semi_f63",
                     passes_ro: int = 2, recovery_ro: float = 0.75,
                     rejet_ro_sels_pct: float = 99.0, rejet_ro_toc_pct: float = 90.0,
                     rejet_ro_sio2_pct: float = 98.0,
                     uv_dose_mj_cm2: float = 200.0, uv_k_cm2_mj: float = 0.03,
                     edi_courant_densite_a_m2: float = 2.0, edi_aire_m2: float = 200.0,
                     edi_fraction_concentrat: float = 0.10,
                     rejet_lit_mixte_sels_pct: float = 99.9, rejet_lit_mixte_sio2_pct: float = 99.0,
                     rejet_lit_mixte_toc_pct: float = 50.0,
                     energie_ro_kwh_m3: float = 4.0,
                     avec_watertap: bool = False) -> Dict[str, Any]:
    """
    Bilan de chaîne ultrapure type : RO (1-2 passes) -> EDI -> UV 185 nm ->
    lit mixte (polissage). Retourne la qualité étage par étage (sels, TOC,
    SiO2), la résistivité finale (κ = κ_eau_pure + sels résiduels en équivalent
    NaCl), la conformité vs `spec`, le bilan des débits et l'énergie spécifique.

    Si `avec_watertap=True`, les skills WaterTAP existants `eaux_osmose` et
    `eaux_echange_ions` sont appelés en import différé pour affiner les étages
    RO et lit mixte (repli déterministe + note si WaterTAP/IPOPT absent).
    """
    if debit_m3_h <= 0:
        raise EauxError("debit_m3_h > 0 requis")
    if min(tds_alim_mg_l, toc_alim_ug_l, sio2_alim_ug_l) < 0:
        raise EauxError("tds_alim_mg_l, toc_alim_ug_l, sio2_alim_ug_l >= 0 requis")
    if passes_ro < 1:
        raise EauxError("passes_ro >= 1 requis")
    if not 0.0 < recovery_ro < 1.0:
        raise EauxError("recovery_ro dans ]0, 1[ requis")
    for r in (rejet_ro_sels_pct, rejet_ro_toc_pct, rejet_ro_sio2_pct,
              rejet_lit_mixte_sels_pct, rejet_lit_mixte_sio2_pct, rejet_lit_mixte_toc_pct):
        if not 0.0 <= r <= 100.0:
            raise EauxError("rendements de rejet dans [0, 100] % requis")
    if not 0.0 < edi_fraction_concentrat < 1.0:
        raise EauxError("edi_fraction_concentrat dans ]0, 1[ requis")
    if energie_ro_kwh_m3 < 0:
        raise EauxError("energie_ro_kwh_m3 >= 0 requis")
    cle_spec = _normaliser_spec(spec)

    etapes: List[Dict[str, Any]] = []

    # --- Étape 1 : osmose inverse (1-2 passes) -------------------------------
    q = debit_m3_h
    tds, toc, sio2 = tds_alim_mg_l, toc_alim_ug_l, sio2_alim_ug_l
    for p in range(1, passes_ro + 1):
        q_conc = q * (1.0 - recovery_ro)
        tds *= (1.0 - rejet_ro_sels_pct / 100.0)
        toc *= (1.0 - rejet_ro_toc_pct / 100.0)
        sio2 *= (1.0 - rejet_ro_sio2_pct / 100.0)
        etapes.append({
            "etape": f"RO passe {p}",
            "debit_entree_m3_h": round(q, 6),
            "debit_permeat_m3_h": round(q - q_conc, 6),
            "debit_concentrat_m3_h": round(q_conc, 6),
            "tds_sortie_mg_l": round(tds, 6),
            "toc_sortie_ug_l": round(toc, 6),
            "sio2_sortie_ug_l": round(sio2, 6),
        })
        q = q - q_conc
    q_ro_permeat = q
    q_ro_concentrat = debit_m3_h - q_ro_permeat

    # --- Étape 2 : EDI sur le perméat RO --------------------------------------
    res_edi = edi(debit_m3_h=q_ro_permeat, tds_alim_mg_l=max(tds, 1e-9),
                  courant_densite_a_m2=edi_courant_densite_a_m2,
                  aire_membranes_m2=edi_aire_m2,
                  fraction_concentrat=edi_fraction_concentrat)
    tds_edi = res_edi["tds_sortie_mg_l"]
    q_edi_diluat = res_edi["debit_diluat_m3_h"]
    q_edi_concentrat = res_edi["debit_concentrat_m3_h"]
    etapes.append({
        "etape": "EDI",
        "debit_entree_m3_h": round(q_ro_permeat, 6),
        "debit_diluat_m3_h": round(q_edi_diluat, 6),
        "debit_concentrat_m3_h": round(q_edi_concentrat, 6),
        "tds_sortie_mg_l": round(tds_edi, 6),
        "rendement_dessalement_pct": res_edi["rendement_dessalement_pct"],
        "regime": res_edi["regime"],
        "courant_limite_a_m2": res_edi["courant_limite_a_m2"],
        "puissance_kw": res_edi["puissance_kw"],
        "energie_kwh_m3": res_edi["energie_kwh_m3"],
    })

    # --- Étape 3 : UV 185 nm (oxydation du COT) --------------------------------
    res_uv = uv_oxydation_toc(toc_entree_ug_l=toc, dose_mj_cm2=uv_dose_mj_cm2, k_cm2_mj=uv_k_cm2_mj)
    toc_uv = res_uv["toc_sortie_ug_l"]
    etapes.append({
        "etape": "UV 185 nm",
        "toc_entree_ug_l": round(toc, 6),
        "toc_sortie_ug_l": round(toc_uv, 6),
        "rendement_toc_pct": res_uv["rendement_toc_pct"],
        "dose_mj_cm2": uv_dose_mj_cm2,
    })

    # --- Étape 4 : lit mixte (polissage final) ---------------------------------
    tds_final = tds_edi * (1.0 - rejet_lit_mixte_sels_pct / 100.0)
    sio2_final = sio2 * (1.0 - rejet_lit_mixte_sio2_pct / 100.0)
    toc_final = toc_uv * (1.0 - rejet_lit_mixte_toc_pct / 100.0)
    etapes.append({
        "etape": "lit mixte (polissage)",
        "tds_sortie_mg_l": round(tds_final, 9),
        "sio2_sortie_ug_l": round(sio2_final, 6),
        "toc_sortie_ug_l": round(toc_final, 6),
    })

    # --- Qualité finale : κ = κ(eau pure 25 °C) + sels résiduels (éq. NaCl) ---
    pure = resistivite_theorique_eau_pure(25.0)
    kappa_pure_us_cm = pure["conductivite_us_cm"]
    c_res_mol_cm3 = (tds_final / MASSE_MOLAIRE_NACL_G_MOL) * 1e-6  # mol/cm³
    kappa_sels_us_cm = LAMBDA_NACL_EQUIV_25C * c_res_mol_cm3 * 1e6
    kappa_finale_us_cm = kappa_pure_us_cm + kappa_sels_us_cm
    rho_finale_mohm_cm = 1.0 / kappa_finale_us_cm

    conf = conformite_ultrapure(spec=cle_spec, conductivite_us_cm=kappa_finale_us_cm,
                                resistivite_mohm_cm=rho_finale_mohm_cm,
                                toc_ug_l=toc_final, sio2_ug_l=sio2_final)

    # --- Bilan des débits et énergie ------------------------------------------
    q_produit = q_edi_diluat  # le lit mixte ne rejette qu'une purge négligeable
    q_rejets = q_ro_concentrat + q_edi_concentrat
    energie_ro_tot_kwh_m3 = energie_ro_kwh_m3 * debit_m3_h / q_produit if q_produit > 0 else 0.0
    energie_tot_kwh_m3 = energie_ro_tot_kwh_m3 + res_edi["energie_kwh_m3"]

    # --- Option : modèles WaterTAP existants (import différé) ------------------
    watertap_info: Dict[str, Any] = {"demande": bool(avec_watertap), "disponible": False, "etapes": {}}
    if avec_watertap:
        try:
            from hermes_local.espaces import skills as _skills
            h_ro = _skills.BUILTIN_SKILLS["eaux_osmose"].handler
            h_ix = _skills.BUILTIN_SKILLS["eaux_echange_ions"].handler
            try:
                watertap_info["etapes"]["ro"] = h_ro(
                    debit_kg_s=debit_m3_h / 3.6, salinite_g_l=tds_alim_mg_l / 1000.0)
                watertap_info["disponible"] = True
            except EauxError as e:
                watertap_info["etapes"]["ro"] = {"erreur": str(e)}
            try:
                watertap_info["etapes"]["lit_mixte"] = h_ix(
                    debit_m3_s=q_produit / 3600.0, conc_cible_kg_m3=max(tds_final, 1e-9) / 1000.0)
                watertap_info["disponible"] = True
            except EauxError as e:
                watertap_info["etapes"]["lit_mixte"] = {"erreur": str(e)}
            if not watertap_info["disponible"]:
                watertap_info["note"] = ("WaterTAP/IPOPT absent : repli sur le bilan déterministe "
                                          "(résultats ci-dessus inchangés)")
        except (ImportError, KeyError) as e:
            watertap_info["erreur"] = f"skills eaux_osmose/eaux_echange_ions indisponibles : {e}"

    return {
        "modele": "chaîne UPW RO -> EDI -> UV 185 nm -> lit mixte (bilan 0D déterministe)",
        "debit_alim_m3_h": debit_m3_h,
        "tds_alim_mg_l": tds_alim_mg_l,
        "toc_alim_ug_l": toc_alim_ug_l,
        "sio2_alim_ug_l": sio2_alim_ug_l,
        "etapes": etapes,
        "qualite_finale": {
            "tds_mg_l": round(tds_final, 9),
            "toc_ug_l": round(toc_final, 6),
            "sio2_ug_l": round(sio2_final, 6),
            "conductivite_us_cm": round(kappa_finale_us_cm, 8),
            "resistivite_mohm_cm": round(rho_finale_mohm_cm, 6),
            "limite_eau_pure_mohm_cm": pure["resistivite_mohm_cm"],
        },
        "conformite": conf,
        "bilan_debits_m3_h": {
            "alimentation": round(debit_m3_h, 6),
            "produit_ultrapur": round(q_produit, 6),
            "rejets_total": round(q_rejets, 6),
            "dont_concentrat_ro": round(q_ro_concentrat, 6),
            "dont_concentrat_edi": round(q_edi_concentrat, 6),
            "ecart_bilan_m3_h": round(debit_m3_h - q_produit - q_rejets, 9),
        },
        "energie": {
            "ro_kwh_m3_produit": round(energie_ro_tot_kwh_m3, 6),
            "edi_kwh_m3_produit": res_edi["energie_kwh_m3"],
            "total_kwh_m3_produit": round(energie_tot_kwh_m3, 6),
        },
        "watertap": watertap_info,
        "unites": {"debit_m3_h": "m³/h", "tds_mg_l": "mg/L", "toc_ug_l": "µg/L",
                   "sio2_ug_l": "µg/L", "conductivite_us_cm": "µS/cm",
                   "resistivite_mohm_cm": "MΩ·cm", "kwh_m3_produit": "kWh/m³ produit"},
        "sources": [
            "rendements de rejet RO/EDI/lit mixte : hypothèses usuelles (fiche fournisseur à valider)",
            "κ finale = κ eau pure (Kw à 25 °C) + λ(NaCl éq.) × sels résiduels",
            f"spec : {conf['source']}",
        ],
        "avertissement": ("pré-dimensionnement (niveau 4) non calé sur site : valider avec les fiches "
                          "fournisseurs (Ovivo, Veolia, Suez) et un essai pilote ; la résistivité mesurée "
                          "dépend aussi du CO2 dissous (dégazage) et de la température"),
    }
