"""Itération 10min #22 — A31-lite : reindex_metadonnees (métadonnées en place, sans ré-embedding)."""
import json
import pytest


def _kb(tmp_path, monkeypatch, backend):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod
    dim = 8 if backend == "sqlite" else 768
    fake = [0.1] * dim
    monkeypatch.setattr(kbmod.ia_manager, "embeddings_batch", lambda texts, **k: [fake] * len(texts))
    kb = KnowledgeBase(collection="t29", persist_dir=tmp_path / "vdb", embedding_fn=lambda t: fake,
                       backend=backend)
    # doc sans métadonnées riches (comme les vieux docs pro)
    kb.add_text("contrat signé en 2024 pour 12 000 € avec Alpha. " * 5, source="C:/pro/contrat.pdf")
    return kb


def test_a31_sqlite_dry_run_puis_apply(tmp_path, monkeypatch):
    kb = _kb(tmp_path, monkeypatch, "sqlite")
    # doc ajouté sans file_ext explicite -> metadata a file_ext? add_text ne met que source+entites
    r = kb.reindex_metadonnees(dry_run=True)
    assert r["dry_run"] is True and r["docs_vus"] == 1 and r["docs_modifies"] == 1
    docs_avant = kb.list_documents()
    assert not docs_avant[0]["metadata"].get("file_mtime")  # rien écrit en dry-run
    r2 = kb.reindex_metadonnees(dry_run=False)
    assert r2["docs_modifies"] == 1
    md = kb.list_documents()[0]["metadata"]
    assert md.get("file_ext") == "pdf"
    assert json.loads(md.get("annees_json")) == [2024]
    assert md.get("montant_max_eur") == 12000.0
    # les filtres A87/A88 marchent maintenant
    assert [d["source"] for d in kb.list_documents(ext="pdf")] != []
    assert [d["source"] for d in kb.list_documents(annee=2024)] != []


def test_a31_chroma_dry_run_puis_apply(tmp_path, monkeypatch):
    pytest.importorskip("chromadb")
    kb = _kb(tmp_path, monkeypatch, "chromadb")
    r = kb.reindex_metadonnees(dry_run=True, max_docs=10)
    assert r["docs_vus"] == 1 and r["docs_modifies"] == 1
    r2 = kb.reindex_metadonnees(dry_run=False, max_docs=10)
    assert r2["docs_modifies"] == 1
    md = kb.list_documents()[0]["metadata"]
    assert md.get("file_ext") == "pdf" and 2024 in json.loads(md.get("annees_json"))
    assert [d["source"] for d in kb.list_documents(ext="pdf")] != []


def test_a31_max_docs_et_idempotent(tmp_path, monkeypatch):
    kb = _kb(tmp_path, monkeypatch, "sqlite")
    kb.reindex_metadonnees(dry_run=False)
    r = kb.reindex_metadonnees(dry_run=False)  # deuxième passage : plus rien à modifier
    assert r["docs_modifies"] == 0
