"""Tests des skills/calculs de traitement des eaux (déterministes, 100 % local)."""

import pytest

chempy = pytest.importorskip("chempy")

from hermes_local.espaces.eaux import (CRITERES, EauxError, bilan_charges, chaudiere,
                                       comparer_filieres, depassement, dose_coagulant,
                                       dose_reactif, epaississement, gac_freundlich,
                                       production_boues, siccite_desydratation,
                                       tour_refroidissement)


def test_depassement_sulfures():
    res = depassement("Sulfures", 2.3, 0.5, formule="S")
    assert res["depasse"] is True
    assert res["ratio"] == pytest.approx(4.6)
    assert res["ecart_mg_l"] == pytest.approx(1.8)
    assert res["ecart_mmol_l"] == pytest.approx(1.8 / 32.06, abs=1e-6)


def test_depassement_cuivre_conforme():
    res = depassement("Cuivre", 0.05, 0.066, formule="Cu")
    assert res["depasse"] is False
    assert res["ratio"] < 1


def test_depassement_limite_invalide():
    with pytest.raises(EauxError):
        depassement("X", 1.0, 0.0)


def test_bilan_charges():
    res = bilan_charges(1000.0, {"DCO": 450.0, "S": 2.3})
    assert res["charges_kg_j"]["DCO"] == pytest.approx(450.0)
    assert res["charges_kg_j"]["S"] == pytest.approx(2.3)
    assert res["total_kg_j"] == pytest.approx(452.3)


def test_bilan_debit_invalide():
    with pytest.raises(EauxError):
        bilan_charges(0.0, {"DCO": 100.0})


def test_dose_sulfures_fer():
    res = dose_reactif("Fe + S -> FeS", "S", "Fe", 2.3, 0.5, 1000.0)
    assert res["dose_theorique_kg_j"] == pytest.approx(3.14, abs=0.01)
    assert res["ecart_mmol_l"] == pytest.approx(1.8 / 32.06, abs=1e-6)


def test_dose_aucun_depassement():
    res = dose_reactif("Fe + S -> FeS", "S", "Fe", 0.4, 0.5, 1000.0)
    assert res["dose_theorique_kg_j"] == 0.0


def test_dose_cible_absente():
    with pytest.raises(EauxError):
        dose_reactif("Fe + S -> FeS", "Cu", "Fe", 2.3, 0.5, 1000.0)


def test_comparer_filieres():
    res = comparer_filieres({"qualite_rejet": 5, "cout_exploitation": 3})
    assert res["classement"][0] in ("boue_activée", "MBR")
    assert len(res["scores"]) == 6
    assert set(CRITERES) >= {"qualite_rejet", "cout_exploitation"}


def test_comparer_critere_inconnu():
    with pytest.raises(EauxError):
        comparer_filieres({"critere_inconnu": 1})


def test_skills_eaux_enregistres():
    from hermes_local.espaces.skills import BUILTIN_SKILLS, run_skill
    for nom in ("eaux_depassement", "eaux_bilan", "eaux_dose", "eaux_comparer"):
        assert nom in BUILTIN_SKILLS
        assert BUILTIN_SKILLS[nom].write is False
    from hermes_local.core.fiche import desarmorcer
    res = desarmorcer(run_skill("eaux_depassement",
                                {"parametre": "Cuivre", "mesure_mg_l": 0.23, "limite_mg_l": 0.066,
                                 "formule": "Cu"})["result"])
    assert res["depasse"] is True
    assert res["ratio"] == pytest.approx(0.23 / 0.066, abs=1e-3)
    fiche = run_skill("eaux_dose", {"equation": "Fe + S -> FeS", "cible": "S", "reactif": "Fe",
                                    "mesure_mg_l": 2.3, "limite_mg_l": 0.5,
                                    "debit_m3_j": 1000.0})["result"]
    assert fiche["confiance"] == 1 and "avertissement" in fiche
    res = desarmorcer(fiche)
    assert res["dose_theorique_kg_j"] == pytest.approx(3.14, abs=0.01)


def test_production_boues():
    res = production_boues(1000.0, 300.0, 20.0, 450.0, 50.0, rendement_y=0.45)
    assert res["mes_retenues_kg_j"] == pytest.approx(280.0)
    assert res["dco_eliminee_kg_j"] == pytest.approx(400.0)
    assert res["boues_ms_kg_j"] == pytest.approx(280.0 + 0.45 * 400.0)


