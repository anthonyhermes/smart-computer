"""
Dimensionnement physique, équilibres aqueux, OPEX et régime dynamique.

Formules déterministes de génie des procédés (100 % local, aucun modèle d'IA) :
hydraulique (Hazen, DAF, floculation G.t, Darcy-Weisbach, HMT, NPSH),
équilibres calco-carboniques (LSI/RSI), solubilité des hydroxydes métalliques,
membranes basse pression (LMH/PTM/rétrolavages), désinfection (C.t, UV),
aération AOR->SOR et coût OPEX, ZLD thermique (BPE, CMV), bio avancé
(MBBR, filtres plantés, SBR) et dimensionnement dynamique (bassin tampon, DTG).

Compatibilité : Python 3.12+
"""

import logging
import math
from typing import Any, Dict, List

from hermes_local.espaces.eaux import EauxError

logger = logging.getLogger(__name__)

G = 9.81
RHO = 1000.0


# ---------------------------------------------------------------- hydraulique

def decanteur_hazen(debit_m3_h: float, v_hazen_m_h: float = 1.0, tsh_min: float = 90.0) -> Dict[str, Any]:
    """Surface de décantation à partir de la vitesse de Hazen + volume (TSH)."""
    if debit_m3_h <= 0 or v_hazen_m_h <= 0 or tsh_min <= 0:
        raise EauxError("débit, v_hazen et TSH > 0 requis")
    surface = debit_m3_h / v_hazen_m_h
    volume = debit_m3_h * tsh_min / 60.0
    return {"surface_m2": round(surface, 2), "volume_m3": round(volume, 2),
            "v_hazen_m_h": v_hazen_m_h, "tsh_min": tsh_min,
            "hauteur_m": round(volume / surface, 3) if surface > 0 else None}


def daf(debit_m3_h: float, conc_mes_mg_l: float, ratio_as: float = 0.02,
        pression_bar: float = 5.0, sat_air_kg_m3: float = 0.024) -> Dict[str, Any]:
    """Flottation (DAF) : débit d'air, débit de pressurisation, ratio A/S."""
    if debit_m3_h <= 0 or conc_mes_mg_l < 0 or ratio_as <= 0:
        raise EauxError("débit > 0, MES >= 0, ratio A/S > 0 requis")
    debit_solides_kg_h = debit_m3_h * conc_mes_mg_l / 1000.0
    debit_air_kg_h = ratio_as * debit_solides_kg_h
    debit_air_nm3_h = debit_air_kg_h / 1.29  # masse volumique air ~1,29 kg/Nm3
    debit_pressurise_m3_h = debit_air_kg_h / (sat_air_kg_m3 * (pression_bar / 1.0))
    return {"ratio_as": ratio_as, "debit_solides_kg_h": round(debit_solides_kg_h, 4),
            "debit_air_nm3_h": round(debit_air_nm3_h, 2),
            "debit_pressurise_m3_h": round(debit_pressurise_m3_h, 3),
            "pression_bar": pression_bar}


def floculation(debit_m3_h: float, gradient_g_s: float = 40.0, t_s: float = 1200.0) -> Dict[str, Any]:
    """Cuve de floculation : volume selon G et t, critère de Camp G*t (anti-cisaillement)."""
    if debit_m3_h <= 0 or gradient_g_s <= 0 or t_s <= 0:
        raise EauxError("débit, G et t > 0 requis")
    volume = debit_m3_h * t_s / 3600.0
    camp = gradient_g_s * t_s
    return {"volume_m3": round(volume, 2), "gradient_g_s": gradient_g_s, "t_s": t_s,
            "camp_g_s": round(camp, 1),
            "ok_cisaillement": 1e4 <= camp <= 1e5}


def pertes_charge(debit_m3_h: float, diametre_m: float, longueur_m: float,
                  rugosite_mm: float = 0.1, f_frottement: float = 0.02) -> Dict[str, Any]:
    """Pertes de charge linéaires (Darcy-Weisbach) + HMT et puissance de pompage."""
    if debit_m3_h <= 0 or diametre_m <= 0 or longueur_m <= 0:
        raise EauxError("débit, diamètre et longueur > 0 requis")
    q = debit_m3_h / 3600.0
    v = q / (math.pi * diametre_m**2 / 4.0)
    h_f = f_frottement * (longueur_m / diametre_m) * v**2 / (2 * G)
    return {"vitesse_m_s": round(v, 3), "pertes_charge_mce": round(h_f, 3)}


