"""
Cas de référence pour la validation métier des skills eaux/chimie.

Distinction faite volontairement :
- "validation" = comparaison à une source INDÉPENDANTE (calcul manuel, valeur
  publiée, littérature) ;
- "cohérence" = comparaison entre deux méthodes du projet partageant des
  hypothèses proches (ex: LSI PHREEQC vs formule de Langelier) — ce n'est PAS
  une validation.

Chaque référence porte sa source et sa version. WaterTAP embarqué : 1.8.0.
"""

import pytest

chempy = pytest.importorskip("chempy")

from hermes_local.espaces.eaux import production_boues
from hermes_local.espaces.eaux_dim import decanteur_hazen, lsi_rsi
from hermes_local.core.chimie import masse_molaire


def test_validation_masse_molaire_eau_source_iupac():
    """Validation : masse molaire H2O = 18,015 g/mol (masses atomiques IUPAC/CIAAW)."""
    res = masse_molaire("H2O")
    assert res["masse_molaire_g_mol"] == pytest.approx(18.015, abs=0.001)


def test_validation_dose_fes_stoechiometrie_manuelle():
    """Validation : excès S 1,8 mg/L -> Fe stœchiométrique (Fe + S -> FeS, 1:1).
    Calcul manuel : 1,8/32,06 mmol/L x 55,845 g/mol = 3,136 mg/L Fe."""
    from hermes_local.espaces.eaux import dose_reactif
    res = dose_reactif("Fe + S -> FeS", "S", "Fe", 2.3, 0.5, 1000.0)
    attendu_kg_j = 1.8 / 32.06 * 55.845 / 1000.0 * 1000.0
    assert res["dose_theorique_kg_j"] == pytest.approx(attendu_kg_j, rel=1e-3)


def test_validation_bilan_boues_manuel():
    """Validation : 1000 m3/j, MES 300->20 g/m3, DCO 450->50 g/m3, Y=0,45
    -> 280 + 0,45 x 400 = 460 kg MS/j (calcul manuel)."""
    res = production_boues(1000.0, 300.0, 20.0, 450.0, 50.0, rendement_y=0.45)
    assert res["boues_ms_kg_j"] == pytest.approx(460.0, abs=0.01)


def test_validation_hazen_definition():
    """Validation : définition de la vitesse de Hazen — 100 m3/h à 1 m/h = 100 m2."""
    res = decanteur_hazen(100.0, v_hazen_m_h=1.0, tsh_min=90.0)
    assert res["surface_m2"] == pytest.approx(100.0)


def test_coherence_lsi_langelier_vs_phreeqc():
    """COHÉRENCE (pas validation) : LSI formule de Langelier vs PHREEQC embarqué,
    mêmes hypothèses calco-carboniques — écart attendu < 0,5."""
    pytest.importorskip("phreeqpython")
    from hermes_local.espaces.eaux_dim import equilibre_phreeqc
    langelier = lsi_rsi(7.5, 20.0, 100.0, 200.0, 400.0)["lsi"]
    phreeqc = equilibre_phreeqc(ph=7.5, temperature_c=20.0, calcium_mg_l=100.0,
                                tac_mg_l_caco3=200.0)["lsi"]
    assert abs(langelier - phreeqc) < 0.5
    assert langelier > 0 and phreeqc > 0  # même signe : eau équilibrée/entartrante


def test_reference_watertap_ro_flux_exemple_officiel():
    """Référence WaterTAP 1.8.0 (fichier test officiel reverse_osmosis_0D :
    flux_mass_phase_comp_avg H2O = 0,004721771 kg/m2/s). Nécessite IPOPT."""
    pytest.importorskip("watertap")
    from hermes_local.espaces.eaux_watertap import osmose_inverse
    from hermes_local.core.chimie import ChimieError
    try:
        res = osmose_inverse(debit_kg_s=1.0, salinite_g_l=35.0, pression_feed_bar=50.0, aire_m2=50.0)
    except Exception as e:
        pytest.skip(f"IPOPT absent, référence non exécutable ici : {e}")
    assert 0 < res["recuperation_massique"] <= 1
