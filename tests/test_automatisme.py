"""Tests du domaine automatisme (lot 9, chantier C24) : calculs déterministes 100 % local."""

import argparse
import json

import pytest

from hermes_local.espaces.automatisme import (
    AutomatismeError,
    asservissement_vitesse,
    capteur_4_20ma,
    convertir_registre,
    crc16_vers_octets,
    grafcet_etapes,
    lecture_schema,
    ma_de_valeur,
    modbus_crc16,
    modbus_liste_registres,
    pid_pas,
    pid_ziegler_nichols,
    valeur_vers_registres,
)


# --- 1. Capteur 4-20 mA -----------------------------------------------------


def test_capteur_12ma_milieu_echelle():
    # 12 mA = milieu de la boucle 4-20 mA -> milieu de l'étendue 0..100
    assert capteur_4_20ma(12.0, 0.0, 100.0) == pytest.approx(50.0)


def test_capteur_bornes():
    assert capteur_4_20ma(4.0, 0.0, 100.0) == pytest.approx(0.0)
    assert capteur_4_20ma(20.0, 0.0, 100.0) == pytest.approx(100.0)
    assert capteur_4_20ma(4.0, -10.0, 10.0) == pytest.approx(-10.0)
    # étendue inverse (ex : -50..50 °C)
    assert capteur_4_20ma(12.0, -50.0, 50.0) == pytest.approx(0.0)


def test_capteur_hors_plage():
    with pytest.raises(AutomatismeError):
        capteur_4_20ma(3.9, 0.0, 100.0)
    with pytest.raises(AutomatismeError):
        capteur_4_20ma(20.1, 0.0, 100.0)
    with pytest.raises(AutomatismeError):
        capteur_4_20ma(12.0, 100.0, 0.0)


def test_ma_de_valeur_inverse():
    assert ma_de_valeur(50.0, 0.0, 100.0) == pytest.approx(12.0)
    assert ma_de_valeur(0.0, 0.0, 100.0) == pytest.approx(4.0)
    assert ma_de_valeur(100.0, 0.0, 100.0) == pytest.approx(20.0)
    # aller-retour
    assert ma_de_valeur(capteur_4_20ma(15.5, -20.0, 80.0), -20.0, 80.0) == pytest.approx(15.5)
    with pytest.raises(AutomatismeError):
        ma_de_valeur(150.0, 0.0, 100.0)


# --- 2. PID ------------------------------------------------------------------


def test_ziegler_nichols_ku10_tu20():
    res = pid_ziegler_nichols(10.0, 20.0)
    assert res["kp"] == pytest.approx(6.0)
    assert res["ti"] == pytest.approx(40.0)
    assert res["td"] == pytest.approx(10.0)
    assert res["ki"] == pytest.approx(6.0 / 40.0)
    assert res["kd"] == pytest.approx(60.0)


def test_ziegler_nichols_invalide():
    with pytest.raises(AutomatismeError):
        pid_ziegler_nichols(0.0, 20.0)
    with pytest.raises(AutomatismeError):
        pid_ziegler_nichols(10.0, -1.0)


def test_pid_simulation_converge_premier_ordre():
    points = pid_pas(consigne=50.0, mesure=0.0, kp=2.0, ki=0.5, kd=0.5,
                     dt=0.05, t_max=60.0,
                     modele={"type": "premier_ordre", "gain": 2.0, "tau": 3.0})
    assert len(points) == 1201
    assert points[0]["t"] == 0.0
    final = points[-1]
    assert final["t"] == pytest.approx(60.0)
    assert abs(final["erreur"]) < 0.01  # convergence vers la consigne
    assert final["mesure"] == pytest.approx(50.0, abs=0.01)


def test_pid_simulation_converge_avec_gains_ziegler_nichols():
    zn = pid_ziegler_nichols(10.0, 20.0)
    points = pid_pas(10.0, 0.0, zn["kp"], zn["ki"], zn["kd"],
                     dt=0.005, t_max=200.0,
                     modele={"type": "premier_ordre", "gain": 1.0, "tau": 1.0})
    final = points[-1]
    assert abs(final["erreur"]) < 0.05  # |erreur| < 0,5 % de la consigne en régime établi
    # commande bornée (pas d'emballement)
    assert max(abs(p["commande"]) for p in points) <= 60.0 + 1e-6


