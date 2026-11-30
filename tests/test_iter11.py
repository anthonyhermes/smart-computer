"""Itération 11 — D25 keep-alive Ollama configurable, D24 mémoire auto opt-in, A21 kb ask --citations."""
import os


# ---------- D25 : keep-alive ----------

def test_keep_alive_defaut_15m(monkeypatch):
    from hermes_local.core.ia_local import _ollama_keep_alive
    monkeypatch.delenv("HERMES_OLLAMA_KEEP_ALIVE", raising=False)
    monkeypatch.delenv("OLLAMA_KEEP_ALIVE", raising=False)
    assert _ollama_keep_alive() == "15m"


def test_keep_alive_env_et_off(monkeypatch):
    from hermes_local.core.ia_local import _ollama_keep_alive
    monkeypatch.setenv("HERMES_OLLAMA_KEEP_ALIVE", "30m")
    assert _ollama_keep_alive() == "30m"
    monkeypatch.setenv("HERMES_OLLAMA_KEEP_ALIVE", "off")
    assert _ollama_keep_alive() is None
    monkeypatch.delenv("HERMES_OLLAMA_KEEP_ALIVE")
    monkeypatch.setenv("OLLAMA_KEEP_ALIVE", "-1")
    assert _ollama_keep_alive() == "-1"


class _FakeResp:
    status_code = 200

    def __init__(self, data):
        self._data = data
        self.text = ""

    def json(self):
        return self._data


def test_payload_generate_contient_keep_alive(monkeypatch):
    import hermes_local.core.ia_local as ia
    captured = {}

    def fake_post(url, json=None, timeout=None):
        captured["url"] = url
        captured["json"] = json
        return _FakeResp({"response": "ok"})

    monkeypatch.setattr(ia.requests, "post", fake_post)
    monkeypatch.setenv("HERMES_OLLAMA_KEEP_ALIVE", "15m")
    client = ia.OllamaClient(host="http://127.0.0.1:11434")
    assert client.generate("bonjour", model="m") == "ok"
    assert captured["json"].get("keep_alive") == "15m"
    monkeypatch.setenv("HERMES_OLLAMA_KEEP_ALIVE", "off")
    client.generate("bonjour", model="m")
    assert "keep_alive" not in captured["json"]


def test_payload_embed_contient_keep_alive(monkeypatch):
    import hermes_local.core.ia_local as ia
    captured = {}

    def fake_post(url, json=None, timeout=None):
        captured["json"] = json
        return _FakeResp({"embeddings": [[0.0] * 768]})

    monkeypatch.setattr(ia.requests, "post", fake_post)
    monkeypatch.setenv("HERMES_OLLAMA_KEEP_ALIVE", "20m")
    client = ia.OllamaClient(host="http://127.0.0.1:11434")
    assert client.embeddings_batch(["a"], model="m") == [[0.0] * 768]
    assert captured["json"].get("keep_alive") == "20m"


# ---------- D24 : mémoire auto opt-in ----------

def test_memoire_auto_env(monkeypatch):
    from hermes_local.cli import _memoire_auto_active
    monkeypatch.delenv("HERMES_MEMOIRE_AUTO", raising=False)
    assert _memoire_auto_active() is False
    monkeypatch.setenv("HERMES_MEMOIRE_AUTO", "1")
    assert _memoire_auto_active() is True
    monkeypatch.setenv("HERMES_MEMOIRE_AUTO", "0")
    assert _memoire_auto_active() is False


def test_chat_parser_memoire_existe():
    from hermes_local.cli import build_parser
    p = build_parser()
    args = p.parse_args(["chat", "salut", "--memoire"])
    assert args.memoire is True


# ---------- A21 : kb ask --citations ----------

def _kb_fausse(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod

    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=lambda t: [0.1] * 4, backend="sqlite")
    fake_results = [
        {"source": "rapport_2024.pdf", "chunk_index": 3, "text": "...", "score": 0.87},
        {"source": "notes.md", "chunk_index": 0, "text": "...", "score": 0.71},
    ]
    monkeypatch.setattr(kb, "search", lambda *a, **k: fake_results)
    monkeypatch.setattr(kbmod.ia_manager, "generate",
                        lambda *a, **k: ("réponse citée", "ollama/qwen"))
    return kb, fake_results


def test_ask_with_results_retourne_3_tuple(tmp_path, monkeypatch):
    kb, fake_results = _kb_fausse(tmp_path, monkeypatch)
    resp, source, results = kb.ask("question ?", with_results=True)
    assert resp == "réponse citée"
    assert source == "ollama/qwen"
    assert results == fake_results
    assert results[0]["source"] == "rapport_2024.pdf" and results[0]["chunk_index"] == 3


def test_ask_sans_results_comportement_inchange(tmp_path, monkeypatch):
    kb, _ = _kb_fausse(tmp_path, monkeypatch)
    out = kb.ask("question ?")
    assert out == ("réponse citée", "ollama/qwen")


def test_ask_sans_contexte_avec_results(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=lambda t: [0.1] * 4, backend="sqlite")
    monkeypatch.setattr(kb, "search", lambda *a, **k: [])
    assert kb.ask("rien", with_results=True) == (None, "no_context", [])
    assert kb.ask("rien") == (None, "no_context")


def test_parser_kb_ask_citations():
    from hermes_local.cli import build_parser
    p = build_parser()
    args = p.parse_args(["kb", "ask", "ma question ?", "--citations", "--hybride"])
    assert args.citations is True and args.hybride is True
    args2 = p.parse_args(["kb", "ask", "ma question ?"])
    assert args2.citations is False
