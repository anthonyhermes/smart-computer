import pytest

from hermes_local.knowledge.knowledge_base import KnowledgeBase, extract_text_from_file
from conftest import fake_embed


@pytest.fixture
def kb(tmp_path):
    return KnowledgeBase(collection="test_kb", persist_dir=tmp_path / "kb",
                         embedding_fn=fake_embed, backend="sqlite")


def test_backend_sqlite_sans_chromadb(kb):
    assert kb.backend == "sqlite"


def test_add_text_et_search(kb):
    res = kb.add_text("Le projet Apollo démarre le 3 mars 2025 avec un budget de 50k.",
                      source="notes.txt")
    assert res["chunks"] >= 1
    results = kb.search("date de début du projet Apollo", top_k=1)
    assert results
    assert "Apollo" in results[0]["text"]
    assert results[0]["source"] == "notes.txt"


def test_add_file_txt(tmp_path, kb):
    f = tmp_path / "doc.txt"
    f.write_text("Contrat de prestation entre la société A et la société B.", encoding="utf-8")
    res = kb.add_file(f)
    assert res["chunks"] == 1
    stats = kb.stats()
    assert stats["documents"] == 1
    assert stats["chunks"] == 1
    assert stats["backend"] == "sqlite"


def test_add_file_introuvable(kb, tmp_path):
    with pytest.raises(FileNotFoundError):
        kb.add_file(tmp_path / "nope.pdf")


def test_list_et_delete_document(kb):
    res = kb.add_text("texte de test", source="t.txt")
    docs = kb.list_documents()
    assert len(docs) == 1
    assert kb.delete_document(res["doc_id"]) is True
    assert kb.list_documents() == []


def test_deduplicate(kb):
    texte = "réunion importante avec l'équipe produit chaque lundi matin"
    kb.add_text(texte, source="a.txt")
    kb.add_text(texte, source="b.txt")
    n = kb.deduplicate(threshold=0.99)
    assert n == 1
    assert kb.stats()["chunks"] == 1


def test_extract_text_from_file_txt(tmp_path):
    f = tmp_path / "x.md"
    f.write_text("# Titre\n\nContenu", encoding="utf-8")
    assert "Contenu" in extract_text_from_file(f)
