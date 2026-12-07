"""Tests déterministes du chantier C39 (lot 9x) : REUT — classes qualité par usage,
barrières sanitaires, bilan de reuse d'eau industrielle (complète eaux_pinch).

100 % local, stdlib uniquement. Les skills ne sont PAS enregistrés dans le registre
global (câblage fait par le parent à l'intégration) : on teste SKILLS_REUT directement.
"""

import json

import pytest

from hermes_local.espaces.eaux_reut import (
    BARRIERES_EXPLOITATION,
    BARRIERES_PHYSIQUES,
    CLASSES,
    CLASSE_ORDRE,
    HORS_CLASSE,
    SEUILS_CLASSE,
    SOURCES_TABLES,
    USAGES,
    EauxReutError,
    barrieres,
    bilan_reuse,
    classe_qualite,
)
from hermes_local.espaces.eaux_reut_skills import (
    SKILLS_REUT,
    SKILLS_REUT_PAR_NOM,
    skills_reut_dicts,
)


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_tables_classes_completes():
    assert set(SEUILS_CLASSE) == set(CLASSES)
    for classe in CLASSES:
        seuils = SEUILS_CLASSE[classe]
        assert seuils["ecoli_ufc_100ml"] > 0
        assert seuils["dbo5_mg_l"] > 0
        assert seuils["mes_mg_l"] > 0
        # seuils microbiologiques croissants de A à D
    for param in ("ecoli_ufc_100ml", "dbo5_mg_l", "mes_mg_l", "phages_arn_f_ufp_100ml"):
        valeurs = [SEUILS_CLASSE[c][param] for c in CLASSES]
        assert valeurs == sorted(valeurs), f"{param} non croissant de A à D"
    # turbidité exigée uniquement en classe A
    assert SEUILS_CLASSE["A"]["turbidite_ntu"] == 5.0
    for c in ("B", "C", "D"):
        assert SEUILS_CLASSE[c]["turbidite_ntu"] is None


def test_usages_valides():
    assert set(CLASSE_ORDRE) == set(CLASSES)
    assert CLASSE_ORDRE["A"] > CLASSE_ORDRE["B"] > CLASSE_ORDRE["C"] > CLASSE_ORDRE["D"]
    for usage, d in USAGES.items():
        assert d["classe_min"] in CLASSES
        assert d["categorie"]
    assert SOURCES_TABLES["seuils_classes"]


# ---------------------------------------------------------------------------
# classe_qualite
# ---------------------------------------------------------------------------

def test_classe_qualite_eau_ultra_propre_atteint_A():
    res = classe_qualite(ecoli_ufc_100ml=1.0, dbo5_mg_l=5.0, mes_mg_l=5.0, turbidite_ntu=2.0)
    assert res["classe_atteinte"] == "A"
    assert res["conforme_reut"] is True
    assert "irrigation_cultures_crues" in res["usages_compatibles"]


def test_classe_qualite_ecoli_borne_la_classe():
    # E. coli = 500 UFC/100 mL -> classe C (seuils 10/100/1000/10000)
    res = classe_qualite(ecoli_ufc_100ml=500.0, dbo5_mg_l=5.0, mes_mg_l=5.0)
    assert res["classe_atteinte"] == "C"
    assert "irrigation_cultures_crues" not in res["usages_compatibles"]
    assert "cultures_industrielles" in res["usages_compatibles"]


def test_classe_qualite_hors_classe_si_seuil_D_depasse():
    res = classe_qualite(ecoli_ufc_100ml=50000.0)
    assert res["classe_atteinte"] == HORS_CLASSE
    assert res["conforme_reut"] is False
    assert res["usages_compatibles"] == []


def test_classe_qualite_turbidite_ne_bloque_que_la_classe_A():
    res = classe_qualite(turbidite_ntu=10.0, ecoli_ufc_100ml=5.0, dbo5_mg_l=5.0, mes_mg_l=5.0)
    assert res["classe_atteinte"] == "B"  # turbidité > 5 NTU : A exclu, B/C/D sans exigence


def test_classe_qualite_parametres_non_mesures_ignores():
    res = classe_qualite(ecoli_ufc_100ml=5.0)
    assert res["classe_atteinte"] == "A"
    assert "dbo5_mg_l" in res["parametres_non_mesures"]


def test_classe_qualite_legionella_conditionnelle():
    # hors risque aérosols : non requise, ne borne pas la classe
    res = classe_qualite(ecoli_ufc_100ml=5.0, legionella_ufc_l=5000.0, risque_aerosols=False)
    assert res["classe_atteinte"] == "A"
    assert res["detail_parametres"]["legionella_ufc_l"]["classe_param"] is None
    # avec risque d'aérosols : Legionella < 1000 UFC/L exigé -> 5000 borne à H
    res2 = classe_qualite(ecoli_ufc_100ml=5.0, legionella_ufc_l=5000.0, risque_aerosols=True)
    assert res2["classe_atteinte"] == HORS_CLASSE