def test_pid_simulation_second_ordre():
    points = pid_pas(10.0, 0.0, 1.5, 0.3, 1.0, dt=0.02, t_max=40.0,
                     modele={"type": "second_ordre", "gain": 1.0, "tau1": 2.0, "tau2": 1.0})
    assert abs(points[-1]["erreur"]) < 0.05


def test_pid_simulation_erreurs():
    with pytest.raises(AutomatismeError):
        pid_pas(1.0, 0.0, 1.0, 1.0, 0.0, dt=0.0, t_max=10.0)
    with pytest.raises(AutomatismeError):
        pid_pas(1.0, 0.0, 1.0, 1.0, 0.0, dt=0.1, t_max=10.0,
                modele={"type": "inconnu"})


def test_pid_points_json_serialisables():
    points = pid_pas(10.0, 0.0, 2.0, 0.5, 0.5, dt=0.1, t_max=1.0)
    json.dumps(points)


# --- 3. Grafcet ---------------------------------------------------------------


def test_grafcet_deux_etapes():
    # Grafcet linéaire à 2 étapes : X1 initiale, X2 activée par BP1
    res = grafcet_etapes([
        ("X1", [("X2", "BP1")]),
        ("X2", []),
    ])
    assert res["deterministe"] is True
    assert res["problemes"] == []
    assert "X1 = 1  (étape initiale)" in res["equations"]
    assert "X2 = (X1 ET BP1)" in res["equations"]


def test_grafcet_cycle_deux_etapes():
    res = grafcet_etapes([
        ("X1", [("X2", "BP1")]),
        ("X2", [("X1", "fin_cycle")]),
    ])
    assert res["deterministe"] is True
    assert "X2 = (X1 ET BP1)" in res["equations"]
    assert any(eq.startswith("X1 =") and "X2 ET fin_cycle" in eq for eq in res["equations"])


def test_grafcet_non_deterministe():
    res = grafcet_etapes([
        ("X1", [("X2", "1"), ("X3", "VRAI")]),
        ("X2", [("X1", "fin")]),
        ("X3", [("X1", "fin")]),
    ])
    assert res["deterministe"] is False
    assert any("non déterministe" in p for p in res["problemes"])


def test_grafcet_cible_inconnue():
    with pytest.raises(AutomatismeError):
        grafcet_etapes([("X1", [("X9", "1")])])


def test_grafcet_doublon():
    res = grafcet_etapes([
        ("X1", [("X2", "BP1"), ("X2", "BP1")]),
        ("X2", [("X1", "1")]),
    ])
    assert res["deterministe"] is False
    assert any("doublon" in p for p in res["problemes"])


# --- 4. Modbus ----------------------------------------------------------------


def test_modbus_crc16_trame_connue():
    # trame de référence : 01 03 00 00 00 01 (lecture 1 registre) -> CRC 0x0A84
    crc = modbus_crc16(bytes.fromhex("010300000001"))
    assert crc == 0x0A84
    # émission RTU : poids faible d'abord -> 84 0A
    assert crc16_vers_octets(crc) == bytes([0x84, 0x0A])


def test_modbus_crc16_trame_vide_et_type():
    assert modbus_crc16(b"") == 0xFFFF
    with pytest.raises(AutomatismeError):
        modbus_crc16("0103")  # str au lieu de bytes


def test_modbus_liste_registres():
    res = modbus_liste_registres(1, [
        {"registre": 0, "nom": "temperature", "type": "float32", "unite": "degC"},
        {"registre": 2, "nom": "pression", "type": "int16", "gain": 0.1, "unite": "bar"},
    ])
    assert res["adresse_esclave"] == 1
    regs = {r["nom"]: r for r in res["registres"]}
    assert regs["temperature"]["adresse_modbus"] == 40001
    assert regs["temperature"]["nb_registres"] == 2
    assert regs["pression"]["adresse_modbus"] == 40003
    assert regs["pression"]["gain"] == pytest.approx(0.1)


