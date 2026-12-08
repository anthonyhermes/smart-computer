"""Tests C5 (rotation cl\u00e9, backup verify, permissions) et C6 (purge avec preuve)."""
import json
import os
import sys
import sqlite3
import time

import pytest

from hermes_local.core.ia_local import IACache
from hermes_local.securite.crypto import LocalCrypto, rotate_master_key, check_key_permissions
from hermes_local.securite.backup import backup, verify_backup
from hermes_local.securite.vault import Vault


@pytest.fixture
def keys():
    from cryptography.fernet import Fernet
    return Fernet.generate_key().decode(), Fernet.generate_key().decode()


@pytest.mark.skipif(sys.platform == "win32", reason="chmod 0o600 POSIX sans effet sous Windows")
def test_rotate_master_key_conserve_ancienne_chiffree(tmp_path, keys):
    old, new = keys
    kf = tmp_path / ".master_key"
    kf.write_text(old + "\n")
    res = rotate_master_key(key_file=kf, new_key=new)
    assert res["ancienne_conservee"] is True
    assert kf.read_text().strip() == new
    old_enc = tmp_path / ".master_key.old.enc"
    assert old_enc.exists()
    assert LocalCrypto(key=new).decrypt_text(old_enc.read_text().strip()) == old
    assert (os.stat(kf).st_mode & 0o777) == 0o600


@pytest.mark.skipif(sys.platform == "win32", reason="chmod 0o644 POSIX sans effet sous Windows")
def test_check_key_permissions_alerte_si_lisible(tmp_path):
    kf = tmp_path / ".master_key"
    kf.write_text("x" * 44)
    os.chmod(kf, 0o644)
    alertes = check_key_permissions(key_file=kf)
    assert any("permissions" in a for a in alertes)
    os.chmod(kf, 0o600)
    assert check_key_permissions(key_file=kf) == []


def test_backup_verify_ok_et_corrompu(tmp_path, keys):
    old, _ = keys
    src = tmp_path / "data"
    src.mkdir()
    (src / "a.txt").write_text("contenu A")
    (src / "b.bin").write_bytes(b"\x00\x01\x02")
    crypto = LocalCrypto(key=old)
    res = backup(src=src, dest=tmp_path / "bk", crypto=crypto)
    v = verify_backup(tmp_path / "bk", crypto=crypto)
    assert v["ok"] and v["verifies"] == res["fichiers"] and v["erreurs"] == []
    # corruption d'un fichier chiffr\u00e9 -> d\u00e9tection
    (tmp_path / "bk" / "a.txt").write_bytes(b"corrompu")
    v2 = verify_backup(tmp_path / "bk", crypto=crypto)
    assert v2["ok"] is False and v2["erreurs"]


def test_cache_reencrypt_apres_rotation(tmp_path, keys):
    old, new = keys
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="clear")
    cache._crypto = LocalCrypto(key=old)
    cache.policy = "encrypted"
    cache.set_text("IBAN FR76 3000 6000 0112 3456 7890 189", "rep", "m1", "ollama")
    res = cache.reencrypt(old, new)
    assert res["rechiffrees"] >= 1 and res["erreurs"] == []
    cache._crypto = LocalCrypto(key=new)
    assert cache.get_text("IBAN FR76 3000 6000 0112 3456 7890 189", "m1") == "rep"


def test_vault_rotate_key(tmp_path, keys):
    old, new = keys
    v = Vault(db_path=tmp_path / "vault.json", crypto=LocalCrypto(key=old))
    e = v.add("mail", login="x", mot_de_passe="secret123")
    res = v.rotate_key(old, new)
    assert res["rechiffrees"] == 1 and res["erreurs"] == []
    v2 = Vault(db_path=tmp_path / "vault.json", crypto=LocalCrypto(key=new))
    assert v2.get(e["id"])["secret"] == "secret123"


