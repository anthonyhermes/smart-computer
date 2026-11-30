"""Itération 10min #19 — C84 : workflow CI tests.yml (check_all --quick --with-releases + fetch-depth 0)."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows" / "tests.yml"


def _yaml():
    yaml = pytest.importorskip("yaml")
    return yaml.safe_load(WF.read_text(encoding="utf-8"))


def test_c84_workflow_valide_et_etape_check_all():
    data = _yaml()
    steps = data["jobs"]["pytest"]["steps"]
    runs = [s.get("run", "") for s in steps if "run" in s]
    assert any("check_all.py --quick --with-releases" in r for r in runs)
    assert any("security_check.py" in r for r in runs)
    assert any("gen_cli_doc.py --check" in r for r in runs)


def test_c84_checkout_fetch_depth_zero():
    data = _yaml()
    checkout = next(s for s in data["jobs"]["pytest"]["steps"] if str(s.get("uses", "")).startswith("actions/checkout"))
    assert checkout.get("with", {}).get("fetch-depth") == 0
