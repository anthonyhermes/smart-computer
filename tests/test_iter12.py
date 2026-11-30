"""Itération 12 — A20-lite (années/montants + filtres kb search), D32 (status --check), C27 (check_all.py)."""
import json
from pathlib import Path
from types import SimpleNamespace


# ---------- A20-lite : extraction entités ----------

def test_extraire_entites_annees_et_montants():
    from hermes_local.knowledge.knowledge_base import extraire_entites
    e = extraire_entites("Signé en 2019, puis avenant 2024 pour 15 000 € et un autre à 2 500 EUR.")
    assert json.loads(e["annees_json"]) == [2019, 2024]
    assert e["montant_max_eur"] == 15000.0


def test_extraire_entites_sans_montant():
    from hermes_local.knowledge.knowledge_base import extraire_entites
    e = extraire_entites("Rien ici, juste du texte de 2021.")
    assert json.loads(e["annees_json"]) == [2021]
    assert e["montant_max_eur"] is None


def _kb_avec_docs(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod
    fake = [0.1] * 8
    monkeypatch.setattr(kbmod.ia_manager, "embeddings_batch",
                        lambda texts, **k: [fake] * len(texts))
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=lambda t: fake, backend="sqlite")
    kb.add_text("Contrat signé en 2024, montant 15000 € pour le projet Alpha. " * 5,
                source="contrat_2024.pdf", metadata={"file_ext": "pdf"})
    kb.add_text("Note de frais de 2019, total 500 € seulement. " * 5,
                source="note_2019.txt", metadata={"file_ext": "txt"})
    return kb


def test_search_filtre_annee(tmp_path, monkeypatch):
    kb = _kb_avec_docs(tmp_path, monkeypatch)
    res = kb.search("contrat projet", top_k=5, annee=2024)
    assert res and all("2024" in r["source"] for r in res)
    res = kb.search("note frais", top_k=5, annee=2019)
    assert res and all("2019" in r["source"] for r in res)
    assert kb.search("contrat", top_k=5, annee=1999) == []


def test_search_filtre_montant_min(tmp_path, monkeypatch):
    kb = _kb_avec_docs(tmp_path, monkeypatch)
    res = kb.search("montant", top_k=5, montant_min=1000)
    assert res and all("2024" in r["source"] for r in res)
    res = kb.search("montant", top_k=5, montant_min=100)
    assert len(res) >= 1
    assert kb.search("montant", top_k=5, montant_min=99999) == []


def test_parser_kb_search_annee_montant():
    from hermes_local.cli import build_parser
    p = build_parser()
    args = p.parse_args(["kb", "search", "contrat", "--annee", "2024", "--montant-min", "1000"])
    assert args.annee == 2024 and args.montant_min == 1000.0


# ---------- D32 : status --check ----------

def _fake_status(monkeypatch, ollama_up: bool):
    import hermes_local.cli as cli
    import hermes_local.core.ia_local as ia

    class FakeCache:
        db_path = Path(__file__)  # existe -> cache présent

        def stats(self):
            return {"total": 0}

    monkeypatch.setattr(ia, "IACache", FakeCache)
    monkeypatch.setattr(cli.ia_manager, "get_status", lambda: {
        "ollama": {"available": ollama_up, "models": []},
        "argos": {"available": True},
        "mistral": {"available": False},
        "local_only": True,
        "cache": {"path": str(Path(__file__)), "exists": True, "stats": {"total": 0}},
    })
    import hermes_local.systeme.ressources as res
    monkeypatch.setattr(res, "recommandations", lambda: {"profil": "standard"})


def test_status_check_ok(monkeypatch, capsys):
    from hermes_local.cli import build_parser, cmd_status
    _fake_status(monkeypatch, ollama_up=True)
    args = build_parser().parse_args(["status", "--check"])
    assert cmd_status(args) == 0
    assert "OK" in capsys.readouterr().err


def test_status_check_echec_si_ollama_down(monkeypatch, capsys):
    from hermes_local.cli import build_parser, cmd_status
    _fake_status(monkeypatch, ollama_up=False)
    args = build_parser().parse_args(["status", "--check"])
    assert cmd_status(args) == 1
    assert "ÉCHEC" in capsys.readouterr().err


def test_status_sans_check_retourne_0(monkeypatch):
    from hermes_local.cli import build_parser, cmd_status
    _fake_status(monkeypatch, ollama_up=False)
    args = build_parser().parse_args(["status"])
    assert cmd_status(args) == 0


# ---------- C27 : check_all.py ----------

def test_check_all_quick_passe():
    import importlib.util
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("check_all", root / "scripts" / "check_all.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main(["--quick"]) == 0  # sécurité + doc CLI à jour
