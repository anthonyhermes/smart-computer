"""Tests de la classification personnalisée (règles utilisateur) et de la commande `classer`."""

import json
import os
import subprocess
import sys
from pathlib import Path

from hermes_local.core.config import Config

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["BASE_DIR"] = str(tmp_path / "base")
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120
    )


def test_regles_utilisateur_prioritaires(tmp_path, monkeypatch):
    import hermes_local.knowledge.ingestion as ingestion
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    (tmp_path / "regles_classement.json").write_text(json.dumps([
        {"espace": "pro", "categorie": "concurrence", "sensible": False,
         "mots": ["concurrent", "veille concurrentielle"]}
    ]), encoding="utf-8")

    f = tmp_path / "doc.txt"
    f.write_text("Veille concurrentielle : panorama des concurrents du secteur.", encoding="utf-8")
    cls = ingestion.classer_fichier(f, use_ia=False)
    assert cls["espace"] == "pro" and cls["categorie"] == "concurrence"
    assert ("pro", "concurrence") in ingestion.categories_ia()


def test_regles_utilisateur_json_invalide_ignorees(tmp_path, monkeypatch):
    import hermes_local.knowledge.ingestion as ingestion
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    (tmp_path / "regles_classement.json").write_text("{ pas du json", encoding="utf-8")
    assert ingestion.charger_regles_utilisateur() == []
    assert ingestion.toutes_regles() == ingestion.REGLES


def test_regles_utilisateur_entrent_dans_la_structure(tmp_path, monkeypatch):
    import hermes_local.espaces.espaces as espaces
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    (tmp_path / "regles_classement.json").write_text(json.dumps([
        {"espace": "prive", "categorie": "recettes", "mots": ["recette"]}
    ]), encoding="utf-8")
    tri = espaces.dossiers()["tri"]
    assert (tmp_path / "espace_prive" / "recettes") in tri  # catégorie perso -> section tri
    espaces.creer_structure()
    assert (tmp_path / "espace_prive" / "recettes").is_dir()


def test_cli_classer_sans_deplacer(tmp_path):
    f = tmp_path / "rapport.txt"
    f.write_text("Rapport d'activité, bilan et indicateurs KPI du trimestre.", encoding="utf-8")
    r = _run_cli("classer", str(f), "--no-ia", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "pro/rapports" in r.stdout
    assert f.exists()  # rien déplacé


def test_cli_classer_regles_json(tmp_path):
    r = _run_cli("classer", "--regles", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert any(regle["categorie"] == "fiscal" for regle in data)


def test_cli_classer_json(tmp_path):
    f = tmp_path / "note.txt"
    f.write_text("Idée : appeler le plombier pour la fuite.", encoding="utf-8")
    r = _run_cli("classer", str(f), "--no-ia", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data[0]["espace"] == "prive" and data[0]["categorie"] == "notes"
