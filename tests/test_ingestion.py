"""Tests de l'ingestion unique (inbox) et du tri par contenu."""

import json
import os
import stat
from pathlib import Path

import pytest

from hermes_local.core.config import Config
from hermes_local.securite.crypto import LocalCrypto


def test_classement_par_contenu_fichier_sans_nom_explicite(tmp_path, monkeypatch):
    """Un fichier au nom opaque (3245824689) est classé sur son CONTENU scanné."""
    import hermes_local.knowledge.ingestion as ingestion
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro" / "documents")
    monkeypatch.setattr(Config, "PRIVE_DIR", tmp_path / "prive")
    monkeypatch.setattr(ingestion, "DEFAULT_INGEST_DIR", tmp_path / "inbox")

    inbox = tmp_path / "inbox"
    inbox.mkdir()
    f = inbox / "3245824689.txt"  # nom opaque
    f.write_text(
        "AVIS D'IMPOSITION 2025 — impôt sur le revenu, déclaration fiscale, "
        "cerfa 2042, case 1AJ : 12 345 €, taxe foncière 890 €.", encoding="utf-8")

    cls = ingestion.classer_fichier(f, use_ia=False)
    assert cls["espace"] == "prive"
    assert cls["categorie"] == "fiscal"
    assert cls["sensible"] is True
    assert "impôt" in cls["apercu"] or "IMPOSITION" in cls["apercu"]


class _FakeKB:
    """KB factice : enregistre les collections et les fichiers indexés."""
    vus = []

    def __init__(self, collection="hermes_kb"):
        self.collection = collection
        _FakeKB.vus.append((collection, None))

    def add_file(self, path, metadata=None):
        _FakeKB.vus.append((self.collection, str(path)))
        return {"doc_id": "x", "chunks": 1}


def _patch_dirs(monkeypatch, tmp_path):
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro" / "documents")
    monkeypatch.setattr(Config, "PRIVE_DIR", tmp_path / "prive")
    monkeypatch.setattr(Config, "PRIVE_VERROUILLE_DIR", tmp_path / "prive" / "verrouille")
    monkeypatch.setattr(Config, "SENSIBLE_MODE", "dossier")
    import hermes_local.knowledge.knowledge_base as knowledge_base
    monkeypatch.setattr(knowledge_base, "KnowledgeBase", _FakeKB)
    _FakeKB.vus.clear()


def test_ingerer_tri_complet_mode_dossier_verrouille(tmp_path, monkeypatch):
    """Mode par défaut "dossier" : le sensible part EN CLAIR dans
    espace_prive/verrouille/<cat>/ (dossier verrouillé 700) et est indexé."""
    import hermes_local.knowledge.ingestion as ingestion
    _patch_dirs(monkeypatch, tmp_path)

    inbox = tmp_path / "inbox"
    inbox.mkdir()
    (inbox / "3245824689.txt").write_text(
        "Avis d'imposition 2025, cerfa 2042, impôt sur les revenus 2024.", encoding="utf-8")
    (inbox / "contrat_acme.txt").write_text(
        "Contrat de prestation entre la société Acme et le prestataire. Clause de résiliation.",
        encoding="utf-8")
    (inbox / "note.txt").write_text("Idée : appeler le plombier pour la fuite.", encoding="utf-8")

    # isolate registry (BASE_DIR) so the test writes only into tmp_path
    monkeypatch.setattr(Config, 'TRI_INDEX_FILE', tmp_path / 'indexes.json')
    res = ingestion.ingerer(dossier=inbox, indexer=True, use_ia=False)
    assert len(res) == 3
    by_name = {Path(r.source).name: r for r in res}

    r_fiscal = by_name["3245824689.txt"]
    assert r_fiscal.espace == "prive" and r_fiscal.categorie == "fiscal" and r_fiscal.sensible
    assert r_fiscal.verrouille is True and r_fiscal.chiffre is False
    dest = Path(r_fiscal.destination)
    # fichier EN CLAIR, accessible, dans le dossier verrouillé
    assert dest.name == "3245824689.txt"
    assert dest.parent == tmp_path / "prive" / "verrouille" / "fiscal"
    assert dest.exists() and "2042" in dest.read_text(encoding="utf-8")
    assert r_fiscal.indexe is True  # indexé dans la KB privée (reste accessible)
    assert any(c == "hermes_kb_prive" and p and "verrouille" in p for c, p in _FakeKB.vus)
    if os.name == "posix":
        assert stat.S_IMODE(dest.parent.stat().st_mode) == 0o700  # dossier verrouillé
        assert stat.S_IMODE((tmp_path / "prive" / "verrouille").stat().st_mode) == 0o700

    r_contrat = by_name["contrat_acme.txt"]
    assert r_contrat.espace == "pro" and r_contrat.categorie == "contrats"
    assert not r_contrat.sensible and not r_contrat.chiffre and not r_contrat.verrouille
    assert Path(r_contrat.destination).exists()
    assert r_contrat.indexe is True

    r_note = by_name["note.txt"]
    assert r_note.espace == "prive" and not r_note.sensible

    # Tous les fichiers ont été traités (placés ou envoyés en doublons par
    # l'implémentation idempotente Fix 1b) ; _doublons est l'unique résidu.
    assert sorted(p.name for p in inbox.iterdir()) == ['_doublons']


