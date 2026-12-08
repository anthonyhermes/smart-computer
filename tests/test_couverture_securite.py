"""Couverture cible des 4 fichiers securite (lot 7b, job CI "coverage").

Tests transverses (pas POSIX-only) qui explorent les chemins restants de :
- hermes_local/securite/crypto.py  (erreurs propres, rotation de cle, HPWD/HBIN)
- hermes_local/interfaces/server.py (routes, auth, Host/Origin, 413, 429, 404)
- hermes_local/knowledge/tri.py    (fonctions pures : dates, slugs, index, attente)
- hermes_local/securite/sandbox.py est couvert par tests/test_sandbox_p0.py.
"""

import http.client
import json
import sys
import threading

import pytest

from hermes_local.securite.crypto import (
    BINARY_MAGIC,
    CryptoError,
    LocalCrypto,
    check_key_permissions,
    rotate_master_key,
)
from hermes_local.securite import crypto as crypto_mod


# --------------------------------------------------------------- crypto.py

def test_crypto_cle_invalide_leve_cryptoerror(tmp_path):
    with pytest.raises(CryptoError, match="invalide"):
        LocalCrypto(key="ceci-nest-pas-une-cle-fernet", key_file=tmp_path / "k")


def test_crypto_cryptography_manquant(tmp_path, monkeypatch):
    import builtins
    vrai_import = builtins.__import__

    def import_casse(name, *a, **k):
        if name.startswith("cryptography"):
            raise ImportError("simulation : cryptography absent")
        return vrai_import(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", import_casse)
    from hermes_local.securite.crypto import _require_cryptography
    with pytest.raises(CryptoError, match="cryptography"):
        _require_cryptography()


def test_crypto_mot_de_passe_roundtrip_texte_et_bytes(tmp_path):
    c = LocalCrypto(key_file=tmp_path / "k")
    tok = c.encrypt_text("secret 42", password="motdepasse")
    assert c.decrypt_text(tok, password="motdepasse") == "secret 42"
    with pytest.raises(CryptoError):
        c.decrypt_text(tok, password="mauvais")  # mauvaise cle derivee
    b = c.encrypt_bytes(b"\x00\x01\xff", password="motdepasse")
    assert b.startswith(b"HPWD")
    assert c.decrypt_bytes(b, password="motdepasse") == b"\x00\x01\xff"


def test_crypto_tokens_invalides_erreurs_propres(tmp_path):
    c = LocalCrypto(key_file=tmp_path / "k")
    with pytest.raises(CryptoError):
        c.decrypt_text("gAAAAA-token-corrompu")          # Fernet invalide
    with pytest.raises(CryptoError, match="Format"):
        c.decrypt_text("AB" * 40)                        # hexa mais pas HPWD
    with pytest.raises(CryptoError, match="passe"):
        c.decrypt_text((b"HPWD" + bytes(16) + b"x" * 60).hex())  # HPWD, hex > 64 cars, sans mot de passe
    with pytest.raises(CryptoError):
        c.decrypt_bytes(b"token-binaire-invalide")


def test_crypto_fichiers_manquants_et_is_encrypted(tmp_path):
    c = LocalCrypto(key_file=tmp_path / "k")
    with pytest.raises(FileNotFoundError):
        c.encrypt_file(tmp_path / "absent.txt")
    with pytest.raises(FileNotFoundError):
        c.decrypt_file(tmp_path / "absent.txt.enc")
    assert LocalCrypto.is_encrypted_file(tmp_path / "absent.enc") is False  # OSError -> False
    plain = tmp_path / "plain.txt"
    plain.write_text("bonjour", encoding="utf-8")
    assert LocalCrypto.is_encrypted_file(plain) is False
    enc = c.encrypt_file(plain)
    assert LocalCrypto.is_encrypted_file(enc) is True   # token Fernet gAAAAA
    bin_src = tmp_path / "img.bin"
    bin_src.write_bytes(b"\x89PNG\xff\xd8")               # binaire -> prefixe HBIN
    enc_bin = c.encrypt_file(bin_src)
    assert enc_bin.read_text(encoding="ascii").startswith(BINARY_MAGIC.decode())
    assert LocalCrypto.is_encrypted_file(enc_bin) is True
    # hexa non HPWD -> False
    hexko = tmp_path / "hexko.enc"
    hexko.write_text("AB" * 40, encoding="ascii")
    assert LocalCrypto.is_encrypted_file(hexko) is False


def test_crypto_rotate_master_key(tmp_path):
    kf = tmp_path / ".master_key"
    c_old = LocalCrypto(key_file=kf)
    token = c_old.encrypt_text("donnee sensible")
    res = rotate_master_key(kf)  # nouvelle cle generee, ancienne conservee
    assert res["ancienne_conservee"] is True
    old_enc = tmp_path / ".master_key.old.enc"
    assert old_enc.exists()
    # l'ancienne cle (conservee chiffree) permet encore de dechiffrer
    from cryptography.fernet import Fernet
    new_raw = kf.read_text(encoding="ascii").strip()
    old_raw = Fernet(new_raw.encode("ascii")).decrypt(old_enc.read_text(encoding="ascii").strip()).decode("ascii")
    assert LocalCrypto(key=old_raw).decrypt_text(token) == "donnee sensible"
    # rotation sans ancienne cle
    res2 = rotate_master_key(tmp_path / "autre" / ".master_key")
    assert res2["ancienne_conservee"] is False


def test_crypto_wrappers_module(tmp_path, monkeypatch):
    monkeypatch.setattr(crypto_mod, "DEFAULT_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(crypto_mod, "crypto", LocalCrypto(key_file=tmp_path / ".master_key"))
    tok = crypto_mod.encrypt_text("via wrapper")
    assert crypto_mod.decrypt_text(tok) == "via wrapper"
    src = tmp_path / "doc.txt"
    src.write_text("contenu", encoding="utf-8")
    enc = crypto_mod.encrypt_file(src)
    dec = crypto_mod.decrypt_file(enc, dst=tmp_path / "doc.dec")
    assert dec.read_text(encoding="utf-8") == "contenu"


@pytest.mark.skipif(sys.platform == "win32", reason="chmod POSIX uniquement")
def test_check_key_permissions_alerte_si_lisible_par_autres(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    kf = tmp_path / ".master_key"
    kf.write_text("x" * 44)
    kf.chmod(0o644)
    tok = tmp_path / ".api_token"
    tok.write_text("t" * 32)
    tok.chmod(0o644)
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tok)
    alertes = check_key_permissions(kf)
    assert len(alertes) == 2
    kf.chmod(0o600)
    tok.chmod(0o600)
    assert check_key_permissions(kf) == []


# --------------------------------------------------------------- server.py

def _serveur(tmp_path, monkeypatch, allow_write=False, rate_limit=None):
    from hermes_local.core.config import Config
    from hermes_local.interfaces.server import create_server, get_or_create_token
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "MASTER_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tmp_path / ".api_token")
    if rate_limit is not None:
        monkeypatch.setattr(Config, "LOCAL_API_RATE_LIMIT", rate_limit)
    token = get_or_create_token(tmp_path / ".api_token")
    srv = create_server(host="127.0.0.1", port=0, token=token, allow_write=allow_write)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, token


def _req(srv, method, path, token=None, body=None, headers=None):
    port = srv.server_address[1]
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    h = dict(headers or {})
    if token:
        h["Authorization"] = f"Bearer {token}"
    try:
        conn.request(method, path, body=body, headers=h)
        resp = conn.getresponse()
        return resp.status, resp.read().decode("utf-8", errors="replace")
    finally:
        conn.close()


def test_serveur_refuse_bind_non_loopback():
    from hermes_local.interfaces.server import create_server
    with pytest.raises(ValueError, match="loopback"):
        create_server(host="0.0.0.0", port=0, token="x")


def test_serveur_routes_get_et_erreurs(tmp_path, monkeypatch):
    srv, token = _serveur(tmp_path, monkeypatch)
    try:
        code, body = _req(srv, "GET", "/", token=token)
        assert code == 200 and "<html" in body.lower()          # _send_html
        assert _req(srv, "GET", "/api/status", token=token)[0] == 200
        assert _req(srv, "GET", "/api/skills", token=token)[0] == 200
        assert _req(srv, "GET", "/api/skills?confiance_min=9", token=token)[0] == 400
        assert _req(srv, "GET", "/api/skills?confiance_min=abc", token=token)[0] == 400
        assert _req(srv, "GET", "/api/skills?requete=contrat", token=token)[0] == 200
        assert _req(srv, "GET", "/api/taches", token=token)[0] == 200
        assert _req(srv, "GET", "/api/dashboard", token=token)[0] == 200
        # /metrics est une route POST
        assert _req(srv, "POST", "/metrics", token=token, body=b"{}",
                    headers={"Content-Type": "application/json"})[0] == 200
        # auth
        assert _req(srv, "GET", "/api/status")[0] == 401                       # sans token
        assert _req(srv, "GET", "/api/status", token="mauvais")[0] == 401      # mauvais token
        # Host non loopback -> 403
        code, _ = _req(srv, "GET", "/api/status", token=token, headers={"Host": "evil.com"})
        assert code == 403
        # Origin non loopback -> 403
        code, _ = _req(srv, "GET", "/api/status", token=token,
                       headers={"Origin": "https://evil.com"})
        assert code == 403
        # route inconnue -> 404
        assert _req(srv, "GET", "/api/inconnue", token=token)[0] == 404
    finally:
        srv.shutdown()
        srv.server_close()


def test_serveur_addin_sans_token(tmp_path, monkeypatch):
    srv, token = _serveur(tmp_path, monkeypatch)
    try:
        code, body = _req(srv, "GET", "/addin/hermes.html")  # pas de Bearer requis
        assert code == 200 and "html" in body.lower()
        assert _req(srv, "GET", "/addin/fichier-inconnu.js")[0] == 404
        assert _req(srv, "GET", "/addin/..%2F..%2Fsecret")[0] == 404  # traversal bloque
    finally:
        srv.shutdown()
        srv.server_close()


def test_serveur_post_erreurs_et_routes(tmp_path, monkeypatch):
    # Ollama indisponible (port fermé) : test hermétique même si un serveur tourne localement.
    # Le host est capturé à l'import dans le singleton ia_manager -> on patche l'instance.
    from hermes_local.core.ia_local import ia_manager
    monkeypatch.setattr(ia_manager.ollama, "host", "http://127.0.0.1:9")
    srv, token = _serveur(tmp_path, monkeypatch)
    try:
        # JSON invalide -> 400
        code, _ = _req(srv, "POST", "/api/chat", token=token, body="{pas du json",
                       headers={"Content-Type": "application/json"})
        assert code == 400
        # JSON non objet -> 400
        code, _ = _req(srv, "POST", "/api/chat", token=token, body="[1,2]",
                       headers={"Content-Type": "application/json"})
        assert code == 400
        # body trop volumineux -> 413 (Content-Length seul suffit)
        code, _ = _req(srv, "POST", "/api/chat", token=token, body="",
                       headers={"Content-Length": "99999999"})
        assert code == 413
        # route POST inconnue -> 404
        code, _ = _req(srv, "POST", "/api/inconnue", token=token, body="{}",
                       headers={"Content-Type": "application/json"})
        assert code == 404
        # ecriture desactivee -> 403
        code, body = _req(srv, "POST", "/api/taches/done", token=token, body='{"id":"x"}',
                          headers={"Content-Type": "application/json"})
        assert code == 403 and "désactivée" in body
        # lang invalide -> 400
        code, _ = _req(srv, "POST", "/api/translate", token=token, body='{"lang":"xxyy"}',
                       headers={"Content-Type": "application/json"})
        assert code == 400
        # chat sans Ollama -> 503 propre (aucun crash serveur)
        code, body = _req(srv, "POST", "/api/chat", token=token,
                          body=json.dumps({"message": "bonjour"}).encode(),
                          headers={"Content-Type": "application/json"})
        assert code == 503 and "error" in json.loads(body)
    finally:
        srv.shutdown()
        srv.server_close()


def test_serveur_rate_limit_429(tmp_path, monkeypatch):
    srv, token = _serveur(tmp_path, monkeypatch, rate_limit=3)
    try:
        codes = [_req(srv, "GET", "/api/status", token=token)[0] for _ in range(4)]
        assert codes[:3] == [200, 200, 200]
        assert codes[3] == 429
    finally:
        srv.shutdown()
        srv.server_close()


# ------------------------------------------------------------------ tri.py

def test_tri_parse_date_formats(tmp_path):
    from hermes_local.knowledge import tri
    assert tri._parse_date("2025-03-14") == "2025-03-14"
    assert tri._parse_date("14/03/2025") == "2025-03-14"
    assert tri._parse_date("14.03.25") == "2025-03-14"
    assert tri._parse_date("14 mars 2025") == "2025-03-14"
    assert tri._parse_date("31 fevrier 2025") is None
    assert tri._parse_date("pas une date") is None


def test_tri_fichier_stable_et_sha256(tmp_path):
    from hermes_local.knowledge import tri
    f = tmp_path / "doc.txt"
    f.write_text("contenu", encoding="utf-8")
    assert tri.fichier_stable(f, delai=0) is True
    assert tri.fichier_stable(tmp_path / "absent.txt", delai=0) is False
    h = tri.sha256_fichier(f)
    assert len(h) == 64 and tri.sha256_fichier(f) == h


def test_tri_slugs_et_collision(tmp_path):
    from hermes_local.knowledge import tri
    assert tri._slug_dossier("Jean Dupont") == "Jean Dupont"       # accents/espaces conserves
    assert tri._slug_dossier('Jean/Dupont: *?"<>|') == "JeanDupont"  # caracteres posix retires
    assert tri._slug_fichier("Facture EDF janvier 2025.pdf") == "Facture_EDF_janvier_2025.pdf"
    dest = tmp_path / "doc.txt"
    dest.write_text("v1", encoding="utf-8")
    ev = tri._eviter_collision(dest)
    assert ev.name == "doc_02.txt"


def test_tri_index_corrompu_puis_marque(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    from hermes_local.knowledge import tri
    monkeypatch.setattr(Config, "TRI_INDEX_FILE", tmp_path / "indexes.json")
    (tmp_path / "indexes.json").write_text("{json corrompu", encoding="utf-8")
    assert tri._charger_index() == {}          # registre illisible -> dict vide, pas de crash
    assert tri.deja_indexe("aa" * 32) is None
    dest = tmp_path / "dest" / "doc.txt"
    tri.marquer_indexe("bb" * 32, dest, {"a": 1})
    vu = tri.deja_indexe("bb" * 32)
    assert vu is not None and str(vu["destination"]).endswith("doc.txt") and vu["a"] == 1


def test_tri_attente_vide_et_sidecar_absent(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    from hermes_local.knowledge import tri
    monkeypatch.setattr(Config, "TRI_ATTENTE_DIR", tmp_path / "attente")
    assert tri.lister_attente() == []
    assert tri.purger_attente(ttl_jours=30) == []
    assert tri._lire_sidecar(tmp_path / "absent.txt.tri.json") == {}


def test_tri_creer_categorie(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    from hermes_local.knowledge import tri
    base = tmp_path / "kb"
    monkeypatch.setattr(Config, "KB_DIR", base)
    p = tri.creer_categorie("pro", "Contrats clients")
    assert p.is_dir() and p.name == "Contrats clients"
    assert tri.creer_categorie("pro", "Contrats clients") == p  # idempotent
    with pytest.raises(ValueError):
        tri.creer_categorie("inconnu", "X")
