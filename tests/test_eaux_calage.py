"""Tests du skill eaux_calage : calage borné déterministe (Nelder-Mead pur Python)."""
import pytest

from hermes_local.espaces.eaux_exploitation import EauxExploitError, calage
from hermes_local.espaces.skills import run_skill

PARAMS = {"modele": "asm1_light", "srt_j": "5,10,15,20",
          "s_nh4_mes_mg_l": "1.08,0.58,0.45,0.39", "s_nh4_in_mg_l": 40.0, "max_iter": 200}


def test_calage_deterministe_et_borne():
    r1 = calage(**PARAMS)
    r2 = calage(**PARAMS)
    assert r1 == r2  # déterministe : deux appels identiques
    for nom, (lo, hi) in r1["bornes"].items():
        assert lo <= r1["parametres_cales"][nom] <= hi
    assert r1["rmse_mg_l"] < 0.1
    assert r1["r2_s_nh4"] > 0.9
    assert len(r1["residus"]) == 4


def test_calage_avec_no3():
    r = calage(**{**PARAMS, "no3_mes_mg_l": "38.9,39.4,39.5,39.6"})
    assert r["n_observations"] == 8
    assert all("no3_calc_mg_l" in x for x in r["residus"])


def test_calage_erreurs():
    with pytest.raises(EauxExploitError):
        calage("modele_inconnu", "5,10", "1,2")
    with pytest.raises(EauxExploitError):
        calage(**{**PARAMS, "srt_j": "5,10", "s_nh4_mes_mg_l": "1.0,2.0,3.0"})
    with pytest.raises(EauxExploitError):
        calage(**{**PARAMS, "srt_j": "0,10", "s_nh4_mes_mg_l": "1.0,2.0"})


def test_skill_fiche_calcul():
    out = run_skill("eaux_calage", PARAMS)
    fiche = out["result"]
    assert fiche["confiance"] == 3
    assert fiche["resultat"]["rmse_mg_l"] == out["result"]["resultat"]["rmse_mg_l"]
    assert "parametres_cales" in fiche["resultat"]
    assert fiche["resultat"]["optimiseur"].startswith("Nelder-Mead")


def test_routage_llm_cale():
    from hermes_local.espaces.registry import selectionner_skills
    r = selectionner_skills("calage du modèle ASM1 sur mes mesures SRT", confiance_min=4)
    ids = [s["id"] for s in r["skills"]]
    assert "eaux_calage" in ids
