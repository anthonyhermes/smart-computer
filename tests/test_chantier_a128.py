"""Chantier A128-A137 — options kb search/ask : --seuil, --nb, --temperature,
--mode, --langue, filtres ask, --sans-rag, multi-tours (historique), --out json."""
import json

import pytest


# ---------- search : seuil ----------

def test_a128_search_seuil_ecarte_les_faibles(kb_sqlite):
    kb_sqlite.add_text("alpha beta gamma " * 20, source="C:/a.txt")
    tous = kb_sqlite.search("alpha", top_k=5)
    assert tous  # score = 1.0 (embeddings factices identiques)
    assert kb_sqlite.search("alpha", top_k=5, seuil=1.01) == []
    assert len(kb_sqlite.search("alpha", top_k=5, seuil=0.5)) == len(tous)


def test_a129_cli_nb_et_seuil(monkeypatch, capsys, kb_sqlite):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: kb_sqlite)
    kb_sqlite.add_text("doc un contenu test " * 20, source="C:/a.txt")
    kb_sqlite.add_text("doc deux autre contenu " * 20, source="C:/b.txt")
    p = cli.build_parser()
    args = p.parse_args(["kb", "search", "contenu", "--nb", "1", "--seuil", "0.0", "--json"])
    assert cli.cmd_kb_search(args) == 0
    out = json.loads(capsys.readouterr().out)
    assert len(out) == 1  # --nb 1


# ---------- ask : nouveaux paramètres ----------

def _kb_fausse(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=lambda t: [0.1] * 4, backend="sqlite")
    fake_results = [{"source": "r.pdf", "chunk_index": 0, "text": "ctx", "score": 0.9}]
    monkeypatch.setattr(kb, "search", lambda *a, **k: fake_results)
    return kb, kbmod


def test_a135_ask_sans_rag_ne_cherche_pas(tmp_path, monkeypatch):
    kb, kbmod = _kb_fausse(tmp_path, monkeypatch)
    appels = {}
    def fake_gen(prompt, system=None, **k):
        appels["prompt"] = prompt
        appels["system"] = system
        return ("réponse directe", "ollama/qwen")
    monkeypatch.setattr(kbmod.ia_manager, "generate", fake_gen)
    monkeypatch.setattr(kb, "search", lambda *a, **k: (_ for _ in ()).throw(AssertionError("search ne doit pas être appelé")))
    resp, source, results = kb.ask("q ?", with_results=True, sans_rag=True)
    assert source == "sans-rag"
    assert results == []
    assert appels["prompt"] == "q ?"  # pas de contexte ajouté


def test_a132_a133_mode_resume_et_langue_dans_le_system(tmp_path, monkeypatch):
    kb, kbmod = _kb_fausse(tmp_path, monkeypatch)
    vu = {}
    monkeypatch.setattr(kbmod.ia_manager, "generate",
                        lambda prompt, system=None, **k: (vu.setdefault("system", system), "m")[1] and ("ok", "m"))
    kb.ask("q", mode="resume", langue="en", with_results=True)
    assert "3 phrases maximum" in vu["system"]
    assert "anglais" in vu["system"]


def test_a136_historique_dans_le_prompt(tmp_path, monkeypatch):
    kb, kbmod = _kb_fausse(tmp_path, monkeypatch)
    vu = {}
    def fake_gen(prompt, system=None, **k):
        vu["prompt"] = prompt
        return ("ok", "m")
    monkeypatch.setattr(kbmod.ia_manager, "generate", fake_gen)
    hist = [{"role": "user", "content": "Q1 old"}, {"role": "assistant", "content": "R1 old"}]
    kb.ask("q2", historique=hist, with_results=True)
    assert "Q1 old" in vu["prompt"] and "R1 old" in vu["prompt"]


def test_a134_ask_transmet_les_filtres_a_search(tmp_path, monkeypatch):
    kb, kbmod = _kb_fausse(tmp_path, monkeypatch)
    monkeypatch.setattr(kbmod.ia_manager, "generate", lambda *a, **k: ("ok", "m"))
    vu = {}
    def fake_search(*a, **k):
        vu.update(k)
        return [{"source": "r.pdf", "chunk_index": 0, "text": "c", "score": 0.9}]
    monkeypatch.setattr(kb, "search", fake_search)
    kb.ask("q", ext="pdf", annee=2024, seuil=0.5, with_results=True)
    assert vu.get("ext") == "pdf" and vu.get("annee") == 2024 and vu.get("seuil") == 0.5


# ---------- CLI ask : parse + export json ----------

def test_a137_cli_ask_out_json(monkeypatch, capsys, tmp_path, kb_sqlite):
    import hermes_local.cli as cli
    import hermes_local.knowledge.knowledge_base as kbmod
    monkeypatch.setattr(cli, "_get_kb", lambda args: kb_sqlite)
    monkeypatch.setattr(kbmod.ia_manager, "generate", lambda *a, **k: ("réponse test", "ollama/x"))
    kb_sqlite.add_text("contenu de test un deux trois " * 20, source="C:/a.txt")
    out = tmp_path / "qr.json"
    p = cli.build_parser()
    args = p.parse_args(["kb", "ask", "question ?", "--sans-rag", "--mode", "resume",
                         "--langue", "en", "--temperature", "0.7", "--out", str(out)])
    assert cli.cmd_kb_ask(args) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["question"] == "question ?"
    assert data["reponse"] == "réponse test"
    assert data["sans_rag"] is True and data["mode"] == "resume" and data["langue"] == "en"


def test_cli_parse_nouvelles_options():
    import hermes_local.cli as cli
    args = cli.build_parser().parse_args(
        ["kb", "ask", "q", "--filtre-ext", "pdf", "--filtre-annee", "2024",
         "--seuil", "0.4", "--top-k", "7"])
    assert args.filtre_ext == "pdf" and args.filtre_annee == 2024
    assert args.seuil == 0.4 and args.top_k == 7 and args.mode == "complet"
