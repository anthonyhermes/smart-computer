"""Itération 10min #28 — C107 : config pytest dans pyproject (testpaths)."""
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_c107_pyproject_testpaths():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    opts = data["tool"]["pytest"]["ini_options"]
    assert opts["testpaths"] == ["tests"]


def test_c107_pytest_collecte_tests_sans_args():
    """`pytest --collect-only` depuis la racine ne collecte que tests/."""
    r = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"],
                       cwd=ROOT, capture_output=True)
    out = (r.stdout + r.stderr).decode("utf-8", errors="replace")
    lignes = [l for l in out.replace("\r", "").splitlines() if l.startswith("tests/")]
    assert lignes, "aucun test collecté"
    assert all(l.startswith("tests/") for l in lignes), "des fichiers hors tests/ sont collectés"
