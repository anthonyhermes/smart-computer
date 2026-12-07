"""Tests lot 8d (C6 finition) : preuve de suppression cross-stores.

Couvre :
- systeme/suppression.py : preuve_suppression (structure, hash chaîné avec le
  journal d'audit, journal JSONL suppressions.jsonl, vérification du hash) ;
- core/cache.py : purge_fuzzy / purge_translations retournent le détail des
  entrées supprimées (rétrocompatible int/dict) + purge_embeddings_textes ;
- cli_kb.py : cmd_kb_rm --preuve (chunks + embeddings + index vectoriel,
  absence réelle vérifiée via l'API publique de knowledge_base) ;
- securite/backup.py : preuves incluses dans le manifeste, docs supprimés listés ;
- systeme/doctor.py : section « suppressions » ;
- test négatif : document encore présent -> supprime:false (preuve en échec).
"""

import json
import sqlite3
import time
from types import SimpleNamespace

import pytest

from conftest import fake_embed

from hermes_local.core.config import Config
from hermes_local.core.ia_local import IACache
from hermes_local.systeme import suppression as sup
from hermes_local.systeme.observabilite import GENESIS, log_event
from hermes_local.systeme.suppression import (
    preuve_suppression,
    verifier_preuve,
    lire_preuves,
    verifier_fichier_suppressions,
    stats_suppressions,
)


def _logs(tmp_path, monkeypatch):
    """Redirige le journal des preuves vers un LOGS_DIR temporaire."""
    logs = tmp_path / "logs"
    monkeypatch.setattr(Config, "LOGS_DIR", logs)
    return logs


def _kb(tmp_path):
    """KnowledgeBase de test (backend SQLite, embeddings déterministes)."""
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    return KnowledgeBase(collection="test_suppr", persist_dir=tmp_path / "kb",
                         embedding_fn=fake_embed, backend="sqlite")


# ---------------------------------------------------------------------------
# preuve_suppression : structure, journal, hash
# ---------------------------------------------------------------------------

def test_preuve_suppression_structure_journal_et_hash(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch)
    stores = [
        {"store": "kb.chunks", "cible": "doc1", "avant_hash": "a" * 64, "apres": 0, "supprime": True},
        {"store": "cache.embeddings", "cible": "doc1", "avant_hash": "b" * 64, "apres": 0, "supprime": True},
    ]
    preuve = preuve_suppression({"type": "kb_document", "doc_id": "doc1"}, stores, profil="test")
    # structure : {ts, profil, quoi, stores, prev, hash_preuve}
    assert {"ts", "profil", "quoi", "stores", "prev", "hash_preuve"} <= set(preuve)
    assert preuve["profil"] == "test"
    assert len(preuve["stores"]) == 2 and all(s["supprime"] for s in preuve["stores"])
    assert len(preuve["hash_preuve"]) == 64
    # écrite dans Config.LOGS_DIR/suppressions.jsonl (une ligne JSON)
    journal = Config.LOGS_DIR / "suppressions.jsonl"
    lignes = [json.loads(l) for l in journal.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lignes) == 1 and lignes[0]["hash_preuve"] == preuve["hash_preuve"]
    # hash vérifiable, et toute altération est détectée
    assert verifier_preuve(preuve) is True
    assert verifier_fichier_suppressions() == {"ok": True, "lignes": 1, "rompue_a": None}
    alteree = dict(preuve)
    alteree["stores"] = preuve["stores"][:1]
    assert verifier_preuve(alteree) is False


