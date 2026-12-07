"""Tests du domaine futur `distribution` : packaging vérifiable hors ligne."""
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_pyproject_packaging_coherent():
    import tomllib
    with open(ROOT / "pyproject.toml", "rb") as f:
        meta = tomllib.load(f)
    proj = meta["project"]
    assert proj["name"] == "hermes-local" and proj["version"] and proj["license"]
    assert proj["requires-python"] == ">=3.12"
    assert "hermes_local*" in meta["tool"]["setuptools"]["packages"]["find"]["include"]
    data = meta["tool"]["setuptools"]["package-data"]["hermes_local"]
    assert "espaces/skills_registry.json" in data
    assert "core/fiche_calcul.schema.json" in data
    cib = meta["tool"]["cibuildwheel"]
    assert "cp312" in cib["build"] and "cp313" in cib["build"]
    # extras documentés
    for extra in ("ui", "eaux", "reseaux", "cli", "dev"):
        assert extra in proj["optional-dependencies"]


def test_scripts_dist_presents():
    assert (ROOT / "scripts/packaging/build_wheels.sh").is_file()
    assert (ROOT / "scripts/packaging/check_packaging.py").is_file()
    assert (ROOT / "docs/distribution.md").is_file()


@pytest.mark.skipif(shutil.which("uv") is None, reason="uv absent")
def test_wheel_contient_registre_et_schema(tmp_path):
    subprocess.run(["uv", "build", "--wheel", "--out-dir", str(tmp_path)],
                   cwd=ROOT, check=True, capture_output=True)
    wheels = list(tmp_path.glob("*.whl"))
    assert wheels, "uv build n'a produit aucun wheel"
    with zipfile.ZipFile(wheels[0]) as z:
        noms = z.namelist()
    assert any(n.endswith("hermes_local/espaces/skills_registry.json") for n in noms)
    assert any(n.endswith("hermes_local/core/fiche_calcul.schema.json") for n in noms)
    assert any(n.endswith("hermes_local/cli_typer.py") for n in noms)
