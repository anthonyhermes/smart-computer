"""Tests de la maintenance avancée des membranes (chantier C42, lot 9x).

Couvre `hermes_local/espaces/eaux_membranes.py` (normalisation à 25 °C, diagnostic
de colmatage via Hermia réutilisé, protocole CIP, antiscalant, indicateur prédictif)
et les définitions de skills `eaux_membranes_skills.py`.
"""

import json
import math

import pytest

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces import eaux_phase3, eaux_dim
from hermes_local.espaces import eaux_membranes as mem
from hermes_local.espaces.eaux_membranes import (antiscalant, diagnostic_colmatage,
                                                 indicateur_predictif, normalisation,
                                                 protocole_cip, tcf_temperature)
from hermes_local.espaces.eaux_membranes_skills import (SKILLS_MEMBRANES,
                                                        SKILLS_MEMBRANES_PAR_NOM,
                                                        skills_membranes_dicts)


# ------------------------------------------------------------- réutilisation par import
def test_reutilise_colmatage_et_eaux_dim_sans_modifier():
    """Le module importe (ne recopie pas) colmatage / permeabilite / lsi_rsi."""
    assert mem.colmatage is eaux_phase3.colmatage
    assert mem.permeabilite is eaux_dim.permeabilite
    assert mem.lsi_rsi is eaux_dim.lsi_rsi


# ------------------------------------------------------------------- TCF / normalisation
def test_tcf_25c_egal_1_et_croissant_avec_froid():
    assert tcf_temperature(25.0)["tcf"] == pytest.approx(1.0)
    assert tcf_temperature(15.0)["tcf"] > 1.0
    assert tcf_temperature(15.0)["tcf"] > tcf_temperature(20.0)["tcf"] > 1.0
    # valeur usuelle FilmTec à 15 °C ≈ 1.36
    assert tcf_temperature(15.0)["tcf"] == pytest.approx(1.36, abs=0.02)
    with pytest.raises(EauxError):
        tcf_temperature(60.0)


def test_normalisation_a_25c_identique_et_a_15c_augmentee():
    ref = normalisation(100.0, 25.0, 25.0, 12.0, 1.5, 1000.0, 10.0,
                        debit_ref_m3_h=100.0, pi_osm_bar=1.0)
    assert ref["tcf"] == pytest.approx(1.0)
    assert ref["debit_normalise_25c_m3_h"] == pytest.approx(100.0)
    assert ref["flux_normalise_25c_lmh"] == pytest.approx(25.0)
    assert ref["ndp_bar"] == pytest.approx(1.5)
    froid = normalisation(100.0, 15.0, 25.0, 12.0, 1.5, 1000.0, 10.0,
                          debit_ref_m3_h=100.0, pi_osm_bar=1.0)
    assert froid["debit_normalise_25c_m3_h"] > 100.0      # Q·TCF avec TCF > 1
    assert froid["ndp_bar"] < 1.5                           # ΔP corrigée de la viscosité (÷TCF)
    assert froid["lp_normalisee_lmh_bar"] > 0


def test_normalisation_passage_sel_et_rapport_debit():
    res = normalisation(100.0, 25.0, 25.0, 12.0, 1.5, 1000.0, 10.0,
                        debit_ref_m3_h=200.0, pi_osm_bar=0.0)
    assert res["passage_sel_pct"] == pytest.approx(99.0)
    # passage normalisé au débit de référence : x (Q_ref/Q) = x2
    assert res["passage_sel_normalise_pct"] == pytest.approx(198.0)
    assert res["rapport_debit_ref"] == pytest.approx(2.0)
    # Lp normalisée = J_n / NDP ; NDP = dp/TCF x (Q_ref/Q) = 1.5 x 2 = 3 bar ici
    assert res["ndp_bar"] == pytest.approx(3.0)
    assert res["lp_normalisee_lmh_bar"] == pytest.approx(25.0 / 3.0, rel=1e-3)


def test_normalisation_erreurs():
    with pytest.raises(EauxError):
        normalisation(0.0, 20.0, 25.0, 12.0, 1.5, 1000.0, 10.0)
    with pytest.raises(EauxError):
        normalisation(100.0, 20.0, 25.0, 12.0, -1.0, 1000.0, 10.0)
    with pytest.raises(EauxError):
        normalisation(100.0, 20.0, 25.0, 12.0, 1.5, 0.0, 10.0)
    with pytest.raises(EauxError):
        # NDP <= pi osmotique -> Lp indéfinie
        normalisation(100.0, 25.0, 25.0, 12.0, 1.0, 1000.0, 10.0, pi_osm_bar=2.0)


# ---------------------------------------------------------- diagnostic colmatage (Hermia)
def test_diagnostic_modele_complet_exact():
    """J = J0·exp(-k·t) : la loi 'complet' (ln J = a + b·t) doit dominer avec R² = 1."""
    temps = ",".join(str(t) for t in range(0, 121, 10))
    flux = ",".join(f"{30.0 * math.exp(-0.01 * t):.4f}" for t in range(0, 121, 10))
    res = diagnostic_colmatage(temps, flux)
    assert res["modele_dominant"] == "complet"
    assert res["r2"] == pytest.approx(1.0, abs=1e-3)
    assert res["type_colmatage_cip"] == "mixte"
    assert set(res["tous_modeles"]) == {"gateau", "standard", "intermediaire", "complet"}
    json.dumps(res)  # JSON-sérialisable


