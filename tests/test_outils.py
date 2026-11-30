import json
import os
import stat
import sys
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from pathlib import Path

import pytest

from conftest import fake_embed


# ---------------------------------------------------------------- mémoire

def test_memoire_keyword_et_oubli(tmp_path):
    from hermes_local.espaces.memoire import MemoireManager
    mm = MemoireManager(db_path=tmp_path / "memoire.json")
    m = mm.remember("Je préfère les réponses courtes", categorie="preference", indexer=False)
    assert mm.recall("style de réponse")[0]["id"] == m.id  # racine "répon"
    assert mm.forget(m.id)
    assert mm.recall("style de réponse") == []


def test_memoire_semantique_avec_kb(tmp_path):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    from hermes_local.espaces.memoire import MemoireManager
    kb = KnowledgeBase(collection="memoire_test", persist_dir=tmp_path / "kb",
                       embedding_fn=fake_embed, backend="sqlite")
    mm = MemoireManager(db_path=tmp_path / "memoire.json", kb=kb)
    m = mm.remember("Mon allergie aux arachides est sévère", categorie="fait", importance=5)
    res = mm.recall("allergie alimentaire", top_k=1)
    assert res and res[0]["id"] == m.id and res[0]["mode"] == "semantique"
    ctx = mm.context_for("allergie alimentaire")
    assert "arachides" in ctx


# ---------------------------------------------------------------- sessions

def test_sessions_cycle_de_vie(tmp_path):
    from hermes_local.espaces.sessions import SessionManager, SessionError
    sm = SessionManager(sessions_dir=tmp_path / "sessions")
    s = sm.create(name="test")
    sm.append(s["id"], "user", "bonjour")
    sm.append(s["id"], "assistant", "salut !")
    msgs = sm.messages(s["id"])
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert sm.list()[0]["messages"] == 2
    assert sm.stats()["sessions"] == 1
    with pytest.raises(SessionError):
        sm.get("inconnu")
    with pytest.raises(SessionError):
        sm.append(s["id"], "pirate", "x")
    assert sm.delete(s["id"])
    assert sm.list() == []


# ---------------------------------------------------------------- agenda

def test_agenda_crud_et_ics_aller_retour(tmp_path):
    from hermes_local.espaces.agenda import AgendaManager
    am = AgendaManager(db_path=tmp_path / "agenda.json")
    futur = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d %H:%M")
    ev = am.add("Réunion, équipe", debut=futur, lieu="Salle A; étage 2")
    assert am.prochains(jours=7)[0].id == ev.id
    ics = am.export_ics(tmp_path / "out.ics")
    texte = ics.read_text(encoding="utf-8")
    assert "BEGIN:VCALENDAR" in texte and "SUMMARY:Réunion\\, équipe" in texte

    am2 = AgendaManager(db_path=tmp_path / "agenda2.json")
    n = am2.import_ics(ics)
    assert n == 1
    assert am2.list(inclure_passes=True)[0].titre == "Réunion, équipe"


def test_agenda_date_invalide(tmp_path):
    from hermes_local.espaces.agenda import AgendaManager
    from hermes_local.espaces.scheduler import SchedulerError
    am = AgendaManager(db_path=tmp_path / "agenda.json")
    with pytest.raises(SchedulerError):
        am.add("X", debut="pas une date")


# ---------------------------------------------------------------- projets / contacts

def test_projets_kanban_jalons_budget(tmp_path):
    from hermes_local.espaces.projets import ProjectManager
    pm = ProjectManager(db_path=tmp_path / "projets.json")
    p = pm.add("Site web", budget_prevu=5000)
    pm.add_task(p.id, "Maquette")
    pm.add_task(p.id, "Livrable", colonne="en_cours")
    pm.move_task(p.id, "Maquette", "fait")
    pm.add_jalon(p.id, "V1", echeance="2026-12-31")
    pm.jalon_fait(p.id, 0)
    pm.update(p.id, depense=1200.0)
    s = pm.stats(p.id)
    assert s["taches"]["fait"] == 1 and s["jalons_faits"] == 1 and s["reste"] == 3800.0


def test_contacts_crud_recherche(tmp_path):
    from hermes_local.espaces.contacts import ContactManager
    cm = ContactManager(db_path=tmp_path / "contacts.json")
    c = cm.add("Dupont", prenom="Jean", societe="Acme", email="j@acme.fr", tags=["client"])
    assert cm.search("acme")[0]["id"] == c.id
    assert cm.list(tag="client")[0].id == c.id
    cm.update(c.id, telephone="0612345678")
    assert cm.get(c.id).telephone == "0612345678"
    assert cm.delete(c.id)