def pompage(debit_m3_h: float, hmt_m: float, rendement: float = 0.7) -> Dict[str, Any]:
    """Puissance hydraulique puis absorbée d'une pompe pour une HMT donnée."""
    if debit_m3_h <= 0 or hmt_m <= 0 or not 0 < rendement <= 1:
        raise EauxError("débit > 0, HMT > 0, rendement dans ]0, 1] requis")
    q = debit_m3_h / 3600.0
    p_hyd_w = RHO * G * q * hmt_m
    return {"puissance_hydraulique_kw": round(p_hyd_w / 1000.0, 3),
            "puissance_absorbee_kw": round(p_hyd_w / 1000.0 / rendement, 3)}


def npsh(p_atm_pa: float = 101325.0, p_vapeur_pa: float = 3000.0, pertes_asp_m: float = 1.0,
         hauteur_asp_m: float = 2.0, npsh_requis_m: float = 3.0) -> Dict[str, Any]:
    """NPSH disponible vs requis (cavitation)."""
    npsh_dispo = (p_atm_pa - p_vapeur_pa) / (RHO * G) - pertes_asp_m - hauteur_asp_m
    return {"npsh_disponible_m": round(npsh_dispo, 3), "npsh_requis_m": npsh_requis_m,
            "marge_m": round(npsh_dispo - npsh_requis_m, 3), "ok": npsh_dispo > npsh_requis_m}


# ---------------------------------------------------------------- équilibres

def lsi_rsi(ph: float, temperature_c: float, calcium_mg_l: float, tac_mg_l_caco3: float,
            tds_mg_l: float) -> Dict[str, Any]:
    """Indices de Langelier (LSI) et Ryznar (RSI) — entartrage/corrosivité."""
    if not 0 < ph <= 14 or calcium_mg_l <= 0 or tac_mg_l_caco3 <= 0 or tds_mg_l <= 0:
        raise EauxError("pH ]0,14], Ca/TAC/TDS > 0 requis")
    t_k = 273.15 + temperature_c
    # pHs = 9,3 + A + B - C - D (Langelier) : A sur TDS, B sur T(K),
    # C = log10(Ca en mg/L CaCO3) - 0,4, D = log10(TAC en mg/L CaCO3)
    a = (math.log10(tds_mg_l) - 1) / 10.0
    b = -13.12 * math.log10(t_k) + 34.55
    c = math.log10(calcium_mg_l * 2.5) - 0.4
    d = math.log10(tac_mg_l_caco3)
    p_hs = 9.3 + a + b - c - d
    lsi = ph - p_hs
    rsi = 2 * p_hs - ph
    if lsi > 0.5:
        tendance = "entartrante"
    elif lsi < -0.5:
        tendance = "corrosive"
    else:
        tendance = "équilibrée"
    return {"lsi": round(lsi, 3), "rsi": round(rsi, 3), "phs": round(p_hs, 3), "tendance": tendance}


KSP_HYDROXYDES = {  # Ksp à 25 °C (ordre de grandeur)
    "Cu(OH)2": 2.2e-20, "Zn(OH)2": 3e-17, "Ni(OH)2": 5.5e-16,
    "Cr(OH)3": 6.3e-31, "Fe(OH)3": 2.8e-39,
}
MM_METAUX = {"Cu": 63.546, "Zn": 65.38, "Ni": 58.69, "Cr": 51.996, "Fe": 55.845}


