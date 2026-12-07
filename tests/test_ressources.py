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
    # profil léger SANS pression RAM : le catalogue vivant décide
    # (cohérent avec `cli.py ressources modele`) ; budget = min(6, 3.2) - 1 (marge)
    # = 2.2 Go de RAM estimée -> taille <= 2.2/1.3 = 1.69 Go -> qwen3.5:0.8b (qualité 2)
    s = _snap(ram_go=8, coeurs=2, libre_go=8)
    assert choisir_modele(snap=s) == "qwen3.5:0.8b"
    assert choisir_modele(prefere="qwen3.5:2b", snap=s) == "qwen3.5:2b"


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


def test_scheduler_frequence_horaire(tmp_path, monkeypatch):
    from datetime import datetime, timedelta

    from hermes_local.espaces.scheduler import Scheduler
    # isole du load machine (flake sous xdist) : jamais de saturation pendant le test
    monkeypatch.setattr("hermes_local.systeme.ressources.saturation_persistante",
                        lambda *a, **k: {"sature": False})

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
    """Le catalogue vivant drive la proposition (env non défini)."""
    from hermes_local.systeme.ressources import modele_conseille
    mc = modele_conseille(snap=_snap(ram_go=8, coeurs=2))
    assert mc["profil"] == "leger" and mc["source"] == "catalogue vivant"
    # budget min(0.75*8, 0.4*8) - marge 1 = 2.2 Go ; filtre sur RAM estimée
    # (taille x 1.3) -> taille <= 1.69 Go -> qwen3.5:0.8b (qualité 2, 1.32 Go)
    assert mc["modele"] == "qwen3.5:0.8b"
    mc = modele_conseille(snap=_snap(ram_go=16, coeurs=4))
    assert mc["profil"] == "standard"
    # budget min(12, 6.4) - 1 = 5.4 Go -> taille <= 4.15 Go -> qwen3.5:4b (qualité 4, 3.32 Go)
    assert mc["modele"] == "qwen3.5:4b"
    mc = modele_conseille(snap=_snap(ram_go=32, coeurs=8))
    assert mc["profil"] == "confort"
    # budget min(24, 12.8) - 1 = 11.8 Go -> taille <= 9.08 Go -> qwen3.5:9b (qualité 5, 6.55 Go)
    assert mc["modele"] == Config.MODELE_GENERATION_CONFORT
    assert mc["commande"] == f"ollama pull {Config.MODELE_GENERATION_CONFORT}"


def test_modele_conseille_surcharge_env(monkeypatch):
    from hermes_local.systeme.ressources import modele_conseille
    monkeypatch.setenv("HERMES_MODELE_GENERATION_LEGER", "mon-modele-leger")
    mc = modele_conseille(snap=_snap(ram_go=8, coeurs=2))
    assert mc["modele"] == "mon-modele-leger" and mc["source"] == "surcharge env"


def test_modele_conseille_repli_catalogue_vide(tmp_path, monkeypatch):
    from hermes_local.systeme import ressources as res_mod
    from hermes_local.systeme.ressources import modele_conseille
    monkeypatch.setattr(res_mod.Config, "CATALOGUE_MODELES_FICHIER", tmp_path / "inexistant.json")
    monkeypatch.setattr("hermes_local.systeme.catalogue_modeles.charger_catalogue", lambda chemin=None: [])
    mc = modele_conseille(snap=_snap(ram_go=16, coeurs=4))
    assert mc["source"] == "repli config" and mc["modele"] == Config.DEFAULT_MODELS["generation"]


def test_choisir_modele_confort_defaut():
    s = _snap(ram_go=64, coeurs=16, libre_go=32)
    assert choisir_modele(snap=s) == Config.MODELE_GENERATION_CONFORT

