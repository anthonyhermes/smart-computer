import sqlite3

from hermes_local.core.ia_local import IACache, IAConfig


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


def test_cache_fuzzy_migration_timestamp(tmp_path):
    db = tmp_path / "old.db"
    with sqlite3.connect(db) as conn:
        conn.execute(
            "CREATE TABLE fuzzy_cache (lang_pair TEXT, source_hash TEXT, source_text TEXT, "
            "target_text TEXT, similarity REAL, PRIMARY KEY (lang_pair, source_hash))"
        )
        conn.commit()
    cache = IACache(db_path=db)
    cache.set_fuzzy("en-fr", "hello", "bonjour")
    hit = cache.get_fuzzy("en-fr", "hello")
    assert hit is not None and hit[0] == "bonjour"


def test_cache_fuzzy_eviction_lru(monkeypatch, tmp_path):
    monkeypatch.setattr(IAConfig, "FUZZY_MAX_ENTRIES", 3)
    cache = IACache(db_path=tmp_path / "c.db")
    for i in range(5):
        cache.set_fuzzy("en-fr", f"texte numero {i}", f"trad {i}")
    with sqlite3.connect(cache.db_path) as conn:
        n = conn.execute("SELECT COUNT(*) FROM fuzzy_cache WHERE lang_pair='en-fr'").fetchone()[0]
    assert n == 3
    assert cache.get_fuzzy("en-fr", "texte numero 4") is not None
    assert cache.get_fuzzy("en-fr", "texte numero 0") is None


def test_cache_fuzzy_scan_limit(monkeypatch, tmp_path):
    monkeypatch.setattr(IAConfig, "FUZZY_SCAN_LIMIT", 1)
    cache = IACache(db_path=tmp_path / "c.db")
    cache.set_fuzzy("en-fr", "premier texte ancien", "traduit ancien")
    cache.set_fuzzy("en-fr", "texte recent", "traduit recent")
    assert cache.get_fuzzy("en-fr", "premier texte ancien") is None
    assert cache.get_fuzzy("en-fr", "texte recent") is not None
    monkeypatch.setattr(IAConfig, "FUZZY_SCAN_LIMIT", 100)
    assert cache.get_fuzzy("en-fr", "premier texte ancien") is not None


def test_cache_fuzzy_prefiltre_longueur(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db")
    cache.set_fuzzy("en-fr", "x" * 1000, "trad long")
    assert cache.get_fuzzy("en-fr", "court", threshold=0.97) is None


def test_cache_stats_hits_misses(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db")
    cache.get_text("a", "m1")            # miss
    cache.set_text("a", "x", "m1", "ollama")
    cache.get_text("a", "m1")            # hit
    cache.get_embedding("e")             # miss
    st = cache.stats()
    assert st["text"] == {"hits": 1, "misses": 1}
    assert st["embedding"] == {"hits": 0, "misses": 1}
    assert st["total"]["hits"] == 1 and st["total"]["misses"] == 2
    assert st["total"]["taux_hit"] == round(1 / 3, 3)