def test_diagnostic_avec_tendance_dp():
    temps = "0,30,60,90,120"
    flux = "30,28.5,27.1,25.8,24.6"
    dp = "1.0,1.1,1.3,1.6,2.0"
    res = diagnostic_colmatage(temps, flux, dp_bar=dp)
    assert res["tendance_dp"]["pente_bar_min"] > 0
    assert "entartrage" in res["tendance_dp"]["interpretation"]
    assert res["modele_dominant"] in mem.MODELES_HERMIA


def test_diagnostic_erreurs():
    with pytest.raises(EauxError):
        diagnostic_colmatage("0,30", "30")           # longueurs différentes
    with pytest.raises(EauxError):
        diagnostic_colmatage("0,30", "30,-5")        # flux <= 0
    with pytest.raises(EauxError):
        diagnostic_colmatage("0", "30")              # un seul point
    with pytest.raises(EauxError):
        diagnostic_colmatage("0,30", "30,25", dp_bar="1,2,3")  # dp de mauvaise longueur


# --------------------------------------------------------------------- antiscalant
def test_antiscalant_sulfate_sursature_recommande_phosphonate():
    res = antiscalant(ph=7.8, temperature_c=20.0, calcium_mg_l=400.0,
                      tac_mg_l_caco3=200.0, tds_mg_l=2000.0,
                      sulfate_mg_l=2000.0, silice_mg_l=10.0)
    sr_caso4 = res["sels"]["CaSO4"]["sr"]
    # SR = ([Ca][SO4])/Ksp = (0.00998 x 0.0208)/2.4e-5 ≈ 8.7
    assert sr_caso4 == pytest.approx(8.65, rel=0.02)
    assert res["sels"]["CaSO4"]["depasse"] is True
    assert "CaSO4" in res["sels_depasses"]
    reco = res["recommandation"]
    assert reco["antiscalant_recommande"] is True
    assert reco["type"] == "phosphonate"
    assert 2.0 <= reco["dose_mg_l"] <= 8.0
    assert "CaCO3" in res["sels"]  # LSI calculé via eaux_dim.lsi_rsi
    json.dumps(res)


def test_antiscalant_eau_douce_rien_recommande():
    res = antiscalant(ph=7.2, calcium_mg_l=40.0, tac_mg_l_caco3=100.0,
                      tds_mg_l=150.0, sulfate_mg_l=20.0, silice_mg_l=5.0)
    assert res["sels_depasses"] == []
    assert res["recommandation"]["antiscalant_recommande"] is False
    assert res["recommandation"]["dose_mg_l"] == 0.0


def test_antiscalant_silice_et_erreurs():
    res = antiscalant(ph=7.5, calcium_mg_l=100.0, tac_mg_l_caco3=200.0,
                      tds_mg_l=400.0, sulfate_mg_l=50.0, silice_mg_l=150.0)
    assert res["sels"]["SiO2"]["depasse"] is True
    with pytest.raises(EauxError):
        antiscalant(ph=0.0)
    with pytest.raises(EauxError):
        antiscalant(ph=7.5, calcium_mg_l=-1.0)


# --------------------------------------------------------------------- protocole CIP
def test_cip_organique_ro_sequence_alcaline():
    res = protocole_cip("organique", "ro", volume_circuit_m3=10.0,
                        debit_circulation_m3_h=50.0)
    noms = [e["etape"] for e in res["etapes"]]
    assert noms[0] == "rinçage_initial"
    assert "lavage_alcalin" in noms
    assert "rinçage_final" in noms
    alcalin = next(e for e in res["etapes"] if e["etape"] == "lavage_alcalin")
    produits = {p["produit"] for p in alcalin["produits"]}
    assert any("NaOH" in p for p in produits)
    assert any("EDTA" in p for p in produits)
    # quantité de NaOH 0,1 % dans 10 m3 ≈ 10 kg
    naoh = next(p for p in alcalin["produits"] if "NaOH" in p["produit"])
    assert naoh["quantite_kg"] == pytest.approx(10.0, rel=1e-3)
    assert res["limites_membrane"]["p_max_bar"] == 4.0
    assert res["critere_acceptation"]["flux_normalise_recupere_pct_min"] == 95.0
    assert "prevention_entartrage" in res
    assert res["duree_totale_min"] == sum(e["duree_min"] for e in res["etapes"])
    json.dumps(res)


def test_cip_entartrage_carbonate_contient_acide():
    res = protocole_cip("entartrage_carbonate", "nf")
    noms = [e["etape"] for e in res["etapes"]]
    assert "lavage_acide" in noms
    assert "lavage_alcalin" not in noms
    acide = next(e for e in res["etapes"] if e["etape"] == "lavage_acide")
    assert any("citrique" in p["produit"] for p in acide["produits"])
    assert acide["ph_cible"] == "2-3"


