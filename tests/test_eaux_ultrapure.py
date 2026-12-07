"""Tests déterministes du domaine eau ultrapure & EDI (lot 9d, chantier C43).

100 % local, stdlib uniquement : conversion résistivité/conductivité, limite
théorique de l'eau pure (Kw), conformité vs specs (ASTM D1193, ISO 3696,
USP <645>, SEMI F63), modèle EDI 0D, oxydation UV du COT, bilan de chaîne
RO -> EDI -> UV -> lit mixte, et skills SKILLS_ULTRAPURE.
"""

import json

import pytest

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_ultrapure import (
    RESISTIVITE_LIMITE_UPW_MOHM_CM,
    SPECS_ULTRAPURE,
    chaine_ultrapure,
    conformite_ultrapure,
    conversion_resistivite,
    edi,
    resistivite,
    resistivite_theorique_eau_pure,
    uv_oxydation_toc,
)
from hermes_local.espaces.eaux_ultrapure_skills import (
    SKILLS_ULTRAPURE,
    SKILLS_ULTRAPURE_PAR_NOM,
    skills_ultrapure_dicts,
)


# ---------------------------------------------------------------------------
# Résistivité / conductivité
# ---------------------------------------------------------------------------

def test_resistivite_theorique_eau_pure_25c():
    r = resistivite_theorique_eau_pure(25.0)
    # limite usuelle : 18,24 MΩ·cm à 25 °C (Kw = 1e-14, λ(H+) + λ(OH-))
    assert r["resistivite_mohm_cm"] == pytest.approx(18.24, abs=0.02)
    assert r["conductivite_us_cm"] == pytest.approx(0.0548, abs=1e-4)
    assert r["conductivite_us_cm"] == pytest.approx(1.0 / r["resistivite_mohm_cm"], rel=1e-3)


def test_resistivite_theorique_decroissante_avec_temperature():
    r20 = resistivite_theorique_eau_pure(20.0)
    r25 = resistivite_theorique_eau_pure(25.0)
    r30 = resistivite_theorique_eau_pure(30.0)
    assert r20["resistivite_mohm_cm"] > r25["resistivite_mohm_cm"] > r30["resistivite_mohm_cm"]
    assert r30["resistivite_mohm_cm"] < RESISTIVITE_LIMITE_UPW_MOHM_CM  # à 30 °C, sous la spec 18,2
    with pytest.raises(EauxError):
        resistivite_theorique_eau_pure(0.0)
    with pytest.raises(EauxError):
        resistivite_theorique_eau_pure(120.0)


def test_conversion_resistivite_exacte():
    r = conversion_resistivite(conductivite_us_cm=0.055)
    assert r["resistivite_mohm_cm"] == pytest.approx(1.0 / 0.055, rel=1e-6)
    r = conversion_resistivite(resistivite_mohm_cm=18.2)
    assert r["conductivite_us_cm"] == pytest.approx(1.0 / 18.2, rel=1e-6)
    # une seule entrée à la fois
    with pytest.raises(EauxError):
        conversion_resistivite()
    with pytest.raises(EauxError):
        conversion_resistivite(conductivite_us_cm=0.05, resistivite_mohm_cm=18.0)
    with pytest.raises(EauxError):
        conversion_resistivite(conductivite_us_cm=0.0)
    with pytest.raises(EauxError):
        conversion_resistivite(resistivite_mohm_cm=-1.0)


def test_resistivite_correction_temperature():
    # κ mesurée 0,05 µS/cm à 20 °C, ramenée à 25 °C avec α = 2 %/°C : 0,05/0,9
    r = resistivite(conductivite_us_cm=0.05, temperature_mesure_c=20.0, temperature_reference_c=25.0)
    assert r["conductivite_reference_us_cm"] == pytest.approx(0.05 / 0.9, abs=1e-7)
    assert r["resistivite_reference_mohm_cm"] == pytest.approx(18.0, abs=1e-5)
    assert r["spec"] == "semi_f63"
    assert r["conforme"] is False  # 18,0 < 18,2 MΩ·cm requis par SEMI F63
    assert r["depassements"]
    # aller-retour : une mesure à 25 °C reste inchangée
    r = resistivite(resistivite_mohm_cm=18.2, temperature_mesure_c=25.0)
    assert r["resistivite_reference_mohm_cm"] == pytest.approx(18.2, abs=1e-5)
    assert r["conforme"] is True
    with pytest.raises(EauxError):
        resistivite(conductivite_us_cm=0.05, temperature_mesure_c=150.0)
    with pytest.raises(EauxError):
        resistivite(conductivite_us_cm=0.05, alpha_par_c=-0.1)
    with pytest.raises(EauxError):
        resistivite(conductivite_us_cm=0.05, spec="spec_inconnue")


# ---------------------------------------------------------------------------
# Conformité aux specs
# ---------------------------------------------------------------------------

