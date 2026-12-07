"""Parite des backends de recherche vectorielle (lot 7b).

La MEME recherche vectorielle (memes textes, meme embedding deterministe,
meme requete) doit retourner le meme classement et les memes scores sur le
backend SQLite (natif) et sur le backend ChromaDB. Le parametre "chroma"
est ignore proprement si chromadb n'est pas installe (importorskip).
"""

import pytest

from conftest import fake_embed
from hermes_local.knowledge.knowledge_base import KnowledgeBase

TEXTES = [
    ("contrat.txt", "Le contrat prevoit une clause de resiliation anticipee "
                    "et une clause de confidentialite pour les deux parties."),
    ("facture.txt", "La facture numero 42 est d'un montant de 100 euros TTC, "
                    "payable a trente jours fin de mois."),
    ("note.txt", "La reunion de lundi matin a valide le planning de livraison "
                 "du prototype et le budget previsionnel du projet."),
]
REQUETE = "resiliation anticipee contrat"


def _peupler(backend, tmp_path):
    """Cree une KB sur le backend demande et y ingere les memes textes."""
    if backend == "chromadb":
        pytest.importorskip("chromadb")
    kb = KnowledgeBase(collection=f"parite_{backend}",
                       persist_dir=tmp_path / f"vs_{backend}",
                       embedding_fn=fake_embed,
                       backend=backend)
    assert kb.backend == backend
    for source, texte in TEXTES:
        res = kb.add_text(texte, source=source)
        assert res["chunks"] >= 1
    return kb


@pytest.mark.parametrize("backend", ["sqlite", "chromadb"], ids=["sqlite", "chroma"])
def test_meme_recherche_meme_classement(tmp_path, backend):
    kb = _peupler(backend, tmp_path)
    resultats = kb.search(REQUETE, top_k=3)
    assert len(resultats) == 3
    # Le chunk le plus pertinent est le contrat, sur les deux backends
    assert "resiliation" in resultats[0]["text"]
    assert resultats[0]["source"] == "contrat.txt"
    for r in resultats:
        assert {"chunk_id", "text", "score", "chunk_index", "source"} <= set(r)
    # Scores décroissants
    scores = [r["score"] for r in resultats]
    assert scores == sorted(scores, reverse=True)


def test_scores_identiques_sqlite_vs_chroma(tmp_path):
    """Parite exacte : memes textes, memes sources, memes scores (cosinus)."""
    pytest.importorskip("chromadb")
    res_sqlite = _peupler("sqlite", tmp_path).search(REQUETE, top_k=3)
    res_chroma = _peupler("chromadb", tmp_path).search(REQUETE, top_k=3)
    assert [r["text"] for r in res_sqlite] == [r["text"] for r in res_chroma]
    for a, b in zip(res_sqlite, res_chroma):
        assert a["source"] == b["source"]
        assert abs(a["score"] - b["score"]) < 1e-6


@pytest.mark.parametrize("backend", ["sqlite", "chromadb"], ids=["sqlite", "chroma"])
def test_parite_suppression_et_count(tmp_path, backend):
    kb = _peupler(backend, tmp_path)
    docs = kb.list_documents()
    assert len(docs) == 3
    doc_id = docs[0]["doc_id"]
    assert kb.delete_document(doc_id) is True
    assert len(kb.list_documents()) == 2
    assert kb.search(REQUETE, top_k=5)  # toujours des resultats, pas de crash
