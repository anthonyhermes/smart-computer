"""Tests du dimensionnement (hydraulique, équilibres, membranes, OPEX, bio, DTG)."""

import pytest

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_dim import (bassin_tampon, bilan_evaporation, breakpoint_chlore,
                                           bpe_elevation, ct_desinfection, daf, decanteur_hazen,
                                           dose_uv, filtres_plantes, floculation, lsi_rsi,
                                           mbbr, membrane_uf, npsh, opex_m3, pertes_charge,
                                           pompage, ratio_fe_p, sbr, solubilite_metal,
                                           sor_depuis_aor, stress_dtg)


def test_decanteur_hazen():
    res = decanteur_hazen(100.0, v_hazen_m_h=1.0, tsh_min=90.0)
    assert res["surface_m2"] == pytest.approx(100.0)
    assert res["volume_m3"] == pytest.approx(150.0)
    assert res["hauteur_m"] == pytest.approx(1.5)


def test_daf():
    res = daf(100.0, 100.0, ratio_as=0.02, pression_bar=5.0)
    assert res["debit_solides_kg_h"] == pytest.approx(10.0)
    assert res["debit_air_nm3_h"] == pytest.approx(0.2 / 1.29, abs=0.01)
    assert res["debit_pressurise_m3_h"] == pytest.approx(0.2 / (0.024 * 5.0), abs=0.01)


def test_floculation_camp():
    res = floculation(100.0, gradient_g_s=40.0, t_s=1200.0)
    assert res["volume_m3"] == pytest.approx(100.0 * 1200 / 3600, abs=0.01)
    assert res["camp_g_s"] == pytest.approx(48000.0)
    assert res["ok_cisaillement"] is True


def test_pompage_et_npsh():
    pc = pertes_charge(100.0, 0.3, 100.0)
    assert pc["vitesse_m_s"] == pytest.approx((100 / 3600) / (3.14159 * 0.09 / 4), abs=1e-3)
    p = pompage(100.0, hmt_m=20.0, rendement=0.7)
    assert p["puissance_hydraulique_kw"] == pytest.approx(1000 * 9.81 * (100 / 3600) * 20 / 1000, abs=0.01)
    assert p["puissance_absorbee_kw"] == pytest.approx(p["puissance_hydraulique_kw"] / 0.7, abs=0.01)
    n = npsh()
    assert n["ok"] is True
    assert n["npsh_disponible_m"] == pytest.approx((101325 - 3000) / (1000 * 9.81) - 3.0, abs=0.01)


def test_lsi_rsi_cohärence():
    res = lsi_rsi(7.5, 20.0, 100.0, 200.0, 400.0)
    assert res["lsi"] == pytest.approx(7.5 - res["phs"])
    assert res["rsi"] == pytest.approx(2 * res["phs"] - 7.5)
    assert res["tendance"] in ("entartrante", "corrosive", "équilibrée")


def test_solubilite_cuivre_ph_basique():
    res = solubilite_metal("Cu", 9.0)
    assert res["concentration_residuelle_mg_l"] < 0.1
    assert res["sous_limite_0_1_mg_l"] is True
    res_acide = solubilite_metal("Cu", 5.0)
    assert res_acide["concentration_residuelle_mg_l"] > res["concentration_residuelle_mg_l"]


def test_ratio_fe_p():
    res = ratio_fe_p(1.0, 10.0)
    mol_p = 1e-3 / 30.97
    mol_fe = 10e-3 / 55.845
    assert res["beta_fe_p_molaire"] == pytest.approx(mol_fe / mol_p, abs=0.01)


def test_membrane_uf_flux_net():
    res = membrane_uf(1000.0, flux_lmh=60.0, duree_filtration_min=30.0, duree_retrolavage_min=2.0,
                      perte_ceb_pct=5.0)
    flux_net = 60.0 * (30.0 / 32.0) * 0.95
    assert res["flux_net_lmh"] == pytest.approx(flux_net, abs=0.01)
    assert res["surface_m2"] == pytest.approx(1000.0 * 1000.0 / (flux_net * 24.0), abs=0.5)


def test_desinfection():
    assert ct_desinfection(1.0, 20.0)["efficace"] is True
    assert ct_desinfection(0.1, 20.0)["efficace"] is False
    assert breakpoint_chlore(0.5, 0.5)["dose_breakpoint_mg_l"] == pytest.approx(4.3)
    assert dose_uv(40.0, 90.0)["dose_efficace_mj_cm2"] == pytest.approx(36.0)
    assert dose_uv(40.0, 90.0)["conforme_40"] is False
    assert dose_uv(50.0, 90.0)["conforme_40"] is True


def test_sor_et_opex():
    res = sor_depuis_aor(500.0)
    cs_t = 9.08 * 0.95
    sor = 500.0 * 9.08 / (0.8 * (cs_t - 2.0))
    assert res["sor_kg_o2_j"] == pytest.approx(sor, abs=0.5)
    assert res["debit_air_nm3_h"] > 0
    op = opex_m3(1000.0, kwh_j=300.0, prix_kwh=0.20, reactifs_eur_j=20.0)
    assert op["opex_eur_j"] == pytest.approx(80.0)
    assert op["opex_eur_m3"] == pytest.approx(0.08)