def test_cip_biofilm_trempage_et_sulfate_sans_acide():
    res = protocole_cip("biofilm", "uf")
    noms = [e["etape"] for e in res["etapes"]]
    assert "trempage_biocide" in noms
    assert res["limites_membrane"]["p_max_bar"] == 3.0  # UF
    res2 = protocole_cip("sulfate", "ro")
    noms2 = [e["etape"] for e in res2["etapes"]]
    assert "lavage_alcalin" in noms2 and "lavage_acide" not in noms2


def test_cip_avec_entartrage_preconise_antiscalant():
    res = protocole_cip("entartrage_carbonate", "ro", ph_alim=8.3,
                        calcium_mg_l=400.0, tac_mg_l_caco3=300.0,
                        tds_mg_l=3000.0, sulfate_mg_l=1500.0, silice_mg_l=20.0)
    prev = res["prevention_entartrage"]
    assert prev["recommandation"]["antiscalant_recommande"] is True


def test_cip_erreurs():
    with pytest.raises(EauxError):
        protocole_cip("plastique")            # type inconnu
    with pytest.raises(EauxError):
        protocole_cip("organique", "edi")    # membrane inconnue
    with pytest.raises(EauxError):
        protocole_cip("organique", "ro", volume_circuit_m3=0.0)


# ---------------------------------------------------------- indicateur prédictif
def test_predictif_flux_en_baisse_alerte():
    # flux 100 -> 91 en 30 j, pente -0,3 LMH/j ; seuil 10 % de 100 = 90 -> ~3,3 j
    res = indicateur_predictif("0,10,20,30", "100,97,94,91", parametre="flux",
                               reference=100.0, seuil_pct=10.0)
    assert res["pente_par_jour"] == pytest.approx(-0.3, abs=1e-6)
    assert res["r2"] == pytest.approx(1.0)
    assert res["jours_avant_cip"] == pytest.approx(10.0 / 3.0, abs=0.05)  # arrondi à 0,1 j
    assert res["niveau"] == "alerte"          # <= 7 j
    json.dumps(res)


def test_predictif_dp_croissante_et_niveaux():
    res = indicateur_predictif("0,10,20,30", "1.0,1.05,1.1,1.12", parametre="dp",
                               reference=1.0, seuil_pct=15.0)
    assert res["pente_par_jour"] > 0
    assert res["seuil"] == pytest.approx(1.15)
    assert res["niveau"] in ("ok", "surveillance", "alerte", "cip_requise")
    # déjà au-delà du seuil -> cip_requise
    res2 = indicateur_predictif("0,10,20", "1.0,1.1,1.3", parametre="dp",
                                reference=1.0, seuil_pct=15.0)
    assert res2["niveau"] == "cip_requise"
    assert res2["jours_avant_cip"] == 0.0
    # flux stable -> ok, pas de jours avant CIP
    res3 = indicateur_predictif("0,10,20", "100,100,100", parametre="flux")
    assert res3["niveau"] == "ok"
    assert res3["jours_avant_cip"] is None


def test_predictif_erreurs():
    with pytest.raises(EauxError):
        indicateur_predictif("0,10", "100", parametre="flux")
    with pytest.raises(EauxError):
        indicateur_predictif("0,10", "100,90", parametre="niveau")
    with pytest.raises(EauxError):
        indicateur_predictif("0,10", "100,90", parametre="flux", seuil_pct=0.0)
    with pytest.raises(EauxError):
        indicateur_predictif("5,5", "100,90", parametre="flux")  # points confondus


# ----------------------------------------------------------------------- skills
def test_skills_definitions_conformes():
    assert [s.nom for s in SKILLS_MEMBRANES] == [
        "eaux_membrane_normalisation", "eaux_cip_protocole", "eaux_fouling_diagnostic"]
    for s in SKILLS_MEMBRANES:
        assert s.write is False
        assert s.confiance == 3
        assert isinstance(s.params, dict) and s.params
        assert callable(s.handler)
    assert set(SKILLS_MEMBRANES_PAR_NOM) == {s.nom for s in SKILLS_MEMBRANES}
    dicts = skills_membranes_dicts()
    assert len(dicts) == 3
    for d in dicts:
        assert {"nom", "description", "params", "write", "confiance", "fonction"} <= set(d)
        json.dumps(d)


def test_skills_handlers_retournent_dicts_json_serialisables():
    for s in SKILLS_MEMBRANES:
        res = s.handler()
        assert isinstance(res, dict)
        json.dumps(res)  # doit être JSON-sérialisable (unités + sources embarquées)
        assert "source" in res
    norm = SKILLS_MEMBRANES_PAR_NOM["eaux_membrane_normalisation"].handler()
    assert norm["debit_normalise_25c_m3_h"] > 0
    diag = SKILLS_MEMBRANES_PAR_NOM["eaux_fouling_diagnostic"].handler()
    assert diag["modele_dominant"] in mem.MODELES_HERMIA
    cip = SKILLS_MEMBRANES_PAR_NOM["eaux_cip_protocole"].handler()
    assert cip["etapes"] and cip["prevention_entartrage"]["recommandation"]["dose_mg_l"] == 0.0
