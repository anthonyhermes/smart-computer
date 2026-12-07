"""Harnais de non-regression CLI (chantier C7).

Reference des commandes et de leurs comportements : tout refactoring de cli.py
(ou des modules extraits) doit garder ces tests verts AVANT et APRES.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120
    )


def test_compat_status(tmp_path):
    r = _run_cli("status", tmp_path=tmp_path)
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert {"ollama", "argos", "mistral", "cache"} <= set(data)


def test_compat_espaces(tmp_path):
    r = _run_cli("espaces", tmp_path=tmp_path)
    assert r.returncode == 0


def test_compat_taches_cycle(tmp_path):
    db = tmp_path / "base" / "espace_prive" / "taches" / "taches.json"
    r_add = _run_cli("taches", "add", "t1", "--db", str(db), tmp_path=tmp_path)
    assert r_add.returncode == 0
    task_id = r_add.stdout.split("[")[1].split("]")[0]
    r = _run_cli("taches", "list", "--db", str(db), tmp_path=tmp_path)
    assert r.returncode == 0 and "t1" in r.stdout
    assert _run_cli("taches", "done", task_id, "--db", str(db), tmp_path=tmp_path).returncode == 0


def test_compat_encrypt_decrypt_roundtrip(tmp_path):
    f = tmp_path / "secret.txt"
    f.write_text("contenu secret", encoding="utf-8")
    assert _run_cli("encrypt", "--fichier", str(f), tmp_path=tmp_path).returncode == 0
    enc = tmp_path / "secret.txt.enc"
    assert enc.exists()
    assert _run_cli("decrypt", "--fichier", str(enc), "--sortie", str(tmp_path / "out.txt"),
                    tmp_path=tmp_path).returncode == 0
    assert (tmp_path / "out.txt").read_text(encoding="utf-8") == "contenu secret"


def test_compat_backup_run_list(tmp_path):
    assert _run_cli("backup", "run", "--dest", str(tmp_path / "bk"), tmp_path=tmp_path).returncode == 0
    r = _run_cli("backup", "list", "--dest", str(tmp_path / "backups"), tmp_path=tmp_path)
    assert r.returncode == 0


def test_compat_kb_stats_vide(tmp_path):
    r = _run_cli("kb", "stats", tmp_path=tmp_path)
    assert r.returncode == 0
    json.loads(r.stdout)


def test_compat_help_groupe_securite(tmp_path):
    r = _run_cli("--help", tmp_path=tmp_path)
    assert r.returncode == 0
    for cmd in ("encrypt", "decrypt", "backup", "status", "taches", "kb"):
        assert cmd in r.stdout
