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
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120
    )


def test_collection_pour_espace():
    import hermes_local.espaces.espaces as espaces
    assert espaces.collection_pour_espace("pro") == "hermes_kb_pro"
    assert espaces.collection_pour_espace("prive") == "hermes_kb_prive"


def test_dossiers_couvrent_les_categories_d_ingestion():
    import hermes_local.espaces.espaces as espaces
    import hermes_local.knowledge.ingestion as ingestion
    d = espaces.dossiers()
    cats = {(r["espace"], r["categorie"], r.get("sensible")) for r in ingestion.REGLES}
    tri = d["tri"]
    assert (Path(Config.BASE_DIR) / "tri" / "input") in tri  # entrée unique du tri
    for e, c, sens in cats:
        if e == "pro":
            assert (Path(Config.BASE_DIR) / "espace_pro" / "documents" / c) in tri
        elif sens:
            assert (Path(Config.BASE_DIR) / "espace_prive" / "verrouille" / c) in tri
        else:
            assert (Path(Config.BASE_DIR) / "espace_prive" / c) in tri
    assert "input" in {p.name for p in d["tri"]}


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
    # section tri claire en tête : input + destinations, verrouille marqué
    assert "[tri]" in arbre and "tri/input/" in arbre
    assert "verrouille" in arbre and "🔒" in arbre
    if os.name == "posix":
        import stat
        v = tmp_path / "espace_prive" / "verrouille"
        assert stat.S_IMODE(v.stat().st_mode) == 0o700  # dossier verrouillé
        assert stat.S_IMODE((v / "fiscal").stat().st_mode) == 0o700

    monkeypatch.setattr(Config, "BASE_DIR", tmp_path / "vide")
    assert espaces.creer_structure(dry_run=True)  # à créer, mais...
    assert not (tmp_path / "vide").exists()  # ...rien n'est créé en dry-run


def test_arborescence_destinations_triees_en_vert(tmp_path, monkeypatch):
    """Destinations du tri avec fichiers triés/ingérés -> ligne verte (couleur forcée)."""
    import hermes_local.espaces.espaces as espaces
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    espaces.creer_structure()
    (tmp_path / "espace_pro" / "documents" / "contrats" / "c.txt").write_text("x", encoding="utf-8")
    (tmp_path / "tri" / "input" / "attente.txt").write_text("y", encoding="utf-8")

    sans = espaces.arborescence(couleur=False)
    assert "\033[" not in sans
    assert "fichiers triés et ingérés" not in sans  # pas de légende sans couleur

    arbre = espaces.arborescence(couleur=True)
    vert, reset = "\033[32m", "\033[0m"
    ligne_triee = next(l for l in arbre.splitlines() if "documents/contrats/" in l)
    assert ligne_triee.startswith(vert) and ligne_triee.endswith(reset)
    assert "(1 fichier(s))" in ligne_triee
    ligne_input = next(l for l in arbre.splitlines() if "tri/input/" in l)
    assert vert not in ligne_input  # entrée du tri : fichiers en attente, pas en vert
    ligne_vide = next(l for l in arbre.splitlines() if "documents/clients/" in l)
    assert vert not in ligne_vide  # destination vide : pas en vert
    assert any("fichiers triés et ingérés" in l for l in arbre.splitlines())  # légende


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
    assert (base / "tri" / "input").is_dir()          # entrée unique du tri
    assert (base / "espace_prive" / "verrouille" / "fiscal").is_dir()  # sensible -> verrouillé
    assert (base / "espace_prive" / "administratif").is_dir()         # non sensible -> espace_prive direct
    assert "[tri]" in r.stdout and "espace_pro" in r.stdout and "espace_prive" in r.stdout

    r = _run_cli("init", "--dry-run", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "SIMULATION" in r.stdout

    r = _run_cli("espaces", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert set(data) == {"tri", "pro", "prive", "commun"}
    assert any(str(p).endswith("input") for p in data["tri"])


def test_migration_ancienne_inbox_vers_tri_input(tmp_path):
    """L'ancienne ~/.hermes_local/inbox est migrée vers tri/input à l'init."""
    base = tmp_path / "base"
    legacy = base / "inbox"
    legacy.mkdir(parents=True)
    (legacy / "vieux_doc.txt").write_text("document déposé avant la section tri", encoding="utf-8")
    r = _run_cli("init", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (base / "tri" / "input" / "vieux_doc.txt").is_file()
    assert not legacy.exists() or not any(legacy.iterdir())


def test_cli_kb_stats_espace(tmp_path):
    r = _run_cli("kb", "stats", "--espace", "pro", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["collection"] == "hermes_kb_pro"
    r = _run_cli("kb", "stats", "--espace", "prive", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["collection"] == "hermes_kb_prive"
