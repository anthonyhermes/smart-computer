"""Tests Lot 2 (C16/C15) : hermes doctor, /metrics, journal structure."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from hermes_local.systeme.doctor import run_doctor, format_texte
from hermes_local.systeme.observabilite import log_event, new_trace_id


def test_doctor_structure_et_ok(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    res = run_doctor()
    assert "ok" in res and "alertes" in res and "checks" in res
    for cle in ("ollama", "chromadb", "port_loopback", "disque", "backup",
                "cache_policy", "sandbox", "api_externe_jour", "master_key"):
        assert cle in res["checks"]
    assert isinstance(format_texte(res), str)


def test_doctor_alerte_si_master_key_absente(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "MASTER_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tmp_path / ".api_token")
    res = run_doctor()
    assert res["checks"]["master_key"]["existe"] is False
    assert res["ok"] is False and res["alertes"]


def test_log_event_jsonl_avec_trace_id(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    tid = log_event(commande="test", espace="pro")
    assert tid == new_trace_id()[:16] or len(tid) == 16
    ligne = json.loads((tmp_path / "logs" / "events.jsonl").read_text(encoding="utf-8").strip())
    assert ligne["trace_id"] == tid and ligne["commande"] == "test"


def _req(srv, path, token=None):
    port = srv.server_address[1]
    r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method="POST", data=b"{}")
    if token:
        r.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def test_metrics_refuse_sans_token_et_repond_avec(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "MASTER_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tmp_path / ".api_token")
    (tmp_path / ".master_key").write_text("x" * 44)
    from hermes_local.interfaces.server import create_server, get_or_create_token
    token = get_or_create_token(tmp_path / ".api_token")
    srv = create_server(host="127.0.0.1", port=0, token=token, allow_write=False)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        code, _ = _req(srv, "/metrics")
        assert code == 401
        code, body = _req(srv, "/metrics", token=token)
        assert code == 200 and "hermes_doctor_ok" in body and "hermes_api_calls_jour" in body
    finally:
        srv.shutdown()
        srv.server_close()
