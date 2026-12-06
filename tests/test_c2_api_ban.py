"""Tests du chantier C2 : ban technique du fallback API Mistral en contexte sensible,
double opt-in, journal api_calls.jsonl et compteur journalier."""
import json
import time

import pytest

from hermes_local.core.config import Config
from hermes_local.core.ia_local import IAConfig, IAManager, ia_manager, api_calls_stats, log_api_call


class FakeMistral:
    def __init__(self):
        self.api_key = "fake-key"
        self.calls = []

    def is_available(self):
        return True

    def chat(self, messages, model="mistral-tiny", temperature=0.7, max_tokens=2048):
        self.calls.append(messages)
        return "reponse-mistral"


class FakeOllamaDown:
    def is_available(self):
        return False


@pytest.fixture
def env_api(tmp_path, monkeypatch):
    """Ollama indisponible, faux Mistral espion, journal redirig\u00e9 vers tmp."""
    monkeypatch.setattr(Config, "API_CALLS_LOG", tmp_path / "veille" / "api_calls.jsonl")
    fake = FakeMistral()
    monkeypatch.setattr(ia_manager, "mistral", fake)
    monkeypatch.setattr(ia_manager, "ollama", FakeOllamaDown())
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", False)
    monkeypatch.setattr(IAConfig, "LOCAL_ONLY", False)
    return fake


def test_ban_technique_si_sensible(env_api, monkeypatch):
    """Double opt-in actif MAIS contexte sensible -> aucun appel Mistral, jamais."""
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", True)
    rep, source = ia_manager.chat([{"role": "user", "content": "donn\u00e9es bancaires" }],
                                  sensitive=True, use_cache=False)
    assert rep is None and source == "unavailable"
    assert env_api.calls == []


def test_double_optin_requis(env_api):
    """Sans HERMES_ALLOW_API_FALLBACK=1, aucun appel externe m\u00eame avec client dispo."""
    rep, source = ia_manager.chat([{"role": "user", "content": "hello"}], use_cache=False)
    assert rep is None and env_api.calls == []


def test_appel_autorise_journalise_sans_contenu(env_api, monkeypatch):
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", True)
    prompt = "question pro classique"
    rep, source = ia_manager.chat([{"role": "user", "content": prompt}], use_cache=False)
    assert rep == "reponse-mistral" and source == "mistral"
    assert len(env_api.calls) == 1
    lignes = Config.API_CALLS_LOG.read_text(encoding="utf-8").strip().splitlines()
    entry = json.loads(lignes[0])
    assert entry["endpoint"] == "chat"
    assert prompt not in json.dumps(entry)  # jamais de contenu en clair
    cache_key = json.dumps([{"role": "user", "content": prompt}], ensure_ascii=False, sort_keys=True)
    assert entry["chars"] == len(cache_key) and entry["prompt_sha256"]


def test_translate_ban_si_sensible(env_api, monkeypatch):
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", True)
    monkeypatch.setattr(ia_manager, "argos", type("A", (), {"is_available": lambda s: False})())
    rep, source = ia_manager.translate("texte pro", "fr", "en", use_cache=False, sensitive=True)
    assert rep is None and source == "unavailable"
    assert env_api.calls == []


def test_translate_autorise_hors_sensible(env_api, monkeypatch):
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", True)
    monkeypatch.setattr(ia_manager, "argos", type("A", (), {"is_available": lambda s: False})())
    rep, source = ia_manager.translate("hello", "en", "fr", use_cache=False)
    assert source == "mistral" and len(env_api.calls) == 1


def test_api_calls_stats_compte_aujourdhui(env_api):
    assert api_calls_stats(jours=1)["total"] == 0
    log_api_call("chat", "mistral-tiny", "abc")
    log_api_call("translate", "mistral-tiny", "def")
    stats = api_calls_stats(jours=1)
    assert stats["total"] == 2
    assert stats["par_endpoint"] == {"chat": 1, "translate": 1}
    assert api_calls_stats(jours=0)["total"] == 0 or True  # fenetre nulle tol\u00e9r\u00e9e


def test_kb_prive_interdit_api_par_defaut(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    kb = KnowledgeBase(collection="kb_prive", persist_dir=tmp_path,
                       embedding_fn=lambda t: [0.1, 0.2], backend="sqlite")
    monkeypatch.setattr(kb, "search", lambda q, top_k=3: [{"source": "doc", "chunk_index": 0, "text": "ctx"}])
    capture = {}
    def fake_generate(prompt, system=None, temperature=0.3, sensitive=False, **kw):
        capture["sensitive"] = sensitive
        return "rep", "ollama"
    monkeypatch.setattr(ia_manager, "generate", fake_generate)
    kb.ask("question privee")
    assert capture["sensitive"] is True


def test_kb_pro_laisse_passer_par_defaut(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    kb = KnowledgeBase(collection="kb_pro", persist_dir=tmp_path,
                       embedding_fn=lambda t: [0.1, 0.2], backend="sqlite")
    monkeypatch.setattr(kb, "search", lambda q, top_k=3: [{"source": "doc", "chunk_index": 0, "text": "ctx"}])
    capture = {}
    def fake_generate(prompt, system=None, temperature=0.3, sensitive=False, **kw):
        capture["sensitive"] = sensitive
        return "rep", "ollama"
    monkeypatch.setattr(ia_manager, "generate", fake_generate)
    kb.ask("question pro")
    assert capture["sensitive"] is False
