"""Tests du chantier C1 : cache chiffré pour les données sensibles (HERMES_CACHE_POLICY)."""
import os
import sqlite3

import pytest

from hermes_local.core.ia_local import IACache, IAConfig

IBAN = "FR76 3000 6000 0112 3456 7890 189"
SIRET = "732 829 320 00074"


@pytest.fixture(autouse=True)
def _master_key_isolee(monkeypatch):
    """Cl\u00e9 ma\u00eetre jetable : les tests ne touchent jamais au vrai .master_key."""
    from cryptography.fernet import Fernet
    monkeypatch.setenv("HERMES_MASTER_KEY", Fernet.generate_key().decode("ascii"))


def _raw_rows(db_path, table):
    with sqlite3.connect(db_path) as conn:
        return conn.execute(f"SELECT * FROM {table}").fetchall()


def test_pii_est_chiffree_en_base(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="encrypted")
    prompt = f"Mon IBAN est {IBAN} merci"
    cache.set_text(prompt, "compris", "m1", "ollama")
    assert cache.get_text(prompt, "m1") == "compris"
    rows = _raw_rows(db, "text_responses")
    assert len(rows) == 1
    raw_prompt, raw_response, enc = rows[0][1], rows[0][2], rows[0][7]
    assert enc == 1
    assert raw_prompt.startswith("ENC:") and IBAN not in raw_prompt
    assert raw_response.startswith("ENC:")


def test_non_sensible_reste_en_clair_en_encrypted(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="encrypted")
    cache.set_text("bonjour le monde", "salut", "m1", "ollama")
    assert cache.get_text("bonjour le monde", "m1") == "salut"
    rows = _raw_rows(db, "text_responses")
    assert rows[0][1] == "bonjour le monde" and rows[0][7] == 0


def test_policy_ephemeral_n_ecrit_rien(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="ephemeral")
    cache.set_text("texte", "rep", "m1", "ollama")
    cache.set_fuzzy("en-fr", "Hello world", "Bonjour le monde")
    cache.set_embedding("texte", [0.1], "bge-m3")
    assert cache.get_text("texte", "m1") is None
    assert cache.get_fuzzy("en-fr", "Hello world") is None
    assert cache.get_embedding("texte") is None
    assert _raw_rows(db, "text_responses") == []
    assert _raw_rows(db, "fuzzy_cache") == []
    assert _raw_rows(db, "embeddings") == []


def test_policy_clear_opt_in_garde_le_clair(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="clear")
    prompt = f"IBAN {IBAN}"
    cache.set_text(prompt, "rep", "m1", "ollama")
    rows = _raw_rows(db, "text_responses")
    assert rows[0][1] == prompt and rows[0][7] == 0
    assert cache.get_text(prompt, "m1") == "rep"


def test_retrocompatibilite_entree_claire(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="encrypted")
    with sqlite3.connect(db) as conn:
        conn.execute(
            "INSERT INTO text_responses (hash, prompt, response, model, source, timestamp, metadata, enc)"
            " VALUES ('h', 'ancien clair', 'rep', 'm', 'ollama', 0, NULL, 0)"
        )
    assert cache.get_text("x", "m") is None  # hash diff\u00e9rent
    with sqlite3.connect(db) as conn:
        row = conn.execute("SELECT response FROM text_responses WHERE hash='h'").fetchone()
    assert row[0] == "rep"


def test_hint_sensitive_chiffre_sans_pii(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="encrypted")
    cache.set_text("contenu anodin", "rep", "m1", "ollama", sensitive=True)
    rows = _raw_rows(db, "text_responses")
    assert rows[0][7] == 1 and rows[0][1].startswith("ENC:")
    assert cache.get_text("contenu anodin", "m1") == "rep"


def test_fuzzy_siret_chiffre_mais_retrouvable(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="encrypted")
    src = f"SIRET {SIRET} en en-t\u00eate"
    cache.set_fuzzy("fr-en", src, "SIRET header")
    rows = _raw_rows(db, "fuzzy_cache")
    assert SIRET not in str(rows)
    assert cache.get_fuzzy("fr-en", src) == ("SIRET header", 1.0)


def test_cle_invalide_entraine_miss_sans_crash(tmp_path, monkeypatch):
    monkeypatch.setenv("HERMES_MASTER_KEY", "cle-invalide!!!")
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="encrypted")
    cache.set_text(f"IBAN {IBAN}", "rep", "m1", "ollama")  # ne doit pas lever
    assert _raw_rows(db, "text_responses") == []
    assert cache.get_text(f"IBAN {IBAN}", "m1") is None


def test_embedding_texte_sensible_chiffre(tmp_path):
    db = tmp_path / "c.db"
    cache = IACache(db_path=db, policy="encrypted")
    cache.set_embedding(f"t\u00e9l 06 12 34 56 78", [0.1, 0.2], "bge-m3")
    assert cache.get_embedding("t\u00e9l 06 12 34 56 78", "bge-m3") == [0.1, 0.2]
    rows = _raw_rows(db, "embeddings")
    assert "06 12 34 56 78" not in str(rows) and rows[0][5] == 1


def test_policy_via_env(monkeypatch):
    try:
        monkeypatch.setenv("HERMES_CACHE_POLICY", "ephemeral")
        IAConfig.load_from_env()
        assert IAConfig.CACHE_POLICY == "ephemeral"
        monkeypatch.setenv("HERMES_CACHE_POLICY", "valeur-inconnue")
        IAConfig.load_from_env()
        assert IAConfig.CACHE_POLICY == "ephemeral"  # invalide : valeur pr\u00e9c\u00e9dente conserv\u00e9e
    finally:
        monkeypatch.delenv("HERMES_CACHE_POLICY")
        IAConfig.CACHE_POLICY = "encrypted"
        IAConfig.load_from_env()
