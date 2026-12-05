"""Tests des skills/calculs de traitement des eaux (déterministes, 100 % local)."""

import pytest

chempy = pytest.importorskip("chempy")

from hermes_local.espaces.eaux import (CRITERES, EauxError, bilan_charges,
                                       comparer_filieres, depassement, dose_reactif)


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
    res = run_skill("eaux_depassement",
                    {"parametre": "Cuivre", "mesure_mg_l": 0.23, "limite_mg_l": 0.066,
                     "formule": "Cu"})["result"]
    assert res["depasse"] is True
    assert res["ratio"] == pytest.approx(0.23 / 0.066, abs=1e-3)
    res = run_skill("eaux_dose", {"equation": "Fe + S -> FeS", "cible": "S", "reactif": "Fe",
                                  "mesure_mg_l": 2.3, "limite_mg_l": 0.5,
                                  "debit_m3_j": 1000.0})["result"]
    assert res["dose_theorique_kg_j"] == pytest.approx(3.14, abs=0.01)
