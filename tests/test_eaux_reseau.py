"""Tests du domaine réseau avancé AEP (chantier C28, lot 9x) : eaux_reseau.py.

100 % local. WNTR est une dépendance optionnelle absente du venv de test :
- les tests du **fallback** (ReseauError explicite "WNTR non installé") tournent
  partout ;
- le test de simulation réelle est gardé par `pytest.importorskip("wntr")`.

La partie stdlib (parseur INP, inventaire EPANET, schéma directeur, skills)
est testée sans aucune dépendance lourde.
"""

import importlib.util
import json

import pytest

from hermes_local.core.fiche import unite_reconnue
from hermes_local.espaces.eaux_reseau import (
    FACTEURS_DEBIT_M3_S,
    ReseauError,
    disponibilite_wntr,
    infos_unites_inp,
    inventaire_epanet,
    lire_sections_inp,
    schema_directeur,
    simuler_hydraulique,
)
from hermes_local.espaces.eaux_reseau_skills import (
    SKILLS_RESEAU,
    SKILLS_RESEAU_PAR_NOM,
    skills_reseau_dicts,
)

INP_AEP = """[TITLE]
Mini réseau AEP test C28
[JUNCTIONS]
;ID   Elev   Demand
 J1   100.0  5.0
 J2   95.0   3.0
[RESERVOIRS]
 R1   150.0
[TANKS]
 T1   120.0  50.0  80.0  60.0  90.0
[PIPES]
;ID  Node1 Node2 Length Diameter Roughness
 P1  R1    J1    1000   300      130
 P2  J1    J2    800    200      130
 P3  J2    T1    500    150      130
[PUMPS]
;aucune
[DEMANDS]
 J1  2.0
 J2  1.0
[PATTERNS]
 PAT1  1.0 1.2 0.8
[TIMES]
 DURATION 24:00
 HYDRAULIC TIMESTEP 1:00
[OPTIONS]
 UNITS LPS
 HEADLOSS Hazen-Williams
[REPORT]
 STATUS Full
[END]
"""

INP_AEP_US = INP_AEP.replace("UNITS LPS", "UNITS GPM")

INP_SWMM_MIN = """[TITLE]
Mini réseau SWMM test C28
[OPTIONS]
 FLOW_UNITS LPS
[SUBCATCHMENTS]
 SB1  RG1  J1  10.0  500.0  40.0  2.0
[CONDUITS]
 C1  J1  OUT1  300.0  0.3  0.0  0.0  0.0
[OUTFALLS]
 OUT1  98.0  FREE
[END]
"""


@pytest.fixture()
def inp_aep(tmp_path):
    p = tmp_path / "mini_aep.inp"
    p.write_text(INP_AEP, encoding="utf-8")
    return str(p)


@pytest.fixture()
def inp_aep_us(tmp_path):
    p = tmp_path / "mini_aep_us.inp"
    p.write_text(INP_AEP_US, encoding="utf-8")
    return str(p)


@pytest.fixture()
def inp_swmm_min(tmp_path):
    p = tmp_path / "mini_swmm.inp"
    p.write_text(INP_SWMM_MIN, encoding="utf-8")
    return str(p)


# ---------------------------------------------------------------------------
# Parseur INP (stdlib)
# ---------------------------------------------------------------------------

def test_lire_sections_inp(inp_aep):
    sections = lire_sections_inp(inp_aep)
    assert "JUNCTIONS" in sections and "PIPES" in sections and "END" in sections
    assert sections["JUNCTIONS"][0] == ["J1", "100.0", "5.0"]
    assert len(sections["PIPES"]) == 3
    assert sections["PIPES"][0][:3] == ["P1", "R1", "J1"]
    # commentaires ignorés : [PUMPS] ne contient que la ligne commentée
    assert sections["PUMPS"] == []
    json.dumps(sections, ensure_ascii=False)