def test_purge_fuzzy_ttl(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db)
    cache.set_fuzzy("en-fr", "Hello world", "Bonjour")
    with sqlite3.connect(db) as conn:
        conn.execute("UPDATE fuzzy_cache SET timestamp = ?", (time.time() - 20 * 86400,))
    assert cache.purge_fuzzy(age_jours=14) == 1
    assert cache.get_fuzzy("en-fr", "Hello world") is None


def test_purge_translations_garde_embeddings(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db)
    cache.set_text("translate:en:fr:hello", "bonjour", "translation", "argos")
    cache.set_embedding("texte", [0.1, 0.2], "bge-m3")
    res = cache.purge_translations()
    assert res["text_responses"] == 1
    assert cache.get_embedding("texte", "bge-m3") == [0.1, 0.2]


def test_purge_dry_run_ne_supprime_rien(tmp_path, monkeypatch):
    from hermes_local.cli import main
    espace = tmp_path / "espace_prive"
    espace.mkdir()
    f = espace / "vieux.txt"
    f.write_text("vieux contenu")
    vieux = time.time() - 400 * 86400
    os.utime(f, (vieux, vieux))
    import io, contextlib, sys
    def run_cli(argv):
        monkeypatch.setattr(sys, "argv", ["cli.py"] + argv)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main()
        return rc, buf.getvalue()
    rc, out = run_cli(["purge", "--age", "365", "--espace", str(espace)])
    assert rc == 0 and f.exists()
    rapport = json.loads(out)
    assert rapport["dry_run"] is True and str(f) in rapport["fichiers"]
    rc, _ = run_cli(["purge", "--age", "365", "--espace", str(espace), "--apply"])
    assert rc == 0 and not f.exists()


def test_backup_exclut_les_cles(tmp_path, keys):
    """La clé maître et le token API ne sont JAMAIS embarqués dans le backup."""
    old, _ = keys
    src = tmp_path / "data"
    src.mkdir()
    (src / "doc.txt").write_text("contenu")
    (src / ".master_key").write_text(old + "\n")
    (src / ".api_token").write_text("tok123\n")
    crypto = LocalCrypto(key=old)
    res = backup(src=src, dest=tmp_path / "bk", crypto=crypto)
    assert res["fichiers"] == 1
    assert not (tmp_path / "bk" / ".master_key").exists()
    assert not (tmp_path / "bk" / ".api_token").exists()
    meta = json.loads((tmp_path / "bk" / "manifest.json").read_text(encoding="utf-8"))
    assert set(meta["exclusions"]) == {".master_key", ".api_token"}
    v = verify_backup(tmp_path / "bk", crypto=crypto)
    assert v["ok"] and v["verifies"] == 1


def test_keyring_utilise_si_active(tmp_path, keys, monkeypatch):
    """HERMES_KEYRING=1 : la clé est lue/écrite via le keyring de l'OS (simulé)."""
    import sys, types
    old, _ = keys
    store = {}
    fake = types.ModuleType("keyring")
    fake.get_password = lambda s, u: store.get((s, u))
    fake.set_password = lambda s, u, v: store.__setitem__((s, u), v)
    monkeypatch.setitem(sys.modules, "keyring", fake)
    monkeypatch.setenv("HERMES_KEYRING", "1")
    kf = tmp_path / ".master_key"
    kf.write_text(old + "\n")
    from hermes_local.securite import crypto as crypto_mod
    res = crypto_mod.migrer_cle_vers_keyring(kf)
    assert res["keyring"] is True
    c = LocalCrypto(key_file=kf)  # lit via le keyring, pas via le fichier
    token = c.encrypt_text("secret")
    assert LocalCrypto(key=old).decrypt_text(token) == "secret"
    # nouvelle clé écrite dans le keyring, pas de fichier créé
    store.clear()
    kf.unlink()
    c2 = LocalCrypto(key_file=kf)
    assert not kf.exists()
    assert c2.encrypt_text("x")


def test_sensible_mode_chiffre_par_defaut():
    """Par défaut, les documents sensibles sont chiffrés (.enc), jamais en clair."""
    from hermes_local.core.config import Config
    assert Config.SENSIBLE_MODE == "fichier"