def test_catalogue_meilleur_modele_budget_et_tri():
    from hermes_local.systeme.catalogue_modeles import meilleur_modele
    # budget serré explicite (2 Go) : seuls les petits modèles passent,
    # la qualité décide (qwen3.5:0.8b, qualité 2, RAM estimée 1.72 Go)
    r = meilleur_modele(snap=_snap(ram_go=4, coeurs=2, libre_go=4), budget_go=2.0)
    assert r["nom"] == "qwen3.5:0.8b"
    # à qualité égale, le plus léger gagne (réactivité)
    cat = [
        {"nom": "lourd:7b", "role": "generation", "taille_go": 5.0, "qualite": 3, "actif": True},
        {"nom": "reactif:3b", "role": "generation", "taille_go": 2.0, "qualite": 3, "actif": True},
    ]
    import hermes_local.systeme.catalogue_modeles as cm
    import hermes_local.systeme.ressources as res_mod
    orig = cm.charger_catalogue
    cm.charger_catalogue = lambda chemin=None: cat
    try:
        r = meilleur_modele(snap=_snap(ram_go=16, coeurs=4, libre_go=16))
        assert r["nom"] == "reactif:3b"
    finally:
        cm.charger_catalogue = orig


def test_catalogue_actualiser_absents(tmp_path, monkeypatch):
    import hermes_local.systeme.catalogue_modeles as cm
    monkeypatch.setattr(cm.Config, "CATALOGUE_MODELES_FICHIER", tmp_path / "cat.json")
    monkeypatch.setattr(cm, "taille_reelle", lambda nom, timeout=15: 2.5 if nom == "qwen3.5:2b" else None)
    res = cm.actualiser_catalogue()
    assert res["verifies"] >= 1 and "qwen3.5:2b" not in res["absents"]
    assert "bge-m3" in res["absents"]
    # le cache local est écrit et relu, les absents sont désactivés
    modeles = cm.charger_catalogue()
    par_nom = {m["nom"]: m for m in modeles}
    assert par_nom["qwen3.5:2b"]["actif"] is True and par_nom["qwen3.5:2b"]["taille_go"] == 2.5
    assert par_nom["bge-m3"]["actif"] is False


def test_catalogue_renouvellement_decouverte(tmp_path, monkeypatch):
    import hermes_local.systeme.catalogue_modeles as cm

    monkeypatch.setattr(cm.Config, "CATALOGUE_FAMILLES_SUIVIES", ["qwen"])
    monkeypatch.setattr(cm.Config, "CATALOGUE_MODELES_FICHIER", tmp_path / "cat.json")
    # bibliothèque : qwen10 existe désormais, qwen3.5 toujours
    monkeypatch.setattr(cm, "familles_disponibles",
                       lambda timeout=15: ["qwen3.5", "qwen10", "codeqwen", "bge-m3"])
    # tags : qwen10 expose 2b/4b ; codeqwen (préfixe non suivi) ignoré
    monkeypatch.setattr(cm, "tags_disponibles",
                        lambda fam, timeout=15: {"qwen10": ["2b", "4b", "4b-q8_0", "latest"],
                                                 "qwen3.5": ["2b"], "codeqwen": ["7b"],
                                                 "bge-m3": ["latest"]}[fam])
    tailles = {"qwen10:2b": 2.0, "qwen10:4b": 4.0, "qwen3.5:2b": 2.68,
               "qwen2.5:1.5b-instruct-q4_K_M": 0.99, "glm-ocr": 2.66, "bge-m3": 1.16}
    # les autres modèles (absents de tailles) -> introuvables au registre
    monkeypatch.setattr(cm, "taille_reelle", lambda nom, timeout=15: tailles.get(nom))
    res = cm.renouveler_catalogue()
    assert "qwen10:2b" in res["ajoutes"] and "qwen10:4b" in res["ajoutes"]
    assert not any(a.startswith("codeqwen") for a in res["ajoutes"])
    assert not any(a.startswith("bge-m3:") for a in res["ajoutes"])
    # score heuristique par taille : 2b -> 2, 4b -> 3
    par_nom = {m["nom"]: m for m in cm.charger_catalogue()}
    assert par_nom["qwen10:2b"]["qualite"] == 2 and par_nom["qwen10:2b"]["source"] == "decouverte"
    assert par_nom["qwen10:4b"]["qualite"] == 3
    # disparus désactivés, existants conservés avec score curé
    assert par_nom["qwen3.5:2b"]["qualite"] == 3 and par_nom["qwen3.5:2b"]["actif"] is True
    introuvables = [n for n, m in par_nom.items() if m["actif"] is False]
    assert any("mistral" in n for n in introuvables)


def test_catalogue_suit_famille():
    from hermes_local.systeme.catalogue_modeles import _suit_famille
    prefixes = ["qwen", "mistral"]
    assert _suit_famille("qwen", prefixes)
    assert _suit_famille("qwen3.5", prefixes)
    assert _suit_famille("qwen10", prefixes)
    assert not _suit_famille("codeqwen", prefixes)
    assert not _suit_famille("mistral-nemo", prefixes)  # suffixe pas un chiffre


