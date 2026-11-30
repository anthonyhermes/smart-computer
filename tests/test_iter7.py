"""Tests itération 7 : kb backup, rafales, CI security_check."""
import json
import pytest
import os
import sys
from pathlib import Path

_PHOTO_TRI = Path.home() / "photo-tri"  # scripts perso machine locale (absents en CI)
if _PHOTO_TRI.is_dir():
    sys.path.insert(0, str(_PHOTO_TRI))


def test_kb_backup(tmp_path, monkeypatch):
    import hermes_local.core.config as cfg
    monkeypatch.setattr(cfg.Config, "VECTOR_DB_DIR", tmp_path / "kb" / "vector_db")
    monkeypatch.setattr(cfg.Config, "BASE_DIR", tmp_path / "base")
    (tmp_path / "kb" / "vector_db").mkdir(parents=True)
    (tmp_path / "kb" / "vector_db" / "data.db").write_bytes(b"x" * 1000)
    import hermes_local.cli as cli

    class A:
        collection = "hermes_kb"

    rc = cli.cmd_kb_backup(A())
    assert rc == 0
    backups = list((tmp_path / "base" / "backups").glob("kb_*"))
    assert len(backups) == 1
    man = json.loads((backups[0] / "manifest.json").read_text(encoding="utf-8"))
    assert man["fichiers"] == 1 and man["taille_octets"] == 1000
    assert (backups[0] / "data.db").exists()


def test_rafales_detection(tmp_path):
    rafales = pytest.importorskip("rafales")
    d = tmp_path / "img"
    d.mkdir()
    t = 1_700_000_000
    for i, sz in enumerate((100, 300, 200)):  # même seconde -> rafale, garde la 300
        p = d / f"IMG_{i:04d}.JPG"
        p.write_bytes(b"\x00" * sz)
        os.utime(p, (t, t))
    (d / "solo.JPG").write_bytes(b"\x00" * 50)
    os.utime(d / "solo.JPG", (t + 100, t + 100))
    groupes = rafales.detecter_rafales(d)
    assert len(groupes) == 1
    v = list(groupes.values())[0]
    assert len(v) == 3 and v[0].stat().st_size == 300  # plus grosse d'abord


def test_ci_tests_yaml_avec_security_check():
    yaml = pytest.importorskip("yaml")
    root = Path(__file__).resolve().parents[1]
    doc = yaml.safe_load((root / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8"))
    steps = doc["jobs"][list(doc["jobs"])[0]]["steps"]
    noms = [s.get("name", "") for s in steps]
    assert any("security_check" in n for n in noms)
    run_cmds = " ".join(s.get("run", "") for s in steps)
    assert "scripts/security_check.py" in run_cmds
