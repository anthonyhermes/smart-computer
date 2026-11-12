from ia_local import IACache


def test_cache_texte_roundtrip(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db")
    assert cache.get_text("bonjour", "m1") is None
    cache.set_text("bonjour", "salut", "m1", "ollama")
    assert cache.get_text("bonjour", "m1") == "salut"
    assert cache.get_text("bonjour", "m2") is None


def test_cache_embedding_roundtrip(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db")
    emb = [0.1, 0.2, 0.3]
    assert cache.get_embedding("texte") is None
    cache.set_embedding("texte", emb, "bge-m3")
    assert cache.get_embedding("texte", "bge-m3") == emb


def test_hash_stable():
    assert IACache._hash_text("abc") == IACache._hash_text("abc")
    assert IACache._hash_text("abc") != IACache._hash_text("abd")
