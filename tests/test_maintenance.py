"""Tests de maintenance : purge TTL + VACUUM du cache, sous-batch auto."""
import sqlite3
import time

from hermes_local.core.ia_local import IACache, _default_sub_batch


def test_purge_older_than_supprime_seulement_les_vieilles(tmp_path):
    c = IACache(tmp_path / "cache.db")
    c.set_text("vieux prompt", "reponse1", "m", "test")
    c.set_text("prompt récent", "reponse2", "m", "test")
    c.set_embedding("vieux texte", [0.1, 0.2], model="nomic-embed-text")
    with sqlite3.connect(c.db_path) as conn:
        conn.execute(
            "UPDATE text_responses SET timestamp = ? WHERE prompt = ?",
            (time.time() - 40 * 86400, "vieux prompt"),
        )
        conn.execute(
            "UPDATE embeddings SET timestamp = ? WHERE text = ?",
            (time.time() - 40 * 86400, "vieux texte"),
        )
        conn.commit()
    res = c.purge_older_than(30)
    assert res["text_responses"] == 1
    assert res["embeddings"] == 1
    assert c.get_text("vieux prompt", "m") is None
    assert c.get_embedding("vieux texte", model="nomic-embed-text") is None
    assert c.get_text("prompt récent", "m") == "reponse2"


def test_purge_ne_touche_pas_les_entrees_recentes(tmp_path):
    c = IACache(tmp_path / "cache.db")
    c.set_text("p", "r", "m", "test")
    res = c.purge_older_than(30)
    assert res["text_responses"] == 0
    assert c.get_text("p", "m") == "r"


def test_vacuum_recupere_espace(tmp_path):
    c = IACache(tmp_path / "cache.db")
    for i in range(200):
        c.set_text(f"prompt {i}", "r" * 500, "m", "test")
    taille_plein = (tmp_path / "cache.db").stat().st_size
    c.purge_older_than(0)  # tout supprimer (TTL 0)
    c.vacuum()
    taille_vide = (tmp_path / "cache.db").stat().st_size
    assert taille_vide < taille_plein


def test_default_sub_batch_env_prioritaire(monkeypatch):
    monkeypatch.setenv("HERMES_EMBED_SUB_BATCH", "48")
    assert _default_sub_batch() == 48


def test_default_sub_batch_auto_profil(monkeypatch):
    monkeypatch.delenv("HERMES_EMBED_SUB_BATCH", raising=False)
    val = _default_sub_batch()
    assert val in (16, 32, 64)  # léger / standard / confort
