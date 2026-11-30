"""Tests itération 8 : kb rm --older-than, bilan HTML photo, README maintenance."""
import csv
import json
import sys
from pathlib import Path

_PHOTO_TRI = Path.home() / "photo-tri"  # scripts perso machine locale (absents en CI)
if _PHOTO_TRI.is_dir():
    sys.path.insert(0, str(_PHOTO_TRI))

from hermes_local.knowledge.knowledge_base import KnowledgeBase
import pytest


def _fake_embed(text: str):
    v = [0.0] * 8
    for w in text.lower().split():
        v[hash(w) % 8] += 1.0
    return v


def test_kb_rm_older_than(tmp_path):
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=_fake_embed, backend="sqlite")
    kb.add_text("vieux document " * 30, source="vieux.pdf",
                metadata={"file_ext": "pdf", "file_mtime": "2024-05-01T00:00:00+00:00"})
    kb.add_text("document récent " * 30, source="recent.pdf",
                metadata={"file_ext": "pdf", "file_mtime": "2026-11-01T00:00:00+00:00"})
    # dry-run : compte sans supprimer
    assert kb.count_older_than("2026-01-01") == 1
    assert len(kb.list_documents()) == 2
    # purge : 1 supprimé, le récent reste, FTS nettoyé
    n = kb.rm_older_than("2026-01-01")
    assert n == 1
    docs = kb.list_documents()
    assert len(docs) == 1 and docs[0]["source"] == "recent.pdf"
    res = kb.search("vieux document", top_k=5, hybride=True, alpha=1.0)
    assert all("vieux.pdf" != r["source"] for r in res)


def test_bilan_html(tmp_path):
    import subprocess
    R = tmp_path / "rapports_tout"
    R.mkdir()
    with open(R / "doublons.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["groupe", "type", "action", "path", "taille_Mo", "date", "md5", "phash"])
        w.writerow(["G1", "doublon", "CONSERVER", "a.jpg", "1", "2024-01-01", "x", ""])
        w.writerow(["G1", "doublon", "doublon", "b.jpg", "2048", "2024-01-01", "x", ""])
    with open(R / "plan.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["action", "src", "dst", "annee", "lieu"])
        w.writerow(["copier", "a.jpg", "d/a.jpg", "2024", "Lyon, France"])
        w.writerow(["copier", "b.jpg", "d/b.jpg", "2025", "Paris, France"])
    (tmp_path / "lieux.json").write_text(json.dumps({"45.7,4.8": "Lyon, France"}), encoding="utf-8")
    out = tmp_path / "bilan.html"
    script = Path.home() / "photo-tri" / "bilan_html.py"
    if not script.exists():
        pytest.skip("script perso photo-tri absent (CI)")
    r = subprocess.run([sys.executable, str(script),
                        "--rapports", str(R), "--out", str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    html = out.read_text(encoding="utf-8")
    assert "2024" in html and "Lyon, France" in html and "doublons" in html


def test_readme_doc_maintenance():
    root = Path(__file__).resolve().parents[1]
    txt = (root / "README.md").read_text(encoding="utf-8")
    for cmd in ("cli.py maintenance", "tri stats", "kb backup", "security_check.py", "kb rm --older-than"):
        assert cmd in txt, cmd


def test_kb_rm_older_than_needs_confirmer(tmp_path, monkeypatch):
    """Garde-fou : sans --confirmer, cmd_kb_rm refuse la purge (exit 2)."""
    from hermes_local.cli import cmd_kb_rm, build_parser
    import hermes_local.cli as cli
    kb_dir = tmp_path / "kb"
    kb_dir.mkdir()
    (kb_dir / "x.db").write_bytes(b"")

    class A:
        doc_id = None
        older_than = "2026-01-01"
        dry_run = False
        confirmer = False
        collection = "hermes_kb"
        espace = None
        db = None

    # _get_kb(args) construit une KB sur le vrai vector_db ; on remplace par un mock
    class FakeKB:
        def count_older_than(self, d): return 3
        def rm_older_than(self, d): raise AssertionError("ne doit pas être appelé")
    monkeypatch.setattr(cli, "_get_kb", lambda args: FakeKB())
    rc = cmd_kb_rm(A())
    assert rc == 2
    A.dry_run = True
    assert cmd_kb_rm(A()) == 0  # dry-run : compte seulement
