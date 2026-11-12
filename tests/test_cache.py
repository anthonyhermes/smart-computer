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


def test_cache_fuzzy_roundtrip(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db")
    assert cache.get_fuzzy("en-fr", "Hello world") is None
    cache.set_fuzzy("en-fr", "Hello world", "Bonjour le monde")
    hit = cache.get_fuzzy("en-fr", "Hello world")
    assert hit is not None and hit[0] == "Bonjour le monde"


def test_cache_fuzzy_threshold(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db")
    base = "Le contrat est signé entre les deux parties."
    cache.set_fuzzy("en-fr", base, "Le contrat traduit.")
    variante = base.replace("signé", "signX")  # un seul caractère changé
    hit = cache.get_fuzzy("en-fr", variante, threshold=0.97)
    assert hit is not None and hit[0] == "Le contrat traduit."
    assert cache.get_fuzzy("en-fr", "zzz contenu sans aucun rapport ici", threshold=0.97) is None
    assert cache.get_fuzzy("fr-en", variante, threshold=0.97) is None