def test_lire_sections_fichier_inexistant():
    with pytest.raises(ReseauError, match="introuvable"):
        lire_sections_inp("/chemin/inexistant.inp")


def test_infos_unites_inp_si_et_us(inp_aep, inp_aep_us):
    si = infos_unites_inp(inp_aep)
    assert si["unite_debit_inp"] == "LPS" and si["systeme"] == "SI"
    assert si["facteur_debit_m3_s"] == pytest.approx(1e-3)
    us = infos_unites_inp(inp_aep_us)
    assert us["systeme"] == "US" and us["tete_en_pieds"] is True
    assert us["facteur_debit_m3_s"] == pytest.approx(FACTEURS_DEBIT_M3_S["GPM"])


# ---------------------------------------------------------------------------
# Inventaire EPANET (stdlib)
# ---------------------------------------------------------------------------

def test_inventaire_epanet(inp_aep):
    inv = inventaire_epanet(inp_aep)
    assert inv["type"] == "AEP_EPANET"
    assert inv["unite_debit_inp"] == "LPS"
    assert inv["effectifs"]["JUNCTIONS"] == 2
    assert inv["effectifs"]["RESERVOIRS"] == 1
    assert inv["effectifs"]["TANKS"] == 1
    assert inv["effectifs"]["PIPES"] == 3
    assert inv["longueur_totale_m"] == pytest.approx(2300.0)
    assert inv["diametre_min_mm"] == pytest.approx(150.0)
    assert inv["diametre_max_mm"] == pytest.approx(300.0)
    assert inv["diametre_dominant_mm"] in (150.0, 200.0, 300.0)
    # demande de base : 5+3 (JUNCTIONS) + 2+1 (DEMANDS) = 11 LPS = 950,4 m3/j
    assert inv["demande_base_totale_m3_j"] == pytest.approx(950.4)
    assert inv["options"]["HEADLOSS"] == "Hazen-Williams"
    assert inv["temps"]["duration_h"] == pytest.approx(24.0)
    json.dumps(inv, ensure_ascii=False)


def test_inventaire_epanet_unites_us(inp_aep_us):
    inv = inventaire_epanet(inp_aep_us)
    assert inv["systeme_unites"] == "US"
    # diamètres en pouces -> mm : 300 in fictifs ici = 7620 mm (conversion x25,4)
    assert inv["diametre_max_mm"] == pytest.approx(300.0 * 25.4)


def test_inventaire_refuse_un_inp_swmm(inp_swmm_min):
    with pytest.raises(ReseauError, match="EPANET"):
        inventaire_epanet(inp_swmm_min)


# ---------------------------------------------------------------------------
# Schéma directeur (stdlib, skill eaux_schema_directeur)
# ---------------------------------------------------------------------------

def test_schema_directeur_aep(inp_aep):
    sd = schema_directeur(inp_aep)
    assert sd["type_reseau"] == "AEP_EPANET"
    assert sd["confiance_suggeree"] == 3
    assert sd["indicateurs"]["longueur_totale_m"] == pytest.approx(2300.0)
    assert sd["indicateurs"]["nb_noeuds"] == 4
    assert sd["indicateurs"]["nb_sources"] == 2
    assert sd["indicateurs"]["demande_base_totale_m3_j"] == pytest.approx(950.4)
    assert any("eaux_epanet_modele" in a for a in sd["actions_recommandees"])
    assert sd["inventaire"]["effectifs"]["PIPES"] == 3
    json.dumps(sd, ensure_ascii=False)


def test_schema_directeur_detecte_swmm(inp_swmm_min):
    sd = schema_directeur(inp_swmm_min)
    assert sd["type_reseau"] == "assainissement_SWMM"
    assert sd["indicateurs"]["surface_totale_ha"] == pytest.approx(10.0)
    assert sd["indicateurs"]["nb_conduits"] == 1
    assert any("eaux_pyswmm_modele" in a for a in sd["actions_recommandees"])
    json.dumps(sd, ensure_ascii=False)


