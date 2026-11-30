"""Tests du pipeline de traduction : chunking, cache flou par chunk, mode sans cache."""
from hermes_local.core.ia_local import ia_manager


def _fake_ollama(monkeypatch, reply="TRADUIT"):
    calls = []

    def gen(prompt, model=None, system=None, temperature=0.7, max_tokens=2048):
        calls.append(prompt)
        return reply

    monkeypatch.setattr(ia_manager.ollama, "is_available", lambda: True)
    monkeypatch.setattr(ia_manager.ollama, "generate", gen)
    monkeypatch.setattr(ia_manager.ollama_gen, "is_available", lambda: True)
    monkeypatch.setattr(ia_manager.ollama_gen, "generate", gen)
    monkeypatch.setattr(ia_manager.argos, "is_available", lambda: False)
    return calls


def test_translate_document_chunking(monkeypatch):
    calls = _fake_ollama(monkeypatch)
    texte = "\n\n".join([chr(65 + i) * 60 for i in range(5)])
    traduction, sources = ia_manager.translate_document(texte, "en", "fr", chunk_size=130)
    assert len(calls) >= 3
    assert all(s == "ollama" for s in sources)
    assert len(sources) == len(calls)
    assert traduction.count("TRADUIT") == len(calls)
    calls.clear()
    traduction2, sources2 = ia_manager.translate_document(texte, "en", "fr", chunk_size=130)
    assert calls == []
    assert all(s == "cache" for s in sources2)
    assert traduction2 == traduction


def test_translate_document_fuzzy_par_chunk(monkeypatch):
    _fake_ollama(monkeypatch)
    chunk = "Le contrat est signé entre les deux parties concernées."
    ia_manager.translate(chunk, "en", "fr", use_cache=True)
    variante = chunk.replace("signé", "signX")
    _, source = ia_manager.translate(variante, "en", "fr", use_cache=True)
    assert source == "cache_fuzzy"


def test_translate_sans_cache_si_desactive(monkeypatch):
    _fake_ollama(monkeypatch)
    texte = "document sensible a traduire"
    traduction, source = ia_manager.translate(texte, "en", "fr", use_cache=False)
    assert source == "ollama" and traduction == "TRADUIT"
    cache_key = f"translate:en:fr:{texte}"
    assert ia_manager.cache.get_text(cache_key, "translation") is None
    assert ia_manager.cache.get_fuzzy("en-fr", texte) is None


def test_chunk_text_bornes():
    chunks = ia_manager.chunk_text("aaa\n\n" + "b" * 10, chunk_size=5)
    assert chunks == ["aaa", "bbbbb", "bbbbb"]
    assert ia_manager.chunk_text("", chunk_size=5) == []