def test_catalogue_renouvellement_exclusions_et_taille(tmp_path, monkeypatch):
    import hermes_local.systeme.catalogue_modeles as cm

    monkeypatch.setattr(cm.Config, "CATALOGUE_FAMILLES_SUIVIES", ["qwen", "llama"])
    monkeypatch.setattr(cm.Config, "CATALOGUE_TAILLE_MAX_GO", 20.0)
    monkeypatch.setattr(cm.Config, "CATALOGUE_MODELES_FICHIER", tmp_path / "cat.json")
    monkeypatch.setattr(cm, "familles_disponibles",
                        lambda timeout=15: ["qwen10", "qwen10-coder", "qwen10-vl", "llama2-uncensored"])
    monkeypatch.setattr(cm, "tags_disponibles",
                        lambda fam, timeout=15: {"qwen10": ["2b", "100b"],
                                                 "qwen10-coder": ["7b"],
                                                 "qwen10-vl": ["8b"],
                                                 "llama2-uncensored": ["7b"]}[fam])
    tailles = {"qwen10:2b": 2.0, "qwen10:100b": 60.0, "qwen10-coder:7b": 4.0,
               "qwen10-vl:8b": 5.0, "llama2-uncensored:7b": 4.0}
    monkeypatch.setattr(cm, "taille_reelle", lambda nom, timeout=15: tailles.get(nom))
    res = cm.renouveler_catalogue()
    assert res["ajoutes"] == ["qwen10:2b"]  # coder/vl exclus, 100b trop gros


def test_bench_modele_mesures(tmp_path, monkeypatch):
    import hermes_local.systeme.benchmark as bm

    class _Resp:
        status_code = 200
        def json(self):
            return {"eval_count": 50, "eval_duration": 5_000_000_000,
                    "load_duration": 2_000_000_000}
    monkeypatch.setattr(bm.requests, "post", lambda *a, **k: _Resp())
    monkeypatch.setattr(bm.requests, "get",
                        lambda *a, **k: type("R", (), {"status_code": 200, "json": lambda s: {"models": [{"name": "m:2b", "size": 3_500_000_000}]}})())
    res = bm.bench_modele("m:2b")
    assert res["tok_s"] == 10.0 and res["chargement_s"] == 2.0
    assert bm._ram_modele("m:2b") == 3.5


def test_bench_catalogue_ecrit_cache(tmp_path, monkeypatch):
    import hermes_local.systeme.benchmark as bm

    chemin = tmp_path / "bench.json"
    monkeypatch.setattr(bm, "bench_modele",
                        lambda nom, host=None, max_tokens=128, timeout=120:
                        {"tok_s": 12.5, "tokens": 50, "chargement_s": 1.0, "ram_go": None}
                        if nom == "qwen3.5:2b" else None)
    monkeypatch.setattr(bm, "_ram_modele", lambda nom, host=None: 3.4)
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.is_available", lambda self: True)
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.list_models",
                        lambda self: ["qwen3.5:2b", "qwen3.5:4b"])
    res = bm.bench_catalogue(chemin=chemin)
    assert "qwen3.5:2b" in res["resultats"] and "qwen3.5:4b" in res["ignores"]
    cache = bm.charger_bench(chemin)
    assert cache["qwen3.5:2b"]["tok_s"] == 12.5 and cache["qwen3.5:2b"]["ram_go"] == 3.4
    assert bm.perf_mesuree("qwen3.5:2b", chemin=chemin) == 12.5
    assert bm.perf_mesuree("jamais-benche", chemin=chemin) == 0


def test_meilleur_modele_prefere_perf_mesuree(tmp_path, monkeypatch):
    from hermes_local.systeme.catalogue_modeles import meilleur_modele

    cat = [
        {"nom": "a:2b", "role": "generation", "taille_go": 2.0, "qualite": 3, "actif": True},
        {"nom": "b:2b", "role": "generation", "taille_go": 2.0, "qualite": 3, "actif": True},
    ]
    import hermes_local.systeme.catalogue_modeles as cm
    import hermes_local.systeme.benchmark as bm
    monkeypatch.setattr(cm, "charger_catalogue", lambda chemin=None: cat)
    monkeypatch.setattr(bm, "charger_bench", lambda chemin=None: {"a:2b": {"tok_s": 5.0}})
    # à qualité égale, a:2b mesuré (5 tok/s) bat b:2b non mesuré
    r = meilleur_modele(snap=_snap(ram_go=16, coeurs=4, libre_go=16))
    assert r["nom"] == "a:2b" and r["perf_tok_s"] == 5.0
    assert "5.0 tok/s" in r["raison"]


