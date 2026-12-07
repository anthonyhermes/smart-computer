"""Évaluation fixe et déterministe de la qualité du RAG (lot8b / C14).

- Jeu d'évaluation : tests/fixtures/eval_rag.json — petit corpus fixture
  (6 documents markdown, 4 sections chacun) indexé en test avec un embedding
  déterministe haché (sha256, 128 buckets + racines) : aucun appel LLM, aucune
  graine aléatoire (la construction par hachage tient lieu de seed fixe).
- Métriques : précision@k et rappel@k (k=3 et k=5) sur les chunk_id retrouvés
  par le chemin ask (KnowledgeBase.search : pool élargi -> rerank local ->
  troncature au top_k) et par la recherche hybride (search_hybride).
- Seuils documentés dans docs/rag-evaluation.md (résultats de référence mesurés
  sur ce jeu fixe).

Rejouer : python -m pytest tests/test_rag_eval.py -q
"""

import hashlib
import json
import re
from pathlib import Path

import pytest

from hermes_local.knowledge.knowledge_base import KnowledgeBase
from hermes_local.knowledge.recherche import rerank_local

FIXTURE = Path(__file__).parent / "fixtures" / "eval_rag.json"

# Seuils documentés (docs/rag-evaluation.md) — résultats de référence mesurés :
# search reranké P@3=1.00 R@3=0.75 P@5=0.74 R@5=0.925 ; hybride P@5=0.76 R@5=0.95.
SEUIL_P3, SEUIL_R3 = 0.80, 0.70
SEUIL_P5, SEUIL_R5 = 0.60, 0.80
SEUIL_HYBRIDE_P5, SEUIL_HYBRIDE_R5 = 0.60, 0.80
SEUIL_HITS_MIN_PAR_QUESTION = 2  # chaque question retrouve >= 2 chunks attendus dans le top-5


def _embed_eval(text: str, dim: int = 128):
    """Embedding déterministe du jeu d'évaluation (pas d'Ollama, pas de LLM) :
    sac de mots hachés par sha256 sur `dim` buckets, plus les racines de
    5 caractères (comme score_mots_cles) pour tolérer les accords."""
    vec = [0.0] * dim
    for w in re.findall(r"\w+", (text or "").lower()):
        if len(w) <= 2:
            continue
        h = int(hashlib.sha256(w.encode("utf-8")).hexdigest(), 16)
        vec[h % dim] += 1.0
        h2 = int(hashlib.sha256(w[:5].encode("utf-8")).hexdigest(), 16)
        vec[h2 % dim] += 0.5
    return vec


@pytest.fixture(scope="module")
def eval_rag(tmp_path_factory):
    """KB sqlite peuplée du corpus fixture (doc_id explicites, chunking sémantique)."""
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    kb = KnowledgeBase(collection="eval_rag",
                       persist_dir=tmp_path_factory.mktemp("rag_eval") / "kb",
                       embedding_fn=_embed_eval, backend="sqlite")
    for doc in data["corpus"]:
        res = kb.add_text(doc["text"], source=doc["source"],
                          doc_id=doc["doc_id"], chunking=data.get("chunking", "semantique"))
        assert res["chunks"] >= 1
    return kb, data


def _metriques(fonction, questions, k):
    """Précision@k et rappel@k moyens (niveau chunk_id) sur le jeu de questions."""
    precisions, rappels, hits_par_question = [], [], []
    for q in questions:
        attendus = set(q["chunks_attendus"])
        retournes = {r["chunk_id"] for r in fonction(q["query"], k)}
        hits = len(retournes & attendus)
        precisions.append(hits / k)
        rappels.append(hits / len(attendus))
        hits_par_question.append(hits)
    n = max(len(questions), 1)
    return sum(precisions) / n, sum(rappels) / n, hits_par_question


# ---------- Jeu fixe ----------

def test_jeu_eval_fixe_charge(eval_rag):
    kb, data = eval_rag
    assert len(data["questions"]) == 10
    assert len(data["corpus"]) == 6
    docs = {d["doc_id"]: d for d in kb.list_documents()}
    assert set(docs) == {d["doc_id"] for d in data["corpus"]}
    for q in data["questions"]:
        assert q["doc_id_attendu"] in docs
        assert q["source_attendue"] == docs[q["doc_id_attendu"]]["source"]
        for cid in q["chunks_attendus"]:
            doc_id, _, idx = cid.partition(":")
            assert doc_id == q["doc_id_attendu"] and int(idx) < docs[doc_id]["chunks"]


# ---------- rerank_local (unitaires) ----------

