"""Tests du module hermes_local.systeme.ressources (CPU/RAM/disque, profil machine).

Aucun besoin de psutil ni de matériel spécifique : les fonctions pures prennent
un `snap` fictif en paramètre.
"""
from hermes_local.core.config import Config
from hermes_local.systeme import ressources
from hermes_local.systeme.ressources import (
    choisir_modele,
    disque_info,
    profil_machine,
    ram_libre_go,
    ram_totale_go,
    recommandations,
    snapshot,
)

GO = 1024 ** 3


def _snap(ram_go=None, coeurs=8, libre_go=None):
    ram = None
    if ram_go is not None:
        ram = {
            "total_octets": int(ram_go * GO),
            "disponible_octets": int((libre_go if libre_go is not None else ram_go) * GO),
            "pourcent_utilise": 0.0,
        }
    return {
        "plateforme": "TestOS",
        "cpu": {"coeurs": coeurs, "charge": None, "pourcent": None},
        "ram": ram,
        "disque": {"chemin": "/", "total_octets": 100 * GO, "libre_octets": 50 * GO,
                   "pourcent_utilise": 50.0},
        "psutil": False,
    }


def test_snapshot_structure():
    s = snapshot()
    assert set(s) >= {"plateforme", "cpu", "ram", "disque", "psutil"}
    assert s["cpu"]["coeurs"] >= 1
    assert s["disque"]["total_octets"] > 0


def test_disque_info_tmp(tmp_path):
    d = disque_info(str(tmp_path))
    assert d["total_octets"] > 0 and d["libre_octets"] > 0
    assert d["chemin"] == str(tmp_path)


def test_profil_confort():
    assert profil_machine(_snap(ram_go=64, coeurs=16)) == "confort"


def test_profil_standard():
    assert profil_machine(_snap(ram_go=16, coeurs=4)) == "standard"


def test_profil_leger():
    assert profil_machine(_snap(ram_go=8, coeurs=2)) == "leger"


def test_profil_sans_ram_repli_cpu():
    assert profil_machine(_snap(ram_go=None, coeurs=8)) == "standard"
    assert profil_machine(_snap(ram_go=None, coeurs=2)) == "leger"


def test_ram_go_helpers():
    s = _snap(ram_go=32, coeurs=8, libre_go=3.5)
    assert ram_totale_go(s) == 32.0
    assert ram_libre_go(s) == 3.5


def test_choisir_modele_profil_leger():
    s = _snap(ram_go=8, coeurs=2, libre_go=8)
    assert choisir_modele(snap=s) == Config.MODELE_GENERATION_LEGER
    assert choisir_modele(prefere="qwen3.5:2b", snap=s) == Config.MODELE_GENERATION_LEGER


def test_choisir_modele_ram_libre_faible():
    s = _snap(ram_go=64, coeurs=16, libre_go=1.0)  # profil confort mais RAM libre faible
    assert choisir_modele(snap=s) == Config.MODELE_GENERATION_LEGER


def test_choisir_modele_confort():
    s = _snap(ram_go=64, coeurs=16, libre_go=32)
    assert choisir_modele(prefere="mon-modele", snap=s) == "mon-modele"
    assert choisir_modele(snap=s) == Config.MODELE_GENERATION_CONFORT


def test_recommandations_structure():
    rec = recommandations(_snap(ram_go=64, coeurs=16, libre_go=32))
    assert rec["profil"] == "confort"
    assert rec["modele_generation"] == Config.MODELE_GENERATION_CONFORT
    assert rec["ocr_apercu_max_pages"] == Config.OCR_PREVIEW_MAX_PAGES
    assert rec["workers_max"] == 8
    assert rec["ram_totale_go"] == 64.0
    assert rec["conseils"] and isinstance(rec["conseils"], list)


def test_recommandations_ram_faible_reduit_ocr():
    rec = recommandations(_snap(ram_go=16, coeurs=4, libre_go=1.0))
    assert rec["modele_generation"] == Config.MODELE_GENERATION_LEGER
    assert rec["ocr_apercu_max_pages"] < Config.OCR_PREVIEW_MAX_PAGES
    assert any("RAM libre faible" in c for c in rec["conseils"])


def test_recommandations_disque_plein():
    s = _snap(ram_go=64, coeurs=16, libre_go=32)
    s["disque"]["libre_octets"] = int(2 * GO)
    rec = recommandations(s)
    assert rec["disque_libre_go"] == 2.0
    assert any("Disque presque plein" in c for c in rec["conseils"])


def test_ram_info_retourne_dict_ou_none():
    ram = ressources.ram_info()
    assert ram is None or {"total_octets", "disponible_octets"} <= set(ram)


def test_saturation_persistante_apres_controles_consecutifs(tmp_path):
    from hermes_local.systeme.ressources import saturation_persistante

    histo = tmp_path / "saturation.json"
    sature = _snap(ram_go=16, coeurs=4, libre_go=1.0)
    for _ in range(Config.SATURATION_CONSECUTIFS_MIN):
        r = saturation_persistante(snap=sature, chemin=histo, enregistrer=True)
    assert r["sature"] is True
    assert r["consecutifs"] == Config.SATURATION_CONSECUTIFS_MIN
    assert r["permanente"] is True


