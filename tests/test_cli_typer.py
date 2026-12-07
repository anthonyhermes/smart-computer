"""Tests de la CLI Typer+Rich optionnelle (domaine futur cli_moderne).

Skippés si l'extra `cli` (typer+rich) n'est pas installé. L'arbre argparse
historique (cli.py) est couvert par test_cli_compat et reste inchangé.
"""
import json

import pytest

typer = pytest.importorskip("typer", reason="extra cli non installé")
from typer.testing import CliRunner

from hermes_local.cli_typer import build_app

runner = CliRunner()


def test_help():
    r = runner.invoke(build_app(), ["--help"])
    assert r.exit_code == 0
    assert "skills" in r.output and "mcp" in r.output


def test_status():
    r = runner.invoke(build_app(), ["status"])
    assert r.exit_code == 0
    assert "RAM" in r.output


def test_skills_list_json():
    r = runner.invoke(build_app(), ["skills", "list", "--json"])
    assert r.exit_code == 0
    skills = json.loads(r.output)
    assert any(s["nom"] == "eaux_bilan" for s in skills)


def test_skills_run():
    r = runner.invoke(build_app(), ["skills", "run", "eaux_bilan",
                                    "--params", json.dumps({"debit_m3_j": 100.0, "concentrations": "dco=400"})])
    assert r.exit_code == 0
    assert "eaux_bilan" in r.output and "id_fiche" in r.output


def test_mcp_lister_et_executer():
    r = runner.invoke(build_app(), ["mcp", "lister", "--intention", "calage nitrification SRT"])
    assert r.exit_code == 0
    r2 = runner.invoke(build_app(), ["mcp", "executer", "eaux_nitrification",
                                     "--params", json.dumps({"debit_m3_j": 1000.0, "n_nh4_in_mg_l": 40.0, "n_nh4_out_mg_l": 2.0})])
    assert r2.exit_code == 0
    assert "audit_id" in r2.output


def test_sans_extra_message_claire():
    import builtins
    import hermes_local.cli_typer as ct
    reel = builtins.__import__

    def _bloque(nom, *a, **k):
        if nom in ("typer", "rich") or nom.startswith(("typer.", "rich.")):
            raise ImportError(nom)
        return reel(nom, *a, **k)

    builtins.__import__ = _bloque
    try:
        with pytest.raises(SystemExit) as exc:
            ct.build_app()
        assert "cli" in str(exc.value)
    finally:
        builtins.__import__ = reel