def test_gpu_info_surcharge_env(monkeypatch):
    from hermes_local.systeme.ressources import gpu_info
    monkeypatch.setenv("HERMES_VRAM_GO", "12")
    g = gpu_info()
    assert g["type"] == "env" and g["vram_go"] == 12.0


def test_meilleur_modele_budget_vram():
    from hermes_local.systeme.catalogue_modeles import meilleur_modele
    s = _snap(ram_go=8, coeurs=4, libre_go=8)
    s["gpu"] = {"type": "nvidia", "vram_go": 12.0, "detail": "NVIDIA, 1 GPU"}
    # budget RAM = min(6, 3.2) - 1 = 2.2 ; VRAM = 12*0.9 = 10.8 -> budget 10.8
    # -> qwen3.5:9b (qualité 5, 6.55 Go, RAM estimée 8.5 Go <= 10.8) devient proposable
    r = meilleur_modele(snap=s)
    assert r["nom"] == "qwen3.5:9b" and r["budget_go"] == 10.8


def test_meilleur_modele_apple_garde_budget_ram():
    from hermes_local.systeme.catalogue_modeles import meilleur_modele
    s = _snap(ram_go=16, coeurs=4, libre_go=16)
    s["gpu"] = {"type": "apple_unifiee", "vram_go": 16.0, "detail": "Apple Silicon"}
    # mémoire unifiée : budget RAM inchangé (min(12, 6.4) - marge 1 = 5.4)
    r = meilleur_modele(snap=s)
    assert r["budget_go"] == 5.4 and r["nom"] == "qwen3.5:4b"


def test_recommandations_inclut_gpu():
    rec = recommandations(_snap(ram_go=32, coeurs=8, libre_go=16))
    assert "gpu" in rec and isinstance(rec["gpu"], dict)
    assert rec["gpu"].get("type") in ("cpu", "nvidia", "amd", "apple_unifiee", "env")


def test_basculer_modele_leger_deja_installe(monkeypatch):
    from hermes_local.systeme import ressources as res_mod
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.is_available", lambda self: True)
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.list_models",
                        lambda self: [Config.MODELE_GENERATION_LEGER])
    r = res_mod.basculer_modele_leger()
    assert r["action"] == "deja_installe" and "bascule automatique effective" in r["message"]


def test_basculer_modele_leger_telecharge(monkeypatch):
    from hermes_local.systeme import ressources as res_mod

    class _Resp:
        status_code = 200
        def json(self):
            return {"status": "success"}
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.is_available", lambda self: True)
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.list_models", lambda self: [])
    monkeypatch.setattr("requests.post", lambda *a, **k: _Resp())
    r = res_mod.basculer_modele_leger()
    assert r["action"] == "installe" and "téléchargé" in r["message"]


def test_basculer_modele_leger_ollama_ko(monkeypatch):
    from hermes_local.systeme import ressources as res_mod
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.is_available", lambda self: False)
    r = res_mod.basculer_modele_leger()
    assert r["action"] is None and "injoignable" in r["message"]


def test_scheduler_autopilote_active(monkeypatch, tmp_path):
    from datetime import datetime

    from hermes_local.espaces.scheduler import Scheduler
    from hermes_local.systeme import ressources as res_mod

    sature = {"sature": True, "consecutifs": 5,
              "seuil_consecutifs": Config.SATURATION_CONSECUTIFS_MIN, "permanente": True}
    monkeypatch.setattr(res_mod, "saturation_persistante", lambda: sature)
    monkeypatch.setattr(res_mod.Config, "AUTO_PILOTE", True)
    appels = []
    monkeypatch.setattr(res_mod, "basculer_modele_leger",
                        lambda: appels.append(1) or {"action": "installe",
                                                      "message": "X téléchargé : bascule effective."})
    sched = Scheduler(jobs_file=tmp_path / "jobs.json")
    sched.add_recurrent("horaire", "surveillance_ressources", {})
    notifs = sched.run_due(now=datetime(2026, 1, 1, 10, 0, 0))
    assert len(appels) == 1
    assert "Auto-pilote" in notifs[0]["message"] and "bascule effective" in notifs[0]["message"]