def test_rerank_local_deterministe_sans_mutation_et_tronque():
    candidats = [
        {"chunk_id": "d:0", "text": "alpha beta gamma", "score": 0.9},
        {"chunk_id": "d:1", "text": "contrat bail duree", "score": 0.5},
        {"chunk_id": "d:2", "text": "autre sujet ici", "score": 0.8},
    ]
    copie = [dict(c) for c in candidats]
    r1 = rerank_local("bail duree contrat", candidats, top_k=2)
    r2 = rerank_local("bail duree contrat", candidats, top_k=2)
    assert r1 == r2                      # déterministe
    assert candidats == copie             # entrées non modifiées
    assert len(r1) == 2                   # troncature au top_k
    assert r1[0]["chunk_id"] == "d:1"     # le lexical promouvoit d:1 (score vectoriel plus faible)
    assert {"score", "score_rerank", "score_lexical"} <= set(r1[0])
    scores = [r["score_rerank"] for r in r1]
    assert scores == sorted(scores, reverse=True)
    assert rerank_local("x", candidats, top_k=0) == []
    assert rerank_local("x", [], top_k=3) == []


def test_rerank_local_poids_vectoriel_seul_preserve_ordre():
    candidats = [
        {"chunk_id": "d:0", "text": "zzz", "score": 0.9},
        {"chunk_id": "d:1", "text": "contrat bail", "score": 0.5},
        {"chunk_id": "d:2", "text": "yyy", "score": 0.8},
    ]
    r = rerank_local("bail contrat", candidats, top_k=3, alpha=1.0, beta=0.0)
    assert [x["chunk_id"] for x in r] == ["d:0", "d:2", "d:1"]  # ordre vectoriel conservé


# ---------- Le chemin ask applique le rerank AVANT la troncature ----------

def test_search_applique_rerank_avant_troncature(tmp_path):
    def fn(t):
        if "motalpha" in t:
            return [1.0, 0.0]          # doc_a : meilleur score vectoriel
        if "contrat" in t:
            return [0.99, 0.1]         # doc_b : très proche vectoriellement
        return [1.0, 0.0]              # requête

    kb = KnowledgeBase(collection="rerank_path", persist_dir=tmp_path / "kb",
                       embedding_fn=fn, backend="sqlite")
    kb.add_text("motalpha xyz", source="doc_a.txt")
    kb.add_text("contrat bail duree trois ans", source="doc_b.txt")
    brut = kb.search("duree bail", top_k=2, rerank=False)
    assert brut[0]["source"] == "doc_a.txt"           # pur vectoriel : doc_a d'abord
    rer = kb.search("duree bail", top_k=1)            # chemin ask : rerank puis top_k
    assert len(rer) == 1
    assert rer[0]["source"] == "doc_b.txt"            # le lexical promeut doc_b
    assert "score_rerank" in rer[0] and "score_lexical" in rer[0]


# ---------- Évaluation précision@k / rappel@k ----------

def test_eval_rag_precision_rappel_search(eval_rag):
    kb, data = eval_rag
    questions = data["questions"]
    p3, r3, hits3 = _metriques(lambda q, k: kb.search(q, top_k=k), questions, 3)
    p5, r5, hits5 = _metriques(lambda q, k: kb.search(q, top_k=k), questions, 5)
    # Seuils documentés (docs/rag-evaluation.md) ; référence mesurée :
    # P@3=1.00 R@3=0.75 P@5=0.74 R@5=0.925.
    assert p3 >= SEUIL_P3, f"précision@3={p3:.3f} < {SEUIL_P3}"
    assert r3 >= SEUIL_R3, f"rappel@3={r3:.3f} < {SEUIL_R3}"
    assert p5 >= SEUIL_P5, f"précision@5={p5:.3f} < {SEUIL_P5}"
    assert r5 >= SEUIL_R5, f"rappel@5={r5:.3f} < {SEUIL_R5}"
    assert min(hits5) >= SEUIL_HITS_MIN_PAR_QUESTION
    # Le rerank ne dégrade pas le classement vectoriel sur ce jeu fixe.
    p5_sans, r5_sans, _ = _metriques(lambda q, k: kb.search(q, top_k=k, rerank=False), questions, 5)
    assert p5 >= p5_sans and r5 >= r5_sans


def test_eval_rag_recherche_hybride(eval_rag):
    kb, data = eval_rag
    p5, r5, _ = _metriques(lambda q, k: kb.search_hybride(q, top_k=k), data["questions"], 5)
    # Référence mesurée : P@5=0.76 R@5=0.95.
    assert p5 >= SEUIL_HYBRIDE_P5, f"hybride précision@5={p5:.3f} < {SEUIL_HYBRIDE_P5}"
    assert r5 >= SEUIL_HYBRIDE_R5, f"hybride rappel@5={r5:.3f} < {SEUIL_HYBRIDE_R5}"