# ---------------------------------------------------------------- NER / diff / relecture

def test_ner_regex():
    from hermes_local.knowledge.ner import extract_entities
    res = extract_entities(
        "Accord signé le 2026-03-10 pour 15 000 €, contact : jean@acme.fr, tél 06 12 34 56 78, "
        "voir https://exemple.fr/contrat", use_ia=False)
    assert "2026-03-10" in res["dates"]
    assert any("15" in m and "€" in m for m in res["montants"])
    assert "jean@acme.fr" in res["emails"]
    assert "06 12 34 56 78" in res["telephones"]
    assert "https://exemple.fr/contrat" in res["urls"]


def test_diff_textes():
    from hermes_local.knowledge.diff_docs import compare_texts
    res = compare_texts("ligne 1\nligne 2", "ligne 1\nligne 3", use_ia=False)
    assert res["nb_ajouts"] == 1 and res["nb_suppressions"] == 1
    assert "ligne 3" in res["ajouts"][0]


def test_relecture_sans_ia_retourne_texte(tmp_path, monkeypatch):
    import hermes_local.knowledge.relecture as relecture
    monkeypatch.setattr(relecture.ia_manager, "generate", lambda *a, **k: (None, "unavailable"))
    corrige, source = relecture.relire("Texte avec fotes.", niveau="orthographe")
    assert corrige == "Texte avec fotes." and source == "indisponible"
    with pytest.raises(ValueError):
        relecture.relire("x", niveau="inconnu")


# ---------------------------------------------------------------- vault / backup / crypto bytes

@pytest.mark.skipif(sys.platform == "win32", reason="chmod 0o600 non supporté par NTFS")
def test_vault_chiffre_au_repos(tmp_path):
    from hermes_local.securite.crypto import LocalCrypto
    from hermes_local.securite.vault import Vault
    crypto = LocalCrypto(key_file=tmp_path / ".master_key")
    v = Vault(db_path=tmp_path / "vault.json", crypto=crypto)
    e = v.add("GitHub", login="anthony", mot_de_passe="S3cret!")
    brut = (tmp_path / "vault.json").read_text(encoding="utf-8")
    assert "S3cret!" not in brut  # chiffré au repos
    assert stat.S_IMODE((tmp_path / "vault.json").stat().st_mode) == 0o600
    got = v.get(e["id"])
    assert got["secret"] == "S3cret!"
    assert "secret" not in v.list()[0]
    assert v.search("github")[0]["id"] == e["id"]


def test_backup_chiffre_et_restore(tmp_path):
    from hermes_local.securite.backup import backup, restore, list_backups
    src = tmp_path / "base"
    (src / "sous").mkdir(parents=True)
    (src / "a.txt").write_text("contenu secret", encoding="utf-8")
    (src / "sous" / "b.bin").write_bytes(b"\x00\x01\x02binary")
    res = backup(src=src, dest=tmp_path / "bk", crypto=__import__("hermes_local.securite.crypto", fromlist=["*"]).LocalCrypto(key_file=tmp_path / ".mk"))
    assert res["fichiers"] == 2
    assert "contenu secret" not in (tmp_path / "bk" / "a.txt").read_text(encoding="ascii", errors="ignore")
    out = restore(tmp_path / "bk", target=tmp_path / "restaure",
                  crypto=__import__("hermes_local.securite.crypto", fromlist=["*"]).LocalCrypto(key_file=tmp_path / ".mk"))
    assert out["restaures"] == 2 and not out["erreurs"]
    assert (tmp_path / "restaure" / "a.txt").read_text(encoding="utf-8") == "contenu secret"
    assert (tmp_path / "restaure" / "sous" / "b.bin").read_bytes() == b"\x00\x01\x02binary"
    assert list_backups(tmp_path)[0]["fichiers"] == 2


def test_crypto_bytes_roundtrip(tmp_path):
    from hermes_local.securite.crypto import LocalCrypto, CryptoError
    c = LocalCrypto(key_file=tmp_path / ".mk")
    data = bytes(range(256))
    assert c.decrypt_bytes(c.encrypt_bytes(data)) == data
    c2 = LocalCrypto(key_file=tmp_path / ".mk2", password="mdp")
    token = c2.encrypt_bytes(data, password="mdp")
    assert c2.decrypt_bytes(token, password="mdp") == data
    with pytest.raises(CryptoError):
        c2.decrypt_bytes(token, password="mauvais")


# ---------------------------------------------------------------- finances / habitudes / journal

