"""Tests de la structure des espaces pro/privé (espaces.py) et des commandes CLI init/espaces."""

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
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120
    )


def test_collection_pour_espace():
    import hermes_local.espaces.espaces as espaces
    assert espaces.collection_pour_espace("pro") == "hermes_kb_pro"
    assert espaces.collection_pour_espace("prive") == "hermes_kb_prive"


def test_dossiers_couvrent_les_categories_d_ingestion():
    import hermes_local.espaces.espaces as espaces
    import hermes_local.knowledge.ingestion as ingestion
    d = espaces.dossiers()
    cats = {(r["espace"], r["categorie"]) for r in ingestion.REGLES}
    pro = {p.name for p in d["pro"]}
    prive = {p.name for p in d["prive"]}
    assert all(c in pro for e, c in cats if e == "pro")
    assert all(c in prive for e, c in cats if e == "prive")
    assert "inbox" in {p.name for p in d["commun"]}


def test_creer_structure_idempotent_et_arborescence(tmp_path, monkeypatch):
    import hermes_local.espaces.espaces as espaces
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)

    crees = espaces.creer_structure()
    assert crees
    for groupe in espaces.dossiers().values():
        for d in groupe:
            assert d.is_dir()
    assert espaces.creer_structure() == []  # idempotent

    f = tmp_path / "espace_pro" / "documents" / "contrats" / "c.txt"
    f.write_text("x", encoding="utf-8")
    arbre = espaces.arborescence()
    assert "espace_pro" in arbre and "espace_prive" in arbre
    assert "(1 fichier(s))" in arbre

    monkeypatch.setattr(Config, "BASE_DIR", tmp_path / "vide")
    assert espaces.creer_structure(dry_run=True)  # à créer, mais...
    assert not (tmp_path / "vide").exists()  # ...rien n'est créé en dry-run


def test_ingestion_route_les_collections_par_espace(tmp_path, monkeypatch):
    import hermes_local.knowledge.ingestion as ingestion
    import hermes_local.knowledge.knowledge_base as knowledge_base
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro" / "documents")
    monkeypatch.setattr(Config, "PRIVE_DIR", tmp_path / "prive")

    collections_vues = []

    class FakeKB:
        def __init__(self, collection="hermes_kb"):
            self.collection = collection
            collections_vues.append(collection)

        def add_file(self, path, metadata=None):
            return {"doc_id": "x", "chunks": 1}

    monkeypatch.setattr(knowledge_base, "KnowledgeBase", FakeKB)

    inbox = tmp_path / "inbox"
    inbox.mkdir()
    (inbox / "contrat.txt").write_text("Contrat de prestation, clause de résiliation.", encoding="utf-8")
    (inbox / "note.txt").write_text("Idée : appeler le plombier pour la fuite.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=True, chiffrer_sensibles=False,
                            use_ia=False, collection=None)
    assert set(collections_vues) == {"hermes_kb_pro", "hermes_kb_prive"}
    assert all(r.indexe for r in res)

    collections_vues.clear()
    inbox2 = tmp_path / "inbox2"
    inbox2.mkdir()
    (inbox2 / "contrat2.txt").write_text("Contrat, avenant, conditions générales.", encoding="utf-8")
    (inbox2 / "note2.txt").write_text("Note : idée de projet.", encoding="utf-8")
    ingestion.ingerer(dossier=inbox2, indexer=True, use_ia=False, collection="ma_col")
    assert collections_vues == ["ma_col"]  # collection explicite prioritaire


def test_cli_init_puis_espaces(tmp_path):
    r = _run_cli("init", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    base = tmp_path / "base"
    assert (base / "espace_pro" / "documents" / "contrats").is_dir()
    assert (base / "espace_prive" / "fiscal").is_dir()
    assert (base / "inbox").is_dir()
    assert "espace_pro" in r.stdout and "espace_prive" in r.stdout

    r = _run_cli("init", "--dry-run", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "SIMULATION" in r.stdout

    r = _run_cli("espaces", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert set(data) == {"pro", "prive", "commun"}


def test_cli_kb_stats_espace(tmp_path):
    r = _run_cli("kb", "stats", "--espace", "pro", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["collection"] == "hermes_kb_pro"
    r = _run_cli("kb", "stats", "--espace", "prive", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["collection"] == "hermes_kb_prive"
