"""Tests du domaine assainissement avancé (chantier C28, lot 9x) : eaux_assainissement.py.

100 % local. PySWMM est une dépendance optionnelle absente du venv de test :
- les tests du **fallback** (AssainissementError explicite "PySWMM non installé")
  tournent partout ;
- le test de simulation réelle est gardé par `pytest.importorskip("pyswmm")`.

La partie stdlib (parseur INP SWMM, inventaire, méthode rationnelle, volume de
ruissellement, injection de pluie de projet, skills) est testée sans dépendance.
"""

import importlib.util
import json

import pytest

from hermes_local.core.fiche import unite_reconnue
from hermes_local.espaces.eaux_reseau import lire_sections_inp
from hermes_local.espaces.eaux_assainissement import (
    AssainissementError,
    disponibilite_pyswmm,
    debit_pointe_rational,
    infos_unites_swmm,
    injetter_pluie,
    inventaire_swmm,
    simuler_pyswmm,
    volume_ruissellement,
)
from hermes_local.espaces.eaux_assainissement_skills import (
    SKILLS_ASSAINISSEMENT,
    SKILLS_ASSAINISSEMENT_PAR_NOM,
    skills_assainissement_dicts,
)

INP_SWMM = """[TITLE]
Mini réseau assainissement test C28
[OPTIONS]
 FLOW_UNITS LPS
 INFILTRATION HORTON
 START_DATE 01/01/2025
 END_DATE 01/02/2025
 REPORT_STEP 00:05:00
 FLOW_ROUTING KINWAVE
[RAINGAGES]
 RG1  INTENSITY  TS1  1:00  1.0
[TIMESERIES]
 TS1  0:00  10.0
 TS1  1:00  0.0
[SUBCATCHMENTS]
;ID  RainGage Outlet Area  Width  %Imperv %Slope
 SB1  RG1      J1     10.0  500.0  40.0    2.0
 SB2  RG1      J1     5.0   250.0  20.0    1.5
[SUBAREAS]
 SB1  0.015  0.05  0.1  0.3  25.0  OUTLET
 SB2  0.015  0.05  0.1  0.3  25.0  OUTLET
[INFILTRATION]
 SB1  3.0  0.5  5.0
 SB2  2.0  0.4  4.0
[JUNCTIONS]
 J1  100.0
[OUTFALLS]
 OUT1  98.0  FREE
[CONDUITS]
 C1  J1  OUT1  300.0  0.3  0.0  0.0  0.0
[XSECTIONS]
 C1  CIRCULAR  0.3  0.0  0.0  0.0
[END]
"""

INP_AEP_MIN = """[JUNCTIONS]
 J1  100.0  5.0
[PIPES]
 P1  J1  J2  100  200  130
[END]
"""


@pytest.fixture()
def inp_swmm(tmp_path):
    p = tmp_path / "mini_swmm.inp"
    p.write_text(INP_SWMM, encoding="utf-8")
    return str(p)


@pytest.fixture()
def inp_aep_min(tmp_path):
    p = tmp_path / "mini_aep.inp"
    p.write_text(INP_AEP_MIN, encoding="utf-8")
    return str(p)


# ---------------------------------------------------------------------------
# Inventaire SWMM (stdlib)
# ---------------------------------------------------------------------------

def test_infos_unites_swmm(inp_swmm):
    infos = infos_unites_swmm(inp_swmm)
    assert infos["unite_debit_inp"] == "LPS"
    assert infos["systeme"] == "SI"
    assert infos["facteur_volume_m3"] == pytest.approx(0.001)  # litres
    assert infos["surface_en_acres"] is False


