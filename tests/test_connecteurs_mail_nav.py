"""Tests Lot 8e (C20 P3) : connecteurs e-mail et navigateur en LECTURE SEULE.

Vérifie : lister/lire sur .eml/.mbox, historique SQLite (copie, mode
read-only immutable), audit systématique, refus sans permission, et aucune
écriture sur les sources (hash avant/après identique, aucun fichier -wal/-journal).
"""

import hashlib
import inspect
import json
import sqlite3
import time

import pytest

from hermes_local.connecteurs import (
    PERMISSIONS_REQUISES, connecteurs_disponibles, verifier_permission,
    lister_emails, lire_email, historique_navigateur,
)

EPOCH_CHROME = 11644473600  # écart ère Chrome (1601) / ère Unix, en secondes

EML_1 = (
    "From: Alice <alice@example.com>\r\n"
    "To: bob@example.com\r\n"
    "Subject: Rapport hebdo\r\n"
    "Date: Mon, 05 Jan 2026 10:00:00 +0100\r\n"
    "Message-ID: <m1@example.com>\r\n"
    "Content-Type: text/plain; charset=\"utf-8\"\r\n"
    "\r\n"
    "Bonjour Bob, voici le rapport de la semaine.\r\n"
)

EML_2 = (
    "From: Carol <carol@example.com>\r\n"
    "Subject: =?utf-8?q?R=C3=A9union_d=C3=A9plac=C3=A9e?=\r\n"
    "Date: Tue, 06 Jan 2026 11:30:00 +0100\r\n"
    "Content-Type: text/plain; charset=\"utf-8\"\r\n"
    "\r\n"
    "La réunion est passée à jeudi.\r\n"
)

MBOX = (
    "From alice@example.com Mon Jan  5 10:00:00 2026\n"
    "From: Alice <alice@example.com>\n"
    "Subject: Premier mbox\n"
    "Date: Mon, 05 Jan 2026 10:00:00 +0100\n"
    "\n"
    "Corps du premier message mbox.\n"
    "From bob@example.com Tue Jan  6 11:00:00 2026\n"
    "From: Bob <bob@example.com>\n"
    "Subject: Second mbox\n"
    "Date: Tue, 06 Jan 2026 11:00:00 +0100\n"
    "\n"
    "Corps du second message mbox.\n"
)


@pytest.fixture
def dossier_mails(tmp_path):
    """Dossier temporaire : deux .eml + une boîte .mbox."""
    (tmp_path / "mail1.eml").write_bytes(EML_1.encode("utf-8"))
    (tmp_path / "sous").mkdir()
    (tmp_path / "sous" / "mail2.eml").write_bytes(EML_2.encode("utf-8"))
    (tmp_path / "boite.mbox").write_bytes(MBOX.encode("utf-8"))
    return tmp_path


@pytest.fixture
def copie_chrome(tmp_path):
    """Copie locale d'historique au schéma Chrome (table urls)."""
    db = tmp_path / "History.sqlite"
    maintenant = time.time()
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE urls (id INTEGER PRIMARY KEY, url TEXT, title TEXT,"
        " visit_count INTEGER DEFAULT 0, last_visit_time INTEGER DEFAULT 0)")
    lignes = [
        ("https://hermes.local/", "Hermes Local", maintenant),
        ("https://exemple.test/archived", "Archive vieille", maintenant - 30 * 86400),
    ]
    for url, titre, ts in lignes:
        conn.execute(
            "INSERT INTO urls (url, title, visit_count, last_visit_time) VALUES (?,?,?,?)",
            (url, titre, 1, int((ts + EPOCH_CHROME) * 1_000_000)))
    conn.commit()
    conn.close()
    return db


@pytest.fixture
def copie_firefox(tmp_path):
    """Copie locale d'historique au schéma Firefox (table moz_places)."""
    db = tmp_path / "places.sqlite"
    maintenant = time.time()
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE moz_places (id INTEGER PRIMARY KEY, url TEXT, title TEXT,"
                 " last_visit_date INTEGER)")
    conn.execute("INSERT INTO moz_places (url, title, last_visit_date) VALUES (?,?,?)",
                 ("https://docs.example.org/", "Doc Firefox", int(maintenant * 1_000_000)))
    conn.commit()
    conn.close()
    return db


