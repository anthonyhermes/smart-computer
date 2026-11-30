"""Itération 10min #6 — A32-lite : scripts/kb_rapport.py (rapport HTML statique KB, lecture seule)."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_rapport():
    spec = importlib.util.spec_from_file_location("kb_rapport", ROOT / "scripts" / "kb_rapport.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _kb_sqlite(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod
    fake = [0.1] * 8
    monkeypatch.setattr(kbmod.ia_manager, "embeddings_batch", lambda texts, **k: [fake] * len(texts))
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path / "vdb", embedding_fn=lambda t: fake,
                       backend="sqlite")
    kb.add_text("contrat 2024 montant 5000 € projet Alpha " * 5, source="C:/pro/contrat_2024.pdf",
                metadata={"file_ext": "pdf"})
    kb.add_text("note 2019 frais 200 € " * 5, source="C:/prive/note_2019.txt",
                metadata={"file_ext": "txt"})
    return kb


def test_a32_collecter_stats(tmp_path, monkeypatch):
    mod = _load_rapport()
    kb = _kb_sqlite(tmp_path, monkeypatch)
    data = mod.collecter_stats(kb)
    assert data["nb_docs"] == 2
    assert data["stats"]["documents"] == 2
    assert dict(data["par_ext"]) == {"pdf": 1, "txt": 1}
    annees = dict(data["par_annee"])
    assert annees.get("2024") == 1 and annees.get("2019") == 1
    assert len(data["top_recents"]) == 2


def test_a32_main_genere_html(tmp_path, monkeypatch):
    mod = _load_rapport()
    _kb_sqlite(tmp_path, monkeypatch)
    out = tmp_path / "rapport.html"
    rc = mod.main(["--persist-dir", str(tmp_path / "vdb"), "--backend", "sqlite",
                   "--collection", "t", "--out", str(out)])
    assert rc == 0
    content = out.read_text(encoding="utf-8")
    assert "Rapport KB" in content and "contrat_2024.pdf" in content
    assert "<td>2</td>" in content  # 2 documents