def test_conformite_specs():
    assert set(SPECS_ULTRAPURE) == {"semi_f63", "astm_type1", "astm_type2", "iso_grade1", "usp_pw"}
    r = conformite_ultrapure(spec="upw", resistivite_mohm_cm=18.2, toc_ug_l=0.5, sio2_ug_l=0.3)
    assert r["spec"] == "semi_f63"          # alias résolu
    assert r["conforme"] is True
    r = conformite_ultrapure(spec="semi_f63", conductivite_us_cm=0.1, toc_ug_l=5.0)
    assert r["conforme"] is False
    assert len(r["depassements"]) == 3      # κ, ρ déduite et TOC
    # USP PW : limite de conductivité 1,3 µS/cm à 25 °C, TOC 500 µg/L
    r = conformite_ultrapure(spec="usp_pw", conductivite_us_cm=1.0, toc_ug_l=100.0)
    assert r["conforme"] is True
    r = conformite_ultrapure(spec="usp_pw", conductivite_us_cm=2.0)
    assert r["conforme"] is False
    with pytest.raises(EauxError):
        conformite_ultrapure(spec="semi_f63")
    with pytest.raises(EauxError):
        conformite_ultrapure(spec="semi_f63", toc_ug_l=-1.0)
    with pytest.raises(EauxError):
        conformite_ultrapure(spec="nimp", toc_ug_l=1.0)


# ---------------------------------------------------------------------------
# EDI 0D
# ---------------------------------------------------------------------------

def test_edi_parametres_invalides():
    with pytest.raises(EauxError):
        edi(debit_m3_h=0.0)
    with pytest.raises(EauxError):
        edi(tds_alim_mg_l=0.0)
    with pytest.raises(EauxError):
        edi(courant_densite_a_m2=-1.0)
    with pytest.raises(EauxError):
        edi(fraction_concentrat=1.0)
    with pytest.raises(EauxError):
        edi(nombre_cellules=0)


def test_edi_bilan_deterministe():
    r = edi()  # 100 m3/h, 10 mg/L, 2 A/m2, 200 m2, 10 % de concentrât
    assert r["courant_limite_a_m2"] == pytest.approx(1.2383, abs=1e-3)
    assert "sur-limite" in r["regime"]      # 2 A/m2 > i_lim : dissociation de l'eau
    assert 0.0 < r["rendement_dessalement_pct"] <= 99.9
    assert r["tds_sortie_mg_l"] < r["tds_alim_mg_l"]
    assert r["tds_sortie_mg_l"] == pytest.approx(1.2781, abs=1e-3)
    assert r["debit_diluat_m3_h"] + r["debit_concentrat_m3_h"] == pytest.approx(r["debit_m3_h"])
    assert r["debit_diluat_m3_h"] == pytest.approx(90.0)
    assert r["tension_stack_v"] == pytest.approx(150.0)   # 100 cellules x 1,5 V
    assert r["puissance_kw"] == pytest.approx(60.0)       # 150 V x 400 A
    assert r["energie_kwh_m3"] == pytest.approx(60.0 / 90.0, rel=1e-6)
    assert r["unites"] and r["sources"]


def test_edi_regime_sous_limite():
    r = edi(courant_densite_a_m2=0.5)
    assert "sous-limite" in r["regime"]
    assert r["rendement_dessalement_pct"] == pytest.approx(21.8048, abs=1e-3)
    assert r["tds_sortie_mg_l"] == pytest.approx(7.8195, abs=1e-3)


# ---------------------------------------------------------------------------
# UV 185 nm (COT)
# ---------------------------------------------------------------------------

def test_uv_oxydation_toc():
    r = uv_oxydation_toc(toc_entree_ug_l=50.0, dose_mj_cm2=200.0, k_cm2_mj=0.03)
    assert r["toc_sortie_ug_l"] == pytest.approx(50.0 * 2.718281828 ** -6.0, rel=1e-3)
    assert r["rendement_toc_pct"] == pytest.approx(99.7521, abs=1e-3)
    r2 = uv_oxydation_toc(toc_entree_ug_l=50.0, dose_mj_cm2=400.0)
    assert r2["toc_sortie_ug_l"] < r["toc_sortie_ug_l"]  # dose croissante -> COT décroissant
    with pytest.raises(EauxError):
        uv_oxydation_toc(dose_mj_cm2=0.0)
    with pytest.raises(EauxError):
        uv_oxydation_toc(toc_entree_ug_l=-1.0)


# ---------------------------------------------------------------------------
# Chaîne ultrapure complète
# ---------------------------------------------------------------------------

