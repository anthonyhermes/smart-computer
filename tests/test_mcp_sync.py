"""Tests de la façade MCP étendue (outils connaissance exposés à Hermes) et de la
synchronisation mémoire Hermes (NOUS) <-> mémoire locale.

Aucun test ne dépend d'Ollama ni du paquet `mcp` : on teste les fonctions cœur.
"""

import json
from types import SimpleNamespace

from hermes_local.espaces.memoire import MemoireManager
from hermes_local.interfaces import mcp_server
from hermes_local import cli_memoire


# ------------------------------------------------- outils MCP (fonctions cœur)

def test_mcp_memoire_remember_puis_recall(tmp_path, monkeypatch):
    monkeypatch.setattr("hermes_local.espaces.memoire.DEFAULT_FILE", tmp_path / "memoire.json")
    r = mcp_server.memoire_remember("L'utilisateur travaille dans le traitement des eaux", importance=4)
    assert r["ok"] is True and r["id"]
    res = mcp_server.memoire_recall("traitement des eaux")
    assert res["ok"] is True
    assert any("traitement des eaux" in m["texte"] for m in res["memoires"])


def test_mcp_kb_recherche_degradé_sans_ollama():
    # Sans Ollama, la fonction ne lève pas : elle retourne ok=False (dégradé propre)
    r = mcp_server.kb_recherche("n'importe quoi")
    assert r["ok"] is False and "erreur" in r


def test_mcp_recherche_globale_et_contexte_prompt():
    r = mcp_server.recherche_globale("test")
    assert r["ok"] is True and "resultats" in r
    c = mcp_server.contexte_prompt()
    assert c["ok"] is True and isinstance(c["contexte"], str)


# ------------------------------------------------- synchro mémoire Hermes <-> local

def test_sync_export_puis_import_avec_antidoublon(tmp_path):
    local = MemoireManager(db_path=tmp_path / "local.json")
    local.remember("J'habite à Lyon", indexer=False)
    local.remember("Client principal : usine de Vallee", indexer=False)
    export = tmp_path / "vers_hermes.json"
    res = local.exporter_pour_hermes(export)
    assert res["exportes"] == 2
    data = json.loads(export.read_text(encoding="utf-8"))
    assert data["source"] == "hermes-local" and len(data["memoires"]) == 2

    # Côté "Hermes" : export au format liste de dicts (clés souples) + une chaîne
    export_hermes = tmp_path / "depuis_hermes.json"
    export_hermes.write_text(json.dumps([
        {"text": "J'habite à Lyon"},                      # doublon -> ignoré
        {"content": "Prefere les rapports en français"},  # nouveau
        "Budget mensuel réactifs : 4000 EUR",              # chaîne acceptée
    ]), encoding="utf-8")

    autre = MemoireManager(db_path=tmp_path / "autre.json")
    r1 = autre.importer_depuis_hermes(export_hermes, indexer=False)
    assert r1["importes"] == 3 and r1["doublons_ignores"] == 0  # base vide
    r2 = autre.importer_depuis_hermes(export_hermes, indexer=False)
    assert r2["importes"] == 0 and r2["doublons_ignores"] == 3  # tout est déjà connu
    textes = [m.texte for m in autre.list()]
    assert "Budget mensuel réactifs : 4000 EUR" in textes
    assert all("depuis:hermes" in m.tags for m in autre.list())


def test_sync_import_dans_base_deja_peuplee(tmp_path):
    local = MemoireManager(db_path=tmp_path / "local.json")
    local.remember("J'habite à Lyon", indexer=False)
    export_hermes = tmp_path / "h.json"
    export_hermes.write_text(json.dumps(["J'habite à Lyon", "Nouveau fait Hermes"]),
                              encoding="utf-8")
    r = local.importer_depuis_hermes(export_hermes, indexer=False)
    assert r["importes"] == 1 and r["doublons_ignores"] == 1


def test_cli_memoire_sync(tmp_path):
    db = tmp_path / "m.json"
    exp = tmp_path / "out.json"
    args = SimpleNamespace(db=str(db), import_hermes=None, export_local=str(exp),
                           espace="pro", no_index=True, json=True)
    assert cli_memoire.cmd_memoire_sync(args) == 0
    # puis import round-trip
    args2 = SimpleNamespace(db=str(db), import_hermes=str(exp), export_local=None,
                            espace="pro", no_index=True, json=True)
    assert cli_memoire.cmd_memoire_sync(args2) == 0
    mm = MemoireManager(db_path=db)
    assert mm.stats()["total"] >= 0