def test_siccitie():
    res = siccite_desydratation(1000.0, 5.0, 25.0)
    assert res["ms_kg"] == pytest.approx(50.0)
    assert res["masse_gateau_kg"] == pytest.approx(200.0)
    assert res["eau_a_retirer_kg"] == pytest.approx(800.0)
    with pytest.raises(EauxError):
        siccite_desydratation(100.0, 30.0, 20.0)


def test_epaississement():
    res = epaississement(1000.0, 5000.0, 40000.0, taux_capture=0.95)
    assert res["charge_entree_kg_j"] == pytest.approx(5000.0)
    assert res["debit_sousverse_m3_j"] == pytest.approx(118.75)


def test_dose_coagulant():
    res = dose_coagulant(1000.0, 30.0, reactif="FeCl3")
    assert res["conso_kg_j"] == pytest.approx(30.0)
    assert res["masse_molaire_g_mol"] == pytest.approx(162.2, abs=0.1)


def test_gac():
    res = gac_freundlich(1000.0, 10.0, 1.0, k=5.0, n=2.5)
    assert res["qe_g_kg"] == pytest.approx(5.0 * 1.0 ** 0.4)
    assert res["charge_kg_j"] == pytest.approx(9.0)
    assert res["masse_gac_kg"] > 0


def test_tour_refroidissement():
    res = tour_refroidissement(500.0, 10.0, pertes_evap_pct=1.0, cycles=5.0)
    assert res["evaporation_m3_h"] == pytest.approx(5.0)
    assert res["purge_m3_h"] == pytest.approx(1.25)
    assert res["appoint_m3_h"] == pytest.approx(6.25)


def test_chaudiere():
    res = chaudiere(durete_th_mmol=2.0, salinite_eau_mg_l=100.0, purge_pct=5.0, debit_vapeur_t_h=2.0)
    assert res["debit_purge_t_h"] == pytest.approx(0.1)
    assert res["sels_apportes_kg_j"] == pytest.approx(2.0 * 100 / 24, abs=1e-3)


def test_skills_lots_1_5_enregistres():
    from hermes_local.espaces.skills import BUILTIN_SKILLS
    for nom in ("eaux_echange_ions", "eaux_boues", "eaux_coagulation", "eaux_gac",
                "eaux_tour", "eaux_chaudiere"):
        assert nom in BUILTIN_SKILLS
        assert BUILTIN_SKILLS[nom].write is False


# --- Garde-fous : NaN/inf et entrées non finies rejetées (fiabilité) ---

def test_nan_inf_rejetes_partout():
    nan, inf = float("nan"), float("inf")
    with pytest.raises(EauxError):
        depassement("X", nan, 1.0)
    with pytest.raises(EauxError):
        depassement("X", 1.0, inf)
    with pytest.raises(EauxError):
        bilan_charges(nan, {"MES": 10.0})
    with pytest.raises(EauxError):
        bilan_charges(100.0, {"MES": inf})
    with pytest.raises(EauxError):
        dose_reactif("2 FeCl3 + 3 H2S -> Fe2S3 + 6 HCl", "H2S", "FeCl3", nan, 0.5, 100.0)
    with pytest.raises(EauxError):
        comparer_filieres({"robustesse": nan})
    with pytest.raises(EauxError):
        production_boues(100.0, inf, 10.0, 400.0, 50.0)
    with pytest.raises(EauxError):
        siccite_desydratation(100.0, nan, 25.0)
    with pytest.raises(EauxError):
        epaississement(inf, 5.0, 50.0)
    with pytest.raises(EauxError):
        dose_coagulant(100.0, nan)
    with pytest.raises(EauxError):
        gac_freundlich(100.0, 10.0, 1.0, k=inf)
    with pytest.raises(EauxError):
        tour_refroidissement(100.0, 10.0, cycles=nan)
    with pytest.raises(EauxError):
        chaudiere(nan)


def test_concentration_negative_rejetee():
    with pytest.raises(EauxError):
        bilan_charges(100.0, {"MES": -5.0})


def test_masse_boues_negative_rejetee():
    with pytest.raises(EauxError):
        siccite_desydratation(-10.0, 20.0, 25.0)


def test_valeur_non_numerique_rejetee():
    with pytest.raises(EauxError):
        bilan_charges("abc", {"MES": 10.0})  # type: ignore[arg-type]