def test_ingerer_mode_fichier_legacy_chiffre_enc(tmp_path, monkeypatch):
    """Mode historique "fichier" (--mode-sensible fichier) : .enc, non indexé."""
    import hermes_local.knowledge.ingestion as ingestion
    _patch_dirs(monkeypatch, tmp_path)
    monkeypatch.setattr(Config, "SENSIBLE_MODE", "fichier")

    inbox = tmp_path / "inbox"
    inbox.mkdir()
    (inbox / "releve.txt").write_text("Relevé bancaire, IBAN FR76 3000 ..., solde 1 234,56 €",
                                      encoding="utf-8")

    crypto = LocalCrypto(key_file=tmp_path / ".mk")
    res = ingestion.ingerer(dossier=inbox, indexer=True, chiffrer_sensibles=True,
                            use_ia=False, crypto=crypto)
    r = res[0]
    assert r.sensible and r.categorie == "banque"
    assert r.chiffre is True and r.verrouille is False
    dest = Path(r.destination)
    assert dest.name == "releve.txt.enc"
    assert dest.exists() and "IBAN" not in dest.read_text(encoding="ascii")
    if os.name == "posix":
        assert stat.S_IMODE(dest.stat().st_mode) == 0o600
    assert not r.indexe  # sensible en mode fichier = pas indexé


def test_dry_run_ne_deplace_rien(tmp_path, monkeypatch):
    import hermes_local.knowledge.ingestion as ingestion
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro")
    monkeypatch.setattr(Config, "PRIVE_DIR", tmp_path / "prive")
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    f = inbox / "devis.txt"
    f.write_text("Devis travaux : montant HT 15 000 €, TVA 20 %, règlement à 30 jours.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, dry_run=True, indexer=False, use_ia=False)
    assert len(res) == 1 and res[0].destination is None
    assert res[0].espace == "pro" and res[0].categorie == "devis-factures"
    assert f.exists()  # rien déplacé


def test_classification_ia_jamais_externe(tmp_path, monkeypatch):
    """Même avec une clé Mistral définie et Ollama arrêté, la classification
    de contenu d'un document ne doit JAMAIS appeler l'API externe."""
    import hermes_local.knowledge.ingestion as ingestion
    from hermes_local.core.ia_local import ia_manager, MistralAPIClient

    def _interdit(*a, **k):
        raise AssertionError("l'API Mistral ne doit jamais être appelée pour classer un document")

    monkeypatch.setattr(MistralAPIClient, "chat", _interdit)
    monkeypatch.setattr(ia_manager.ollama, "is_available", lambda: False)
    precedent = ia_manager.mistral.api_key
    ia_manager.mistral.api_key = "cle-secrete"
    try:
        f = tmp_path / "doc_opaque.txt"
        f.write_text("contenu sans aucun mot-clé connu du tout zzz qqq", encoding="utf-8")
        cls = ingestion.classer_fichier(f, use_ia=True)  # ne doit pas exploser
        assert cls["espace"] == "prive" and cls["categorie"] == "autres"
        assert ia_manager.mistral.api_key == "cle-secrete"  # état restauré
    finally:
        ia_manager.mistral.api_key = precedent


def test_ingest_cli_json(tmp_path):
    import os, subprocess, sys
    ROOT = Path(__file__).resolve().parent.parent
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    (inbox / "3245824689.txt").write_text("Relevé bancaire, IBAN FR76 ..., solde : 1 234,56 €",
                                          encoding="utf-8")
    env = dict(os.environ)
    env["BASE_DIR"] = str(tmp_path / "base")
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env.pop("MISTRAL_API_KEY", None)
    r = subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), "ingest", "--dossier", str(inbox),
         "--no-ia", "--no-index", "--json"],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data[0]["categorie"] == "banque" and data[0]["sensible"] is True
    # mode par défaut "dossier" : verrouillé, en clair, PAS chiffré .enc
    assert data[0]["verrouille"] is True and data[0]["chiffre"] is False
    assert "verrouille" in data[0]["destination"]

    # mode historique "fichier" : .enc
    inbox2 = tmp_path / "inbox2"
    inbox2.mkdir()
    (inbox2 / "releve2.txt").write_text("Relevé bancaire, IBAN FR76 ..., solde 42 €", encoding="utf-8")
    r2 = subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), "ingest", "--dossier", str(inbox2),
         "--no-ia", "--no-index", "--mode-sensible", "fichier", "--json"],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120)
    assert r2.returncode == 0, r2.stderr
    data2 = json.loads(r2.stdout)
    assert data2[0]["chiffre"] is True and data2[0]["destination"].endswith(".enc")