def test_classe_qualite_usage_autorise():
    res = classe_qualite(ecoli_ufc_100ml=50.0, usage="irrigation_cultures_crues")
    assert res["classe_requise"] == "A"
    assert res["usage_autorise"] is False  # classe B atteinte < A requis
    res2 = classe_qualite(ecoli_ufc_100ml=5.0, usage="irrigation_cultures_crues")
    assert res2["usage_autorise"] is True


def test_classe_qualite_erreurs():
    with pytest.raises(EauxReutError):
        classe_qualite()  # aucun paramètre
    with pytest.raises(EauxReutError):
        classe_qualite(ecoli_ufc_100ml=-1.0)
    with pytest.raises(EauxReutError):
        classe_qualite(ecoli_ufc_100ml=5.0, usage="usage_inconnu")


# ---------------------------------------------------------------------------
# bilan_reuse
# ---------------------------------------------------------------------------

DEMANDES = json.dumps([
    {"usage": "irrigation_cultures_crues", "debit_m3_j": 30.0},   # classe A requise
    {"usage": "lavage_voirie", "debit_m3_j": 60.0},               # classe C requise
])
SOURCES = json.dumps([
    {"nom": "STEP", "debit_m3_j": 100.0, "classe": "B"},
    {"nom": "process", "debit_m3_j": 50.0, "classe": "A"},
])


def test_bilan_reuse_cascade_par_classe():
    res = bilan_reuse(DEMANDES, SOURCES)
    assert res["demande_totale_m3_j"] == 90.0
    # la source A (50 m3/j) couvre les 30 m3/j de classe A requise (préservée) ;
    # la source B couvre les 60 m3/j de classe C
    assert res["reutilise_m3_j"] == 90.0
    assert res["eau_neuve_m3_j"] == 0.0
    assert res["taux_reuse_pct"] == 100.0
    assert res["rejet_m3_j"] == 60.0  # 150 - 90
    demande_crues = next(d for d in res["detail_demandes"] if d["usage"] == "irrigation_cultures_crues")
    assert demande_crues["classe_min"] == "A"
    assert demande_crues["sources"][0]["source"] == "process"


def test_bilan_reuse_besoin_en_eau_neuve():
    sources = json.dumps([{"nom": "STEP", "debit_m3_j": 50.0, "classe": "B"}])
    res = bilan_reuse(DEMANDES, sources)
    # seule la demande classe C (60) est éligible à la source B : 50 réutilisés, 10 neuf
    assert res["reutilise_m3_j"] == 50.0
    assert res["eau_neuve_m3_j"] == 40.0  # 10 (lavage) + 30 (crues, classe A non tenue)
    assert res["taux_reuse_pct"] == pytest.approx(round(100.0 * 50.0 / 90.0, 2), abs=1e-9)


def test_bilan_reuse_classe_min_explicite():
    demandes = json.dumps([{"classe_min": "D", "debit_m3_j": 10.0, "usage": "custom"}])
    sources = json.dumps([{"nom": "s", "debit_m3_j": 20.0, "classe": "C"}])
    res = bilan_reuse(demandes, sources)
    assert res["reutilise_m3_j"] == 10.0
    assert res["detail_demandes"][0]["classe_min"] == "D"


def test_bilan_reuse_avec_cascade_pinch():
    sources = json.dumps([
        {"nom": "STEP", "debit_m3_j": 100.0, "classe": "B", "dco_mg_l": 20.0},
        {"nom": "process", "debit_m3_j": 50.0, "classe": "A", "dco_mg_l": 5.0},
    ])
    res = bilan_reuse(DEMANDES, sources, limite_reuse_mg_l=30.0)
    assert "cascade_pinch" in res
    assert res["cascade_pinch"]["limite_reuse_mg_l"] == 30.0
    assert res["cascade_pinch"]["taux_reuse_pct"] >= 0.0
    # le bilan par classe fait foi, le pinch est un complément
    assert res["taux_reuse_pct"] == 100.0