def test_chaine_ultrapure_bilan_complet():
    r = chaine_ultrapure()  # 100 m3/h, 300 mg/L TDS, 500 µg/L TOC/SiO2, spec SEMI F63
    etapes = [e["etape"] for e in r["etapes"]]
    assert etapes == ["RO passe 1", "RO passe 2", "EDI", "UV 185 nm", "lit mixte (polissage)"]
    qf = r["qualite_finale"]
    assert qf["resistivite_mohm_cm"] == pytest.approx(18.248, abs=1e-2)
    assert qf["resistivite_mohm_cm"] >= RESISTIVITE_LIMITE_UPW_MOHM_CM
    assert qf["toc_ug_l"] < 1.0             # spec SEMI F63 : TOC < 1 µg/L
    assert qf["sio2_ug_l"] < 0.5
    assert r["conformite"]["conforme"] is True
    assert r["conformite"]["spec"] == "semi_f63"
    bilan = r["bilan_debits_m3_h"]
    assert bilan["alimentation"] == pytest.approx(bilan["produit_ultrapur"] + bilan["rejets_total"])
    assert bilan["ecart_bilan_m3_h"] == pytest.approx(0.0, abs=1e-6)
    assert bilan["produit_ultrapur"] == pytest.approx(100.0 * 0.75 ** 2 * 0.9)  # 50,625 m3/h
    assert r["energie"]["total_kwh_m3_produit"] > 0.0
    assert r["watertap"]["demande"] is False


def test_chaine_ultrapure_eau_chargee_non_conforme_si_pas_de_polissage():
    # 1 passe RO seulement, pas de lit mixte agressif : la chaîne reste conforme ici,
    # mais une eau très chargée avec rejets faibles doit dégrader la conformité
    r = chaine_ultrapure(tds_alim_mg_l=5000.0, toc_alim_ug_l=5000.0,
                         passes_ro=1, rejet_ro_sels_pct=90.0, spec="semi_f63")
    assert r["qualite_finale"]["toc_ug_l"] > 1.0 or r["conformite"]["conforme"] is False


def test_chaine_ultrapure_avec_watertap_repli_si_absent():
    """avec_watertap=True : réutilise eaux_osmose/eaux_echange_ions en import différé ;
    sans WaterTAP/IPOPT installé, repli déterministe + note explicite."""
    r = chaine_ultrapure(avec_watertap=True)
    wt = r["watertap"]
    assert wt["demande"] is True
    assert "ro" in wt["etapes"] and "lit_mixte" in wt["etapes"]
    # le bilan déterministe est produit dans tous les cas
    assert r["qualite_finale"]["resistivite_mohm_cm"] >= RESISTIVITE_LIMITE_UPW_MOHM_CM
    json.dumps(r, ensure_ascii=False)  # résultat JSON-sérialisable


def test_chaine_ultrapure_parametres_invalides():
    with pytest.raises(EauxError):
        chaine_ultrapure(debit_m3_h=0.0)
    with pytest.raises(EauxError):
        chaine_ultrapure(passes_ro=0)
    with pytest.raises(EauxError):
        chaine_ultrapure(recovery_ro=1.0)
    with pytest.raises(EauxError):
        chaine_ultrapure(spec="inconnue")
    with pytest.raises(EauxError):
        chaine_ultrapure(tds_alim_mg_l=-5.0)


# ---------------------------------------------------------------------------
# Skills (définitions enregistrées à l'intégration par le parent)
# ---------------------------------------------------------------------------

def test_skills_ultrapure_structure():
    assert len(SKILLS_ULTRAPURE) == 3
    noms = {s.nom for s in SKILLS_ULTRAPURE}
    assert noms == {"eaux_edi", "eaux_chaine_ultrapure", "eaux_resistivite"}
    assert set(SKILLS_ULTRAPURE_PAR_NOM) == noms
    for s in SKILLS_ULTRAPURE:
        assert s.write is False
        assert s.confiance in (3, 4)        # 3 = préliminaire déterministe, 4 = orchestration
        assert callable(s.handler)
        assert s.params                    # schéma de paramètres non vide
    dicts = skills_ultrapure_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_ultrapure_niveaux_confiance():
    assert SKILLS_ULTRAPURE_PAR_NOM["eaux_edi"].confiance == 3
    assert SKILLS_ULTRAPURE_PAR_NOM["eaux_chaine_ultrapure"].confiance == 4
    assert SKILLS_ULTRAPURE_PAR_NOM["eaux_resistivite"].confiance == 3


def test_skills_ultrapure_handlers_appelables():
    r = SKILLS_ULTRAPURE_PAR_NOM["eaux_resistivite"].handler(resistivite_mohm_cm=18.2)
    assert r["conforme"] is True
    assert r["resistivite_reference_mohm_cm"] == pytest.approx(18.2, abs=1e-5)
    json.dumps(r, ensure_ascii=False)
    assert "unites" in r and "sources" in r

    r = SKILLS_ULTRAPURE_PAR_NOM["eaux_edi"].handler(debit_m3_h=100.0, tds_alim_mg_l=10.0)
    assert r["tds_sortie_mg_l"] < 10.0
    assert r["energie_kwh_m3"] > 0.0
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_ULTRAPURE_PAR_NOM["eaux_chaine_ultrapure"].handler(
        debit_m3_h=100.0, tds_alim_mg_l=300.0, toc_alim_ug_l=500.0, spec="semi_f63")
    assert r["conformite"]["conforme"] is True
    assert r["qualite_finale"]["resistivite_mohm_cm"] >= 18.2
    json.dumps(r, ensure_ascii=False)
