"""Démo de bout en bout : jeu d'autosurveillance STEP-VALLEE-01 (valeurs < LQ).

Valide la chaîne complète sur une base SQLite temporaire isolée :
coherence_analyse (LQ multi-param) -> reconciliation (+7 % hydraulique)
-> balayage catégoriel (0/lq_2/lq) -> rejeu par (id_site, point_mesure).
"""
import json
import os

import pytest

from hermes_local.espaces import eaux_phase3
from hermes_local.espaces.skills import run_skill

LQS = "dco=30,dbo5=3,ntk=1.0,ptot=0.1"
REJET_J0 = {"debit_m3_j": 1980.0, "ca_mg_l": 120.0, "hco3_mg_l": 300.0, "cl_mg_l": 80.0,
            "so4_mg_l": 90.0, "dco_mg_l": 29.0, "dbo5_mg_l": 2.0, "ntk_mg_l": 7.2,
            "n_nh4_mg_l": 0.09, "ptot_mg_l": 0.09, "po4_mg_l": 0.04, "conduc_mes_us_cm": 880.0}


@pytest.fixture
def db_demo(tmp_path, monkeypatch):
    monkeypatch.setattr(eaux_phase3, "_DB_PATH", str(tmp_path / "demo.db"))
    monkeypatch.setenv("HERMES_UI_DB", str(tmp_path / "demo.db"))
    return tmp_path / "demo.db"


def test_chaine_autosurveillance(db_demo):
    # 1. cohérence analytique avec valeurs < LQ (convention lq_2)
    p = dict(REJET_J0)
    p.update({"id_site": "STEP-VALLEE-01", "point_mesure": "rejet",
              "convention_lq": "lq_2", "lqs_par_parametre": LQS})
    r = run_skill("eaux_coherence_analyse", p)
    res = r["result"]["resultat"]
    assert len(res["traces_lq"]) == 3  # dco, dbo5, ptot censurés
    assert "dco_mg_l" in res["traces_lq"][0]
    json.dumps(r["result"])  # sérialisable
    eaux_phase3.archiver_fiche(json.dumps(r["result"]))

    # 1b. convention "0" : pas de ZeroDivisionError, pas d'inf/NaN dans le JSON
    p0 = dict(REJET_J0)
    p0.update({"id_site": "STEP-VALLEE-01", "point_mesure": "rejet-c0",
               "convention_lq": "0", "lqs_par_parametre": LQS})
    r0 = run_skill("eaux_coherence_analyse", p0)
    s = json.dumps(r0["result"])
    assert "Infinity" not in s and "NaN" not in s

    # 2. reconciliation : écart hydraulique +7 % hors tolérance 5 %
    r2 = run_skill("eaux_reconciliation", {
        "q_mes_m3_j": 1980.0, "q_calc_m3_j": 1850.0, "dco_mes_mg_l": 14.5,
        "dco_calc_mg_l": 14.5, "tol_pct": 5.0,
        "id_site": "STEP-VALLEE-01", "point_mesure": "rejet"})
    res2 = r2["result"]["resultat"]
    assert res2["ecart_q_pct"] > 5.0 and res2["dans_tolerance"] is False

    # 3. balayage catégoriel des conventions < LQ
    r3 = run_skill("eaux_balayage", {"skill_id": "eaux_coherence_analyse",
                                     "param": "convention_lq", "valeurs": "0,lq_2,lq",
                                     "id_site": "STEP-VALLEE-01", "archiver": "true"})
    tab = r3["result"]["resultat"]["tableau"]
    assert [l["valeur"] for l in tab] == ["0", "lq_2", "lq"]

    # 4. rejeu longitudinal filtré par point_mesure
    r4 = run_skill("eaux_rejeu_site", {"id_site": "STEP-VALLEE-01", "point_mesure": "rejet"})
    assert r4["result"]["resultat"]["total"] >= 1
