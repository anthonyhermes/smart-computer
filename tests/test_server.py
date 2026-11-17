import json
import stat
import sys
import threading
import urllib.error
import urllib.request

import pytest

from conftest import fake_embed  # noqa: F401  (résout le chemin racine)
from hermes_local.interfaces.server import create_server, get_or_create_token


@pytest.fixture
def serveur(tmp_path):
    token = get_or_create_token(tmp_path / ".api_token")
    srv = create_server(host="127.0.0.1", port=0, token=token, allow_write=False)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield srv, token
    srv.shutdown()
    srv.server_close()


def _req(srv, path, method="GET", body=None, token=None, host=None, origin=None):
    port = srv.server_address[1]
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method)
    if token is not None:
        r.add_header("Authorization", f"Bearer {token}")
    if host:
        r.add_header("Host", host)
    if origin:
        r.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_bind_loopback_uniquement(tmp_path):
    with pytest.raises(ValueError):
        create_server(host="0.0.0.0", port=0, token="x")
    with pytest.raises(ValueError):
        create_server(host="192.168.1.10", port=0, token="x")


def test_serveur_binde_sur_127_0_0_1(serveur):
    srv, _ = serveur
    assert srv.server_address[0] == "127.0.0.1"


@pytest.mark.skipif(sys.platform == "win32", reason="chmod 0o600 non supporté par NTFS")
def test_token_fichier_chmod_600(tmp_path):
    path = tmp_path / ".api_token"
    get_or_create_token(path)
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert get_or_create_token(path) == get_or_create_token(path)  # stable


def test_sans_token_401(serveur):
    srv, _ = serveur
    code, _ = _req(srv, "/api/status")
    assert code == 401


def test_mauvais_token_401(serveur):
    srv, _ = serveur
    code, _ = _req(srv, "/api/status", token="mauvais")
    assert code == 401


def test_host_etranger_403(serveur):
    srv, token = serveur
    code, _ = _req(srv, "/api/status", token=token, host="evil.example.com")
    assert code == 403


def test_origin_etranger_403(serveur):
    srv, token = serveur
    code, _ = _req(srv, "/api/status", token=token, origin="http://evil.example.com")
    assert code == 403


def test_status_avec_token_200(serveur):
    srv, token = serveur
    code, body = _req(srv, "/api/status", token=token)
    assert code == 200
    data = json.loads(body)
    assert "ollama" in data and "cache" in data
    assert "mistral_api_key" not in body.decode("utf-8").lower()


def test_ui_servie(serveur):
    srv, token = serveur
    code, body = _req(srv, "/", token=token)
    assert code == 200
    assert b"Hermes Local" in body


def test_ecriture_bloquee_par_defaut(serveur):
    srv, token = serveur
    code, _ = _req(srv, "/api/taches/done", method="POST", body={"id": "x"}, token=token)
    assert code == 403


def test_skill_ecriture_bloquee_par_defaut(serveur):
    srv, token = serveur
    code, _ = _req(srv, "/api/skills/run", method="POST",
                   body={"skill": "taches_add", "params": {"titre": "x"}}, token=token)
    assert code == 400  # refusé par allow_write=False


def test_route_inconnue_404(serveur):
    srv, token = serveur
    code, _ = _req(srv, "/api/inexistant", token=token)
    assert code == 404


def test_body_trop_volumineux(serveur):
    srv, token = serveur
    port = srv.server_address[1]
    r = urllib.request.Request(f"http://127.0.0.1:{port}/api/chat",
                               data=b"x" * 2_000_000, method="POST")
    r.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            code = resp.status
    except urllib.error.HTTPError as e:
        code = e.code
    except urllib.error.URLError:
        code = 413  # connexion fermée par le serveur après le 413
    assert code == 413


def test_skills_liste_lecture_autorisee(serveur):
    srv, token = serveur
    code, body = _req(srv, "/api/skills", token=token)
    assert code == 200
    skills = json.loads(body)["skills"]
    assert all(not s["write"] for s in skills)  # écriture masquée par défaut
    assert any(s["nom"] == "kb_search" for s in skills)