def test_finances_stats_et_csv(tmp_path):
    from hermes_local.espaces.finances import Finances
    f = Finances(db_path=tmp_path / "fin.json")
    f.add(date_str="2026-03-05", montant=-42.5, categorie="courses", description="Super")
    f.add(date_str="2026-03-01", montant=1500, categorie="salaire")
    f.set_budget("2026-03", 800)
    s = f.stats_mois("2026-03")
    assert s["depenses"] == 42.5 and s["recettes"] == 1500 and s["reste"] == 757.5
    csv = tmp_path / "export.csv"
    csv.write_text("date;montant;categorie;description\n2026-03-07;-10;transport;bus\n", encoding="utf-8")
    assert f.import_csv(csv) == 1
    assert f.list(mois="2026-03")[0].categorie in ("courses", "transport")


def test_habitudes_streak_et_journal_chiffre(tmp_path):
    from hermes_local.securite.crypto import LocalCrypto
    from hermes_local.espaces.habitudes import Habitudes, journal_ecrire, journal_lire, journal_list
    h = Habitudes(db_path=tmp_path / "hab.json")
    hab = h.add("Lecture", frequence="quotidien")
    h.check(hab.id, date_str=date.today().isoformat())
    h.check(hab.id, date_str=(date.today() - timedelta(days=1)).isoformat())
    assert h.streak(hab.id) == 2
    assert h.stats()["habitudes"][0]["taux"] == 1.0

    crypto = LocalCrypto(key_file=tmp_path / ".mk")
    jdir = tmp_path / "journal"
    enc = journal_ecrire("Pensée privée", date_str="2026-03-01", journal_dir=jdir, crypto=crypto)
    assert enc.name == "2026-03-01.txt.enc"
    assert not (jdir / "2026-03-01.txt").exists()  # clair supprimé
    assert "Pensée privée" not in enc.read_text(encoding="ascii")
    assert journal_lire(enc, crypto=crypto) == "Pensée privée"
    assert journal_list(jdir) == ["2026-03-01.txt"]


# ---------------------------------------------------------------- scheduler / skills / sandbox

