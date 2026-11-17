import json
import os
import subprocess
import sys
import threading
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from conftest import fake_embed  # noqa: F401  (résout le chemin racine)
import hermes_local.core.ia_local as ia_local
import hermes_local.interfaces.office_addin as office_addin
from hermes_local.interfaces.office_addin import ADDIN_DIR, assist, build_manifest, build_messages, safe_addin_path
from hermes_local.interfaces.server import create_server, get_or_create_token

ROOT = Path(__file__).resolve().parent.parent
NS = "{http://schemas.microsoft.com/office/appforoffice/1.1}"
XSI = "{http://www.w3.org/2001/XMLSchema-instance}"


# ---------------------------------------------------------------- module

def test_safe_addin_path_liste_blanche():
    assert safe_addin_path("hermes.html") == (ADDIN_DIR / "hermes.html").resolve()
    assert safe_addin_path("icon-32.png") is not None
    assert safe_addin_path("../config.py") is None
    assert safe_addin_path("config.py") is None
    assert safe_addin_path("sous/dossier/hermes.html") is None
    assert safe_addin_path("") is None


def test_manifest_xml_valide_word():
    xml = build_manifest(app="word", port=11435)
    root = ET.fromstring(xml)
    assert root.get(XSI + "type") == "TaskPaneApp"
    assert root.find(f"{NS}DefaultSettings/{NS}SourceLocation").get("DefaultValue") == \
        "http://127.0.0.1:11435/addin/hermes.html"
    assert '<Host Name="Document"/>' in xml
    assert "<Permissions>ReadWriteDocument</Permissions>" in xml
    assert "http://127.0.0.1:11435/addin/icon-32.png" in xml


def test_manifest_excel_et_gardes_fous():
    assert '<Host Name="Workbook"/>' in build_manifest(app="excel", port=1)
    with pytest.raises(ValueError):
        build_manifest(app="outlook")
    with pytest.raises(ValueError):
        build_manifest(host="0.0.0.0")


def test_build_messages():
    msgs = build_messages("résume", selection="texte du contrat",
                          historique=[{"role": "user", "content": "q"},
                                      {"role": "assistant", "content": "r"},
                                      {"role": "system", "content": "ignoré"}])
    assert msgs[0]["role"] == "system"
    assert msgs[1] == {"role": "user", "content": "q"}
    assert msgs[2] == {"role": "assistant", "content": "r"}
    assert "résume" in msgs[-1]["content"] and "texte du contrat" in msgs[-1]["content"]
    assert "Aucun texte sélectionné" in build_messages("x")[-1]["content"]


class _FakeIA:
    def chat(self, messages, model=None, temperature=0.7, **kw):
        assert messages[0]["role"] == "system"
        return "REPONSE", "ollama"


def test_assist(monkeypatch):
    monkeypatch.setattr(ia_local, "ia_manager", _FakeIA())
    rep, source = assist("corrige", selection="bonjor")
    assert (rep, source) == ("REPONSE", "ollama")
    with pytest.raises(ValueError):
        assist("   ")


# ---------------------------------------------------------------- serveur

@pytest.fixture
def serveur(tmp_path):
    token = get_or_create_token(tmp_path / ".api_token")
    srv = create_server(host="127.0.0.1", port=0, token=token, allow_write=False)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield srv, token
    srv.shutdown()
    srv.server_close()


def _req(srv, path, method="GET", body=None, token=None, host=None):
    port = srv.server_address[1]
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method)
    if token is not None:
        r.add_header("Authorization", f"Bearer {token}")
    if host:
        r.add_header("Host", host)
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, resp.headers.get("Content-Type", ""), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), e.read()


def test_addin_statique_sans_token_mais_host_controle(serveur):
    srv, _ = serveur
    code, ctype, body = _req(srv, "/addin/hermes.html")
    assert code == 200 and "text/html" in ctype and b"Hermes" in body
    code, ctype, _ = _req(srv, "/addin/icon-32.png")
    assert code == 200 and ctype == "image/png"
    code, _, _ = _req(srv, "/addin/hermes.html", host="evil.example.com")
    assert code == 403
    code, _, _ = _req(srv, "/addin/../config.py")
    assert code == 404
    code, _, _ = _req(srv, "/addin/config.py")
    assert code == 404


def test_office_assist_requiert_token(serveur):
    srv, _ = serveur
    code, _, _ = _req(srv, "/api/office/assist", method="POST", body={"consigne": "x"})
    assert code == 401


def test_office_assist_200(serveur, monkeypatch):
    monkeypatch.setattr(office_addin, "assist", lambda *a, **k: ("TEXTE", "ollama"))
    srv, token = serveur
    code, _, body = _req(srv, "/api/office/assist", method="POST",
                         body={"consigne": "corrige", "selection": "bonjor"}, token=token)
    assert code == 200
    data = json.loads(body)
    assert data["reponse"] == "TEXTE" and data["source"] == "ollama"


def test_office_assist_consigne_vide_400(serveur):
    srv, token = serveur
    code, _, body = _req(srv, "/api/office/assist", method="POST", body={"consigne": ""}, token=token)
    assert code == 400
    assert "consigne" in json.loads(body)["error"]


# ---------------------------------------------------------------- CLI

def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run([sys.executable, str(ROOT / "cli.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120)


def test_cli_addin_manifest(tmp_path):
    out = tmp_path / "hermes-word.xml"
    r = _run_cli("addin", "manifest", "--app", "word", "--sortie", str(out), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    root = ET.parse(out).getroot()
    assert root.get(XSI + "type") == "TaskPaneApp"
    assert "11435" in out.read_text(encoding="utf-8")


def test_cli_addin_test_sans_service_ia(tmp_path):
    r = _run_cli("addin", "test", "résume ce texte", "--selection", "abc", tmp_path=tmp_path)
    assert r.returncode == 1
    assert "Aucun service" in r.stderr
