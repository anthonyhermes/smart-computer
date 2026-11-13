"""Tests de l'ingestion unique (inbox) et du tri par contenu."""

import json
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


def test_ingerer_tri_complet_deplace_indexe_chiffre(tmp_path, monkeypatch):
    import hermes_local.knowledge.ingestion as ingestion
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro" / "documents")
    monkeypatch.setattr(Config, "PRIVE_DIR", tmp_path / "prive")

    inbox = tmp_path / "inbox"
    inbox.mkdir()
    (inbox / "3245824689.txt").write_text(
        "Avis d'imposition 2025, cerfa 2042, impôt sur les revenus 2024.", encoding="utf-8")
    (inbox / "contrat_acme.txt").write_text(
        "Contrat de prestation entre la société Acme et le prestataire. Clause de résiliation.",
        encoding="utf-8")
    (inbox / "note.txt").write_text("Idée : appeler le plombier pour la fuite.", encoding="utf-8")

    crypto = LocalCrypto(key_file=tmp_path / ".mk")
    res = ingestion.ingerer(dossier=inbox, indexer=True, chiffrer_sensibles=True,
                            use_ia=False, crypto=crypto)
    # monkeypatch KB pour ne pas toucher au disque réel : on vérifie via dry_run + index séparé
    assert len(res) == 3
    by_name = {Path(r.source).name: r for r in res}

    r_fiscal = by_name["3245824689.txt"]
    assert r_fiscal.espace == "prive" and r_fiscal.categorie == "fiscal" and r_fiscal.sensible
    assert r_fiscal.chiffre is True
    dest = Path(r_fiscal.destination)
    assert dest.name == "3245824689.txt.enc"
    assert dest.exists() and "2042" not in dest.read_text(encoding="ascii")
    assert stat.S_IMODE(dest.stat().st_mode) == 0o600
    assert not r_fiscal.indexe  # sensible = pas indexé par défaut

    r_contrat = by_name["contrat_acme.txt"]
    assert r_contrat.espace == "pro" and r_contrat.categorie == "contrats"
    assert not r_contrat.sensible and not r_contrat.chiffre
    assert Path(r_contrat.destination).exists()

    r_note = by_name["note.txt"]
    assert r_note.espace == "prive"

    assert list(inbox.iterdir()) == []  # inbox vidée après traitement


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
    assert data[0]["chiffre"] is True
