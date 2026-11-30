"""Tests itération 9 : kb export JSON, photo_query, sessions stats."""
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


def test_kb_export_json(tmp_path):
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=_fake_embed, backend="sqlite")
    kb.add_text("contenu doc test " * 40, source="doc.pdf",
                metadata={"file_ext": "pdf", "file_mtime": "2026-11-01T00:00:00+00:00"})
    out = tmp_path / "export.json"
    resume = kb.export_json(out, include_chunks=True)
    assert resume["documents"] == 1 and resume["chunks"] >= 1
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["documents"][0]["source"] == "doc.pdf"
    assert any("contenu doc test" in c["text"] for c in data["chunks"])


def test_photo_query_filtres(tmp_path):
    photo_query = pytest.importorskip("photo_query")
    cache = {
        "a.jpg": {"path": "a.jpg", "ext": ".jpg", "size": 10_000_000, "date": "2024-05-01T10:00:00", "md5": "m1", "gps": [45.76, 4.83]},
        "b.jpg": {"path": "b.jpg", "ext": ".jpg", "size": 2_000_000, "date": "2025-01-01T10:00:00", "md5": "m2"},
        "c.cr2": {"path": "c.cr2", "ext": ".cr2", "size": 50_000_000, "date": "2024-06-01T10:00:00", "md5": "m1"},
    }
    cp = tmp_path / "cache.json"
    cp.write_text(json.dumps(cache), encoding="utf-8")
    lieux = tmp_path / "lieux.json"
    lieux.write_text(json.dumps({"45.76,4.83": "Lyon, France"}), encoding="utf-8")
    # on appelle main via subprocess pour couvrir le CLI complet
    import subprocess
    out = tmp_path / "res.csv"
    r = subprocess.run([sys.executable, str(Path.home() / "photo-tri" / "photo_query.py"),
                        "--cache", str(cp), "--lieux", str(lieux),
                        "--annee", "2024", "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    lignes = out.read_text(encoding="utf-8").strip().splitlines()
    assert len(lignes) == 3  # header + a.jpg + c.cr2 (2024)
    assert "a.jpg" in lignes[1] and "c.cr2" in lignes[2]
    # filtre gps : seul a.jpg est près de Lyon
    r2 = subprocess.run([sys.executable, str(Path.home() / "photo-tri" / "photo_query.py"),
                         "--cache", str(cp), "--gps-near", "45.76,4.83", "--km", "5"],
                        capture_output=True, text=True)
    assert "a.jpg" in r2.stdout and "b.jpg" not in r2.stdout


def test_sessions_stats_cli(tmp_path):
    from hermes_local.espaces.sessions import SessionManager
    import hermes_local.cli as cli
    sm = SessionManager(sessions_dir=tmp_path)
    s = sm.create(name="s1")
    sm.append(s["id"], "user", "bonjour")
    sm.append(s["id"], "assistant", "salut")

    class A:
        dir = str(tmp_path)
        json = True
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cli.cmd_sessions_stats(A())
    assert rc == 0
    st = json.loads(buf.getvalue())
    assert st["sessions"] == 1 and st["messages"] == 2
