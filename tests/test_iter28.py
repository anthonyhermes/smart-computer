"""Itération 10min #21 — A88 : list_documents(ext/annee) avec filtre where côté Chroma + filtre Python sqlite."""
import json
import pytest


def _kb_sqlite(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod
    fake = [0.1] * 8
    monkeypatch.setattr(kbmod.ia_manager, "embeddings_batch", lambda texts, **k: [fake] * len(texts))
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path / "vdb", embedding_fn=lambda t: fake,
                       backend="sqlite")
    kb.add_text("contrat 2024 " * 10, source="C:/a.pdf", metadata={"file_ext": "pdf"})
    kb.add_text("note 2019 " * 10, source="C:/b.txt", metadata={"file_ext": "txt"})
    return kb


def test_a88_sqlite_filtres(tmp_path, monkeypatch):
    kb = _kb_sqlite(tmp_path, monkeypatch)
    assert len(kb.list_documents()) == 2
    assert [d["source"] for d in kb.list_documents(ext="pdf")] == ["C:/a.pdf"]
    assert [d["source"] for d in kb.list_documents(annee=2024)] == ["C:/a.pdf"]
    assert [d["source"] for d in kb.list_documents(annee=2019)] == ["C:/b.txt"]
    assert kb.list_documents(ext="pdf", annee=2019) == []


def test_a88_chroma_where_ext(tmp_path, monkeypatch):
    """Backend Chroma réel (tmp) : le filtre ext passe par where= côté serveur."""
    pytest.importorskip("chromadb")
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod
    fake = [0.05] * 768
    monkeypatch.setattr(kbmod.ia_manager, "embeddings_batch", lambda texts, **k: [fake] * len(texts))
    kb = KnowledgeBase(collection="t88", persist_dir=tmp_path / "cdb", embedding_fn=lambda t: fake,
                       backend="chromadb")
    kb.add_text("contrat 2024 alpha " * 10, source="C:/x.pdf", metadata={"file_ext": "pdf"})
    kb.add_text("note 2019 beta " * 10, source="C:/y.txt", metadata={"file_ext": "txt"})
    tous = kb.list_documents()
    assert len(tous) == 2
    filtres = kb.list_documents(ext="pdf")
    assert [d["source"] for d in filtres] == ["C:/x.pdf"]
    assert [d["source"] for d in kb.list_documents(ext="pdf", annee=2024)] == ["C:/x.pdf"]
    assert kb.list_documents(ext="pdf", annee=2019) == []