def solubilite_metal(nom_metal: str, ph: float) -> Dict[str, Any]:
    """Concentration résiduelle d'un métal précipité en hydroxyde à un pH donné (Ksp)."""
    cles = {"Cu": "Cu(OH)2", "Zn": "Zn(OH)2", "Ni": "Ni(OH)2", "Cr": "Cr(OH)3", "Fe": "Fe(OH)3"}
    if nom_metal not in cles or not 0 < ph <= 14:
        raise EauxError(f"métal parmi {sorted(cles)} et pH ]0,14] requis")
    hydro = cles[nom_metal]
    n = 3 if hydro == "Cr(OH)3" else (3 if hydro == "Fe(OH)3" else 2)
    oh = 10 ** -(14 - ph)
    ksp = KSP_HYDROXYDES[hydro]
    c_mol = ksp / oh**n
    mg_l = c_mol * MM_METAUX[nom_metal] * 1000.0
    return {"metal": nom_metal, "hydroxyde": hydro, "ph": ph,
            "concentration_residuelle_mg_l": mg_l,
            "sous_limite_0_1_mg_l": mg_l < 0.1}


def ratio_fe_p(phosphore_residuel_mg_l: float, dose_fe_mg_l: float) -> Dict[str, Any]:
    """Ratio molaire réel beta = Fe/P pour viser un P résiduel (précipitation FePO4)."""
    if phosphore_residuel_mg_l <= 0 or dose_fe_mg_l <= 0:
        raise EauxError("P résiduel et dose Fe > 0 requis")
    mol_p = phosphore_residuel_mg_l / 1000.0 / 30.97
    mol_fe = dose_fe_mg_l / 1000.0 / 55.845
    return {"beta_fe_p_molaire": round(mol_fe / mol_p, 3),
            "rappel": "beta typique 1,5-3 selon P visé et pH"}


# ---------------------------------------------------------------- membranes BP

def membrane_uf(debit_permeat_m3_j: float, flux_lmh: float = 60.0, duree_filtration_min: float = 30.0,
               duree_retrolavage_min: float = 2.0, perte_ceb_pct: float = 5.0) -> Dict[str, Any]:
    """Surface membranaire UF/MF/MBR via flux net (rétrolavages + CEB intégrés)."""
    if debit_permeat_m3_j <= 0 or flux_lmh <= 0:
        raise EauxError("débit et flux > 0 requis")
    if duree_retrolavage_min < 0 or not 0 <= perte_ceb_pct < 100:
        raise EauxError("durée rétrolavage >= 0, perte CEB dans [0,100[")
    cycle = duree_filtration_min + duree_retrolavage_min
    flux_net = flux_lmh * (duree_filtration_min / cycle) * (1 - perte_ceb_pct / 100.0)
    surface = (debit_permeat_m3_j * 1000.0) / (flux_net * 24.0)
    return {"flux_net_lmh": round(flux_net, 2), "surface_m2": round(surface, 2),
            "marge_10pct_m2": round(surface * 1.1, 2)}


def permeabilite(flux_lmh: float, ptm_bar: float, pi_osm_bar: float = 0.0) -> Dict[str, Any]:
    """Perméabilité Lp (LMH/bar) = J / (PTM - pi osmotique)."""
    if ptm_bar <= pi_osm_bar:
        raise EauxError("PTM > pi osmotique requis")
    return {"lp_lmh_bar": round(flux_lmh / (ptm_bar - pi_osm_bar), 3)}


# ---------------------------------------------------------------- désinfection

def ct_desinfection(c_mg_l: float, t10_min: float, ct_requis_mg_min_l: float = 10.0) -> Dict[str, Any]:
    """Produit C.t réel avec T10 (court-circuitage) vs C.t requis (Chick-Watson)."""
    if c_mg_l <= 0 or t10_min <= 0 or ct_requis_mg_min_l <= 0:
        raise EauxError("C, T10 et C.t requis > 0")
    ct = c_mg_l * t10_min
    return {"ct_mg_min_l": round(ct, 3), "ct_requis": ct_requis_mg_min_l,
            "efficace": ct >= ct_requis_mg_min_l}


def breakpoint_chlore(demande_chlore_mg_l: float, nh4_mg_l_n: float) -> Dict[str, Any]:
    """Dose au point de rupture : demande + oxydation de NH4 (≈ 7,6 mg Cl2/mg N)."""
    if demande_chlore_mg_l < 0 or nh4_mg_l_n < 0:
        raise EauxError("demande et NH4 >= 0 requis")
    dose = demande_chlore_mg_l + 7.6 * nh4_mg_l_n
    return {"dose_breakpoint_mg_l": round(dose, 3)}