def test_inventaire_swmm(inp_swmm):
    inv = inventaire_swmm(inp_swmm)
    assert inv["type"] == "assainissement_SWMM"
    assert inv["effectifs"]["SUBCATCHMENTS"] == 2
    assert inv["effectifs"]["CONDUITS"] == 1
    assert inv["effectifs"]["OUTFALLS"] == 1
    assert inv["effectifs"]["RAINGAGES"] == 1
    # surfaces en hectares (système SI) : 10 + 5 = 15 ha
    assert inv["surface_totale_ha"] == pytest.approx(15.0)
    # imperméabilité moyenne pondérée : (10*40 + 5*20) / 15 = 33,33 %
    assert inv["impermeabilite_moyenne_pct"] == pytest.approx(33.33, abs=0.01)
    assert inv["longueur_conduits_m"] == pytest.approx(300.0)
    assert inv["options"]["FLOW_ROUTING"] == "KINWAVE"
    assert inv["pluies_declarees"][0]["raingage"] == "RG1"
    assert inv["unites"]["surface_ha"] == "ha"
    json.dumps(inv, ensure_ascii=False)


def test_inventaire_refuse_un_inp_aep(inp_aep_min):
    with pytest.raises(AssainissementError, match="SWMM"):
        inventaire_swmm(inp_aep_min)


# ---------------------------------------------------------------------------
# Hydraulique urbaine déterministe (stdlib, niveau 3)
# ---------------------------------------------------------------------------

def test_debit_pointe_rational():
    # Q = C·i·A/0.36 = 0,5·50·2/0,36 = 138,89 L/s = 0,5 m3/h
    r = debit_pointe_rational(surface_ha=2.0, coefficient_ruissellement=0.5,
                              intensite_mm_h=50.0)
    assert r["debit_pointe_l_s"] == pytest.approx(138.89, abs=0.01)
    assert r["debit_pointe_m3_h"] == pytest.approx(0.5)
    assert r["confiance_suggeree"] == 3
    json.dumps(r, ensure_ascii=False)


def test_debit_pointe_rational_invalides():
    with pytest.raises(AssainissementError):
        debit_pointe_rational(0.0, 0.5, 50.0)
    with pytest.raises(AssainissementError):
        debit_pointe_rational(2.0, 0.0, 50.0)
    with pytest.raises(AssainissementError):
        debit_pointe_rational(2.0, 1.5, 50.0)
    with pytest.raises(AssainissementError):
        debit_pointe_rational(2.0, 0.5, -1.0)


def test_volume_ruissellement():
    # V = C·P·A·10 = 0,5·30·2·10 = 300 m3
    r = volume_ruissellement(surface_ha=2.0, coefficient_ruissellement=0.5, pluie_mm=30.0)
    assert r["volume_ruissellement_m3"] == pytest.approx(300.0)
    assert r["confiance_suggeree"] == 3
    json.dumps(r, ensure_ascii=False)


def test_volume_ruissellement_invalides():
    with pytest.raises(AssainissementError):
        volume_ruissellement(2.0, 0.5, 0.0)
    with pytest.raises(AssainissementError):
        volume_ruissellement(-1.0, 0.5, 30.0)


# ---------------------------------------------------------------------------
# Injection d'une pluie de projet (stdlib)
# ---------------------------------------------------------------------------

def test_injetter_pluie(inp_swmm, tmp_path):
    dest = str(tmp_path / "avec_pluie.inp")
    r = injetter_pluie(inp_swmm, pluie_mm_h=10.0, duree_h=2.0, chemin_dest=dest)
    assert r["nb_sous_bassins"] == 2
    assert r["pluie_mm_h"] == 10.0 and r["duree_h"] == 2.0
    sections = lire_sections_inp(dest)
    assert sections["RAINGAGES"] == [["RG_HERMES", "INTENSITY", "TS_HERMES", "1:00", "1.0"]]
    for row in sections["SUBCATCHMENTS"]:
        assert row[1] == "RG_HERMES"
    ts = [row for row in sections["TIMESERIES"] if row[0] == "TS_HERMES"]
    assert [row[1] for row in ts] == ["0:00", "2:00", "2:01"]
    assert all(row[2] == "10.0" for row in ts[:2]) and ts[2][2] == "0.0"
    # la pluie d'origine est conservée, et [END] est bien en dernier
    assert any(row[0] == "TS1" for row in sections["TIMESERIES"])
    assert "END" in sections
    json.dumps(r, ensure_ascii=False)


