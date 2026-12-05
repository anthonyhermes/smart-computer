"""Banc d'essai du routage LLM en deux temps (partie déterministe, sans modèle).

Simule les 3 scénarios du protocole sur la base STEP-VALLEE-01 ingérée :
1. ingestion & diagnostic audit  2. pivot tour 2 (domaine)  3. mode strict confiance_min=2
La partie génération de texte (choix du modèle) reste côté LLM local ; ici on valide
que le sélecteur expose les bons tools et que les appels effectifs sont corrects.
"""
import os

import pytest

from hermes_local.espaces import eaux_phase3
from hermes_local.espaces.registry import selectionner_skills
from hermes_local.espaces.skills import run_skill

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "sandre_step_vallee_01.csv")


@pytest.fixture
def db_essai(tmp_path, monkeypatch):
    monkeypatch.setattr(eaux_phase3, "_DB_PATH", str(tmp_path / "essai.db"))
    monkeypatch.setenv("HERMES_UI_DB", str(tmp_path / "essai.db"))
    return tmp_path


def test_scenario1_ingestion_et_diagnostic(db_essai):
    # pré-filtrage "audit" actif
    sel = selectionner_skills("Ingère l'export CSV de STEP-VALLEE-01 et signale les anomalies", 4)
    ids = [s["id"] for s in sel["skills"]]
    assert "eaux_ingerer_labo" in ids and "audit" in sel["mode"]
    assert "eaux_selectionner_domaine" in ids  # porte de sortie tour 2
    # appel effectif : écart hydraulique + traces < LQ restitués fidèlement
    r = run_skill("eaux_ingerer_labo", {"chemin_fichier": FIXTURE, "id_site": "STEP-VALLEE-01"})
    res = r["result"]["resultat"]
    assert res["reconciliations"][0]["ecart_q_pct"] == 7.03
    rejet = next(c for c in res["campagnes"] if "rejet/2026-11-04" in c["campagne"])
    assert rejet["traces_lq"] >= 3
    assert len(r["result"]["tracabilite_amont"]) == 4


def test_scenario2_pivot_tour2_nitrification(db_essai):
    # la requête J+30 matche exploitation/thermo ; eaux_nitrification exposé via découverte
    sel = selectionner_skills("rejet J+30 NH4 3,8 mg N/L : vérifie la nitrification et l'alcalinité", 4)
    ids = [s["id"] for s in sel["skills"]]
    assert "eaux_selectionner_domaine" in ids
    # découverte du domaine exploitation
    dom = run_skill("eaux_selectionner_domaine", {"cas_usage": "exploitation", "confiance_max": 4})
    assert "eaux_nitrification" in [s["id"] for s in dom["result"]["skills"]]
    # passage exact de 3,8 mg N/L (PAS de re-division par 1,2878 : déjà en N)
    r = run_skill("eaux_nitrification", {"debit_m3_j": 1910.0, "n_nh4_in_mg_l": 3.8, "n_nh4_out_mg_l": 0.5})
    res = r["result"]["resultat"]
    assert res["n_oxyde_kg_j"] == pytest.approx(1910.0 * 3.3 / 1000.0, abs=0.01)
    assert res["besoin_o2_kg_j"] == pytest.approx(4.57 * res["n_oxyde_kg_j"], abs=0.01)


def test_scenario3_mode_strict_exclut_niveau4(db_essai):
    sel = selectionner_skills("Lance une modélisation ASM2d complète sur STEP-VALLEE-01", confiance_min=2)
    ids = [s["id"] for s in sel["skills"]]
    assert all(s["confiance"] <= 2 for s in sel["skills"])
    assert "eaux_aeration_asm2d" not in ids  # niveau 4 invisible en strict
    assert "eaux_filiere" not in ids
