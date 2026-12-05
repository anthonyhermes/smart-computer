"""Tests des vérifications chimiques déterministes (ChemPy/RDKit, 100 % local)."""

import pytest

from hermes_local.core.chimie import ChimieError

chempy = pytest.importorskip("chempy")
rdkit = pytest.importorskip("rdkit")

from hermes_local.core.chimie import equilibrer, masse_molaire, reactif_limitant, smiles_info


def test_masse_molaire_acide_sulfurique():
    res = masse_molaire("H2SO4")
    assert res["formule"] == "H2SO4"
    assert res["masse_molaire_g_mol"] == pytest.approx(98.079, abs=0.01)


def test_masse_molaire_chlorure_ferrique():
    res = masse_molaire("FeCl3")
    assert res["masse_molaire_g_mol"] == pytest.approx(162.2, abs=0.1)


def test_masse_molaire_formule_invalide():
    with pytest.raises(ChimieError):
        masse_molaire("Xyz123!")


def test_equilibrer_eau():
    res = equilibrer("H2 + O2 -> H2O")
    assert res["reactifs"] == {"H2": 2, "O2": 1}
    assert res["produits"] == {"H2O": 2}
    assert "2 H2" in res["equilibree"] and "2 H2O" in res["equilibree"]


def test_equilibrer_fecl3():
    res = equilibrer("Fe + Cl2 -> FeCl3")
    assert res["reactifs"] == {"Fe": 2, "Cl2": 3}
    assert res["produits"] == {"FeCl3": 2}


def test_equilibrer_sans_fleche():
    with pytest.raises(ChimieError):
        equilibrer("H2 O2 H2O")


def test_equilibrer_avec_coefficients_entree():
    res = equilibrer("2 Fe + 3 Cl2 -> 2 FeCl3")
    assert res["reactifs"] == {"Fe": 2, "Cl2": 3}
    assert res["produits"] == {"FeCl3": 2}


def test_equilibrer_resultat_json_serialisable():
    import json
    json.dumps(equilibrer("CuSO4 + Ca(OH)2 -> Cu(OH)2 + CaSO4"))


def test_reactif_limitant_mol():
    res = reactif_limitant("H2 + O2 -> H2O", {"H2": 4.0, "O2": 1.0}, unite="mol")
    assert res["reactif_limitant"] == "O2"
    assert res["avancement_max_mol"] == pytest.approx(1.0)
    assert res["restes_mol"]["H2"] == pytest.approx(4.0 - 1.0 * 2)
    assert res["restes_mol"]["O2"] == pytest.approx(0.0)


def test_reactif_limitant_grammes():
    res = reactif_limitant("H2 + O2 -> H2O", {"H2": 4.0, "O2": 16.0}, unite="g")
    assert res["reactif_limitant"] == "O2"
    assert res["avancement_max_mol"] == pytest.approx(0.5, abs=1e-3)


def test_reactif_limitant_reactif_inconnu():
    with pytest.raises(ChimieError):
        reactif_limitant("H2 + O2 -> H2O", {"N2": 1.0})


def test_smiles_phénol_valide():
    res = smiles_info("c1ccccc1O")
    assert res["formule"] == "C6H6O"
    assert res["masse_molaire_g_mol"] == pytest.approx(94.11, abs=0.01)
    assert res["nb_atomes"] == 7
    assert res["smiles_canonique"]


def test_smiles_invalide():
    with pytest.raises(ChimieError):
        smiles_info("C1CC")


def test_skills_chimie_enregistres():
    from hermes_local.espaces.skills import BUILTIN_SKILLS, run_skill
    for nom in ("chimie_masse", "chimie_equilibrer", "chimie_limitant", "chimie_smiles"):
        assert nom in BUILTIN_SKILLS
        assert BUILTIN_SKILLS[nom].write is False
    from hermes_local.core.fiche import desarmorcer
    fiche = run_skill("chimie_masse", {"formule": "H2O"})["result"]
    assert fiche["confiance"] == 1 and "avertissement" in fiche and "entrees" in fiche
    res = desarmorcer(fiche)
    assert res["masse_molaire_g_mol"] == pytest.approx(18.015, abs=0.01)
    res = desarmorcer(run_skill("chimie_smiles", {"smiles": "CCO"})["result"])
    assert res["formule"] == "C2H6O"
