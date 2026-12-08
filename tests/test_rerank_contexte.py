"""Tests du rerank cross-encoder local (repli lexical) et du contexte conversationnel.

Aucun test ne dépend d'Ollama : le chemin cross-encoder est simulé par monkeypatch
du client Ollama, le repli lexical est testé quand rerank() renvoie None/lève.
"""

import json

import pytest

from hermes_local.core import ia_local
from hermes_local.espaces.contexte import GestionnaireContexte
from hermes_local.knowledge import recherche


# ---------------------------------------------------------------- rerank

def _pool():
    return [
        {"score": 0.9, "text": "la pompe dose le chlorure ferrique", "source": "a"},
        {"score": 0.5, "text": "le traitement biologique nitrifie", "source": "b"},
        {"score": 0.7, "text": "dosage du réactif coagulant en jar-test", "source": "c"},
    ]


def test_rerank_cross_repli_lexical_si_rerank_indisponible(monkeypatch):
    monkeypatch.setattr(ia_local.ia_manager.ollama, "rerank", lambda *a, **k: None)
    out = recherche.rerank_cross_encoder("dosage chlorure ferrique", _pool(), top_k=2)
    assert len(out) == 2
    assert all(r["rerank_mode"] == "lexical_fallback" for r in out)
    assert "score_rerank" in out[0]


def test_rerank_cross_repli_lexical_si_exception(monkeypatch):
    def _boom(*a, **k):
        raise RuntimeError("ollama arrêté")
    monkeypatch.setattr(ia_local.ia_manager.ollama, "rerank", _boom)
    out = recherche.rerank_cross_encoder("nitrification", _pool(), top_k=3)
    assert len(out) == 3
    assert all(r["rerank_mode"] == "lexical_fallback" for r in out)


def test_rerank_cross_scores_cross_encoder_appliques(monkeypatch):
    # Le cross-encoder inverse volontairement l'ordre : b > a > c
    scores = [
        {"index": 1, "relevance_score": 0.95},
        {"index": 0, "relevance_score": 0.60},
        {"index": 2, "relevance_score": 0.10},
    ]
    monkeypatch.setattr(ia_local.ia_manager.ollama, "rerank", lambda *a, **k: scores)
    pool = _pool()
    out = recherche.rerank_cross_encoder("requete", pool, top_k=3)
    assert [r["source"] for r in out] == ["b", "a", "c"]
    assert all(r["rerank_mode"] == "cross-encoder" for r in out)
    assert out[0]["score_cross"] == pytest.approx(0.95)
    # les dictionnaires d'entrée ne sont pas modifiés
    assert "score_cross" not in pool[0]


def test_rerank_cross_pool_vide():
    assert recherche.rerank_cross_encoder("q", [], top_k=5) == []


# ---------------------------------------------------------------- contexte

def _gc(tmp_path, budget=200):
    return GestionnaireContexte(
        db_path=tmp_path / "travail.json",
        archive_path=tmp_path / "archives.jsonl",
        budget=budget,
    )


def test_contexte_compaction_archive_et_garde_la_fenetre(tmp_path, monkeypatch):
    def _boom(*a, **k):
        raise RuntimeError("pas de modèle local")
    monkeypatch.setattr(ia_local.ia_manager, "generate", _boom)
    gc = _gc(tmp_path, budget=200)
    gc.ajouter("user", "x" * 150)
    gc.ajouter("assistant", "y" * 150)   # dépasse le budget -> le 1er est archivé
    st = gc.stats()
    assert st["archives_total"] == 1
    assert st["messages_actifs"] == 1
    assert st["taille_actuelle"] <= 200
    assert gc.fenetre()[0].contenu.startswith("y")
    # trace d'archivage écrite en JSONL
    lignes = (tmp_path / "archives.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lignes) == 1
    assert json.loads(lignes[0])["contenu"].startswith("x")
    # repli déterministe du résumé (pas de modèle)
    assert "archivé" in gc.resume
    bloc = gc.prompt_context()
    assert "Résumé des échanges archivés" in bloc and "[assistant]" in bloc


def test_contexte_persistance_rechargement(tmp_path, monkeypatch):
    monkeypatch.setattr(GestionnaireContexte, "_resumer", lambda self, a: "résumé test")
    gc = _gc(tmp_path, budget=10_000)
    gc.ajouter("user", "bonjour")
    gc2 = _gc(tmp_path, budget=10_000)
    assert len(gc2.fenetre()) == 1
    assert gc2.fenetre()[0].contenu == "bonjour"


def test_contexte_vider_garde_archives(tmp_path, monkeypatch):
    monkeypatch.setattr(GestionnaireContexte, "_resumer", lambda self, a: "r")
    gc = _gc(tmp_path, budget=50)
    gc.ajouter("user", "message assez long pour depasser")
    gc.ajouter("assistant", "autre message long aussi")
    n = gc.vider()
    assert n >= 1
    assert gc.fenetre() == []
    assert (tmp_path / "archives.jsonl").exists()
    assert gc.stats()["archives_total"] >= 1


def test_contexte_cli_handlers(tmp_path):
    from types import SimpleNamespace
    from hermes_local import cli_contexte
    args = SimpleNamespace(db=str(tmp_path / "t.json"), archive=str(tmp_path / "a.jsonl"),
                           budget=500, json=False, role="user", contenu="salut",
                           sans_resume=True)
    assert cli_contexte.cmd_contexte_ajouter(args) == 0
    assert cli_contexte.cmd_contexte_voir(args) == 0
    assert cli_contexte.cmd_contexte_compacter(args) == 0
    assert cli_contexte.cmd_contexte_stats(args) == 0
    assert cli_contexte.cmd_contexte_vider(args) == 0