def test_modbus_liste_registres_erreurs():
    with pytest.raises(AutomatismeError):
        modbus_liste_registres(0, [])  # adresse hors 1..247
    with pytest.raises(AutomatismeError):
        modbus_liste_registres(1, [
            {"registre": 0, "nom": "a", "type": "float32"},
            {"registre": 1, "nom": "b", "type": "int16"},  # chevauche le float32
        ])
    with pytest.raises(AutomatismeError):
        modbus_liste_registres(1, [{"registre": 0, "nom": "x", "type": "int64"}])


def test_convertir_registre_float32_big_endian():
    import struct
    octets = struct.pack(">f", 12.5)
    assert convertir_registre(octets, "float32") == pytest.approx(12.5)
    assert valeur_vers_registres(12.5, "float32") == octets


def test_convertir_registre_int16_signe():
    assert convertir_registre(b"\xff\x9c", "int16") == -100.0  # 0xFF9C = -100 big-endian
    assert valeur_vers_registres(-100.0, "int16") == b"\xff\x9c"
    assert convertir_registre(b"\x30\x39", "uint16") == 12345.0
    with pytest.raises(AutomatismeError):
        convertir_registre(b"\x01", "int16")  # mauvais nombre d'octets
    with pytest.raises(AutomatismeError):
        valeur_vers_registres(40000.0, "int16")  # hors plage


# --- 5. Asservissement de vitesse ---------------------------------------------


def test_asservissement_vitesse():
    res = asservissement_vitesse(100.0, 1024, 10.0)
    assert res["tr_min_moteur"] == pytest.approx(1000.0)  # 100 tr/min sortie x rapport 10
    # 50 Hz = 1500 tr/min -> f = 50 * 1000/1500
    assert res["frequence_variateur_hz"] == pytest.approx(50.0 * 1000.0 / 1500.0)
    assert res["frequence_codeur_hz"] == pytest.approx(1000.0 / 60.0 * 1024)


def test_asservissement_vitesse_erreurs():
    with pytest.raises(AutomatismeError):
        asservissement_vitesse(-1.0, 1024, 10.0)
    with pytest.raises(AutomatismeError):
        asservissement_vitesse(100.0, 0, 10.0)
    with pytest.raises(AutomatismeError):
        asservissement_vitesse(100.0, 1024, 0.0)


# --- 6. Schéma électrique textuel ----------------------------------------------


def test_lecture_schema_auto_maintien():
    res = lecture_schema("KM1 auto + BP1")
    assert res["sorties"] == ["KM1"]
    assert res["equations"] == ["KM1 = (KM1 ET S1) OU (BP1)"]


def test_lecture_schema_avec_arret_explicite():
    res = lecture_schema("KM2 auto + BP2 - S2")
    assert res["equations"] == ["KM2 = (KM2 ET S2) OU (BP2)"]


def test_lecture_schema_equation_explicite():
    res = lecture_schema("KM1 = BP1 ET S1")
    assert res["equations"] == ["KM1 = BP1 ET S1"]
    res2 = lecture_schema("KM3 = (BP1 OU BP2) ET NON AU")
    assert res2["equations"] == ["KM3 = ( BP1 OU BP2 ) ET NON AU"]


def test_lecture_schema_multi_lignes():
    res = lecture_schema("KM1 auto + BP1; KM2 = BP2 ET S2")
    assert len(res["equations"]) == 2


def test_lecture_schema_erreurs():
    with pytest.raises(AutomatismeError):
        lecture_schema("")
    with pytest.raises(AutomatismeError):
        lecture_schema("KM1 auto")  # pas de bouton de marche
    with pytest.raises(AutomatismeError):
        lecture_schema("KM1 = BP1 && S1")  # jeton invalide


# --- 7. Skills + CLI (câblage parent ultérieur) --------------------------------