def test_injetter_pluie_invalides(inp_swmm):
    with pytest.raises(AssainissementError, match="introuvable"):
        injetter_pluie("/chemin/inexistant.inp", 10.0, 2.0)
    with pytest.raises(AssainissementError):
        injetter_pluie(inp_swmm, 0.0, 2.0)
    with pytest.raises(AssainissementError):
        injetter_pluie(inp_swmm, 10.0, 0.0)


# ---------------------------------------------------------------------------
# PySWMM : fallback explicite + simulation réelle si PySWMM présent
# ---------------------------------------------------------------------------

def test_disponibilite_pyswmm_structure():
    dispo = disponibilite_pyswmm()
    assert dispo["bibliotheque"] == "pyswmm"
    assert isinstance(dispo["disponible"], bool)
    if not dispo["disponible"]:
        assert "pip install pyswmm" in dispo["commande_installation"]
    json.dumps(dispo, ensure_ascii=False)


def test_simuler_fichier_inexistant():
    with pytest.raises(AssainissementError, match="introuvable"):
        simuler_pyswmm("/chemin/inexistant.inp")


def test_simuler_params_invalides(inp_swmm):
    with pytest.raises(AssainissementError):
        simuler_pyswmm(inp_swmm, pluie_mm_h=10.0, duree_h=0.0)


def test_simuler_sans_pyswmm_erreur_claire(inp_swmm):
    """Sans PySWMM : AssainissementError explicite avec la commande d'installation."""
    if importlib.util.find_spec("pyswmm") is not None:
        pytest.skip("PySWMM installé sur cette machine")
    with pytest.raises(AssainissementError, match="PySWMM non installé"):
        simuler_pyswmm(inp_swmm)


def test_simuler_avec_pyswmm_si_present(inp_swmm):
    """Avec PySWMM : simulation réelle avec pluie de projet injectée (sinon sauté)."""
    pytest.importorskip("pyswmm")
    res = simuler_pyswmm(inp_swmm, pluie_mm_h=10.0, duree_h=2.0)
    assert res["pluie_mm_h"] == 10.0
    assert res["injection_pluie"]["nb_sous_bassins"] == 2
    assert "volumes" in res and "rejet_exutoires_m3" in res["volumes"]
    assert "debordements_total_m3" in res["volumes"]
    assert res["nb_noeuds_debordes"] == len(res["noeuds_debordes"])
    assert res["unites"]["volumes_m3"] == "m³"
    assert res["confiance_suggeree"] == 4
    assert any("non calé" in w for w in res["warnings"])
    json.dumps(res, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

def test_skills_assainissement_structure():
    assert {s.nom for s in SKILLS_ASSAINISSEMENT} == {"eaux_pyswmm_modele"}
    assert set(SKILLS_ASSAINISSEMENT_PAR_NOM) == {"eaux_pyswmm_modele"}
    for s in SKILLS_ASSAINISSEMENT:
        assert s.write is False
        assert callable(s.handler)
        assert s.params
        # run_skill exige un suffixe d'unité reconnu pour chaque paramètre
        for p in s.params:
            assert unite_reconnue(p), f"paramètre {p!r} sans suffixe d'unité reconnu"
    dicts = skills_assainissement_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_assainissement_niveau_confiance():
    assert SKILLS_ASSAINISSEMENT_PAR_NOM["eaux_pyswmm_modele"].confiance == 4


def test_skill_pyswmm_handler_sans_pyswmm(inp_swmm):
    """Sans PySWMM, le handler lève une AssainissementError explicite (skill indisponible)."""
    if importlib.util.find_spec("pyswmm") is not None:
        pytest.skip("PySWMM installé sur cette machine")
    with pytest.raises(AssainissementError, match="indisponible"):
        SKILLS_ASSAINISSEMENT_PAR_NOM["eaux_pyswmm_modele"].handler(
            chemin_fichier=inp_swmm, pluie_mm_h=10.0, duree_h=2.0)