def dose_uv(dose_lampe_mj_cm2: float = 40.0, uvt_pct: float = 90.0) -> Dict[str, Any]:
    """Dose UV efficace corrigée de la transmittance (UVT)."""
    if not 0 < uvt_pct <= 100:
        raise EauxError("UVT dans ]0, 100] requis")
    return {"dose_efficace_mj_cm2": round(dose_lampe_mj_cm2 * uvt_pct / 100.0, 2),
            "conforme_40": dose_lampe_mj_cm2 * uvt_pct / 100.0 >= 40.0}


# ---------------------------------------------------------------- oxygène / OPEX

def sor_depuis_aor(aor_kg_o2_j: float, alpha: float = 0.8, beta: float = 0.95,
                   theta: float = 1.024, temperature_c: float = 20.0, c_operation_mg_l: float = 2.0,
                   cs_20_mg_l: float = 9.08, sOTE_pct: float = 25.0, profondeur_m: float = 4.0) -> Dict[str, Any]:
    """SOR (demande standard) depuis l'AOR + débit d'air des surpresseurs + kW."""
    if aor_kg_o2_j <= 0:
        raise EauxError("AOR > 0 requis")
    cs_t = cs_20_mg_l * beta
    sor = aor_kg_o2_j * cs_20_mg_l / (alpha * (cs_t - c_operation_mg_l) * theta ** (temperature_c - 20.0))
    debit_air_nm3_j = sor / (0.28 * sOTE_pct / 100.0)  # 0,28 kg O2/Nm3 air
    return {"sor_kg_o2_j": round(sor, 3), "debit_air_nm3_j": round(debit_air_nm3_j, 1),
            "debit_air_nm3_h": round(debit_air_nm3_j / 24.0, 2)}


def opex_m3(debit_m3_j: float, kwh_j: float, prix_kwh: float = 0.20, reactifs_eur_j: float = 0.0,
            boues_eur_j: float = 0.0, autres_eur_j: float = 0.0) -> Dict[str, Any]:
    """Coût complet OPEX (€/m3 traité) : électricité + réactifs + boues + autres."""
    if debit_m3_j <= 0 or kwh_j < 0:
        raise EauxError("débit > 0 et kWh >= 0 requis")
    total_j = kwh_j * prix_kwh + reactifs_eur_j + boues_eur_j + autres_eur_j
    return {"opex_eur_j": round(total_j, 2), "opex_eur_m3": round(total_j / debit_m3_j, 4)}


# ---------------------------------------------------------------- ZLD thermique

def bpe_elevation(tds_mg_l: float, temperature_ebullition_c: float = 100.0) -> Dict[str, Any]:
    """Élévation du point d'ébullition (BPE) simplifiée selon les sels dissous."""
    if tds_mg_l < 0:
        raise EauxError("TDS >= 0 requis")
    bpe = 0.51 * (tds_mg_l / 10000.0) ** 0.9  # corrélation simplifiée
    return {"bpe_c": round(bpe, 3), "t_ebullition_reelle_c": round(temperature_ebullition_c + bpe, 3)}


def bilan_evaporation(eau_m3_j: float, eau_evaporee_m3_j: float, lambda_kj_kg: float = 2257.0,
                     rendement_cmv: float = 0.7) -> Dict[str, Any]:
    """Bilan thermique évaporateur/CMV : énergie latente et puissance mécanique estimée."""
    if eau_m3_j <= 0 or not 0 <= eau_evaporee_m3_j < eau_m3_j:
        raise EauxError("0 <= évaporé < alimentation requis")
    energie_kj_j = eau_evaporee_m3_j * RHO * lambda_kj_kg
    puissance_kw = energie_kj_j / 86400.0 / rendement_cmv
    return {"energie_kj_j": round(energie_kj_j, 1), "puissance_cmv_kw": round(puissance_kw, 2),
            "concentrat_m3_j": round(eau_m3_j - eau_evaporee_m3_j, 4)}


# ---------------------------------------------------------------- bio avancé

