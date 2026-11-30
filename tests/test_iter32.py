"""Itération 10min #26 — C99 : .gitignore couvre rapports/, *.log, logs watchdog + test de synchro."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_c99_gitignore_patterns():
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in ["rapports/", "*.log", "__pycache__/", ".venv/"]:
        assert pattern in gi, f"pattern manquant dans .gitignore: {pattern}"


def test_c99_check_ignore_reel():
    """git check-ignore réel : un rapport et un log de watchdog sont ignorés."""
    for cible in ["rapports/rapport_test.html", "prototype/watchdog.log", ".venv/x"]:
        r = subprocess.run(["git", "-C", str(ROOT), "check-ignore", cible],
                           capture_output=True)
        assert r.returncode == 0 and cible in r.stdout.decode(), f"non ignoré: {cible}"
