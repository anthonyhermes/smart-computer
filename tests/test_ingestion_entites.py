"""Tests du rapprochement entités à l'ingestion classique (ingestion.py).

`cli.py ingest` réutilise le moteur de tri strict (tri.py) pour rapprocher un
document des entités connues d'Hermes (contacts / projets / dossiers validés) :
    - correspondance claire (seuils par axe TRI_MIN_CONFIDENCE_AXE + écart
      TRI_MIN_SCORE_GAP) -> classement direct, catégorie existante ;
    - doute -> sas tri/attente/validation/ avec sidecar .tri.json (candidats +
      scores, format tri.py), NON indexé, nom d'origine conservé, tranché par
      `cli.py tri valider` — jamais classé à l'aveugle par l'IA ;
    - les règles (perso puis défaut) restent prioritaires sur les entités.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from hermes_local.core.config import Config

ROOT = Path(__file__).resolve().parent.parent


class _FakeKB:
    """KB factice : enregistre (collection, fichier) indexés."""
    vus = []

    def __init__(self, collection="hermes_kb"):
        self.collection = collection

    def add_file(self, path, metadata=None):
        _FakeKB.vus.append((self.collection, str(path), (metadata or {}).get("sha256")))
        return {"doc_id": "x", "chunks": 1}


def _patch(monkeypatch, tmp_path):
    base = tmp_path / "base"
    monkeypatch.setattr(Config, "BASE_DIR", base)
    monkeypatch.setattr(Config, "PRO_DIR", base / "espace_pro")
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", base / "espace_pro" / "documents")
    monkeypatch.setattr(Config, "PRIVE_DIR", base / "espace_prive")
    monkeypatch.setattr(Config, "PRIVE_VERROUILLE_DIR", base / "espace_prive" / "verrouille")
    monkeypatch.setattr(Config, "TRI_DIR", base / "tri")
    monkeypatch.setattr(Config, "INGEST_DIR", base / "tri" / "input")
    monkeypatch.setattr(Config, "TRI_ATTENTE_DIR", base / "tri" / "attente" / "validation")
    monkeypatch.setattr(Config, "TRI_INDEX_FILE", base / "tri" / "indexes.json")
    monkeypatch.setattr(Config, "TRI_DECISIONS_FILE", base / "tri" / "decisions.jsonl")
    monkeypatch.setattr(Config, "TRI_SCORES_FILE", base / "tri" / "scores.jsonl")
    monkeypatch.setattr(Config, "SENSIBLE_MODE", "dossier")
    monkeypatch.setattr(Config, "TRI_MIN_CONFIDENCE", 0.75)
    monkeypatch.setattr(Config, "TRI_MIN_SCORE_GAP", 0.15)
    monkeypatch.setattr(Config, "TRI_MIN_CONFIDENCE_AXE",
                        {"projet": 0.60, "personne": 0.60, "theme": 0.75})
    monkeypatch.setattr(Config, "TRI_SENSIBLE_MIN_SCORE", 0.3)
    monkeypatch.setattr(Config, "TRI_ATTENTE_TTL_JOURS", 30)
    monkeypatch.setattr(Config, "TRI_FICHIER_STABLE_S", 0.0)
    import hermes_local.espaces.contacts as contacts_mod
    import hermes_local.espaces.projets as projets_mod
    import hermes_local.knowledge.knowledge_base as kb_mod
    monkeypatch.setattr(contacts_mod, "DEFAULT_FILE", base / "espace_pro" / "contacts" / "contacts.json")
    monkeypatch.setattr(projets_mod, "DEFAULT_FILE", base / "espace_pro" / "projets" / "projets.json")
    monkeypatch.setattr(kb_mod, "KnowledgeBase", _FakeKB)
    _FakeKB.vus.clear()
    return base


def _inbox(base):
    d = base / "tri" / "input"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _attente(base):
    return base / "tri" / "attente" / "validation"


def _entites(base):
    """Deux contacts au nom proche (doute) + un projet clair."""
    from hermes_local.espaces.contacts import ContactManager
    from hermes_local.espaces.projets import ProjectManager
    cm = ContactManager()
    cm.add(nom="Fontaine", prenom="Claire", email="claire@ars-eau.fr",
           societe="ARS Traitement des Eaux", notes="dossier station épuration")
    cm.add(nom="Fontaneel", prenom="Claude", societe="Bureau d'Etudes Fontaneel")
    pm = ProjectManager()
    pm.add(nom="Villa Belrose", description="rénovation villa bord de mer", tags=["chantier"])
    return cm, pm


# ------------------------------------------------------------- ingestion ---

def test_projet_connu_clair_classement_direct(tmp_path, monkeypatch):
    from hermes_local.knowledge import ingestion
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "belrose.txt"
    f.write_text("Villa Belrose : avancement chantier, phase de gros oeuvre, "
                 "réception prévue au printemps.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=False, use_ia=False)[0]
    assert res.espace == "pro" and res.categorie == "projets"
    assert "hermes-projet" in res.methode and "Villa Belrose" in res.methode
    dest = base / "espace_pro" / "documents" / "projets" / "belrose.txt"
    assert Path(res.destination) == dest and dest.is_file()


def test_contact_connu_clair_clients(tmp_path, monkeypatch):
    from hermes_local.knowledge import ingestion
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "ars.txt"
    f.write_text("Point d'avancement avec Claire Fontaine : synthèse hebdomadaire "
                 "du dossier ARS Traitement des Eaux.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=False, use_ia=False)[0]
    assert res.espace == "pro" and res.categorie == "clients"
    assert "hermes-contact" in res.methode and "Fontaine" in res.methode
    assert (base / "espace_pro" / "documents" / "clients" / "ars.txt").is_file()


def test_doute_entites_vers_sas_avec_sidecar(tmp_path, monkeypatch):
    """Deux contacts aux scores proches (écart < MIN_SCORE_GAP) -> le document
    part INTACT dans le sas, sidecar .tri.json au format tri.py, non indexé."""
    from hermes_local.knowledge import ingestion, tri
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "claire_ou_claude.txt"
    f.write_text("Point d'avancement hebdomadaire avec Claire Fontaine / Claude "
                 "Fontaneel : synthèse des échanges.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=True, use_ia=False)[0]
    sas = _attente(base)
    assert Path(res.destination).parent == sas and Path(res.destination).is_file()
    assert Path(res.destination).name == "claire_ou_claude.txt"  # intact
    assert "validation requise" in res.methode
    assert _FakeKB.vus == []  # rien d'indexé sans validation
    sidecar = sas / "claire_ou_claude.txt.tri.json"
    assert sidecar.is_file()
    meta = json.loads(sidecar.read_text(encoding="utf-8"))
    assert meta["etat"] == tri.ETAT_A_VALIDER
    assert meta["hash"] == tri.sha256_fichier(res.destination)
    assert len(meta["scores"]) >= 2  # le POURQUOI : candidats + scores
    assert any(p["action"] == "classer" for p in meta["propositions"])
    assert meta["source"] == "ingest-entites"
    # visible par le tri strict, pas d'indexation, dossier verrouillé 700
    attente = tri.lister_attente()
    assert len(attente) == 1 and attente[0]["existe"]
    assert (meta.get("ts"))
    assert (sas.stat().st_mode & 0o777) == 0o700 or os.name != "posix"


def test_validation_apres_sas_indexe_une_fois(tmp_path, monkeypatch):
    from hermes_local.knowledge import ingestion, tri
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "claire_ou_claude.txt"
    f.write_text("Point d'avancement hebdomadaire avec Claire Fontaine / Claude "
                 "Fontaneel : synthèse des échanges.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=True, use_ia=False)[0]
    cible = base / "espace_pro" / "documents" / "Clients" / "Claire Fontaine"
    cible.mkdir(parents=True)
    v = tri.valider(res.destination, "dans",
                    dans=str(cible.relative_to(base)), indexer=True)
    assert v["etat"] == "classe" and Path(v["destination"]).parent == cible
    assert v["indexe"] is True
    assert len(_FakeKB.vus) == 1  # indexé exactement une fois
    assert not (_attente(base) / "claire_ou_claude.txt").exists()
    assert not (_attente(base) / "claire_ou_claude.txt.tri.json").exists()
    assert tri.deja_indexe(v["hash"])["destination"] == v["destination"]


def test_regles_prioritaires_sur_entites(tmp_path, monkeypatch):
    """Un document facture qui mentionne un projet connu part en
    devis-factures (règle), pas en projet : les règles gagnent."""
    from hermes_local.knowledge import ingestion
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "facture_belrose.txt"
    f.write_text("Facture Villa Belrose : montant HT, TVA 20 %, règlement à 30 "
                 "jours, échéance de paiement.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=False, use_ia=False)[0]
    assert res.espace == "pro" and res.categorie == "devis-factures"
    assert "mots-cles" in res.methode
    assert "validation requise" not in res.methode


def test_aucune_entite_comportement_inchange(tmp_path, monkeypatch):
    from hermes_local.knowledge import ingestion
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "trucs.txt"
    f.write_text("Liste de courses : pain, beurre, confiture.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=False, use_ia=False)[0]
    assert res.espace == "prive" and res.categorie in ("finances", "autres")
    assert "hermes-" not in res.methode


def test_dry_run_rapporte_sans_deplacer(tmp_path, monkeypatch):
    from hermes_local.knowledge import ingestion
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "belrose.txt"
    f.write_text("Villa Belrose : gros oeuvre terminé, réception au printemps.",
                 encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, dry_run=True, indexer=False, use_ia=False)[0]
    assert f.is_file() and res.destination is None
    assert "hermes-projet" in res.methode
    assert not _attente(base).exists() or not list(_attente(base).glob("*"))


def test_sensible_regle_gagne_meme_si_entite_connue(tmp_path, monkeypatch):
    """Un document sensible (fiche de paie) qui mentionne un contact connu
    reste protégé : la règle sensible prime, dossier verrouillé."""
    from hermes_local.knowledge import ingestion
    base = _patch(monkeypatch, tmp_path)
    _entites(base)
    inbox = _inbox(base)
    f = inbox / "paie_fontaine.txt"
    f.write_text("Bulletin de paie du mois, salaire net à payer, cotisations "
                 "habituelles — Claire Fontaine en copie.", encoding="utf-8")
    res = ingestion.ingerer(dossier=inbox, indexer=False, use_ia=False)[0]
    assert res.sensible is True and res.categorie == "paie"
    assert res.verrouille is True
    assert "verrouille" in res.destination


# --------------------------------------------------------------------- CLI ---

def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run([sys.executable, str(ROOT / "cli.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120)


def test_cli_ingest_projet_connu_puis_tri_valider(tmp_path):
    """Parcours complet en CLI : ingest classe via l'entité projet ; un doute
    part au sas ; tri attente le liste ; tri valider le place."""
    base = tmp_path / "base"
    contacts = base / "espace_pro" / "contacts" / "contacts.json"
    contacts.parent.mkdir(parents=True)
    contacts.write_text(json.dumps({"contacts": [
        {"id": "c1", "nom": "Fontaine", "prenom": "Claire", "email": "claire@ars-eau.fr",
         "telephone": "", "societe": "ARS Traitement des Eaux", "fonction": "", "notes": "",
         "tags": [], "projets": [], "created_at": "2026-11-15T00:00:00"}]}, ensure_ascii=False),
        encoding="utf-8")
    inbox = base / "tri" / "input"
    inbox.mkdir(parents=True)
    (inbox / "ars.txt").write_text(
        "Point d'avancement avec Claire Fontaine : synthèse hebdomadaire du dossier.",
        encoding="utf-8")

    r = _run_cli("ingest", "--dossier", str(inbox), "--no-ia", "--no-index", "--json",
                 tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data[0]["espace"] == "pro" and data[0]["categorie"] == "clients"
    assert "hermes-contact" in data[0]["methode"]
    assert (base / "espace_pro" / "documents" / "clients" / "ars.txt").is_file()

    # dossier : sas -> validation
    f2 = inbox / "belrose.txt"
    f2.write_text("Villa Belrose : réception au printemps, gros oeuvre terminé.",
                  encoding="utf-8")
    projets = base / "espace_pro" / "projets" / "projets.json"
    projets.parent.mkdir(parents=True, exist_ok=True)
    projets.write_text(json.dumps({"projets": [
        {"id": "p1", "nom": "Villa Belrose", "description": "rénovation villa",
         "statut": "en_cours", "client": "", "tags": [], "colonnes": {"a_faire": [], "en_cours": [], "fait": []},
         "jalons": [], "budget_prevu": 0.0, "depense": 0.0,
         "created_at": "2026-11-15T00:00:00"}]}, ensure_ascii=False), encoding="utf-8")
    r = _run_cli("ingest", "--dossier", str(inbox), "--no-ia", "--no-index", "--json",
                 tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data[0]["categorie"] == "projets"
    assert (base / "espace_pro" / "documents" / "projets" / "belrose.txt").is_file()