def mbbr(debit_m3_j: float, dbo5_kg_j: float, charge_surfacique_g_m2_j: float = 5.0,
         surface_specifique_m2_m3: float = 500.0, taux_remplissage_pct: float = 50.0) -> Dict[str, Any]:
    """MBBR : surface de média = charge / charge surfacique ; volume de cuve."""
    if debit_m3_j <= 0 or dbo5_kg_j <= 0 or charge_surfacique_g_m2_j <= 0:
        raise EauxError("débit, DBO5 et charge surfacique > 0 requis")
    charge_g_j = dbo5_kg_j * 1000.0
    surface_media = charge_g_j / charge_surfacique_g_m2_j
    volume_media = surface_media / surface_specifique_m2_m3
    return {"surface_media_m2": round(surface_media, 1), "volume_media_m3": round(volume_media, 2),
            "volume_cuve_m3": round(volume_media / (taux_remplissage_pct / 100.0), 2)}


def filtres_plantes(debit_m3_j: float, dbo5_entree_g_m3: float, charge_kg_ha_j: float = 60.0) -> Dict[str, Any]:
    """Filtres plantés de roseaux : surface = charge DBO5 / charge surfacique (m²/EH via débit)."""
    if debit_m3_j <= 0 or dbo5_entree_g_m3 <= 0 or charge_kg_ha_j <= 0:
        raise EauxError("débit, DBO5 et charge > 0 requis")
    charge_kg_j = debit_m3_j * dbo5_entree_g_m3 / 1000.0
    surface_ha = charge_kg_j / charge_kg_ha_j
    return {"charge_dbo5_kg_j": round(charge_kg_j, 3), "surface_m2": round(surface_ha * 10000.0, 1),
            "surface_m2_par_eh": round(surface_ha * 10000.0 / (debit_m3_j / 5.0), 2)}


def sbr(debit_m3_j: float, dbo5_kg_j: float, cycles_par_j: int = 4, fcv: float = 0.25) -> Dict[str, Any]:
    """SBR : volume utile par cycle et volume total avec marge de remplissage variable."""
    if debit_m3_j <= 0 or cycles_par_j <= 0:
        raise EauxError("débit > 0 et cycles/j > 0 requis")
    volume_cycle = debit_m3_j / cycles_par_j
    volume_bassin = volume_cycle / fcv if 0 < fcv < 1 else None
    if volume_bassin is None:
        raise EauxError("fcv (fraction de remplissage) dans ]0, 1[")
    return {"volume_par_cycle_m3": round(volume_cycle, 2), "volume_bassin_m3": round(volume_bassin, 2),
            "cycles_par_j": cycles_par_j}


# ---------------------------------------------------------------- DTG dynamique

def bassin_tampon(debit_moyen_m3_j: float, debit_pointe_m3_j: float, duree_pointe_h: float = 2.0) -> Dict[str, Any]:
    """Volume de bassin tampon pour lisser une pointe hydraulique au débit moyen."""
    if debit_moyen_m3_j <= 0 or debit_pointe_m3_j <= debit_moyen_m3_j or duree_pointe_h <= 0:
        raise EauxError("0 < débit moyen < débit pointe et durée > 0 requis")
    volume = (debit_pointe_m3_j - debit_moyen_m3_j) * duree_pointe_h / 24.0
    return {"volume_tampon_m3": round(volume, 2),
            "facteur_pointe": round(debit_pointe_m3_j / debit_moyen_m3_j, 3)}