def test_bilan_reuse_erreurs():
    with pytest.raises(EauxReutError):
        bilan_reuse("json_invalide", SOURCES)
    with pytest.raises(EauxReutError):
        bilan_reuse("[]", SOURCES)  # liste vide
    with pytest.raises(EauxReutError):
        bilan_reuse(json.dumps([{"usage": "lavage_voirie", "debit_m3_j": -5}]), SOURCES)
    with pytest.raises(EauxReutError):
        bilan_reuse(json.dumps([{"usage": "inconnu", "debit_m3_j": 5}]), SOURCES)
    with pytest.raises(EauxReutError):
        bilan_reuse(json.dumps([{"debit_m3_j": 5}]), SOURCES)  # ni usage ni classe_min
    with pytest.raises(EauxReutError):
        bilan_reuse(DEMANDES, json.dumps([{"nom": "s", "debit_m3_j": 10.0, "classe": "Z"}]))
    with pytest.raises(EauxReutError):
        bilan_reuse(DEMANDES, SOURCES, limite_reuse_mg_l=-1.0)
    # limite_reuse_mg_l > 0 exige dco_mg_l sur toutes les sources
    with pytest.raises(EauxReutError):
        bilan_reuse(DEMANDES, SOURCES, limite_reuse_mg_l=30.0)


# ---------------------------------------------------------------------------
# barrieres
# ---------------------------------------------------------------------------

def test_barrieres_usage_conforme():
    res = barrieres("irrigation_cultures_crues", classe="A")
    assert res["conforme"] is True
    assert res["classe_requise"] == "A"
    assert res["si_non_conforme"] is None
    assert any("Signalétique" in b for b in res["barrieres_physiques"])
    assert any("aérosols" in b for b in res["barrieres_physiques"])  # usage à risque aérosols
    assert any("disconnection" in b.lower() or "Disconnection" in b for b in res["barrieres_physiques"])
    assert res["barrieres_exploitation"] == list(BARRIERES_EXPLOITATION)
    assert res["barrieres_physiques"] != list(BARRIERES_PHYSIQUES)  # enrichies (aérosols + distances)


def test_barrieres_usage_non_conforme():
    res = barrieres("irrigation_cultures_crues", classe="B")
    assert res["conforme"] is False
    assert "INTERDIT" in res["si_non_conforme"]
    assert len(res["barrieres_traitement"]) >= 3  # filtration + UV + chlore (+ quaternaire pour A)


def test_barrieres_sans_aerosols():
    res = barrieres("cultures_industrielles", classe="D")
    assert res["conforme"] is True
    # usage sans risque aérosols : la barrière d'aérosols dédiée n'est pas ajoutée
    assert not any("Pas d'aérosols vers" in b for b in res["barrieres_physiques"])


def test_barrieres_erreurs():
    with pytest.raises(EauxReutError):
        barrieres("usage_inconnu", classe="A")
    with pytest.raises(EauxReutError):
        barrieres("lavage_voirie", classe="Z")


# ---------------------------------------------------------------------------
# Skills (non enregistrés : câblage par le parent)
# ---------------------------------------------------------------------------

def test_skills_reut_structure():
    assert len(SKILLS_REUT) == 3
    noms = {s.nom for s in SKILLS_REUT}
    assert noms == {"eaux_reut_classe_qualite", "eaux_reut_bilan", "eaux_reut_barrieres"}
    assert set(SKILLS_REUT_PAR_NOM) == noms
    for s in SKILLS_REUT:
        assert s.write is False
        assert s.confiance in (2, 3)  # périmètre C39 : confiance 2-3
        assert s.handler is not None
        assert isinstance(s.params, dict) and s.params
        assert s.description


def test_skills_reut_dicts_export():
    dicts = skills_reut_dicts()
    assert len(dicts) == 3
    for d in dicts:
        assert {"nom", "description", "params", "write", "confiance", "fonction"} <= set(d)
        json.dumps(d)  # sérialisable


def test_skills_reut_handlers_json_serialisables():
    h = SKILLS_REUT_PAR_NOM["eaux_reut_classe_qualite"].handler
    res = h(ecoli_ufc_100ml=5.0, dbo5_mg_l=5.0, mes_mg_l=5.0, usage="lavage_voirie")
    json.dumps(res)
    assert res["classe_atteinte"] == "A"
    assert res["usage_autorise"] is True

    h = SKILLS_REUT_PAR_NOM["eaux_reut_bilan"].handler
    res = h(demandes_json=DEMANDES, sources_json=SOURCES)
    json.dumps(res)
    assert res["taux_reuse_pct"] == 100.0

    h = SKILLS_REUT_PAR_NOM["eaux_reut_barrieres"].handler
    res = h(usage="refroidissement_tar", classe="D")
    json.dumps(res)
    assert res["conforme"] is False  # classe C requise, D fournie
    assert res["classe_requise"] == "C"


def test_module_importable_sans_dependance_lourde():
    # stdlib uniquement : réimport propre du module
    import importlib
    import hermes_local.espaces.eaux_reut as m
    importlib.reload(m)
    assert m.CLASSES == ("A", "B", "C", "D")
