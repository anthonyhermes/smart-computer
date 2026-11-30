"""Itération 10min #23 — D94 : `status` affiche saturation_recente_30min + bench."""
import json
import time
from pathlib import Path


def _fake_status(monkeypatch, tmp_path, sat_recent: bool):
    import hermes_local.cli as cli
    import hermes_local.core.ia_local as ia
    from hermes_local.core.config import Config

    class FakeCache:
        db_path = Path(__file__)

        def stats(self):
            return {"total": 0}

    monkeypatch.setattr(ia, "IACache", FakeCache)
    monkeypatch.setattr(cli.ia_manager, "get_status", lambda: {
        "ollama": {"available": True, "models": []},
        "argos": {"available": True},
        "mistral": {"available": False},
        "local_only": True,
        "cache": {"path": str(Path(__file__)), "exists": True, "stats": {}},
    })
    import hermes_local.systeme.ressources as res
    monkeypatch.setattr(res, "recommandations", lambda: {
        "profil": "standard", "bench": {"date": "2026-11-27", "age_jours": 2.2, "perime": False}})
    # fichier saturations dans un BASE_DIR temporaire
    ts = time.time() if sat_recent else time.time() - 3600
    (tmp_path).mkdir(exist_ok=True)
    (tmp_path / "ressources_saturation.json").write_text(
        json.dumps({"entrees": [{"ts": ts, "sature": True}]}), encoding="utf-8")
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)


def test_d94_status_saturation_recente_vraie(monkeypatch, tmp_path, capsys):
    from hermes_local.cli import build_parser, cmd_status
    _fake_status(monkeypatch, tmp_path, sat_recent=True)
    args = build_parser().parse_args(["status"])
    assert cmd_status(args) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["saturation_recente_30min"] is True
    assert out["bench"]["age_jours"] == 2.2


def test_d94_status_saturation_ancienne_fausse(monkeypatch, tmp_path, capsys):
    from hermes_local.cli import build_parser, cmd_status
    _fake_status(monkeypatch, tmp_path, sat_recent=False)
    args = build_parser().parse_args(["status"])
    assert cmd_status(args) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["saturation_recente_30min"] is False