def test_skills_automatisme_niveaux():
    from hermes_local.espaces.automatisme_skills import SKILLS_AUTOMATISME
    assert len(SKILLS_AUTOMATISME) >= 8
    par_nom = {s.nom: s for s in SKILLS_AUTOMATISME}
    assert par_nom["automatisme_capteur_4_20ma"].confiance == 1
    assert par_nom["automatisme_modbus_crc16"].confiance == 1
    assert par_nom["automatisme_pid_ziegler_nichols"].confiance == 3
    assert par_nom["automatisme_pid_simuler"].confiance == 3
    for s in SKILLS_AUTOMATISME:
        assert s.write is False
        assert s.handler is not None
        json.dumps(s.to_dict(), ensure_ascii=False)


def test_skills_handlers_fonctionnent():
    from hermes_local.espaces.automatisme_skills import SKILLS_AUTOMATISME
    par_nom = {s.nom: s for s in SKILLS_AUTOMATISME}
    res = par_nom["automatisme_capteur_4_20ma"].handler(
        valeur_brute_ma=12.0, etendue_min=0.0, etendue_max=100.0)
    assert res["valeur_physique"] == pytest.approx(50.0)
    res = par_nom["automatisme_modbus_crc16"].handler(trame_hex="01 03 00 00 00 01")
    assert res["crc16"] == 0x0A84


def test_cli_module_importable_sans_cablage():
    import hermes_local.cli_automatisme as cli_auto
    assert hasattr(cli_auto, "register")
    for nom in ("cmd_automatisme_capteur", "cmd_automatisme_pid_regler",
                "cmd_automatisme_pid_simuler", "cmd_automatisme_grafcet",
                "cmd_automatisme_modbus_crc", "cmd_automatisme_modbus_convert",
                "cmd_automatisme_modbus_registres", "cmd_automatisme_variateur",
                "cmd_automatisme_schema"):
        assert callable(getattr(cli_auto, nom))


def test_cli_register_et_exec_json(capsys):
    import hermes_local.cli_automatisme as cli_auto

    parser = argparse.ArgumentParser(prog="hermes")
    sub = parser.add_subparsers(dest="cmd", required=True)
    cli_auto.register(sub)

    args = parser.parse_args([
        "automatisme", "capteur", "--ma", "12", "--min", "0", "--max", "100", "--json"])
    assert args.func is cli_auto.cmd_automatisme_capteur
    rc = args.func(args)
    assert rc == 0
    out = capsys.readouterr().out
    res = json.loads(out)
    assert res["valeur_physique"] == pytest.approx(50.0)

    args = parser.parse_args([
        "automatisme", "modbus-crc", "--trame", "01 03 00 00 00 01", "--json"])
    rc = args.func(args)
    assert rc == 0
    res = json.loads(capsys.readouterr().out)
    assert res["crc16"] == 0x0A84

    args = parser.parse_args([
        "automatisme", "pid", "regler", "--ku", "10", "--tu", "20", "--json"])
    rc = args.func(args)
    assert rc == 0
    res = json.loads(capsys.readouterr().out)
    assert res["kp"] == pytest.approx(6.0)
    assert res["ti"] == pytest.approx(40.0)
    assert res["td"] == pytest.approx(10.0)

    args = parser.parse_args([
        "automatisme", "grafcet", "--etape", "X1", "--etape", "X2",
        "--transition", "X1>X2:BP1", "--transition", "X2>X1:fin", "--json"])
    rc = args.func(args)
    assert rc == 0
    res = json.loads(capsys.readouterr().out)
    assert res["deterministe"] is True
    assert "X2 = (X1 ET BP1)" in res["equations"]

    args = parser.parse_args([
        "automatisme", "variateur", "--consigne", "100", "--ppr", "1024",
        "--rapport", "10", "--json"])
    rc = args.func(args)
    assert rc == 0
    res = json.loads(capsys.readouterr().out)
    assert res["tr_min_moteur"] == pytest.approx(1000.0)

    args = parser.parse_args([
        "automatisme", "schema", "--description", "KM1 auto + BP1", "--json"])
    rc = args.func(args)
    assert rc == 0
    res = json.loads(capsys.readouterr().out)
    assert res["equations"] == ["KM1 = (KM1 ET S1) OU (BP1)"]
