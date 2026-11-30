"""Itération 10min #9 — D41 : sessions export (Markdown/JSON) pour la traçabilité."""
import json
from pathlib import Path


def test_d41_to_markdown(tmp_path):
    from hermes_local.espaces.sessions import SessionManager
    sm = SessionManager(sessions_dir=tmp_path)
    s = sm.create(name="test export")
    sm.append(s["id"], "user", "bonjour")
    sm.append(s["id"], "assistant", "salut ! Voici la réponse.")
    md = sm.to_markdown(s["id"])
    assert md.startswith(f"# Session {s['id']} — test export")
    assert "## user" in md and "bonjour" in md
    assert "## assistant" in md and "salut ! Voici la réponse." in md


def test_d41_export_json(tmp_path):
    from hermes_local.espaces.sessions import SessionManager
    sm = SessionManager(sessions_dir=tmp_path)
    s = sm.create(name="js")
    sm.append(s["id"], "user", "q")
    data = json.loads(json.dumps(sm.get(s["id"])))
    assert data["messages"][0]["content"] == "q"


def test_d41_cli_export_md_et_json(tmp_path):
    from hermes_local.cli import build_parser, cmd_sessions_export
    from hermes_local.espaces.sessions import SessionManager
    SessionManager(sessions_dir=tmp_path).create(name="cli")
    sm = SessionManager(sessions_dir=tmp_path)
    sid = sm.list()[0]["id"]
    sm.append(sid, "user", "message de test")
    p = build_parser()
    out_md = tmp_path / "s.md"
    args = p.parse_args(["sessions", "export", sid, "--format", "md", "--out", str(out_md), "--dir", str(tmp_path)])
    assert cmd_sessions_export(args) == 0
    content = out_md.read_text(encoding="utf-8")
    assert "## user" in content and "message de test" in content
    out_json = tmp_path / "s.json"
    args = p.parse_args(["sessions", "export", sid, "--format", "json", "--out", str(out_json), "--dir", str(tmp_path)])
    assert cmd_sessions_export(args) == 0
    data = json.loads(out_json.read_text(encoding="utf-8"))
    assert data["id"] == sid and data["messages"][0]["content"] == "message de test"