def test_scheduler_autopilote_desactive_suggere(monkeypatch, tmp_path):
    from datetime import datetime

    from hermes_local.espaces.scheduler import Scheduler
    from hermes_local.systeme import ressources as res_mod

    sature = {"sature": True, "consecutifs": 5,
              "seuil_consecutifs": Config.SATURATION_CONSECUTIFS_MIN, "permanente": True}
    monkeypatch.setattr(res_mod, "saturation_persistante", lambda: sature)
    monkeypatch.setattr(res_mod.Config, "AUTO_PILOTE", False)
    appels = []
    monkeypatch.setattr(res_mod, "basculer_modele_leger",
                        lambda: appels.append(1) or {"action": None, "message": "jamais"})
    sched = Scheduler(jobs_file=tmp_path / "jobs.json")
    sched.add_recurrent("horaire", "surveillance_ressources", {})
    notifs = sched.run_due(now=datetime(2026, 1, 1, 10, 0, 0))
    assert appels == []  # jamais appelé hors opt-in
    assert "HERMES_AUTO_PILOTE=1" in notifs[0]["message"]


def test_scores_live_mapping():
    from hermes_local.systeme.scores_live import repo_huggingface, score_depuis_downloads
    assert repo_huggingface("qwen3.5:2b") == "Qwen/Qwen3.5-2B"
    assert repo_huggingface("qwen10:4b") == "Qwen/Qwen10-4B"
    assert repo_huggingface("llama3.1:8b") == "meta-llama/Llama-3.1-8B-Instruct"
    assert repo_huggingface("gemma3:4b") == "google/gemma-3-4b-it"
    assert repo_huggingface("deepseek-r1:7b") == "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B"
    assert repo_huggingface("mistral:7b") == "mistralai/Mistral-7B-Instruct-v0.3"
    assert repo_huggingface("gpt-oss:20b") == "openai/gpt-oss-20b"
    assert repo_huggingface("inconnu:3b") is None
    assert score_depuis_downloads(4_697_454) == 5
    assert score_depuis_downloads(298_435) == 4
    assert score_depuis_downloads(15_000) == 3
    assert score_depuis_downloads(500) == 1


def test_scores_live_fetch(monkeypatch):
    from hermes_local.systeme import scores_live as sl

    class _Resp:
        status_code = 200
        def json(self):
            return {"downloads": 250_000, "likes": 100}
    monkeypatch.setattr(sl.requests, "get", lambda *a, **k: _Resp())
    r = sl.score_live("qwen3.5:2b")
    assert r["score"] == 4 and r["downloads"] == 250_000


def test_scores_live_echec_non_bloquant(monkeypatch):
    from hermes_local.systeme import scores_live as sl

    class _Resp:
        status_code = 404
        def json(self):
            return {}
    monkeypatch.setattr(sl.requests, "get", lambda *a, **k: _Resp())
    assert sl.score_live("qwen3.5:2b") is None
    assert sl.score_live("inconnu:3b") is None


def test_renouvellement_score_live(tmp_path, monkeypatch):
    import hermes_local.systeme.catalogue_modeles as cm
    from hermes_local.systeme import scores_live as sl

    monkeypatch.setattr(cm.Config, "CATALOGUE_FAMILLES_SUIVIES", ["qwen"])
    monkeypatch.setattr(cm.Config, "CATALOGUE_MODELES_FICHIER", tmp_path / "cat.json")
    monkeypatch.setattr(cm, "familles_disponibles", lambda timeout=15: ["qwen10"])
    monkeypatch.setattr(cm, "tags_disponibles", lambda fam, timeout=15: ["2b"])
    monkeypatch.setattr(cm, "taille_reelle", lambda nom, timeout=15: 2.0)
    # qwen10:2b très téléchargé -> score live 5 ; qwen3.5:2b échec -> heuristique
    monkeypatch.setattr(sl, "score_live",
                        lambda nom, timeout=15: {"score": 5, "downloads": 2_000_000, "repo": "Qwen/Qwen10-2B"}
                        if nom == "qwen10:2b" else None)
    res = cm.renouveler_catalogue()
    assert "qwen10:2b" in res["ajoutes"]
    par_nom = {m["nom"]: m for m in cm.charger_catalogue()}
    assert par_nom["qwen10:2b"]["qualite"] == 5
    assert "live" in par_nom["qwen10:2b"]["source_score"]
    # entrées curées : jamais de source_score ajouté
    assert "source_score" not in par_nom["qwen3.5:2b"]