def test_hash_chaine_avec_le_journal_audit_si_dispo(tmp_path, monkeypatch):
    logs = _logs(tmp_path, monkeypatch)
    # sans journal d'audit : prev = GENESIS
    p1 = preuve_suppression({"type": "test"}, [])
    assert p1["prev"] == GENESIS
    # avec journal d'audit : prev = hash de la dernière ligne de events.jsonl
    log_event(commande="chat", iteration=1)
    p2 = preuve_suppression({"type": "test2"}, [])
    lignes = [json.loads(l) for l in (logs / "events.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert p2["prev"] == lignes[-1]["hash"]
    assert p2["prev"] != GENESIS
    assert verifier_preuve(p1) and verifier_preuve(p2)
    # les deux preuves sont dans le journal des suppressions
    assert [p["quoi"]["type"] for p in lire_preuves()] == ["test", "test2"]


def test_preuve_ecrite_aussi_au_chemin_demande(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch)
    chemin = tmp_path / "exports" / "preuve.json"
    preuve = preuve_suppression({"type": "cache_purge"}, [], chemin=chemin)
    assert chemin.exists()
    assert json.loads(chemin.read_text(encoding="utf-8"))["hash_preuve"] == preuve["hash_preuve"]


# ---------------------------------------------------------------------------
# Suppression d'un document KB : preuve cross-stores + absence réelle
# ---------------------------------------------------------------------------

def test_suppression_document_kb_preuve_cross_stores(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch)
    kb = _kb(tmp_path)
    texte = "\n\n".join(
        f"Paragraphe numéro {i} du contrat, contenu unique {i} : clause, montant, échéance."
        for i in range(60)
    )
    res = kb.add_text(texte, source="contrat.txt")
    doc_id = res["doc_id"]
    assert res["chunks"] >= 2

    # Simule le cache IA des embeddings des chunks (production : ia_manager.embeddings)
    cache = IACache(db_path=tmp_path / "cache" / "ia_cache.db", policy="clear")
    etat = sup.capturer_etat_document(kb, doc_id)
    assert etat["present"] is True and len(etat["chunks_textes"]) == res["chunks"]
    for t in etat["chunks_textes"]:
        cache.set_embedding(t, fake_embed(t), "bge-m3")

    chemin = tmp_path / "preuve_doc.json"
    out = sup.supprimer_document_avec_preuve(kb, doc_id, chemin_preuve=chemin, cache=cache)

    assert out["ok"] is True
    stores = {s["store"]: s for s in out["stores"]}
    # la preuve couvre chunks + embeddings + index vectoriel
    assert {"kb.index_vectoriel", "kb.chunks", "cache.embeddings"} <= set(stores)
    assert all(s["supprime"] for s in stores.values())

    # absence réelle vérifiée via l'API publique de knowledge_base
    assert all(d["doc_id"] != doc_id for d in kb.list_documents())
    assert kb.stats()["documents"] == 0 and kb.stats()["chunks"] == 0
    assert sup._chunks_du_doc(kb, doc_id) == []
    for t in etat["chunks_textes"]:
        assert cache.get_embedding(t, "bge-m3") is None

    # preuve journalisée + écrite au chemin demandé + hash vérifiable
    preuves = lire_preuves()
    assert len(preuves) == 1
    assert preuves[0]["hash_preuve"] == out["preuve"]["hash_preuve"]
    assert verifier_preuve(preuves[0]) is True
    assert preuves[0]["quoi"]["type"] == "kb_document"
    assert preuves[0]["quoi"]["doc_id"] == doc_id
    assert proofs_fichier(chemin, out["preuve"])


def proofs_fichier(chemin, preuve):
    return json.loads(chemin.read_text(encoding="utf-8"))["hash_preuve"] == preuve["hash_preuve"]


def test_negatif_document_encore_present_preuve_en_echec(tmp_path, monkeypatch):
    """Test négatif : doc NON supprimé -> supprime:false dans chaque store."""
    _logs(tmp_path, monkeypatch)
    kb = _kb(tmp_path)
    doc_id = kb.add_text("contenu unique alpha beta gamma delta", source="note.txt")["doc_id"]
    etat = sup.capturer_etat_document(kb, doc_id)
    # vérification SANS suppression
    stores = sup.verifier_suppression_document(kb, doc_id, etat_avant=etat)
    assert stores and not any(s["supprime"] for s in stores)
    preuve = preuve_suppression({"type": "kb_document", "doc_id": doc_id}, stores)
    assert verifier_preuve(preuve) is True               # hash intègre...
    assert all(not s["supprime"] for s in preuve["stores"])  # ...mais preuve en échec
    assert any(d["doc_id"] == doc_id for d in kb.list_documents())


def test_cmd_kb_rm_avec_preuve(tmp_path, monkeypatch, capsys):
    """cmd_kb_rm --preuve <chemin> : supprime le doc puis écrit la preuve."""
    _logs(tmp_path, monkeypatch)
    import hermes_local.cli_kb as cli_kb
    kb = _kb(tmp_path)
    doc_id = kb.add_text("contenu secret du document à supprimer alpha beta gamma", source="secret.txt")["doc_id"]
    monkeypatch.setattr(cli_kb, "_get_kb", lambda args: kb)
    chemin = tmp_path / "preuve.json"
    args = SimpleNamespace(doc_id=doc_id, collection="test_suppr", espace=None, preuve=str(chemin))
    rc = cli_kb.cmd_kb_rm(args)
    assert rc == 0
    assert all(d["doc_id"] != doc_id for d in kb.list_documents())
    assert chemin.exists()
    preuve = json.loads(chemin.read_text(encoding="utf-8"))
    assert preuve["quoi"]["doc_id"] == doc_id and verifier_preuve(preuve)
    assert any(p["hash_preuve"] == preuve["hash_preuve"] for p in lire_preuves())

    # sans --preuve (attribut absent) : comportement historique inchangé
    doc2 = kb.add_text("autre document", source="autre.txt")["doc_id"]
    args2 = SimpleNamespace(doc_id=doc2, collection="test_suppr", espace=None)
    assert cli_kb.cmd_kb_rm(args2) == 0
    assert cli_kb.cmd_kb_rm(args2) == 1  # déjà supprimé -> introuvable


# ---------------------------------------------------------------------------
# Purge du cache IA : détail des entrées supprimées + preuve
# ---------------------------------------------------------------------------

def test_purge_fuzzy_retourne_detail_retrocompatible(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db", policy="clear")
    cache.set_fuzzy("en-fr", "Hello world", "Bonjour le monde")
    with sqlite3.connect(cache.db_path) as conn:
        conn.execute("UPDATE fuzzy_cache SET timestamp = ?", (time.time() - 20 * 86400,))
    res = cache.purge_fuzzy(age_jours=14)
    assert res == 1                                   # rétrocompatible : int
    assert isinstance(res, int)
    assert json.dumps({"n": res}) == '{"n": 1}'       # sérialise comme un int
    assert res.to_dict()["supprimes"] == 1
    assert len(res.entrees) == 1
    assert res.entrees[0]["supprime"] is True and "source_hash" in res.entrees[0]
    assert cache.get_fuzzy("en-fr", "Hello world") is None


def test_purge_translations_retourne_detail_retrocompatible(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db", policy="clear")
    cache.set_text("translate:en:fr:hello", "bonjour", "translation", "argos")
    cache.set_fuzzy("en-fr", "hi there", "salut")
    cache.set_embedding("texte", [0.1, 0.2], "bge-m3")
    res = cache.purge_translations()
    assert res["text_responses"] == 1 and res["fuzzy_cache"] == 1  # clés historiques
    assert len(res["entrees"]) == 2 and all(e["supprime"] for e in res["entrees"])
    assert {e["table"] for e in res["entrees"]} == {"text_responses", "fuzzy_cache"}
    # jamais de contenu dans le détail, seulement des hash
    assert all("prompt" not in e and "response" not in e for e in res["entrees"])
    assert cache.get_embedding("texte", "bge-m3") == [0.1, 0.2]     # embeddings intacts


def test_purge_embeddings_textes(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db", policy="clear")
    cache.set_embedding("chunk A", [0.1], "bge-m3")
    cache.set_embedding("chunk B", [0.2], "bge-m3")
    cache.set_embedding("autre", [0.3], "bge-m3")
    res = cache.purge_embeddings_textes(["chunk A", "chunk B"], model="bge-m3")
    assert res["supprimes"] == 2 and all(e["supprime"] for e in res["entrees"])
    assert cache.get_embedding("chunk A", "bge-m3") is None
    assert cache.get_embedding("chunk B", "bge-m3") is None
    assert cache.get_embedding("autre", "bge-m3") == [0.3]  # le reste est intact


def test_purge_cache_avec_preuve(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch)
    cache = IACache(db_path=tmp_path / "c.db", policy="clear")
    cache.set_fuzzy("en-fr", "Hello world", "Bonjour")
    cache.set_text("translate:en:fr:hello", "bonjour", "translation", "argos")
    cache.set_embedding("texte", [0.1, 0.2], "bge-m3")
    with sqlite3.connect(cache.db_path) as conn:
        conn.execute("UPDATE fuzzy_cache SET timestamp = ?", (time.time() - 20 * 86400,))
    out = sup.purger_cache_avec_preuve(cache, fuzzy_age_jours=14, translations=True)
    assert out["ok"] is True
    assert {s["store"] for s in out["stores"]} == {"cache.text_responses", "cache.fuzzy_cache"}
    assert all(s["supprime"] for s in out["stores"])
    # absence réelle
    assert cache.get_fuzzy("en-fr", "Hello world") is None
    assert cache.get_text("translate:en:fr:hello", "translation") is None
    assert cache.get_embedding("texte", "bge-m3") == [0.1, 0.2]  # embeddings bge-m3 conservés
    # preuve journalisée et vérifiable
    preuves = lire_preuves()
    assert len(preuves) == 1 and preuves[0]["quoi"]["type"] == "cache_purge"
    assert verifier_preuve(preuves[0]) is True
    assert stats_suppressions()["nombre"] == 1


# ---------------------------------------------------------------------------
# Backup : preuves dans le manifeste, docs supprimés exclus
# ---------------------------------------------------------------------------

def test_backup_manifeste_inclut_preuves_et_docs_supprimes(tmp_path, monkeypatch):
    from cryptography.fernet import Fernet
    from hermes_local.securite.backup import backup, verify_backup
    from hermes_local.securite.crypto import LocalCrypto
    base = tmp_path / "base"
    logs = base / "logs"
    logs.mkdir(parents=True)
    monkeypatch.setattr(Config, "LOGS_DIR", logs)
    preuve_suppression(
        {"type": "kb_document", "doc_id": "abc123", "collection": "hermes_kb"},
        [{"store": "kb.chunks", "cible": "abc123", "avant_hash": "h" * 64, "apres": 0, "supprime": True}],
    )
    (base / "data.txt").write_text("contenu", encoding="utf-8")
    key = Fernet.generate_key().decode()
    crypto = LocalCrypto(key=key)
    res = backup(src=base, dest=tmp_path / "bk", crypto=crypto)
    assert res["fichiers"] >= 2  # data.txt + logs/suppressions.jsonl (chiffré)
    manifest = json.loads((tmp_path / "bk" / "manifest.json").read_text(encoding="utf-8"))
    s = manifest["suppressions"]
    assert s["nombre"] == 1 and s["fichier"] == "logs/suppressions.jsonl"
    assert s["verification"]["ok"] is True
    assert s["docs_supprimes"] == ["abc123"]  # doc supprimé avec preuve -> exclu du magasin vectoriel
    assert s["preuves"][0]["quoi"]["doc_id"] == "abc123"
    assert verifier_preuve(s["preuves"][0]) is True
    # la sauvegarde (preuve comprise) reste vérifiable intégralement
    v = verify_backup(tmp_path / "bk", crypto=crypto)
    assert v["ok"] and v["verifies"] == res["fichiers"] and v["erreurs"] == []


def test_backup_sans_preuve_manifeste_vide_ok(tmp_path):
    from cryptography.fernet import Fernet
    from hermes_local.securite.backup import backup
    from hermes_local.securite.crypto import LocalCrypto
    base = tmp_path / "base"
    base.mkdir()
    (base / "a.txt").write_text("x", encoding="utf-8")
    crypto = LocalCrypto(key=Fernet.generate_key().decode())
    backup(src=base, dest=tmp_path / "bk", crypto=crypto)
    manifest = json.loads((tmp_path / "bk" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["suppressions"]["nombre"] == 0
    assert manifest["suppressions"]["verification"]["ok"] is True


# ---------------------------------------------------------------------------
# Doctor : section « suppressions »
# ---------------------------------------------------------------------------

def test_doctor_section_suppressions(tmp_path, monkeypatch):
    from hermes_local.systeme.doctor import run_doctor, format_texte
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "MASTER_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tmp_path / ".api_token")
    preuve_suppression({"type": "cache_purge"}, [
        {"store": "cache.fuzzy_cache", "cible": "h", "avant_hash": "h", "apres": None, "supprime": True}])
    preuve_suppression({"type": "kb_document", "doc_id": "d1"}, [
        {"store": "kb.chunks", "cible": "d1", "avant_hash": "h", "apres": 0, "supprime": True}])
    res = run_doctor()
    s = res["checks"]["suppressions"]
    assert s["nombre"] == 2
    assert s["hash_ok"] is True and s["ok"] is True
    assert s["derniere"]["quoi"]["doc_id"] == "d1"
    assert len(s["derniere"]["hash_preuve"]) == 64
    txt = format_texte(res)
    assert "suppressions" in txt and "preuves=2" in txt


def test_doctor_suppressions_hash_invalide_detecte(tmp_path, monkeypatch):
    from hermes_local.systeme.doctor import run_doctor
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    logs = _logs(tmp_path, monkeypatch)
    monkeypatch.setattr(Config, "MASTER_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tmp_path / ".api_token")
    preuve_suppression({"type": "cache_purge"}, [])
    # corrompt la ligne du journal
    journal = logs / "suppressions.jsonl"
    ligne = json.loads(journal.read_text(encoding="utf-8").strip())
    ligne["stores"] = [{"store": "x", "cible": "y", "avant_hash": "z", "apres": None, "supprime": True}]
    journal.write_text(json.dumps(ligne) + "\n", encoding="utf-8")
    res = run_doctor()
    s = res["checks"]["suppressions"]
    assert s["hash_ok"] is False and s["ok"] is False and s["rompue_a"] == 1
    assert any("suppressions" in a for a in res["alertes"])