@pytest.fixture
def logs(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    return tmp_path / "logs"


def _hash_fichier(p) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _lignes_audit(logs):
    return [json.loads(l) for l in
            (logs / "connecteurs.jsonl").read_text(encoding="utf-8").strip().splitlines()]


# ---------------------------------------------------------------- e-mail


def test_lister_email_eml_et_mbox(dossier_mails, logs):
    perms = [PERMISSIONS_REQUISES["email"]]
    mails = lister_emails(str(dossier_mails), permissions=perms, profil="alice")
    assert len(mails) == 4  # 2 .eml + 2 messages .mbox
    sujets = {m["sujet"] for m in mails}
    assert {"Rapport hebdo", "Réunion déplacée", "Premier mbox", "Second mbox"} <= sujets
    for m in mails:
        assert m["expediteur"] and m["date"] and m["id"] and m["source"]
    # audit de la liste
    entrees = _lignes_audit(logs)
    assert any(e["connecteur"] == "email" and e["action"] == "liste"
               and e["autorise"] is True and e["profil"] == "alice" for e in entrees)


def test_lire_email_texte_brut(dossier_mails, logs):
    perms = [PERMISSIONS_REQUISES["email"]]
    mails = lister_emails(str(dossier_mails), permissions=perms)
    cible = next(m for m in mails if m["sujet"] == "Rapport hebdo")
    texte = lire_email(str(dossier_mails), cible["id"], permissions=perms)
    assert "voici le rapport de la semaine" in texte
    assert "Subject: Rapport hebdo" in texte  # texte brut (en-têtes inclus)
    # message mbox : id de la forme <fichier>#<index>
    mbox_msg = next(m for m in mails if m["sujet"] == "Second mbox")
    assert mbox_msg["id"].endswith("#1")
    assert "Corps du second message mbox" in lire_email(
        str(dossier_mails), mbox_msg["id"], permissions=perms)
    # audit de la lecture
    entrees = _lignes_audit(logs)
    assert any(e["connecteur"] == "email" and e["action"] == "lecture"
               and e["autorise"] is True for e in entrees)


def test_lire_email_id_inconnu(dossier_mails, logs):
    perms = [PERMISSIONS_REQUISES["email"]]
    with pytest.raises(FileNotFoundError):
        lire_email(str(dossier_mails), "n-existe-pas.eml", permissions=perms)


def test_email_permission_refusee(dossier_mails, logs):
    assert verifier_permission("email", [], "alice") is False
    with pytest.raises(PermissionError, match="email:lire"):
        lister_emails(str(dossier_mails), permissions=[], profil="alice")
    with pytest.raises(PermissionError, match="email:lire"):
        lire_email(str(dossier_mails), "mail1.eml", permissions=[])
    entrees = _lignes_audit(logs)
    assert any(e["connecteur"] == "email" and e["autorise"] is False for e in entrees)


# ------------------------------------------------------------ navigateur


def test_historique_chrome_filtre_jours(copie_chrome, logs):
    perms = [PERMISSIONS_REQUISES["navigateur"]]
    hist = historique_navigateur(str(copie_chrome), jours=7, permissions=perms)
    assert len(hist) == 1  # l'entrée de 30 jours est exclue
    entree = hist[0]
    assert entree["url"] == "https://hermes.local/"
    assert entree["titre"] == "Hermes Local"
    assert abs(entree["ts"] - time.time()) < 60  # conversion ère Chrome -> Unix
    # avec 60 jours, les deux entrées passent, triées du plus récent au plus ancien
    hist60 = historique_navigateur(str(copie_chrome), jours=60, permissions=perms)
    assert len(hist60) == 2 and hist60[0]["ts"] >= hist60[1]["ts"]
    entrees = _lignes_audit(logs)
    assert any(e["connecteur"] == "navigateur" and e["action"] == "historique"
               and e["autorise"] is True for e in entrees)


def test_historique_firefox(copie_firefox, logs):
    perms = [PERMISSIONS_REQUISES["navigateur"]]
    hist = historique_navigateur(str(copie_firefox), jours=1, permissions=perms)
    assert len(hist) == 1
    assert hist[0]["url"] == "https://docs.example.org/"
    assert abs(hist[0]["ts"] - time.time()) < 60  # conversion ère Unix directe


def test_navigateur_permission_refusee(copie_chrome, logs):
    with pytest.raises(PermissionError, match="navigateur:lire"):
        historique_navigateur(str(copie_chrome), jours=7, permissions=[])
    entrees = _lignes_audit(logs)
    assert any(e["connecteur"] == "navigateur" and e["autorise"] is False for e in entrees)


# --------------------------------------------------- lecture seule garantie


def test_aucune_ecriture_sur_les_sources(dossier_mails, copie_chrome, copie_firefox, logs):
    perms_mail = [PERMISSIONS_REQUISES["email"]]
    perms_nav = [PERMISSIONS_REQUISES["navigateur"]]
    sources = [dossier_mails / "mail1.eml", dossier_mails / "sous" / "mail2.eml",
               dossier_mails / "boite.mbox", copie_chrome, copie_firefox]
    avant = {p: _hash_fichier(p) for p in sources}
    mails = lister_emails(str(dossier_mails), permissions=perms_mail)
    for m in mails:
        lire_email(str(dossier_mails), m["id"], permissions=perms_mail)
    historique_navigateur(str(copie_chrome), jours=365, permissions=perms_nav)
    historique_navigateur(str(copie_firefox), jours=365, permissions=perms_nav)
    for p in sources:
        assert _hash_fichier(p) == avant[p], f"source modifiée: {p}"
    # aucun fichier compagnon SQLite créé à côté des copies (pas de -wal/-journal/-shm)
    for db in (copie_chrome, copie_firefox):
        for suffixe in ("-wal", "-shm", "-journal"):
            assert not (db.parent / (db.name + suffixe)).exists()


# ------------------------------------------------------------ contrat paquet


def test_connecteurs_disponibles_et_permissions():
    dispo = connecteurs_disponibles()
    assert {"fichiers", "calendrier", "email", "navigateur"} <= set(dispo)
    assert PERMISSIONS_REQUISES["email"] == "email:lire"
    assert PERMISSIONS_REQUISES["navigateur"] == "navigateur:lire"


def test_aucun_reseau_dans_les_modules_connecteurs():
    import hermes_local.connecteurs as c
    from hermes_local.connecteurs import email as m_email
    from hermes_local.connecteurs import navigateur as m_nav
    for module in (c, m_email, m_nav):
        src = inspect.getsource(module)
        for jeton in ("requests", "smtplib", "urllib", "socket", "http"):
            assert jeton not in src, f"{jeton} présent dans {module.__name__}"