# ---------------------------------------------------------------------------
# WNTR : fallback explicite + simulation réelle si WNTR présent
# ---------------------------------------------------------------------------

def test_disponibilite_wntr_structure():
    dispo = disponibilite_wntr()
    assert dispo["bibliotheque"] == "wntr"
    assert isinstance(dispo["disponible"], bool)
    if not dispo["disponible"]:
        assert "pip install wntr" in dispo["commande_installation"]
    json.dumps(dispo, ensure_ascii=False)


def test_simuler_fichier_inexistant():
    with pytest.raises(ReseauError, match="introuvable"):
        simuler_hydraulique("/chemin/inexistant.inp")


def test_simuler_params_invalides(inp_aep):
    with pytest.raises(ReseauError):
        simuler_hydraulique(inp_aep, duree_h=0.0)
    with pytest.raises(ReseauError, match="moteur"):
        simuler_hydraulique(inp_aep, moteur="inconnu")


def test_simuler_sans_wntr_erreur_claire(inp_aep):
    """Sans WNTR : ReseauError explicite avec la commande d'installation."""
    if importlib.util.find_spec("wntr") is not None:
        pytest.skip("WNTR installé sur cette machine")
    with pytest.raises(ReseauError, match="WNTR non installé"):
        simuler_hydraulique(inp_aep)


def test_simuler_avec_wntr_si_present(inp_aep):
    """Avec WNTR : simulation EPANET réelle sur le mini-réseau (sinon test sauté)."""
    pytest.importorskip("wntr")
    res = simuler_hydraulique(inp_aep, duree_h=24.0, pas_h=1.0)
    assert res["moteur"] == "epanet"
    assert res["nb_noeuds"] == 4
    assert res["nb_troncons"] == 3
    assert res["pression_min_globale_m"] is not None
    assert res["noeud_pression_min"] in ("J1", "J2", "T1", "R1")
    assert res["unites"]["pression_m"] == "mCE"
    assert res["confiance_suggeree"] == 4
    assert any("non calé" in w for w in res["warnings"])
    json.dumps(res, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

def test_skills_reseau_structure():
    assert {s.nom for s in SKILLS_RESEAU} == {"eaux_epanet_modele", "eaux_schema_directeur"}
    assert set(SKILLS_RESEAU_PAR_NOM) == {"eaux_epanet_modele", "eaux_schema_directeur"}
    for s in SKILLS_RESEAU:
        assert s.write is False
        assert callable(s.handler)
        assert s.params
        # run_skill exige un suffixe d'unité reconnu pour chaque paramètre
        for p in s.params:
            assert unite_reconnue(p), f"paramètre {p!r} sans suffixe d'unité reconnu"
    dicts = skills_reseau_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_reseau_niveaux_confiance():
    assert SKILLS_RESEAU_PAR_NOM["eaux_epanet_modele"].confiance == 4
    assert SKILLS_RESEAU_PAR_NOM["eaux_schema_directeur"].confiance == 3


def test_skill_schema_directeur_handler(inp_aep):
    r = SKILLS_RESEAU_PAR_NOM["eaux_schema_directeur"].handler(chemin_fichier=inp_aep)
    assert r["type_reseau"] == "AEP_EPANET"
    json.dumps(r, ensure_ascii=False)


def test_skill_epanet_handler_sans_wntr(inp_aep):
    """Sans WNTR, le handler lève une ReseauError explicite (skill indisponible)."""
    if importlib.util.find_spec("wntr") is not None:
        pytest.skip("WNTR installé sur cette machine")
    with pytest.raises(ReseauError, match="indisponible"):
        SKILLS_RESEAU_PAR_NOM["eaux_epanet_modele"].handler(
            chemin_fichier=inp_aep, duree_h=24.0, pas_h=1.0)