def test_zld():
    b = bpe_elevation(50000.0)
    assert b["bpe_c"] == pytest.approx(0.51 * 5.0**0.9, abs=0.01)
    e = bilan_evaporation(100.0, 90.0)
    assert e["energie_kj_j"] == pytest.approx(90.0 * 1000.0 * 2257.0)
    assert e["concentrat_m3_j"] == pytest.approx(10.0)


def test_bio_avance():
    m = mbbr(1000.0, 200.0)
    assert m["surface_media_m2"] == pytest.approx(40000.0)
    assert m["volume_cuve_m3"] == pytest.approx(160.0)
    f = filtres_plantes(1000.0, 200.0)
    assert f["surface_m2"] == pytest.approx(200.0 / 60.0 * 10000.0, abs=1.0)
    s = sbr(1000.0, 200.0, cycles_par_j=4, fcv=0.25)
    assert s["volume_par_cycle_m3"] == pytest.approx(250.0)
    assert s["volume_bassin_m3"] == pytest.approx(1000.0)


def test_dtg_dynamique():
    t = bassin_tampon(1000.0, 2500.0, duree_pointe_h=2.0)
    assert t["volume_tampon_m3"] == pytest.approx(125.0)
    st = stress_dtg(1000.0, [{"nom": "hiver", "concentration": 80.0},
                             {"nom": "ete", "concentration": 120.0}], limite_mg_l=100.0)
    assert st["dtg_ok"] is False
    assert st["scenarios"][1]["depasse"] is True


def test_parametres_invalides():
    with pytest.raises(EauxError):
        decanteur_hazen(0.0)
    with pytest.raises(EauxError):
        bassin_tampon(2000.0, 1000.0)
    with pytest.raises(EauxError):
        solubilite_metal("Pb", 7.0)


def test_skills_dim_enregistres():
    from hermes_local.espaces.skills import BUILTIN_SKILLS
    for nom in ("eaux_decanteur", "eaux_daf", "eaux_floculation", "eaux_pompage", "eaux_equilibres",
                "eaux_membrane_uf", "eaux_desinfection", "eaux_oxygene_opex", "eaux_zld",
                "eaux_bio_avance", "eaux_dtg", "eaux_phreeqc", "eaux_aeration_asm2d"):
        assert nom in BUILTIN_SKILLS
        assert BUILTIN_SKILLS[nom].write is False


def test_phreeqc_embarque():
    pytest.importorskip("phreeqpython")
    from hermes_local.espaces.eaux_dim import equilibre_phreeqc
    res = equilibre_phreeqc(ph=7.5, temperature_c=20.0, calcium_mg_l=100.0, tac_mg_l_caco3=200.0)
    assert res["moteur"].startswith("PHREEQC")
    assert res["ph"] == pytest.approx(7.5, abs=0.01)
    assert -2.0 < res["lsi"] < 2.0
    assert res["tendance"] in ("entartrante", "corrosive", "équilibrée")
    with pytest.raises(EauxError):
        equilibre_phreeqc(ph=0.0)


def test_lsi_formule_corrigee_coherent_avec_phreeqc():
    """Audit : à pH 7,5 / 20 °C / Ca 100 / TAC 200 / TDS 400, LSI doit être
    positif comme PHREEQC (+0,366), pas négatif (-1,82 avec l'ancienne formule)."""
    res = lsi_rsi(7.5, 20.0, 100.0, 200.0, 400.0)
    assert res["lsi"] > 0, f"LSI incohérent avec PHREEQC : {res['lsi']}"
    assert res["lsi"] == pytest.approx(0.157, abs=0.05)
    assert res["tendance"] in ("équilibrée", "entartrante")


def test_phreeqc_auto_balance_ions():
    pytest.importorskip("phreeqpython")
    from hermes_local.espaces.eaux_dim import equilibre_phreeqc
    res = equilibre_phreeqc(ph=7.5, calcium_mg_l=100.0, tac_mg_l_caco3=200.0,
                            chlorure_mg_l=0.0, auto_balance_ions=True)
    assert res["auto_equilibrage"] is True
    assert abs(res["balance_ionique_meq_l"]) > 0.05  # écart avant correction


def test_fractionnement_conservation_masse():
    from hermes_local.espaces.eaux_dim import fractionnement_dco
    res = fractionnement_dco(450.0, 200.0, 300.0, 40.0, 8.0)
    v = res["vecteur_asm2d"]
    assert res["conservation_ok"] is True
    assert sum(v.values()) == pytest.approx(res["somme_dco_g_m3"], abs=0.01)
    assert res["somme_dco_g_m3"] <= 450.0
    with pytest.raises(EauxError):
        fractionnement_dco(0.0)


def test_filiere_convergence():
    from hermes_local.espaces.eaux_dim import filiere
    res = filiere(1000.0, 450.0, dco_limite_g_m3=90.0)
    assert 1 <= res["passes_effectuees"] <= 3
    assert res["charge_finale_kg_j"] > 0
    assert res["opex_eur_m3"] > 0
    assert len(res["historique"]) == res["passes_effectuees"]


def test_skills_orchestration_enregistres():
    from hermes_local.espaces.skills import BUILTIN_SKILLS
    for nom in ("eaux_fractionnement", "eaux_filiere"):
        assert nom in BUILTIN_SKILLS
        assert BUILTIN_SKILLS[nom].write is False
