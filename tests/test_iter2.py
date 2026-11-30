"""Tests itération 2 : filtres kb search, tri stats, logging JSON."""
import json
import logging
import tempfile
from pathlib import Path

from hermes_local.core.logging_conf import setup_logging
from hermes_local.knowledge.ingestion import stats_decisions
from hermes_local.knowledge.knowledge_base import KnowledgeBase


def _fake_embed(text: str):
    v = [0.0] * 8
    for w in text.lower().split():
        v[hash(w) % 8] += 1.0
    return v


def _kb_sqlite(tmp_path):
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=_fake_embed, backend="sqlite")
    return kb


def test_kb_search_filtre_ext(tmp_path, monkeypatch):
    monkeypatch.setenv("BASE_DIR", str(tmp_path))
    kb = _kb_sqlite(tmp_path)
    kb.add_text("rapport annuel 2026 tres long " * 30, source="a.pdf",
                metadata={"file_ext": "pdf", "file_mtime": "2026-11-01T10:00:00+00:00"})
    kb.add_text("note rapide " * 30, source="b.txt",
                metadata={"file_ext": "txt", "file_mtime": "2026-06-01T10:00:00+00:00"})
    res = kb.search("rapport", top_k=5, ext="pdf")
    assert res and all(r["metadata"].get("file_ext") == "pdf" for r in res)
    res2 = kb.search("note", top_k=5, since="2026-10-01")
    assert res2 and all(r["metadata"]["file_mtime"] >= "2026-10-01" for r in res2)
    res3 = kb.search("rapport", top_k=5, ext="txt")
    assert all(r["metadata"].get("file_ext") == "txt" for r in res3)
    assert "a.pdf" not in [r["source"] for r in res3]


def test_stats_decisions(tmp_path):
    p = tmp_path / "decisions.jsonl"
    lignes = [
        {"ts": "2026-11-28T10:00:00", "etat": "classe", "categorie": "fiscal",
         "espace": "pro", "methode": "regles", "hash": "aaa", "sensible": False},
        {"ts": "2026-11-28T11:00:00", "etat": "attente", "categorie": "autre",
         "espace": "prive", "methode": "ia", "hash": "aaa", "sensible": True},
        {"ts": "2026-11-29T09:00:00", "etat": "classe", "categorie": "fiscal",
         "espace": "pro", "methode": "regles", "hash": "bbb", "sensible": False},
    ]
    p.write_text("\n".join(json.dumps(l) for l in lignes), encoding="utf-8")
    st = stats_decisions(p)
    assert st["total"] == 3
    assert st["sensibles"] == 1
    assert st["doublons_hash"] == 1  # hash "aaa" vu 2 fois
    assert st["par_etat"] == {"classe": 2, "attente": 1}
    assert st["par_categorie"]["fiscal"] == 2
    assert "2026-11-29" in st["par_jour_7j"]


def test_logging_json_rotation(tmp_path):
    d = setup_logging(tmp_path / "logs")
    logging.getLogger("test.iter2").warning("hello json")
    for h in logging.getLogger().handlers:
        h.flush()
    ligne = (d / "hermes.log").read_text(encoding="utf-8").strip().splitlines()[-1]
    obj = json.loads(ligne)
    assert obj["level"] == "WARNING" and obj["msg"] == "hello json" and "ts" in obj
    # idempotent : pas de doublon de handler
    n = sum(1 for h in logging.getLogger().handlers if getattr(h, "_hermes_json", False))
    setup_logging(tmp_path / "logs")
    assert sum(1 for h in logging.getLogger().handlers if getattr(h, "_hermes_json", False)) == n