def test_bench_modele_mediane_runs(monkeypatch):
    import hermes_local.systeme.benchmark as bm

    durees = [5_000_000_000, 2_500_000_000, 10_000_000_000]  # 10, 20, 5 tok/s
    it = iter(durees)

    class _Resp:
        status_code = 200
        def __init__(self, d):
            self._d = d
        def json(self):
            return {"eval_count": 50, "eval_duration": self._d,
                    "load_duration": 1_000_000_000}
    monkeypatch.setattr(bm.requests, "post", lambda *a, **k: _Resp(next(it)))
    res = bm.bench_modele("m:2b", runs=3)
    assert res["tok_s"] == 10.0 and res["runs"] == 3 and res["chargement_s"] == 1.0
    # tous les runs en échec -> None
    monkeypatch.setattr(bm.requests, "post",
                        lambda *a, **k: type("R", (), {"status_code": 500})())
    assert bm.bench_modele("m:2b", runs=2) is None


def test_bench_perime_et_infos(tmp_path):
    import json as _json
    from datetime import datetime, timedelta

    import hermes_local.systeme.benchmark as bm

    chemin = tmp_path / "bench.json"
    assert bm.bench_perime(chemin) is True  # pas de cache
    vieux = (datetime.now() - timedelta(days=30)).isoformat(timespec="seconds")
    chemin.write_text(_json.dumps({"date": vieux, "resultats": {}}), encoding="utf-8")
    assert bm.bench_perime(chemin) is True
    infos = bm.infos_bench(chemin)
    assert infos["perime"] is True and infos["age_jours"] >= 29
    recent = datetime.now().isoformat(timespec="seconds")
    chemin.write_text(_json.dumps({"date": recent, "resultats": {}}), encoding="utf-8")
    assert bm.bench_perime(chemin) is False
    assert bm.infos_bench(chemin)["perime"] is False


def test_meilleur_modele_marge_et_facteur_ram(monkeypatch):
    from hermes_local.systeme.catalogue_modeles import meilleur_modele, ram_runtime_estimee
    assert ram_runtime_estimee({"taille_go": 2.0}) == round(2.0 * Config.RAM_RUNTIME_FACTOR, 2)
    # sans marge ni facteur : ancien comportement (phi4-mini:3.8b sur 8 Go)
    monkeypatch.setattr(Config, "RAM_HEADROOM_GO", 0.0)
    monkeypatch.setattr(Config, "RAM_RUNTIME_FACTOR", 1.0)
    r = meilleur_modele(snap=_snap(ram_go=8, coeurs=2, libre_go=8))
    assert r["nom"] == "phi4-mini:3.8b" and r["budget_go"] == 3.2


def test_modele_pour_tache_routage():
    from hermes_local.systeme.ressources import modele_pour_tache
    leger = _snap(ram_go=8, coeurs=2, libre_go=8)
    r = modele_pour_tache("resume", snap=leger)
    assert r["modele"] == Config.MODELE_GENERATION_LEGER
    r = modele_pour_tache("redaction_longue", snap=leger)
    assert r["modele"] == "qwen3.5:0.8b"  # tâche exigeante -> meilleur modèle machine
    confort = _snap(ram_go=64, coeurs=16, libre_go=32)
    r = modele_pour_tache("resume", snap=confort)
    assert r["modele"] == Config.MODELE_GENERATION_CONFORT  # machine confortable : pas de dégradation


def test_draft_pour():
    from hermes_local.systeme.catalogue_modeles import draft_pour
    d = draft_pour("qwen3.5:9b")
    assert d["draft"] == "qwen3.5:0.8b"
    assert d["modelfile"] == "FROM qwen3.5:9b\nDRAFT qwen3.5:0.8b\n"
    assert "ollama create" in d["commande"]
    assert draft_pour("qwen2.5:1.5b-instruct-q4_K_M") is None