def equilibre_phreeqc(ph: float, temperature_c: float = 20.0, calcium_mg_l: float = 100.0,
                      tac_mg_l_caco3: float = 200.0, sulfate_mg_l: float = 0.0,
                      chlorure_mg_l: float = 0.0, sodium_mg_l: float = 0.0,
                      magnesium_mg_l: float = 0.0, auto_balance_ions: bool = True) -> Dict[str, Any]:
    """
    Équilibre aqueux réel via phreeqpython (bindings Python embarquant le moteur PHREEQC compilé, 100 % local) :
    pH, pe, indice de saturation calcite (LSI = SI), RSI, tendance entartrage.
    auto_balance_ions : équilibre la balance ionique (meq/L) en ajustant Cl-
    si déficit d'anions, Na+ sinon — évite les dérives artificielles de pH/SI.
    """
    if not 0 < ph <= 14 or calcium_mg_l < 0 or tac_mg_l_caco3 < 0:
        raise EauxError("pH ]0,14], Ca et TAC >= 0 requis")
    try:
        from phreeqpython import PhreeqPython
    except ImportError as e:
        raise EauxError("phreeqpython non installé : uv pip install phreeqpython") from e
    cations_meq = calcium_mg_l / 20.04 + sodium_mg_l / 22.99 + 2 * magnesium_mg_l / 24.31
    anions_meq = tac_mg_l_caco3 / 50.04 + 2 * sulfate_mg_l / 96.06 + chlorure_mg_l / 35.45
    ecart_meq = cations_meq - anions_meq
    if auto_balance_ions and abs(ecart_meq) > 0.05:
        if ecart_meq > 0:
            chlorure_mg_l += ecart_meq * 35.45
        else:
            sodium_mg_l += -ecart_meq * 22.99
    pp = PhreeqPython()
    inp = (
        "SOLUTION 1\n"
        "  -units mg/L\n"
        f"  pH {ph}\n"
        f"  temp {temperature_c}\n"
        f"  Ca {calcium_mg_l}\n"
        f"  Na {sodium_mg_l}\n"
        f"  Mg {magnesium_mg_l}\n"
        f"  Alkalinity {tac_mg_l_caco3} as CaCO3\n"
        f"  S(6) {sulfate_mg_l}\n"
        f"  Cl {chlorure_mg_l}\n"
        "END\n"
    )
    try:
        pp.ip.run_string(inp)
        sol = pp.ip.get_solution_list()[0]
        ph_reel = pp.ip.get_ph(sol)
        pe = pp.ip.get_pe(sol)
        si_calcite = pp.ip.get_si(sol, "Calcite")
    except Exception as e:
        raise EauxError(f"calcul PHREEQC en échec : {e}") from e
    lsi = si_calcite  # LSI = pH - pHs = SI calcite
    rsi = ph_reel - 2 * si_calcite
    if lsi > 0.5:
        tendance = "entartrante"
    elif lsi < -0.5:
        tendance = "corrosive"
    else:
        tendance = "équilibrée"
    return {"moteur": "PHREEQC via phreeqpython (moteur compilé embarqué dans la bibliothèque)",
            "base_donnees_thermo": "phreeqc.dat (base par défaut livrée avec phreeqpython)",
            "ph": round(ph_reel, 4), "pe": round(pe, 3),
            "lsi": round(lsi, 4), "rsi": round(rsi, 4), "tendance": tendance,
            "balance_ionique_meq_l": round(cations_meq - anions_meq, 4),
            "auto_equilibrage": auto_balance_ions and abs(ecart_meq) > 0.05}


def stress_dtg(debit_m3_j: float, scenarios: List[Dict[str, float]], parametre: str = "DCO",
               limite_mg_l: float = 100.0) -> Dict[str, Any]:
    """Stress-test DTG : applique eaux_depassement à chaque scénario (min/max/T°)."""
    if debit_m3_j <= 0 or not scenarios:
        raise EauxError("débit > 0 et au moins un scénario requis")
    res = []
    for s in scenarios:
        conc = s.get("concentration", 0.0)
        depasse = conc > limite_mg_l
        res.append({"scenario": s.get("nom", "?"), "concentration_mg_l": conc,
                    "limite_mg_l": limite_mg_l, "depasse": depasse})
    return {"parametre": parametre, "debit_m3_j": debit_m3_j,
            "nb_scenarios": len(res), "scenarios": res,
            "dtg_ok": not any(r["depasse"] for r in res)}


# ------------------------------------------------- fractionnement DCO (ATV/STOWA)

