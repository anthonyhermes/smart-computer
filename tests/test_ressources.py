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
    assert choisir_modele(prefere="qwen2.5:3b-instruct-q4_K_M", snap=s) == Config.MODELE_GENERATION_LEGER


def test_choisir_modele_ram_libre_faible():
    s = _snap(ram_go=64, coeurs=16, libre_go=1.0)  # profil confort mais RAM libre faible
    assert choisir_modele(snap=s) == Config.MODELE_GENERATION_LEGER


def test_choisir_modele_confort():
    s = _snap(ram_go=64, coeurs=16, libre_go=32)
    assert choisir_modele(prefere="mon-modele", snap=s) == "mon-modele"
    assert choisir_modele(snap=s) == Config.DEFAULT_MODELS["generation"]


def test_recommandations_structure():
    rec = recommandations(_snap(ram_go=64, coeurs=16, libre_go=32))
    assert rec["profil"] == "confort"
    assert rec["modele_generation"] == Config.DEFAULT_MODELS["generation"]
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
