"""Tests de la boucle de feedback qualité (feedback hashé + évaluation RAG rejouée).

Aucun test ne dépend d'Ollama : l'évaluation est testée avec une KB factice.
"""

import json
from types import SimpleNamespace

from hermes_local.espaces.feedback import FeedbackManager
from hermes_local.espaces.scheduler import Scheduler, ACTIONS_RECURRENTES
from hermes_local import cli_feedback


def test_feedback_enregistre_hashe_et_stats(tmp_path):
    fm = FeedbackManager(db_path=tmp_path / "fb.jsonl", historique_path=tmp_path / "hist.jsonl")
    fm.enregistrer("chat", "ma question secrète", "ma réponse", note=1, commentaire="utile")
    fm.enregistrer("kb ask", "autre question", "réponse", note=-1)
    lignes = (tmp_path / "fb.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lignes) == 2
    e = json.loads(lignes[0])
    assert "ma question secrète" not in json.dumps(e)  # pas de contenu en clair
    assert e["sha256_requete"] and e["note"] == 1
    st = fm.stats()
    assert st["total"] == 2 and st["positifs"] == 1 and st["negatifs"] == 1
    assert st["taux_positif"] == 0.5
    import pytest
    with pytest.raises(ValueError):
        fm.enregistrer("chat", "q", "r", note=0)


def test_evaluer_jeu_precision_rappel_avec_kb_factice(tmp_path):
    jeu = {"questions": [
        {"id": "q1", "query": "bail commercial", "source_attendue": "bail.md"},
        {"id": "q2", "query": "recette tarte", "source_attendue": "recette.md"},
    ]}
    jeu_path = tmp_path / "jeu.json"
    jeu_path.write_text(json.dumps(jeu), encoding="utf-8")

    class FakeKB:
        def search(self, q, top_k=5):
            src = "bail.md" if "bail" in q else "recette.md"
            return [{"source": src, "text": "...", "score": 0.9}]

    fm = FeedbackManager(db_path=tmp_path / "fb.jsonl", historique_path=tmp_path / "hist.jsonl")
    res = fm.evaluer_jeu(jeu_path, kb=FakeKB(), top_k=3)
    assert res["questions"] == 2
    import pytest
    assert res["precision@k"] == pytest.approx(2 / (2 * 3), abs=1e-3)
    assert res["rappel@k"] == 1.0
    hist = fm.historique_qualite()
    assert len(hist) == 1 and hist[0]["rappel@k"] == 1.0


def test_scheduler_action_evaluation_qualite(tmp_path, monkeypatch):
    assert "evaluation_qualite" in ACTIONS_RECURRENTES
    from hermes_local.espaces import feedback as fb_mod
    monkeypatch.setattr(fb_mod, "DEFAULT_FEEDBACK_FILE", tmp_path / "fb.jsonl")
    monkeypatch.setattr(fb_mod, "DEFAULT_HISTORIQUE_QUALITE", tmp_path / "hist.jsonl")
    monkeypatch.setattr(FeedbackManager, "evaluer_jeu",
                        lambda self, jeu, kb=None, top_k=5: {
                            "ts": "now", "top_k": top_k, "questions": 10,
                            "precision@k": 0.74, "rappel@k": 0.925})
    sc = Scheduler(jobs_file=tmp_path / "jobs.json", notifications_file=tmp_path / "n.jsonl")
    sc.add_recurrent("hebdomadaire", "evaluation_qualite", {"jeu": "x.json"})
    notifs = sc.run_due()
    assert notifs and "Évaluation qualité" in notifs[0]["titre"]
    assert "R@5=0.925" in notifs[0]["message"]


def test_cli_feedback_handlers(tmp_path):
    args = SimpleNamespace(db=str(tmp_path / "fb.jsonl"), commande="chat",
                           requete="q", reponse="r", note=1, commentaire="ok",
                           json=False, limite=10, jeu="", top_k=5, frequence="hebdomadaire")
    assert cli_feedback.cmd_feedback_noter(args) == 0
    assert cli_feedback.cmd_feedback_stats(SimpleNamespace(db=args.db, json=False)) == 0
    assert cli_feedback.cmd_feedback_list(SimpleNamespace(db=args.db, limite=10, json=False)) == 0
    assert cli_feedback.cmd_feedback_historique(SimpleNamespace(db=args.db, limite=10, json=False)) == 0