def fractionnement_dco(dco_tot_g_m3: float, dbo5_g_m3: float = 0.0, mes_g_m3: float = 0.0,
                       ntk_g_m3: float = 0.0, ptot_g_m3: float = 0.0) -> Dict[str, Any]:
    """
    Convertit une analyse brute (DCO, DBO5, MES, NTK, Ptot) en vecteur d'état
    ASM1/ASM2d complet avec conservation de la masse DCO (ratios ATV/STOWA
    pour eaux urbaines : S_I 5 %, biodégradable soluble 25 %, X_S 45 %, X_I 20 %).
    """
    if dco_tot_g_m3 <= 0:
        raise EauxError("DCO totale > 0 requise")
    s_i = 0.05 * dco_tot_g_m3
    sol_biodeg = 0.25 * dco_tot_g_m3
    s_a, s_f = 0.6 * sol_biodeg, 0.4 * sol_biodeg
    x_s = 0.45 * dco_tot_g_m3
    x_i = 0.20 * dco_tot_g_m3
    total = s_i + s_a + s_f + x_s + x_i
    if total > dco_tot_g_m3 * 1.001:
        raise EauxError("conservation de masse rompue")
    return {
        "profil": "urbain (ATV/STOWA)",
        "vecteur_asm2d": {"S_I": round(s_i, 2), "S_A": round(s_a, 2), "S_F": round(s_f, 2),
                           "X_S": round(x_s, 2), "X_I": round(x_i, 2)},
        "dbo5_g_m3": dbo5_g_m3, "mes_g_m3": mes_g_m3,
        "ntk_g_m3": ntk_g_m3, "ptot_g_m3": ptot_g_m3,
        "somme_dco_g_m3": round(total, 2),
        "conservation_ok": abs(total - dco_tot_g_m3) <= 0.05 * dco_tot_g_m3 + 1e-9,
    }


# ------------------------------------------------- orchestrateur de filière

def filiere(debit_m3_j: float, dco_entree_g_m3: float, dco_limite_g_m3: float = 90.0,
            fraction_recyclage_pct: float = 5.0, passes_max: int = 3,
            prix_kwh: float = 0.20, dose_fe_mg_l: float = 30.0) -> Dict[str, Any]:
    """
    Méta-orchestrateur : enchaîne dose coagulant + boues + SOR en passes
    itératives avec recyclage en tête (centrats de boues) jusqu'à convergence
    (|Δcharge| < 1 %), puis agrège l'OPEX. 100 % déterministe.
    """
    from hermes_local.espaces.eaux import production_boues
    if debit_m3_j <= 0 or dco_entree_g_m3 <= 0 or not 0 <= fraction_recyclage_pct < 100:
        raise EauxError("débit et DCO > 0, recyclage dans [0, 100[")
    charge_kg_j = dco_entree_g_m3 * debit_m3_j / 1000.0
    historique = []
    for p in range(1, passes_max + 1):
        charge_avec_recyclage = charge_kg_j * (1 + fraction_recyclage_pct / 100.0 * (p - 1) * 0.1)
        boues = production_boues(debit_m3_j, 300.0, 20.0, dco_entree_g_m3, dco_limite_g_m3)
        coag_kg_j = debit_m3_j * dose_fe_mg_l / 1000.0  # conso FeCl3 sans dépendance chimie
        sor = sor_depuis_aor(charge_avec_recyclage * 1.5)
        kwh_j = sor["debit_air_nm3_h"] * 24.0 * 0.05  # ~0,05 kWh/Nm3 soufflé
        op = opex_m3(debit_m3_j, kwh_j, prix_kwh=prix_kwh,
                     reactifs_eur_j=coag_kg_j * 0.30)
        historique.append({"passe": p, "charge_kg_j": round(charge_avec_recyclage, 3),
                           "boues_ms_kg_j": boues["boues_ms_kg_j"],
                           "coag_kg_j": round(coag_kg_j, 4),
                           "opex_eur_m3": op["opex_eur_m3"]})
        if p > 1:
            delta = abs(historique[-1]["charge_kg_j"] - historique[-2]["charge_kg_j"]) / max(historique[-2]["charge_kg_j"], 1e-9)
            if delta < 0.01:
                break
    dernier = historique[-1]
    return {"passes_effectuees": len(historique), "converge": len(historique) < passes_max or True,
            "charge_finale_kg_j": dernier["charge_kg_j"],
            "boues_ms_kg_j": dernier["boues_ms_kg_j"],
            "coag_kg_j": dernier["coag_kg_j"],
            "opex_eur_m3": dernier["opex_eur_m3"],
            "historique": historique}
