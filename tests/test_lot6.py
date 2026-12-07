"""Tests Lot 6 (C20) : connecteurs lecture seule, permissions granulaires, audit."""
import json

import pytest

from hermes_local.connecteurs import (
    lire_fichiers, lire_calendrier, verifier_permission, PERMISSIONS_REQUISES,
)


def test_permission_refusee_sans_grant(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    assert verifier_permission("fichiers", [], "alice") is False
    with pytest.raises(PermissionError):
        lire_fichiers(str(tmp_path), permissions=[], profil="alice")
    # le refus est audite
    lignes = (tmp_path / "logs" / "connecteurs.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert any(json.loads(l)["autorise"] is False for l in lignes)


def test_lecture_fichiers_avec_grant(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "b.txt").write_text("y")
    out = lire_fichiers(str(tmp_path), permissions=[PERMISSIONS_REQUISES["fichiers"]])
    assert sorted(f for f in out if f.endswith(".txt")) == sorted(
        [str(tmp_path / "a.txt"), str(tmp_path / "b.txt")])


def test_calendrier_lecture_seule(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    ics = tmp_path / "agenda.ics"
    ics.write_text("BEGIN:VEVENT\nSUMMARY:Réunion\nDTSTART:20260101T100000\nEND:VEVENT\n", encoding="utf-8")
    evs = lire_calendrier(str(ics), permissions=[PERMISSIONS_REQUISES["calendrier"]])
    assert evs and evs[0]["SUMMARY"] == "Réunion"
    with pytest.raises(PermissionError):
        lire_calendrier(str(ics), permissions=[])


def test_aucun_reseau_dans_connecteurs():
    import inspect
    import hermes_local.connecteurs as c
    src = inspect.getsource(c)
    assert "requests" not in src and "socket" not in src
