"""Tests Lot 5 : C12 orchestrateur (niveaux d'autonomie, dry-run), C19 parcours eaux,
C18 UI (import)."""
import json

import pytest

from hermes_local.core.orchestrateur import (
    Orchestrateur, NIVEAU_AUTONOME, NIVEAU_SUPERVISE, NIVEAU_VALIDATION,
)
from hermes_local.espaces.eaux_parcours import (
    calculer_bilan, lire_mesures_csv, parcours_analyse_rejet, executer_parcours,
)


@pytest.fixture
def orch(tmp_path):
    from hermes_local.securite.autorisation import ActionPolicy
    return Orchestrateur(policy=ActionPolicy(journal=tmp_path / "auth.jsonl"))


def test_mission_dry_run_par_defaut(orch):
    r = orch.executer("résumer le contrat X", dry_run=True)
    assert r.dry_run and r.ok
    assert all("dry-run" in e["statut"] for e in r.etapes)


def test_niveau_2_refuse_sans_confirmation(orch):
    from hermes_local.core.orchestrateur import Etape
    orch.handlers["rediger"] = lambda p: "brouillon"
    plan = [Etape("rediger", "rédiger un rapport", niveau=NIVEAU_SUPERVISE)]
    r = orch.executer("rédiger un rapport", niveau_max=NIVEAU_SUPERVISE, dry_run=False,
                     confirmed=False, etapes=plan)
    assert not r.ok and any("REFUS" in e or "niveau" in e for e in r.erreurs)
    # avec confirmation explicite -> autorise
    r2 = orch.executer("rédiger un rapport", niveau_max=NIVEAU_SUPERVISE, dry_run=False,
                      confirmed=True, etapes=plan)
    assert r2.ok and r2.etapes[0]["statut"] == "ok"


def test_niveau_1_execute_lecture_seule(orch):
    from hermes_local.core.orchestrateur import Etape
    orch.handlers["rechercher"] = lambda p: ["doc1"]
    plan = [Etape("rechercher", "chercher X", niveau=NIVEAU_AUTONOME)]
    r = orch.executer("chercher X", niveau_max=NIVEAU_AUTONOME, dry_run=False, etapes=plan)
    assert r.ok and r.etapes[0]["statut"] == "ok"


def test_niveau_3_jamais_sans_validation_explicite(orch):
    from hermes_local.core.orchestrateur import Etape
    plan = [Etape("supprimer", "supprimer des données", niveau=NIVEAU_VALIDATION)]
    r = orch.executer("supprimer des données", niveau_max=NIVEAU_VALIDATION, dry_run=False,
                     confirmed=False, etapes=plan)
    assert not r.ok


def test_parcours_eaux_plan(orch):
    etapes = parcours_analyse_rejet("mesures.csv")
    actions = [e.action for e in etapes]
    assert actions[:2] == ["lire", "calculer"] and "rediger" in actions


def test_calcul_bilan_deterministe(tmp_path):
    csv = tmp_path / "m.csv"
    csv.write_text("pH,MES_mg_L,DCO_mg_L\n7.0,10,50\n9.5,80,300\n", encoding="utf-8")
    mesures = lire_mesures_csv(str(csv))
    bilan = calculer_bilan(mesures)
    assert bilan["nb_mesures"] == 2
    assert bilan["max"]["DCO_mg_L"] == 300.0
    assert any("DCO" in a for a in bilan["anomalies"])  # 300 > 125
    assert any("pH" in a for a in bilan["anomalies"])   # 9.5 > 8.5


def test_executer_parcours_dry_run(tmp_path):
    csv = tmp_path / "m.csv"
    csv.write_text("pH,MES_mg_L\n7.0,10\n", encoding="utf-8")
    res = executer_parcours(str(csv), dry_run=True)
    assert res["dry_run"] is True and res["etapes"]


def test_ui_importable():
    import importlib
    mod = importlib.import_module("hermes_local.ui.app")
    assert hasattr(mod, "main")
