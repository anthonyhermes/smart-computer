"""Itération 10min #5 — D30 : scripts/backup_chiffre.py (snapshot chiffré GPG, rotation, verify)."""
import importlib.util
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_backup():
    spec = importlib.util.spec_from_file_location("backup_chiffre", ROOT / "scripts" / "backup_chiffre.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def backup_mod():
    mod = _load_backup()
    if not mod.__dict__.get("_GPG_OK"):
        import shutil
        if not (shutil.which("gpg") or shutil.which("gpg.exe")):
            pytest.skip("gpg non installé")
    return mod


def _source_fixture(tmp_path):
    src = tmp_path / "hermes_local"
    (src / "tri").mkdir(parents=True)
    (src / "tri" / "decisions.jsonl").write_text('{"a": 1}\n', encoding="utf-8")
    (src / "kb.txt").write_text("contenu secret " * 100, encoding="utf-8")
    return src


def test_d30_snapshot_chiffre_roundtrip(tmp_path, monkeypatch, backup_mod):
    src = _source_fixture(tmp_path)
    dest = tmp_path / "backups"
    monkeypatch.setenv("HERMES_BACKUP_PASSPHRASE", "phrase-secrete-test")
    rc = backup_mod.main(["--source", str(src), "--dest", str(dest), "--keep", "3"])
    assert rc == 0
    snaps = backup_mod.lister_snapshots(dest)
    assert len(snaps) == 1 and snaps[0].suffix == ".gpg"
    # le fichier ne contient PAS le contenu en clair
    brut = snaps[0].read_bytes()
    assert b"contenu secret" not in brut
    # verify : déchiffre et lit le tar
    n = backup_mod.verifier_snapshot(snaps[0], "phrase-secrete-test")
    assert n >= 2  # au moins les 2 fichiers (+ dossiers)
    assert backup_mod.verifier_snapshot(snaps[0], "mauvaise-phrase") == 0


def test_d30_rotation_keep(tmp_path, monkeypatch, backup_mod):
    src = _source_fixture(tmp_path)
    dest = tmp_path / "backups"
    monkeypatch.setenv("HERMES_BACKUP_PASSPHRASE", "pw")
    for i in range(4):
        backup_mod.creer_snapshot(src, dest, "pw", keep=2)
    assert len(backup_mod.lister_snapshots(dest)) == 2


def test_d30_list_et_dry_run(tmp_path, monkeypatch, backup_mod, capsys):
    src = _source_fixture(tmp_path)
    dest = tmp_path / "backups"
    monkeypatch.setenv("HERMES_BACKUP_PASSPHRASE", "pw")
    assert backup_mod.main(["--source", str(src), "--dest", str(dest), "--dry-run"]) == 0
    assert list(dest.glob("*.gpg")) == [] if dest.exists() else True  # dry-run n'écrit rien
    backup_mod.creer_snapshot(src, dest, "pw", keep=5)
    assert backup_mod.main(["--dest", str(dest), "--list"]) == 0
    assert "hermes_local_" in capsys.readouterr().out
