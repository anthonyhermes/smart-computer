"""Tests des briques intégrées après l'audit comparatif externe.

Couvre : consolidation planifiée de la mémoire (Sentient), graphe de connaissances
léger (Thoth), expansion de requête (Khoj) et action scheduler associée.
"""

import json

from hermes_local.core.config import Config
from hermes_local.espaces.memoire import MemoireManager
from hermes_local.espaces.scheduler import ACTIONS_RECURRENTES
from hermes_local.knowledge.graphe import KnowledgeGraph
from hermes_local.knowledge import recherche


def test_consolider_fusionne_doublons_et_journalise(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    mm = MemoireManager(db_path=tmp_path / "memoire.json")
    mm.remember("J'habite à Lyon", categorie="fait", indexer=False)
    mm.remember("J'habite a Lyon.", categorie="fait", indexer=False)
    res = mm.consolider()
    assert res["doublons_fusionnes"] >= 1
    assert res["apres"] < res["avant"]
    journal = tmp_path / "logs" / "consolidation_memoire.jsonl"
    lignes = [json.loads(l) for l in journal.read_text(encoding="utf-8").splitlines()]
    assert lignes[-1]["avant"] == res["avant"]


def test_graphe_entites_relations_voisins(tmp_path):
    g = KnowledgeGraph(db_path=tmp_path / "graphe.db")
    g.add_relation("Projet Alpha", "depend_de", "Contrat Beta")
    g.add_relation("Contrat Beta", "signé_par", "Client Gamma")
    ent = g.get_entite("projet alpha")  # insensible à la casse
    assert ent is not None
    rels = g.relations_de("Projet Alpha")
    assert any(r["cible"] == "Contrat Beta" and r["predicat"] == "depend_de" for r in rels)
    voisins = g.voisins("Projet Alpha", profondeur=2)
    noms = {v["nom"] for v in voisins}
    assert {"Contrat Beta", "Client Gamma"} <= noms
    stats = g.stats()
    assert stats["entites"] == 3
    assert stats["relations"] == 2


def test_expansion_requete_repli_sans_modele(monkeypatch):
    def _boom(*a, **k):
        raise RuntimeError("pas de modèle local")
    monkeypatch.setattr(recherche, "ia_manager", None, raising=False)
    from hermes_local.core import ia_local
    monkeypatch.setattr(ia_local.ia_manager, "generate", _boom)
    assert recherche.expansion_requete("ma requête") == []


def test_search_expand_fusionne_et_reclasse(monkeypatch):
    monkeypatch.setattr(recherche, "expansion_requete", lambda q, max_sous_requetes=3: ["autre requete"])
    ru = recherche.RechercheUnifiee(kb_collection="hermes_kb_test")
    monkeypatch.setattr(ru, "_kb", lambda q, top_k, out: out.extend([
        {"source": "kb", "score": 0.9 if q == "autre requete" else 0.5,
         "text": f"doc sur {q}", "ref": "doc1"}]))
    for m in ("_memoire", "_taches", "_notes", "_agenda", "_contacts", "_projets"):
        monkeypatch.setattr(ru, m, lambda *a, **k: None)
    res = ru.search("ma requete", top_k=5, expand=True)
    assert res
    assert "score_rerank" in res[0]


def test_action_scheduler_consolidation_enregistree():
    assert "consolidation_memoire" in ACTIONS_RECURRENTES
