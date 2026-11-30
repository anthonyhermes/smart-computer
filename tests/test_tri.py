"""Tests du moteur de tri strict (hermes_local/knowledge/tri.py, `cli.py tri`).

Couvre : score/confiance + écart (seuils configurables), état "à valider" et sas
attente/validation/, arbitrage Projet > Personne > Thème, sous-dossiers Personne
et nommage AAAA-MM-JJ_Categorie_Emetteur.ext, protection des sensibles dès le
sas, dédup SHA-256 (indexation exactement une fois), validation explicite CLI.
"""

import json
import os
import stat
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


# ---------------------------------------------------------------- analyse ---

def test_analyser_classe_si_confiance_et_ecart_suffisants(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    f = tmp_path / "devis.txt"
    f.write_text("Devis travaux : facture, montant HT 15 000 EUR, TVA 20 %, "
                 "règlement à 30 jours, échéance de paiement.", encoding="utf-8")
    r = tri.analyser(f, use_ia=False)
    assert r["etat"] == tri.ETAT_CLASSE
    assert r["espace"] == "pro" and r["categorie"] == "devis-factures"
    assert r["chemin"] == str((base / "espace_pro" / "documents" / "devis-factures").relative_to(base))
    assert any(p["action"] == "classer" for p in r["propositions"])


def test_analyser_a_valider_si_scores_proches(tmp_path, monkeypatch):
    """Deux règles avec des scores proches (écart < MIN_SCORE_GAP) -> validation."""
    from hermes_local.knowledge import tri
    _patch(monkeypatch, tmp_path)
    f = tmp_path / "doute.txt"
    f.write_text("contrat signé avec le client, relance envoyée, clause jointe.", encoding="utf-8")
    r = tri.analyser(f, use_ia=False)
    assert r["etat"] == tri.ETAT_A_VALIDER
    cats = {c["categorie"] for c in r["candidats"]}
    assert {"contrats", "clients"} <= cats
    labels = [p["label"] for p in r["propositions"]]
    assert any("Classer dans le dossier existant" in l for l in labels)
    assert any("Créer la catégorie" in l for l in labels)
    assert any("Laisser en attente" in l for l in labels)


def test_seuils_configurables_declenchent_a_valider(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    _patch(monkeypatch, tmp_path)
    f = tmp_path / "devis.txt"
    f.write_text("Devis, facture, montant HT, TVA, règlement, échéance de paiement.", encoding="utf-8")
    assert tri.analyser(f, use_ia=False)["etat"] == tri.ETAT_CLASSE
    # seuil par axe theme relevé au-dessus du score -> doute
    monkeypatch.setattr(Config, "TRI_MIN_CONFIDENCE_AXE",
                        {"projet": 0.60, "personne": 0.60, "theme": 1.01})
    assert tri.analyser(f, use_ia=False)["etat"] == tri.ETAT_A_VALIDER
    monkeypatch.setattr(Config, "TRI_MIN_CONFIDENCE_AXE",
                        {"projet": 0.60, "personne": 0.60, "theme": 0.75})
    monkeypatch.setattr(Config, "TRI_MIN_SCORE_GAP", 0.99)  # écart insuffisant -> doute
    assert tri.analyser(f, use_ia=False)["etat"] == tri.ETAT_A_VALIDER


def test_seuil_par_axe_theme_vs_entite(tmp_path, monkeypatch):
    """Seuils par axe : un match flou sur un thème (0.67) passe avec un seuil
    theme abaissé à 0.60, mais pas à 0.75 ; un match exact projet (0.9) passe
    avec le seuil projet 0.60."""
    from hermes_local.knowledge import tri
    _patch(monkeypatch, tmp_path)
    # nom de fichier neutre : un mot-clé dans le NOM compte x3 (signal fort),
    # on veut ici tester le seuil sur le seul contenu (0.67 < 0.75)
    f = tmp_path / "zz.txt"
    f.write_text("contrat et clause signés.", encoding="utf-8")
    assert tri.analyser(f, use_ia=False)["etat"] == tri.ETAT_A_VALIDER  # 0.67 < 0.75
    monkeypatch.setattr(Config, "TRI_MIN_CONFIDENCE_AXE",
                        {"projet": 0.60, "personne": 0.60, "theme": 0.60})
    assert tri.analyser(f, use_ia=False)["etat"] == tri.ETAT_CLASSE


def test_doute_espace_pro_prive_avec_memes_seuils(tmp_path, monkeypatch):
    """Niveau 1 explicite : meilleurs scores pro et privé proches -> doute
    pro/prive (mêmes seuils), propositions dans les deux espaces."""
    from hermes_local.knowledge import tri
    _patch(monkeypatch, tmp_path)
    f = tmp_path / "mixte.txt"
    f.write_text("contrat, clause, facture électricité, facture eau.", encoding="utf-8")
    r = tri.analyser(f, use_ia=False)
    assert r["etat"] == tri.ETAT_A_VALIDER and r["doute_espace"] is True
    espaces = {c["espace"] for c in r["candidats"]}
    assert espaces == {"pro", "prive"}
    assert any(p.get("chemin", "").startswith("espace_pro") for p in r["propositions"])
    assert any(p.get("chemin", "").startswith("espace_prive") for p in r["propositions"])


def test_arbitrage_projet_puis_personne_puis_theme(tmp_path, monkeypatch):
    """Un document qui matche projet + personne + thème : le chemin PHYSIQUE
    suit Projet > Personne > Thème, les autres axes partent en tags."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    from hermes_local.espaces.contacts import ContactManager
    from hermes_local.espaces.projets import ProjectManager
    ContactManager().add(nom="Dupont", prenom="Jean", societe="Acme")
    ProjectManager().add(nom="Site Web", description="refonte du site")
    f = tmp_path / "doc.txt"
    f.write_text("Site Web : réunion avec Dupont, cahier des charges et planning.", encoding="utf-8")
    r = tri.analyser(f, use_ia=False)
    assert r["etat"] == tri.ETAT_CLASSE
    assert r["candidat"]["axe"] == tri.AXE_PROJET
    assert r["chemin"].endswith(str(Path("espace_pro/documents/Projets/Site Web")))
    assert "personne:Jean Dupont" in r["tags"]
    assert any(t.startswith("theme:") for t in r["tags"])


def test_personne_privee_sous_dossier_et_nommage_normalise(tmp_path, monkeypatch):
    """Dossier Personne avec sous-dossiers standards + nom AAAA-MM-JJ_Categorie_Emetteur.ext."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    (base / "espace_prive" / "Personnes" / "Marie").mkdir(parents=True)
    f = tmp_path / "doc.txt"
    f.write_text("Justificatif de domicile de Marie en date du 2025-03-14.", encoding="utf-8")
    r = tri.analyser(f, use_ia=False)
    assert r["etat"] == tri.ETAT_CLASSE
    assert r["candidat"]["axe"] == tri.AXE_PERSONNE
    assert r["chemin"].endswith(str(Path("espace_prive/Personnes/Marie/Identite")))
    nom = tri.nom_fichier_normalise(f, "Justificatif de domicile de Marie en date du 2025-03-14.",
                                    r["categorie"], emetteur="Marie", date=r["date"])
    assert nom == "2025-03-14_administratif_Marie.txt"


def test_secours_autres_si_contenu_vide(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    f = tmp_path / "vide.txt"
    f.write_text("", encoding="utf-8")
    r = tri.analyser(f, use_ia=False)
    assert r["etat"] == tri.ETAT_CLASSE and r["categorie"] == "autres"
    assert r["chemin"].endswith(str(Path("espace_prive/autres")))


def test_nouvelle_categorie_si_aucun_candidat_connu(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    _patch(monkeypatch, tmp_path)
    f = tmp_path / "etrange.txt"
    f.write_text("zxqw vbnm kkk jjj qqq.", encoding="utf-8")
    r = tri.analyser(f, use_ia=False)
    assert r["etat"] == tri.ETAT_NOUVELLE_CATEGORIE
    assert any(p["action"] == "nouvelle_categorie" for p in r["propositions"])


# ------------------------------------------------------------------ trier ---

def test_trier_doute_vers_sas_sans_indexation_ni_dossier(tmp_path, monkeypatch):
    """Comportement strict : doute -> sas attente/validation/, NON indexé,
    aucun dossier créé sous espace_pro."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "doute.txt").write_text(
        "contrat signé avec le client, relance envoyée, clause jointe.", encoding="utf-8")
    res = tri.trier(dossier=inbox, indexer=True, use_ia=False)
    assert len(res) == 1 and res[0]["etat"] == tri.ETAT_A_VALIDER
    att = _attente(base)
    assert (att / "doute.txt").is_file()
    assert (att / "doute.txt.tri.json").is_file()  # sidecar de proposition
    meta = json.loads((att / "doute.txt.tri.json").read_text(encoding="utf-8"))
    assert meta["etat"] == tri.ETAT_A_VALIDER and "apercu" not in meta  # pas de contenu en clair
    assert _FakeKB.vus == []  # RIEN d'indexé tant que pas validé
    assert not (base / "espace_pro" / "documents" / "contrats").exists()  # aucun dossier créé
    assert list(inbox.iterdir()) == []


def test_trier_classe_deplace_et_indexe(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "devis.txt").write_text(
        "Devis, facture, montant HT, TVA, règlement, échéance de paiement.", encoding="utf-8")
    res = tri.trier(dossier=inbox, indexer=True, use_ia=False)
    r = res[0]
    assert r["etat"] == tri.ETAT_CLASSE and r["indexe"] is True
    dest = Path(r["destination"])
    assert dest.parent == base / "espace_pro" / "documents" / "devis-factures"
    assert dest.name.startswith("20") and "_devis-factures_" in dest.name
    assert dest.is_file()
    assert any(c == "hermes_kb_pro" for c, p, h in _FakeKB.vus)


def test_trier_sensible_verrouille_des_le_sas(tmp_path, monkeypatch):
    """Catégorie sensible : protection existante dès l'analyse du sas
    (verrouille/, chmod 700), jamais de séjour en clair dans le sas."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "impot.txt").write_text(
        "Avis d'imposition 2025, cerfa 2042, déclaration fiscale, revenus, taxe foncière.",
        encoding="utf-8")
    res = tri.trier(dossier=inbox, indexer=True, use_ia=False)
    r = res[0]
    assert r["sensible"] and r["etat"] == tri.ETAT_CLASSE and r["verrouille"]
    dest = Path(r["destination"])
    assert dest.parent == base / "espace_prive" / "verrouille" / "fiscal"
    assert dest.is_file() and r["indexe"] is True  # mode dossier : en clair, indexé KB privée
    assert not list(_attente(base).glob("*")) if _attente(base).is_dir() else True
    if os.name == "posix":
        assert stat.S_IMODE(dest.parent.stat().st_mode) == 0o700


def test_trier_sensible_mode_fichier_chiffre_enc(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    from hermes_local.securite.crypto import LocalCrypto
    base = _patch(monkeypatch, tmp_path)
    monkeypatch.setattr(Config, "SENSIBLE_MODE", "fichier")
    inbox = _inbox(base)
    (inbox / "releve.txt").write_text("Relevé bancaire, IBAN FR76 3000, solde 1 234,56 EUR",
                                      encoding="utf-8")
    crypto = LocalCrypto(key_file=tmp_path / ".mk")
    res = tri.trier(dossier=inbox, indexer=True, use_ia=False, crypto=crypto)
    r = res[0]
    assert r["sensible"] and r["chiffre"] is True and not r["indexe"]
    assert Path(r["destination"]).name.endswith(".enc")
    assert _FakeKB.vus == []


def test_dedup_sha256_indexe_exactement_une_fois(tmp_path, monkeypatch):
    """Même contenu redéposé -> déjà indexé (SHA-256) : pas de réindexation."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    contenu = "Devis, facture, montant HT, TVA, règlement, échéance de paiement."
    (inbox / "a.txt").write_text(contenu, encoding="utf-8")
    r1 = tri.trier(dossier=inbox, indexer=True, use_ia=False)[0]
    assert r1["indexe"] is True and not r1["deja_indexe"]
    (inbox / "b.txt").write_text(contenu, encoding="utf-8")  # même contenu, autre nom
    r2 = tri.trier(dossier=inbox, indexer=True, use_ia=False)[0]
    assert r2["deja_indexe"] is True and r2["indexe"] is False
    assert len(_FakeKB.vus) == 1  # une seule indexation pour ce hash
    assert Path(r2["destination"]).is_file()  # déplacé quand même (pas de réveil du watcher)


# --------------------------------------------------------------- validation ---

def _doc_en_attente(base, tmp_path, texte="contrat signé avec le client, relance envoyée, clause jointe."):
    from hermes_local.knowledge import tri
    inbox = _inbox(base)
    (inbox / "doute.txt").write_text(texte, encoding="utf-8")
    tri.trier(dossier=inbox, indexer=False, use_ia=False)
    return _attente(base) / "doute.txt"


def test_valider_dans_dossier_existant(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    cible = base / "espace_pro" / "documents" / "contrats"
    cible.mkdir(parents=True)
    f = _doc_en_attente(base, tmp_path)
    res = tri.valider(f, "dans", dans="espace_pro/documents/contrats", indexer=True)
    assert res["etat"] == tri.ETAT_CLASSE and res["indexe"] is True
    dest = Path(res["destination"])
    assert dest.parent == cible and dest.is_file()
    assert not (base / "tri" / "attente" / "validation" / "doute.txt").exists()
    assert not (base / "tri" / "attente" / "validation" / "doute.txt.tri.json").exists()
    assert any(h for c, p, h in _FakeKB.vus)


def test_valider_refuse_dossier_non_confirme(tmp_path, monkeypatch):
    """Aucune écriture dans un dossier non confirmé : refus + reste en attente."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    f = _doc_en_attente(base, tmp_path)
    with pytest.raises(ValueError):
        tri.valider(f, "dans", dans="espace_pro/documents/NouveauDossierInconnu")
    assert f.is_file()  # toujours dans le sas
    assert not (base / "espace_pro" / "documents" / "NouveauDossierInconnu").exists()
    with pytest.raises(ValueError):
        tri.valider(f, "dans", dans="../hors_base")  # échappement refusé
    assert f.is_file()


def test_valider_nouvelle_categorie_puis_dedup(tmp_path, monkeypatch):
    """'Créer la catégorie Y' : Hermes (CLI) crée le dossier, déplace, indexe
    une seule fois même si le même contenu revient."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "etrange.txt").write_text("zxqw vbnm kkk jjj qqq.", encoding="utf-8")
    tri.trier(dossier=inbox, indexer=False, use_ia=False)
    f = _attente(base) / "etrange.txt"
    res = tri.valider(f, "categorie", categorie="Investissements", espace="pro", indexer=True)
    assert res["etat"] == tri.ETAT_CLASSE and res["indexe"] is True
    dest = Path(res["destination"])
    assert dest.parent == base / "espace_pro" / "documents" / "Investissements"
    assert len(_FakeKB.vus) == 1
    # le même contenu redéposé puis re-trié : pas de réindexation
    (inbox / "copie.txt").write_text("zxqw vbnm kkk jjj qqq.", encoding="utf-8")
    r2 = tri.trier(dossier=inbox, indexer=True, use_ia=False)[0]
    assert r2["deja_indexe"] is True and r2["indexe"] is False
    assert len(_FakeKB.vus) == 1


def test_valider_personne_cree_sous_dossiers_standards(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    f = _doc_en_attente(base, tmp_path, texte="Justificatif de domicile de Marie, 2025-03-14.")
    res = tri.valider(f, "categorie", categorie="administratif", espace="prive",
                      axe="personne", nom="Marie", indexer=False)
    dest = Path(res["destination"])
    assert dest.parent == base / "espace_prive" / "Personnes" / "Marie" / "Identite"
    assert dest.name.startswith("2025-03-14_administratif_Marie")
    for sd in tri.SOUS_DOSSIERS_PERSONNE:
        assert (base / "espace_prive" / "Personnes" / "Marie" / sd).is_dir()


def test_valider_attente_laisse_dans_le_sas(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    f = _doc_en_attente(base, tmp_path)
    res = tri.valider(f, "attente")
    assert res["etat"] == tri.ETAT_ATTENTE and f.is_file()
    meta = json.loads((_attente(base) / "doute.txt.tri.json").read_text(encoding="utf-8"))
    assert meta["etat"] == tri.ETAT_ATTENTE


def test_lister_attente(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    _doc_en_attente(base, tmp_path)
    att = tri.lister_attente()
    assert len(att) == 1 and att[0]["etat"] == tri.ETAT_A_VALIDER
    assert att[0]["existe"] is True


def test_dry_run_ne_deplace_rien(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    f = inbox / "devis.txt"
    f.write_text("Devis, facture, montant HT, TVA, règlement, échéance de paiement.", encoding="utf-8")
    res = tri.trier(dossier=inbox, dry_run=True, indexer=False, use_ia=False)
    assert res[0]["destination"] is None and f.exists()
    assert not _attente(base).exists() or not list(_attente(base).glob("*"))


# --------------------------------------------------------------------- CLI ---

def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run([sys.executable, str(ROOT / "cli.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120)


def test_cli_tri_analyser_traiter_attente_valider(tmp_path):
    base = tmp_path / "base"
    inbox = base / "tri" / "input"
    inbox.mkdir(parents=True)
    (inbox / "doute.txt").write_text(
        "contrat signé avec le client, relance envoyée, clause jointe.", encoding="utf-8")

    r = _run_cli("tri", "analyser", str(inbox / "doute.txt"), "--no-ia", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data[0]["etat"] == "a_valider"

    r = _run_cli("tri", "traiter", "--dossier", str(inbox), "--no-ia", "--no-index", "--json",
                 tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)[0]["etat"] == "a_valider"
    assert (base / "tri" / "attente" / "validation" / "doute.txt").is_file()

    r = _run_cli("tri", "attente", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)[0]["etat"] == "a_valider"

    # validation refusée sur dossier inexistant
    r = _run_cli("tri", "valider", "doute.txt", "--dans", "espace_pro/documents/Inconnu",
                 tmp_path=tmp_path)
    assert r.returncode == 2
    assert (base / "tri" / "attente" / "validation" / "doute.txt").is_file()

    # création explicite de catégorie (point d'entrée Hermes)
    r = _run_cli("tri", "categorie", "add", "Contrats Perso", "--espace", "pro", "--json",
                 tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (base / "espace_pro" / "documents" / "Contrats Perso").is_dir()

    r = _run_cli("tri", "valider", "doute.txt", "--dans", "espace_pro/documents/Contrats Perso",
                 "--no-index", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    res = json.loads(r.stdout)
    assert res["etat"] == "classe"
    assert Path(res["destination"]).parent == base / "espace_pro" / "documents" / "Contrats Perso"
    assert Path(res["destination"]).is_file()


# ------------------------------------------------- points de vigilance ---

def test_sensible_decouplee_du_seuil_de_confiance(tmp_path, monkeypatch):
    """Un seul mot-clé sensible (score 0.33) suffit à protéger (haut rappel),
    indépendamment de MIN_CONFIDENCE — jamais de séjour non protégé dans le sas."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "paie.txt").write_text("bulletin de paie de mars.", encoding="utf-8")
    res = tri.trier(dossier=inbox, indexer=False, use_ia=False)
    r = res[0]
    assert r["sensible"] is True and r["categorie"] == "paie"
    assert Path(r["destination"]).parent == base / "espace_prive" / "verrouille" / "paie"
    assert not list(_attente(base).glob("*"))  # pas dans le sas
    # seuil de sensibilité remonté : plus de protection -> tri normal (sas)
    monkeypatch.setattr(Config, "TRI_SENSIBLE_MIN_SCORE", 0.99)
    inbox2 = _inbox(base)
    (inbox2 / "paie2.txt").write_text("bulletin de paie de mars.", encoding="utf-8")
    r2 = tri.trier(dossier=inbox2, indexer=False, use_ia=False)[0]
    assert r2["sensible"] is False and r2["etat"] == tri.ETAT_A_VALIDER
    assert Path(r2["destination"]).parent == _attente(base)


def test_fichier_instable_pas_hash_premature(tmp_path, monkeypatch):
    """Fichier en cours d'écriture (stabilité non confirmée) : laissé dans
    l'entrée, non déplacé, non journalisé avec un hash."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    f = inbox / "en_cours.txt"
    f.write_text("Devis, facture, montant HT, TVA, règlement, échéance de paiement.", encoding="utf-8")
    monkeypatch.setattr(tri, "fichier_stable", lambda p, d=None: False)
    res = tri.trier(dossier=inbox, indexer=False, use_ia=False)
    assert res[0]["etat"] == tri.ETAT_ATTENTE and res[0]["hash"] is None
    assert f.exists() and res[0]["destination"] is None  # intouché


def test_logs_tri_jamais_de_nom_de_fichier_en_clair(tmp_path, monkeypatch, caplog):
    """Étanchéité testable du sas : aucun nom de fichier ne transite en clair
    dans les logs du moteur de tri (hash uniquement)."""
    import logging
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "NOMSECRET_98765.txt").write_text(
        "contrat signé avec le client, relance envoyée, clause jointe.", encoding="utf-8")
    with caplog.at_level(logging.INFO, logger="hermes_local.knowledge.tri"):
        tri.trier(dossier=inbox, indexer=False, use_ia=False)
    assert "NOMSECRET_98765" not in caplog.text
    assert "contrat signé" not in caplog.text  # pas de contenu non plus


def test_collision_suffixe_02_et_nom_original_en_metadata(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    f = inbox / "devis.txt"
    contenu = "Devis, facture, montant HT, TVA, règlement, échéance de paiement."
    f.write_text(contenu, encoding="utf-8")
    r0 = tri.analyser(f, use_ia=False)
    dest_dir = base / "espace_pro" / "documents" / "devis-factures"
    dest_dir.mkdir(parents=True)
    nom = tri.nom_fichier_normalise(f, "", "devis-factures", date=r0["date"])
    (dest_dir / nom).write_text("déjà là", encoding="utf-8")  # collision provoquée
    res = tri.trier(dossier=inbox, indexer=False, use_ia=False)
    assert Path(res[0]["destination"]).name == nom.replace(".txt", "_02.txt")
    assert res[0]["nom_original"] == "devis.txt"  # nom d'origine en métadonnée


def test_date_document_vs_ingestion(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    _patch(monkeypatch, tmp_path)
    f = tmp_path / "doc.txt"
    f.write_text("rapport sans date.", encoding="utf-8")
    assert tri.date_document("rapport sans date.", f)[1] == "ingestion"
    assert tri.date_document("édité le 2025-03-14.", f) == ("2025-03-14", "document")
    r = tri.analyser(f, use_ia=False)
    assert r["date_source"] == "ingestion"


def test_ttl_sas_alerte_et_purge_vers_secours(tmp_path, monkeypatch):
    """Cycle de vie du sas : alerte TTL + purge vers prive/autres (jamais de
    suppression)."""
    from datetime import datetime, timedelta
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    f = _doc_en_attente(base, tmp_path)
    sc = _attente(base) / "doute.txt.tri.json"
    meta = json.loads(sc.read_text(encoding="utf-8"))
    meta["ts"] = (datetime.now() - timedelta(days=40)).isoformat(timespec="seconds")
    sc.write_text(json.dumps(meta), encoding="utf-8")
    att = tri.lister_attente()
    assert att[0]["alerte_ttl"] is True and att[0]["age_jours"] >= 40
    purges = tri.purger_attente(dry_run=True)
    assert len(purges) == 1 and purges[0]["destination"] is None and f.exists()
    purges = tri.purger_attente()
    assert purges[0]["destination"] is not None
    assert Path(purges[0]["destination"]).parent == base / "espace_prive" / "autres"
    assert not f.exists() and not sc.exists()


def test_journal_audit_et_distribution_scores(tmp_path, monkeypatch):
    """Auditabilité : tri/decisions.jsonl (règle, scores, seuils, version) et
    tri/scores.jsonl (calibration des seuils)."""
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "devis.txt").write_text(
        "Devis, facture, montant HT, TVA, règlement, échéance de paiement.", encoding="utf-8")
    (inbox / "doute.txt").write_text("contrat signé avec le client, relance envoyée, clause jointe.",
                                     encoding="utf-8")
    tri.trier(dossier=inbox, indexer=False, use_ia=False)
    decisions = [json.loads(l) for l in (base / "tri" / "decisions.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(decisions) == 2
    d = decisions[0]
    assert d["version"] == tri.TRI_VERSION and "seuils" in d and "scores" in d and d["etat"] in tri.ETATS
    scores = [json.loads(l) for l in (base / "tri" / "scores.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(scores) == 2 and all("scores" in s for s in scores)


def test_registre_hash_persistant(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    tri.marquer_indexe("abc123", base / "x" / "doc.txt")
    # "redémarrage" : le registre est relu depuis le disque
    assert tri.deja_indexe("abc123")["destination"].endswith("doc.txt")
    tri.marquer_indexe("abc123", base / "y" / "doc.txt")  # doublon : 2e destination
    entry = tri.deja_indexe("abc123")
    assert len(entry["destinations"]) == 2 and entry["destination"].endswith("x" + os.sep + "doc.txt")


def test_doublon_reference_croisee(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    contenu = "Devis, facture, montant HT, TVA, règlement, échéance de paiement."
    (inbox / "a.txt").write_text(contenu, encoding="utf-8")
    tri.trier(dossier=inbox, indexer=True, use_ia=False)
    (inbox / "b.txt").write_text(contenu, encoding="utf-8")
    r2 = tri.trier(dossier=inbox, indexer=True, use_ia=False)[0]
    assert r2["doublon_de"] and r2["indexe"] is False
    assert len(_FakeKB.vus) == 1
    assert len(tri.deja_indexe(r2["hash"])["destinations"]) == 2


def test_reclasser_boucle_de_retour_et_regle_perso(tmp_path, monkeypatch):
    """Reclassification manuelle d'un document déjà classé : déplacement vers un
    dossier existant, registre mis à jour, journal, et règle perso alimentée
    (mots-clés explicites)."""
    from hermes_local.knowledge import tri
    from hermes_local.knowledge import ingestion
    base = _patch(monkeypatch, tmp_path)
    inbox = _inbox(base)
    (inbox / "devis.txt").write_text(
        "Devis, facture, montant HT, TVA, règlement, échéance de paiement.", encoding="utf-8")
    r = tri.trier(dossier=inbox, indexer=True, use_ia=False)[0]
    src = Path(r["destination"])
    cible = base / "espace_pro" / "documents" / "projets"
    cible.mkdir(parents=True)
    res = tri.reclasser(src, "espace_pro/documents/projets",
                        categorie="projets", espace="pro", mots=["devis", "facture"])
    assert res["reclasse_de"] == str(src)
    assert Path(res["destination"]).parent == cible and Path(res["destination"]).is_file()
    assert not src.exists()
    assert res["destination"] in tri.deja_indexe(res["hash"])["destinations"]
    regles = ingestion.charger_regles_utilisateur()
    assert any(x["categorie"] == "projets" and "devis" in x["mots"] for x in regles)
    # reclasser refuse un dossier inexistant et l'entrée/le sas
    with pytest.raises(ValueError):
        tri.reclasser(res["destination"], "espace_pro/documents/inexistant")
    with pytest.raises(ValueError):
        tri.reclasser(str(_inbox(base) / "x.txt"), "espace_pro/documents/projets")