def test_gpu_vulkan_detecte(monkeypatch):
    from hermes_local.systeme import ressources as res_mod
    monkeypatch.delenv("HERMES_VRAM_GO", raising=False)

    def fake_run(cmd, **kw):
        if cmd[0] in ("nvidia-smi", "rocm-smi"):
            raise OSError("absent")
        if cmd[0] == "vulkaninfo":
            return type("R", (), {"returncode": 0,
                                  "stdout": "deviceName = Intel(R) UHD Graphics 620\napiVersion = 1.3.0"})()
        raise OSError("inconnu")
    monkeypatch.setattr(res_mod.subprocess, "run", fake_run)
    g = res_mod.gpu_info()
    assert g["type"] == "vulkan" and "Intel" in g["detail"] and g["vram_go"] is None


def test_gpu_windows_cim_detecte(monkeypatch):
    from hermes_local.systeme import ressources as res_mod
    monkeypatch.delenv("HERMES_VRAM_GO", raising=False)
    monkeypatch.setattr(res_mod.os, "name", "nt")

    def fake_run(cmd, **kw):
        if cmd[0] in ("nvidia-smi", "rocm-smi", "vulkaninfo"):
            raise OSError("absent")
        if cmd[0] == "powershell":
            return type("R", (), {"returncode": 0, "stdout":
                                  '[{"Name": "Intel UHD Graphics 630", "AdapterRAM": 8000000000}]'})()
        raise OSError("inconnu")
    monkeypatch.setattr(res_mod.subprocess, "run", fake_run)
    g = res_mod.gpu_info()
    assert g["type"] == "intel_igpu" and g["vram_go"] == 8.0 and "Intel" in g["detail"]


def test_ecrire_recommandation_config(tmp_path):
    from hermes_local.systeme.ressources import ecrire_recommandation_config
    cl = tmp_path / "config_local.py"
    cl.write_text("from config import Config\n\n# commentaire\n", encoding="utf-8")
    p = ecrire_recommandation_config("qwen2.5:1.5b-instruct-q4_K_M", chemin=cl)
    assert p == cl
    assert 'Config.MODELE_GENERATION_LEGER = "qwen2.5:1.5b-instruct-q4_K_M"' in cl.read_text(encoding="utf-8")
    # idempotent : une seconde écriture remplace la ligne sans la dupliquer
    ecrire_recommandation_config("autre:1b", chemin=cl)
    txt = cl.read_text(encoding="utf-8")
    assert txt.count("Config.MODELE_GENERATION_LEGER") == 1
    assert 'Config.MODELE_GENERATION_LEGER = "autre:1b"' in txt
    # fichier absent : jamais créé
    assert ecrire_recommandation_config("x:1b", chemin=tmp_path / "absent.py") is None
    assert not (tmp_path / "absent.py").exists()


def test_basculer_modele_leger_ecrit_config_si_opt_in(monkeypatch, tmp_path):
    from hermes_local.systeme import ressources as res_mod
    cl = tmp_path / "config_local.py"
    cl.write_text("from config import Config\n", encoding="utf-8")
    monkeypatch.setattr(res_mod.Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(res_mod.Config, "AUTO_PILOTE_CONFIG", True)
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.is_available", lambda self: True)
    monkeypatch.setattr("hermes_local.core.ia_local.OllamaClient.list_models",
                        lambda self: [Config.MODELE_GENERATION_LEGER])
    r = res_mod.basculer_modele_leger()
    assert r["action"] == "deja_installe" and "config_local.py" in r["message"]
    assert "Config.MODELE_GENERATION_LEGER" in cl.read_text(encoding="utf-8")
    # sans l'opt-in : aucune écriture
    cl.write_text("from config import Config\n", encoding="utf-8")
    monkeypatch.setattr(res_mod.Config, "AUTO_PILOTE_CONFIG", False)
    r = res_mod.basculer_modele_leger()
    assert "config_local.py" not in r["message"]
    assert "Config.MODELE_GENERATION_LEGER" not in cl.read_text(encoding="utf-8")


def test_recommandations_inclut_etat_bench(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "BENCH_MODELES_FICHIER", tmp_path / "bench.json")
    rec = recommandations(_snap(ram_go=32, coeurs=8, libre_go=16))
    assert rec["bench"]["perime"] is True and rec["bench"]["date"] is None
    assert any("benchmark" in c.lower() for c in rec["conseils"])