def test_saturation_interrompue_non_permanente(tmp_path):
    from hermes_local.systeme.ressources import saturation_persistante

    histo = tmp_path / "saturation.json"
    sature = _snap(ram_go=16, coeurs=4, libre_go=1.0)
    ok = _snap(ram_go=32, coeurs=8, libre_go=16)
    for _ in range(Config.SATURATION_CONSECUTIFS_MIN - 1):
        saturation_persistante(snap=sature, chemin=histo, enregistrer=True)
    r = saturation_persistante(snap=ok, chemin=histo, enregistrer=True)
    assert r["sature"] is False
    assert r["consecutifs"] == 0
    assert r["permanente"] is False


def test_saturation_snap_fictif_sans_enregistrement(tmp_path):
    from hermes_local.systeme.ressources import saturation_persistante

    histo = tmp_path / "saturation.json"
    sature = _snap(ram_go=16, coeurs=4, libre_go=1.0)
    r = saturation_persistante(snap=sature, chemin=histo)
    assert r["permanente"] is False
    assert not histo.exists()


def test_recommandations_propose_modele_leger_si_saturation_permanente(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "SATURATION_HISTOIRE_FICHIER", tmp_path / "saturation.json")
    sature = _snap(ram_go=16, coeurs=4, libre_go=1.0)
    monkeypatch.setattr(ressources, "snapshot", lambda: sature)
    rec = None
    for _ in range(Config.SATURATION_CONSECUTIFS_MIN):
        rec = recommandations()
    assert rec["saturation"]["permanente"] is True
    assert any("Saturation permanente" in c and Config.MODELE_GENERATION_LEGER in c for c in rec["conseils"])


def test_recommandations_inclut_saturation():
    rec = recommandations(_snap(ram_go=32, coeurs=8, libre_go=16))
    assert {"sature", "consecutifs", "permanente"} <= set(rec["saturation"])


def test_scheduler_surveillance_notifie_une_fois_par_episode(tmp_path, monkeypatch):
    from datetime import datetime, timedelta

    from hermes_local.espaces.scheduler import Scheduler
    from hermes_local.systeme import ressources as res_mod

    sature = {"sature": True, "consecutifs": 5,
              "seuil_consecutifs": Config.SATURATION_CONSECUTIFS_MIN, "permanente": True}
    ok = {"sature": False, "consecutifs": 0,
          "seuil_consecutifs": Config.SATURATION_CONSECUTIFS_MIN, "permanente": False}
    etat = {"sat": sature}
    monkeypatch.setattr(res_mod, "saturation_persistante", lambda: etat["sat"])

    sched = Scheduler(jobs_file=tmp_path / "jobs.json")
    sched.add_recurrent("horaire", "surveillance_ressources", {})
    t0 = datetime(2026, 1, 1, 10, 0, 0)
    # premier contrôle : saturation permanente -> notification
    notifs = sched.run_due(now=t0)
    assert len(notifs) == 1 and "Saturation permanente" in notifs[0]["titre"]
    assert Config.MODELE_GENERATION_LEGER in notifs[0]["message"]
    # contrôle suivant (t0+1h) : épisode déjà notifié, pas de nouvelle notification
    assert sched.run_due(now=t0 + timedelta(hours=1)) == []
    # retour à la normale : drapeau réarmé
    etat["sat"] = ok
    assert sched.run_due(now=t0 + timedelta(hours=2)) == []
    # nouvel épisode de saturation permanente -> nouvelle notification
    etat["sat"] = sature
    notifs = sched.run_due(now=t0 + timedelta(hours=3))
    assert len(notifs) == 1


def test_scheduler_frequence_horaire(tmp_path):
    from datetime import datetime, timedelta

    from hermes_local.espaces.scheduler import Scheduler

    sched = Scheduler(jobs_file=tmp_path / "jobs.json")
    job = sched.add_recurrent("horaire", "surveillance_ressources", {})
    assert job["frequence"] == "horaire"
    now = datetime.now()
    sched.run_due(now=now)
    # pas avant une heure
    assert sched.run_due(now=now + timedelta(minutes=30)) == []
    # après une heure : contrôle exécuté (aucune notification si pas saturé)
    assert sched.run_due(now=now + timedelta(hours=1, minutes=1)) == []


def test_modele_conseille_par_profil():
    from hermes_local.systeme.ressources import modele_conseille
    mc = modele_conseille(snap=_snap(ram_go=8, coeurs=2))
    assert mc["profil"] == "leger" and mc["modele"] == Config.MODELE_GENERATION_LEGER
    mc = modele_conseille(snap=_snap(ram_go=16, coeurs=4))
    assert mc["profil"] == "standard" and mc["modele"] == Config.DEFAULT_MODELS["generation"]
    mc = modele_conseille(snap=_snap(ram_go=32, coeurs=8))
    assert mc["profil"] == "confort" and mc["modele"] == Config.MODELE_GENERATION_CONFORT
    assert mc["commande"] == f"ollama pull {Config.MODELE_GENERATION_CONFORT}"


def test_choisir_modele_confort_defaut():
    s = _snap(ram_go=64, coeurs=16, libre_go=32)
    assert choisir_modele(snap=s) == Config.MODELE_GENERATION_CONFORT