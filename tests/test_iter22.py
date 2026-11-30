"""Itération 10min #13 — C55-fix : pyproject inclut les sous-packages (packages.find)."""
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_c55_pyproject_packages_find():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    find = data["tool"]["setuptools"]["packages"]["find"]
    assert find["include"] == ["hermes_local*"]
    # le point d'entrée console existe
    assert data["project"]["scripts"]["hermes"] == "hermes_local.cli:main"


def test_c55_sous_packages_really_exist():
    pkg = ROOT / "hermes_local"
    subs = [d.name for d in pkg.iterdir() if d.is_dir() and (d / "__init__.py").exists()]
    for attendu in ["core", "espaces", "knowledge", "systeme"]:
        assert attendu in subs, f"sous-package manquant: {attendu}"


def test_c55_entry_point_importable():
    from hermes_local.cli import main
    assert callable(main)
