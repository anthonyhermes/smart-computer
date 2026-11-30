"""Chantier C lot 1 — C108/C139/C151/C152/C154/C157/C168 : version, __main__,
--quiet/--verbose/--no-color globaux, marqueur smoke, ruff/pre-commit/Makefile/LICENSE."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_c154_version_flag():
    import hermes_local.cli as cli
    p = cli.build_parser()
    try:
        p.parse_args(["--version"])
        raise SystemExit  # argparse --version fait SystemExit(0)
    except SystemExit as e:
        assert e.code == 0


def test_c154_main_module():
    r = subprocess.run([sys.executable, "-m", "hermes_local", "--version"],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0 and "hermes-local" in r.stdout


def test_c157_global_flags_parse():
    import hermes_local.cli as cli
    p = cli.build_parser()
    args = p.parse_args(["--quiet", "kb", "stats"])
    assert args.quiet is True and args.commande == "kb"
    args = p.parse_args(["--verbose", "--no-color", "status", "--check"])
    assert args.verbose and args.no_color


def test_c139_markers_in_pyproject():
    import tomllib
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    markers = data["tool"]["pytest"]["ini_options"]["markers"]
    assert any("smoke" in m for m in markers)


def test_c108_c151_c152_c168_fichiers_presents():
    for f in [".pre-commit-config.yaml", "Makefile", "LICENSE", "CONTRIBUTING.md"]:
        assert (ROOT / f).exists(), f
    ruff = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert "[tool.ruff]" in ruff
    lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in lic
