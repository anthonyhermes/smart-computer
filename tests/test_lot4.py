"""Tests Lot 4 : C13 mémoire (budget/archivage/espace/doublons), C14 RAG (chunking
sémantique, BM25 hybride, citations), C10 validation registre skills."""
import pytest

from hermes_local.espaces.memoire import MemoireManager
from hermes_local.espaces.skills import validate_manifest, verifier_registre
from hermes_local.knowledge.knowledge_base import (
    KnowledgeBase, chunk_text_semantique, _BM25,
)


# ---------- C13 ----------

def test_memoire_budget_et_archivage(tmp_path):
    kb = KnowledgeBase(collection="memoire", persist_dir=tmp_path / "kb",
                       embedding_fn=lambda t: [0.1, 0.2], backend="sqlite")
    mm = MemoireManager(db_path=tmp_path / "memoire.json", kb=kb)
    for i in range(10):
        mm.remember("x" * 400 + f" #{i}", indexer=False)
    assert mm.taille_totale() > mm.BUDGET_CARACTERES
    res = mm.archive_vers_rag(budget=2000)
    assert res["archivees"] > 0 and mm.taille_totale() <= 2000 + 500  # marge dernier chunk


def test_memoire_fusion_doublons(tmp_path):
    mm = MemoireManager(db_path=tmp_path / "memoire.json", kb=None)
    mm.remember("Paris est la capitale de la France", indexer=False)
    mm.remember("Paris est la capitale de la France", indexer=False)
    assert mm.fusionner_doublons() == 1
    assert len(mm.entries) == 1


def test_memoire_separation_espace(tmp_path):
    mm = MemoireManager(db_path=tmp_path / "memoire.json", kb=None)
    mm.remember("pref pro transport", espace="pro", indexer=False)
    mm.remember("pref prive sante", espace="prive", indexer=False)
    assert all(r.get("texte", "").startswith("pref pro") for r in mm.recall("transport", espace="pro"))
    assert all(r.get("texte", "").startswith("pref prive") for r in mm.recall("sante", espace="prive"))


# ---------- C14 ----------

def test_chunk_semantique_conserve_titres():
    texte = "# Titre A\ncontenu A\n\n# Titre B\ncontenu B\n"
    chunks = chunk_text_semantique(texte, chunk_size=800)
    assert any(c.startswith("# Titre A") for c in chunks)
    assert any(c.startswith("# Titre B") for c in chunks)


def test_bm25_scores_pertinence():
    bm = _BM25(["le chat dort", "chien et chat", "la traduction de texte"])
    scores = bm.scores("chat")
    assert scores[1] > 0 and scores[0] > 0 and scores[2] == 0.0


def test_search_hybride_et_citations(tmp_path, monkeypatch):
    kb = KnowledgeBase(collection="kb_pro", persist_dir=tmp_path / "kb",
                       embedding_fn=lambda t: [0.1, 0.2, 0.3], backend="sqlite")
    kb.add_text("Le contrat de bail dure trois ans", source="bail.pdf")
    kb.add_text("Recette de tarte aux pommes", source="cuisine.md")
    res = kb.search_hybride("durée du bail", top_k=2)
    assert res and any("bail" in r["source"] for r in res[:2])
    from hermes_local.core.ia_local import ia_manager
    monkeypatch.setattr(ia_manager, "generate", lambda *a, **k: ("reponse", "ollama"))
    rep, src, sources = kb.ask_avec_sources("durée du bail ?")
    assert rep == "reponse" and sources and sources[0]["source"]


# ---------- C10 ----------

def test_validate_manifest_contrat():
    assert validate_manifest({}) != []
    ok = {"nom": "x", "version": "1.0", "entrypoint": "x:main",
          "permissions": [], "entrees": {}, "sorties": {}}
    assert validate_manifest(ok) == []


def test_registre_skills_valide():
    res = verifier_registre()
    assert res["ok"] and res["skills"] >= 50
