"""Tests du package métier isolé « eaux » (lot 7c1, ADR-0008).

Vérifie que :
- `import eaux` fonctionne depuis la racine du dépôt ;
- `eaux.__all__` est non vide et chaque nom est bien ré-exporté depuis
  `hermes_local.espaces.eaux*` (mêmes objets, pas de copie) ;
- `python -m eaux --help` fonctionne (point d'entrée __main__) ;
- la CLI autonome exécute un calcul déterministe de bout en bout ;
- le script console `hermes-eaux` est déclaré dans `eaux/pyproject.toml`.
"""

import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EAUX_DIR = ROOT / "eaux"


def _run_module(*args: str) -> subprocess.CompletedProcess:
    """Exécute `python -m eaux <args>` depuis la racine du dépôt."""
    return subprocess.run(
        [sys.executable, "-m", "eaux", *args],
        cwd=str(ROOT), capture_output=True, text=True,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        timeout=120,
    )


def test_import_eaux_depuis_racine():
    import eaux
    assert eaux.__version__ == "0.1.0"


def test_all_non_vide_et_resolu():
    import eaux
    assert isinstance(eaux.__all__, list)
    assert len(eaux.__all__) > 50  # API publique des 9 modules eaux
    for nom in eaux.__all__:
        assert hasattr(eaux, nom), f"eaux.{nom} manquant"


def test_reexports_identiques_a_hermes_local():
    """Les ré-exports sont les MÊMES objets que ceux de hermes_local (pas de copie)."""
    import eaux
    import hermes_local.espaces.eaux as hl_eaux
    import hermes_local.espaces.eaux_dim as hl_dim
    import hermes_local.espaces.eaux_ingestion as hl_ing
    import hermes_local.espaces.eaux_metier as hl_metier
    import hermes_local.espaces.eaux_parcours as hl_parcours
    import hermes_local.espaces.eaux_phase3 as hl_p3
    import hermes_local.espaces.eaux_report as hl_report
    import hermes_local.espaces.eaux_watertap as hl_wt

    correspondances = {
        "depassement": hl_eaux.depassement,
        "bilan_charges": hl_eaux.bilan_charges,
        "EauxError": hl_eaux.EauxError,
        "decanteur_hazen": hl_dim.decanteur_hazen,
        "filiere": hl_dim.filiere,
        "ingerer_labo": hl_ing.ingerer_labo,
        "parser_export_labo": hl_ing.parser_export_labo,
        "IngestionError": hl_ing.IngestionError,
        "conformite_rejet": hl_metier.conformite_rejet,
        "note_calcul": hl_metier.note_calcul,
        "executer_parcours": hl_parcours.executer_parcours,
        "lire_mesures_csv": hl_parcours.lire_mesures_csv,
        "acv": hl_p3.acv,
        "archiver_fiche": hl_p3.archiver_fiche,
        "rapport_html": hl_report.rapport_html,
        "osmose_inverse": hl_wt.osmose_inverse,
        "bassin_aeration": hl_wt.bassin_aeration,
    }
    for nom, obj in correspondances.items():
        assert getattr(eaux, nom) is obj, f"eaux.{nom} n'est pas l'objet hermes_local"
        assert getattr(eaux, nom).__module__.startswith("hermes_local"), (
            f"eaux.{nom} devrait venir de hermes_local, pas de {getattr(eaux, nom).__module__}"
        )


def test_python_m_eaux_help():
    res = _run_module("--help")
    assert res.returncode == 0, res.stderr
    assert "usage" in res.stdout.lower()
    for commande in ("depassement", "bilan", "dim", "parcours-eaux", "labo", "rapport"):
        assert commande in res.stdout, f"commande {commande} absente du --help"


def test_cli_depassement_json():
    """Bout en bout : `python -m eaux depassement ... --json` (déterministe, sans chempy)."""
    res = _run_module("depassement", "--parametre", "S", "--mesure", "2.3",
                      "--limite", "0.5", "--json")
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["depasse"] is True
    assert data["ratio"] == pytest.approx(4.6)


def test_cli_bilan_json():
    res = _run_module("bilan", "--debit", "1000", "--concentrations", "DCO=450,S=2.3", "--json")
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["total_kg_j"] == pytest.approx(452.3)


def test_cli_erreur_retour_1():
    """Une limite invalide doit produire une erreur propre (rc=1, message sur stderr)."""
    res = _run_module("depassement", "--parametre", "X", "--mesure", "1", "--limite", "0")
    assert res.returncode == 1
    assert "Erreur" in res.stderr


def test_pyproject_declare_script_console():
    """eaux/pyproject.toml déclare name/version/dépendance hermes-local + script hermes-eaux."""
    pyproject = EAUX_DIR / "pyproject.toml"
    assert pyproject.is_file()
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    projet = data["project"]
    assert projet["name"] == "hermes-eaux"
    assert projet["version"] == "0.1.0"
    assert any(d.startswith("hermes-local") for d in projet["dependencies"])
    scripts = projet["scripts"]
    assert scripts["hermes-eaux"] == "eaux.cli:main"


def test_cli_main_callable():
    """eaux.cli:main est importable et utilisable comme point d'entrée console."""
    from eaux.cli import build_parser, main
    assert callable(main)
    parser = build_parser()
    assert parser.prog == "hermes-eaux"
