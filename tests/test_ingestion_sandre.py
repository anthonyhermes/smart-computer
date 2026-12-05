"""Test d'intégration du connecteur Sandre/CSV sur la fixture STEP-VALLEE-01."""
import os

import pytest

from hermes_local.espaces import eaux_phase3
from hermes_local.espaces.skills import run_skill

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "sandre_step_vallee_01.csv")


@pytest.fixture
def db_ingest(tmp_path, monkeypatch):
    monkeypatch.setattr(eaux_phase3, "_DB_PATH", str(tmp_path / "ingest.db"))
    monkeypatch.setenv("HERMES_UI_DB", str(tmp_path / "ingest.db"))
    return tmp_path


def test_ingestion_sandre_bout_en_bout(db_ingest):
    r = run_skill("eaux_ingerer_labo", {"chemin_fichier": FIXTURE,
                                         "id_site": "STEP-VALLEE-01", "forcer": "false"})
    res = r["result"]["resultat"]
    assert res["lignes_parsees"] == 24
    # 3 campagnes archivées (amont J0, rejet J0, rejet J+30)
    assert len(res["campagnes"]) == 3
    rejet_j0 = next(c for c in res["campagnes"] if "rejet/2026-11-04" in c["campagne"])
    assert rejet_j0["traces_lq"] == 3  # DCO, DBO5, NH4, Pt censurés (4 en fait: dco,dbo5,nh4,pt)
    # reconciliation auto : +7 % hors tolérance
    assert res["reconciliations"] and res["reconciliations"][0]["dans_tolerance"] is False
    # idempotence SHA-256
    r2 = run_skill("eaux_ingerer_labo", {"chemin_fichier": FIXTURE,
                                          "id_site": "STEP-VALLEE-01", "forcer": "false"})
    assert all(c["statut"] == "deja_archivee" for c in r2["result"]["resultat"]["campagnes"])


def test_parsing_censure_et_conversions():
    from hermes_local.espaces.eaux_ingestion import parser_export_labo
    lignes = parser_export_labo(FIXTURE)
    nh4 = next(l for l in lignes if l["code_sandre"] == "1335" and l["point_mesure"] == "amont")
    # 52,8 mg NH4+/L -> mg N/L : / 1,2878
    assert nh4["censored"] is False
    assert abs(nh4["valeur"] - 52.8 / 1.2878) < 1e-6
    dco_rejet = next(l for l in lignes if l["code_sandre"] == "1314" and l["point_mesure"] == "rejet")
    assert dco_rejet["censored"] is True and dco_rejet["lq"] == 30.0
    debit = next(l for l in lignes if l["code_sandre"] == "1552" and l["point_mesure"] == "amont")
    assert abs(debit["valeur"] - 77.08 * 24.0) < 1e-6  # m3/h -> m3/j