def test_scheduler_rappel_et_echeances(tmp_path):
    from hermes_local.espaces.scheduler import Scheduler
    from hermes_local.espaces.taches import TaskManager
    tdb = tmp_path / "taches.json"
    tm = TaskManager(db_path=tdb)
    tm.add("Rapport", echeance=(date.today() + timedelta(days=1)).isoformat())
    sc = Scheduler(jobs_file=tmp_path / "jobs.json",
                   notifications_file=tmp_path / "notifs.jsonl",
                   taches_db=tdb)
    sc.add_rappel((datetime.now() - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M"), "test rappel")
    job = sc.add_echeances(horizon_heures=48)
    notifs = sc.run_due()
    titres = [n["titre"] for n in notifs]
    assert "Rappel" in titres and "Échéance proche" in titres
    assert sc.notifications()
    assert sc.rm(job["id"])


def test_skills_liste_et_run_readonly():
    from hermes_local.espaces.skills import list_skills, run_skill, SkillsError
    noms = [s["nom"] for s in list_skills(inclure_write=False)]
    assert "kb_search" in noms and "taches_add" not in noms
    with pytest.raises(SkillsError):
        run_skill("taches_add", {"titre": "x"}, allow_write=False)
    with pytest.raises(SkillsError):
        run_skill("inconnu", {})


def test_sandbox_exec_et_timeout_et_reseau_bloque(tmp_path):
    from hermes_local.securite.sandbox import run_code
    res = run_code("print(6*7)")
    assert res["ok"] and "42" in res["stdout"]
    res = run_code("import socket\nsocket.socket()", allow_network=False)
    assert not res["ok"] and "désactivé" in res["stderr"]
    res = run_code("import time; time.sleep(5)", timeout=1)
    assert res["timeout_atteint"]
    res = run_code("raise ValueError('boom')")
    assert not res["ok"] and "boom" in res["stderr"]


# ---------------------------------------------------------------- recherche / imports / mails / web / veille

def test_recherche_unifiee_keyword(tmp_path, monkeypatch):
    import hermes_local.espaces.taches as taches_mod
    import hermes_local.espaces.agenda as agenda_mod
    from hermes_local.espaces.taches import TaskManager
    from hermes_local.espaces.agenda import AgendaManager
    from datetime import datetime as dt
    tdb = tmp_path / "t.json"
    adb = tmp_path / "a.json"
    monkeypatch.setattr(taches_mod, "DEFAULT_DB", tdb)
    monkeypatch.setattr(agenda_mod, "DEFAULT_FILE", adb)
    monkeypatch.setattr("hermes_local.knowledge.recherche.Config.PRIVE_NOTES_DIR", tmp_path / "inexistant")
    monkeypatch.setattr("hermes_local.knowledge.recherche.Config.PRO_NOTES_DIR", tmp_path / "inexistant")
    TaskManager(db_path=tdb).add("Préparer la réunion client", tags=["reunion"])
    AgendaManager(db_path=adb).add("Réunion client",
                                   debut=(dt.now() + timedelta(days=2)).strftime("%Y-%m-%d %H:%M"))
    from hermes_local.knowledge.recherche import RechercheUnifiee
    res = RechercheUnifiee().search("réunion client")
    sources = {r["source"] for r in res}
    assert "taches" in sources and "agenda" in sources


def test_imports_todoist_et_csv(tmp_path):
    from hermes_local.knowledge.imports import import_todoist_json, import_csv_taches
    from hermes_local.espaces.taches import TaskManager
    tm = TaskManager(db_path=tmp_path / "t.json")
    todoist = tmp_path / "todoist.json"
    todoist.write_text(json.dumps({"items": [
        {"content": "Appeler le client", "due": {"date": "2026-03-15"}, "priority": 4},
        {"content": "Envoyer devis", "priority": 1},
    ]}), encoding="utf-8")
    creees = import_todoist_json(todoist, task_manager=tm)
    assert len(creees) == 2
    assert creees[0].echeance == "2026-03-15" and creees[0].priorite.value == "haute"
    csv = tmp_path / "taches.csv"
    csv.write_text("titre;echeance;priorite;tags\nLire le contrat;;haute;pro\n", encoding="utf-8")
    assert len(import_csv_taches(csv, task_manager=tm)) == 1


def test_mail_eml(tmp_path):
    from hermes_local.knowledge.mails import lire_eml, resumer_mail
    msg = EmailMessage()
    msg["Subject"] = "Contrat v2"
    msg["From"] = "client@acme.fr"
    msg["To"] = "moi@exemple.fr"
    msg["Date"] = "Wed, 10 Mar 2026 09:00:00 +0100"
    msg.set_content("Voici la version 2 du contrat. Merci de la relire avant vendredi.")
    eml = tmp_path / "mail.eml"
    eml.write_bytes(msg.as_bytes())
    infos = lire_eml(eml)
    assert infos["sujet"] == "Contrat v2" and "version 2" in infos["corps"]
    import hermes_local.knowledge.mails as mails
    mails.ia_manager.generate = lambda *a, **k: ("Résumé IA indisponible en test", "unavailable")
    res = resumer_mail(eml, extraire_actions=False)
    assert res["sujet"] == "Contrat v2"


def test_web_local_only_et_html_to_text():
    from hermes_local.interfaces.web import fetch_url, search_web, html_to_text
    with pytest.raises(ValueError):
        fetch_url("https://exemple.fr", local_only=True)
    with pytest.raises(ValueError):
        search_web("test", local_only=True)
    with pytest.raises(ValueError):
        fetch_url("pas-une-url")
    texte = html_to_text("<html><body><h1>Titre</h1><p>Bonjour <b>monde</b></p><script>x()</script></body></html>")
    assert "Bonjour" in texte and "monde" in texte and "x()" not in texte


def test_veille_signets_sans_reseau(tmp_path):
    from hermes_local.espaces.veille import Veille
    v = Veille(db_path=tmp_path / "signets.json")
    s = v.ajouter_signet("https://exemple.fr/article", titre="Article test",
                         resumer=False)
    assert v.list()[0]["id"] == s["id"]
    assert v.list(tag="x") == []
    assert v.supprimer(s["id"])


# ---------------------------------------------------------------- génération docs / dashboard

def test_generation_template():
    from hermes_local.knowledge.generation_docs import render_template, list_templates, _vars_from_option
    assert "mail_pro" in list_templates()
    texte = render_template("mail_pro", **_vars_from_option("destinataire=Jean,corps=Salut,signature= Moi"))
    assert "Bonjour Jean," in texte and "Salut" in texte
    with pytest.raises(ValueError):
        render_template("inconnu")


def test_dashboard_metrics_et_rapport(tmp_path, monkeypatch):
    import hermes_local.espaces.dashboard as dashboard
    import hermes_local.espaces.taches as taches_mod
    from hermes_local.espaces.taches import TaskManager
    monkeypatch.setattr(dashboard.Config, "CACHE_DB", tmp_path / "nope.db")
    monkeypatch.setattr(taches_mod, "DEFAULT_DB", tmp_path / "taches" / "taches.json")
    TaskManager().add("Une tâche")
    m = dashboard.metrics()
    assert m["taches"]["total"] == 1
    rapport = dashboard.rapport_hebdo()
    assert "Rapport Hermes Local" in rapport and "Tâches" in rapport
