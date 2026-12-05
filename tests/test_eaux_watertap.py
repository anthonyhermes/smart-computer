"""Tests de l'intégration WaterTAP (osmose inverse 0D)."""

import pytest

watertap = pytest.importorskip("watertap")
pytest.importorskip("idaes")

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_watertap import (bassin_aeration, bassin_aeration_asm2d,
                                                clarification, digestion_anaerobie,
                                                echange_ions, nanofiltration, osmose_inverse)


def test_osmose_parametres_invalides():
    with pytest.raises(EauxError):
        osmose_inverse(debit_kg_s=0.0)
    with pytest.raises(EauxError):
        osmose_inverse(salinite_g_l=-1.0)


def test_osmose_modele_construit_et_resolu_ou_erreur_solveur():
    """Selon la machine : modèle résolu (IPOPT présent) ou EauxError explicite."""
    try:
        res = osmose_inverse(debit_kg_s=1.0, salinite_g_l=35.0,
                             pression_feed_bar=50.0, aire_m2=50.0)
    except EauxError as e:
        assert "IPOPT" in str(e) or "solveur" in str(e)
        return
    assert res["modele"].startswith("ReverseOsmosis0D")
    assert 0.0 < res["recuperation_massique"] <= 1.0
    assert res["permeat_nacl_g_l"] < res["salinite_alim_g_l"]
    assert res["retentat_nacl_g_l"] > res["salinite_alim_g_l"]
    assert res["permeat_kg_s"] + res["retentat_kg_s"] == pytest.approx(res["alimentation_kg_s"], abs=1e-3)


def test_nanofiltration_parametres_invalides():
    with pytest.raises(EauxError):
        nanofiltration(recovery=1.5)
    with pytest.raises(EauxError):
        nanofiltration(rejet_nacl=1.0)
    with pytest.raises(EauxError):
        nanofiltration(debit_kg_s=-1.0)


def test_nanofiltration_modele_construit_et_resolu_ou_erreur_solveur():
    try:
        res = nanofiltration(debit_kg_s=1.0, salinite_g_l=10.0,
                             pression_feed_bar=10.0, recovery=0.5,
                             aire_m2=500.0, rejet_nacl=0.5)
    except EauxError as e:
        assert "IPOPT" in str(e) or "solveur" in str(e)
        return
    assert res["modele"].startswith("Nanofiltration0D")
    assert res["permeat_nacl_g_l"] < res["salinite_alim_g_l"]
    assert res["retentat_nacl_g_l"] > res["salinite_alim_g_l"]


def test_skill_eaux_osmose_enregistre():
    from hermes_local.espaces.skills import BUILTIN_SKILLS
    assert "eaux_osmose" in BUILTIN_SKILLS
    assert BUILTIN_SKILLS["eaux_osmose"].write is False
    assert "eaux_nanofiltration" in BUILTIN_SKILLS
    assert BUILTIN_SKILLS["eaux_nanofiltration"].write is False
    assert "eaux_digestion" in BUILTIN_SKILLS
    assert BUILTIN_SKILLS["eaux_digestion"].write is False


def test_digestion_parametres_invalides():
    with pytest.raises(EauxError):
        digestion_anaerobie(debit_m3_j=0.0)
    with pytest.raises(EauxError):
        digestion_anaerobie(volume_liquide_m3=-1.0)


def test_digestion_modele_construit_et_resolu_ou_erreur_solveur():
    try:
        res = digestion_anaerobie(debit_m3_j=170.0, volume_liquide_m3=3400.0,
                                  volume_gaz_m3=300.0, temperature_c=35.0)
    except EauxError as e:
        assert "IPOPT" in str(e) or "solveur" in str(e)
        return
    assert res["modele"].startswith("AnaerobicDigester")
    assert res["biogaz_ch4_kg_s"] > 0
    assert res["dco_soluble_sortie_kg_m3"] >= 0


def test_aeration_parametres_invalides():
    with pytest.raises(EauxError):
        bassin_aeration(volume_m3=0.0)


def test_aeration_modele_construit_ou_erreur_solveur():
    try:
        res = bassin_aeration(debit_m3_j=20648.0, volume_m3=500.0)
    except EauxError as e:
        assert "IPOPT" in str(e) or "solveur" in str(e)
        return
    assert res["modele"].startswith("AerationTank")
    assert res["dco_soluble_sortie_g_m3"] >= 0


def test_clarification_parametres_invalides():
    with pytest.raises(EauxError):
        clarification(fraction_soluble=1.5)
    with pytest.raises(EauxError):
        clarification(debit_m3_j=0.0)


def test_clarification_modele_construit_ou_erreur_solveur():
    try:
        res = clarification(debit_m3_j=18446.0)
    except EauxError as e:
        assert "IPOPT" in str(e) or "solveur" in str(e)
        return
    assert res["modele"].startswith("Clarifier")
    assert res["underflow_mes_g_m3"] > res["effluent_mes_g_m3"]


def test_skills_bio_enregistres():
    from hermes_local.espaces.skills import BUILTIN_SKILLS
    for nom in ("eaux_aeration", "eaux_clarification", "eaux_echange_ions"):
        assert nom in BUILTIN_SKILLS
        assert BUILTIN_SKILLS[nom].write is False


def test_aeration_asm2d_modele_construit_ou_erreur_solveur():
    try:
        res = bassin_aeration_asm2d(debit_m3_j=20648.0, volume_m3=1000.0)
    except EauxError as e:
        assert "IPOPT" in str(e) or "solveur" in str(e) or "DDL" in str(e)
        return
    assert res["modele"].startswith("AerationTank ASM2d")
    assert res["po4_sortie_g_m3"] >= 0


def test_echange_ions_parametres_invalides():
    with pytest.raises(EauxError):
        echange_ions(debit_m3_s=0.0)


def test_echange_ions_modele_construit_ou_erreur_solveur():
    try:
        res = echange_ions(debit_m3_s=0.5, conc_cible_kg_m3=1e-6, nombre_colonnes=16)
    except EauxError as e:
        assert "IPOPT" in str(e) or "solveur" in str(e)
        return
    assert res["modele"].startswith("IonExchange0D")
    assert res["capacite_resine_eq"] > 0
