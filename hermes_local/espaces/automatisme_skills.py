"""Définitions de skills du domaine automatisme (lot 9, chantier C24).

Liste SKILLS_AUTOMATISME au format inspiré de BUILTIN_SKILLS (hermes_local/espaces/skills.py) :
objets Skill (nom, description, params, write, handler, confiance).
Elles seront enregistrées dans le registre global à l'intégration (câblage parent).

Niveaux de confiance (0-4) :
  - 1-2 : conversions et mappings exacts et déterministes (capteur 4-20 mA, CRC16 Modbus,
    registres, table de correspondance, asservissement de vitesse, Grafcet, schéma) ;
  - 3   : PID — réglage Ziegler-Nichols et simulation : indicatif, à affiner sur le procédé réel.

Tous les handlers sont 100 % locaux et déterministes (stdlib uniquement, aucun appel LLM).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill


def _skill_capteur_4_20ma(valeur_brute_ma: float = 4.0, etendue_min: float = 0.0,
                          etendue_max: float = 100.0, inverse: str = "non") -> Dict[str, Any]:
    from hermes_local.espaces.automatisme import capteur_4_20ma, ma_de_valeur
    if str(inverse).lower() in ("oui", "true", "1"):
        return {"mode": "valeur_vers_ma",
                "courant_ma": ma_de_valeur(valeur_brute_ma, etendue_min, etendue_max)}
    return {"mode": "ma_vers_valeur", "courant_ma": valeur_brute_ma,
            "valeur_physique": capteur_4_20ma(valeur_brute_ma, etendue_min, etendue_max),
            "etendue_min": etendue_min, "etendue_max": etendue_max}


def _skill_pid_ziegler_nichols(ku: float = 10.0, tu: float = 20.0) -> Dict[str, Any]:
    from hermes_local.espaces.automatisme import pid_ziegler_nichols
    return pid_ziegler_nichols(ku, tu)


def _skill_pid_simuler(consigne: float = 10.0, mesure: float = 0.0, kp: float = 2.0,
                       ki: float = 0.5, kd: float = 0.5, dt: float = 0.01, t_max: float = 30.0,
                       modele: str = "premier_ordre", gain: float = 1.0, tau: float = 1.0,
                       tau1: float = 1.0, tau2: float = 1.0) -> Dict[str, Any]:
    from hermes_local.espaces.automatisme import pid_pas
    m: Dict[str, Any] = {"type": modele, "gain": gain}
    if modele == "premier_ordre":
        m["tau"] = tau
    else:
        m["tau1"] = tau1
        m["tau2"] = tau2
    points = pid_pas(consigne, mesure, kp, ki, kd, dt, t_max, m)
    return {"nb_points": len(points), "erreur_finale": points[-1]["erreur"],
            "mesure_finale": points[-1]["mesure"], "points": points}


def _skill_grafcet(etapes: str = "") -> Dict[str, Any]:
    """etapes : 'X1>X2:BP1;X2>X1:fin' + étapes initiales sans transition entrante."""
    from hermes_local.espaces.automatisme import grafcet_etapes
    ids: List[str] = []
    trans: Dict[str, list] = {}
    for bloc in (etapes or "").split(";"):
        bloc = bloc.strip()
        if not bloc:
            continue
        src_cible, _, cond = bloc.partition(":")
        src, _, cible = src_cible.partition(">")
        for i in (src.strip(), cible.strip()):
            if i and i not in ids:
                ids.append(i)
        trans.setdefault(src.strip(), []).append((cible.strip(), cond.strip() or "1"))
    return grafcet_etapes([(i, trans.get(i, [])) for i in ids])


def _skill_modbus_crc16(trame_hex: str = "010300000001") -> Dict[str, Any]:
    from hermes_local.espaces.automatisme import crc16_vers_octets, modbus_crc16
    trame = bytes.fromhex("".join(trame_hex.split()).replace("0x", ""))
    crc = modbus_crc16(trame)
    return {"trame_hex": trame.hex().upper(), "crc16": crc, "crc16_hex": f"0x{crc:04X}",
            "octets_crc_emission_rtu": list(crc16_vers_octets(crc))}


def _skill_modbus_convertir(octets_hex: str = "", type_registre: str = "float32",
                            inverse: str = "non", valeur: float = 0.0) -> Dict[str, Any]:
    from hermes_local.espaces.automatisme import convertir_registre, valeur_vers_registres
    if str(inverse).lower() in ("oui", "true", "1"):
        octets = valeur_vers_registres(valeur, type_registre)
        return {"mode": "valeur_vers_octets", "type": type_registre, "valeur": valeur,
                "octets_hex": octets.hex().upper()}
    octets = bytes.fromhex("".join(octets_hex.split()).replace("0x", ""))
    return {"mode": "octets_vers_valeur", "type": type_registre,
            "octets_hex": octets.hex().upper(), "valeur": convertir_registre(octets, type_registre)}


def _skill_modbus_registres(adresse_esclave: int = 1, table: str = "") -> Dict[str, Any]:
    """table : 'REG=NOM:TYPE;...' ex: '0=temperature:float32;2=pression:int16'."""
    from hermes_local.espaces.automatisme import modbus_liste_registres
    entrees = []
    for item in (table or "").split(";"):
        item = item.strip()
        if not item:
            continue
        reg, _, nom_type = item.partition("=")
        nom, _, type_reg = nom_type.partition(":")
        entrees.append({"registre": int(reg.strip()), "nom": nom.strip(),
                        "type": type_reg.strip() or "int16"})
    return modbus_liste_registres(adresse_esclave, entrees)


def _skill_asservissement_vitesse(vitesse_consigne_tr_min: float = 100.0, codeur_ppr: int = 1024,
                                 rapport_reducteur: float = 10.0,
                                 vitesse_nominale_tr_min: float = 1500.0,
                                 frequence_nominale_hz: float = 50.0) -> Dict[str, Any]:
    from hermes_local.espaces.automatisme import asservissement_vitesse
    return asservissement_vitesse(vitesse_consigne_tr_min, codeur_ppr, rapport_reducteur,
                                  vitesse_nominale_tr_min=vitesse_nominale_tr_min,
                                  frequence_nominale_hz=frequence_nominale_hz)


def _skill_lecture_schema(description: str = "") -> Dict[str, Any]:
    from hermes_local.espaces.automatisme import lecture_schema
    return lecture_schema(description)


# Niveau 1-2 : conversions exactes ; niveau 3 : PID (réglage indicatif)
SKILLS_AUTOMATISME: List[Skill] = [
    Skill("automatisme_capteur_4_20ma",
          "Conversion boucle de courant 4-20 mA <-> valeur physique (linéaire, exacte)",
          {"valeur_brute_ma": "float", "etendue_min": "float", "etendue_max": "float",
           "inverse": "str"}, False, _skill_capteur_4_20ma, confiance=1),
    Skill("automatisme_modbus_crc16",
          "CRC16 Modbus (0xA001, init 0xFFFF) d'une trame hex + octets d'émission RTU",
          {"trame_hex": "str"}, False, _skill_modbus_crc16, confiance=1),
    Skill("automatisme_modbus_convertir",
          "Conversion de registre big-endian (int16/uint16/float32) dans les deux sens",
          {"octets_hex": "str", "type_registre": "str", "inverse": "str", "valeur": "float"},
          False, _skill_modbus_convertir, confiance=1),
    Skill("automatisme_modbus_registres",
          "Mapping d'une table de correspondance de registres d'un esclave Modbus (4xxxx)",
          {"adresse_esclave": "int", "table": "str"}, False, _skill_modbus_registres, confiance=2),
    Skill("automatisme_variateur",
          "Asservissement de vitesse : tr/min moteur, fréquence variateur (Hz), fréquence codeur (Hz)",
          {"vitesse_consigne_tr_min": "float", "codeur_ppr": "int", "rapport_reducteur": "float",
           "vitesse_nominale_tr_min": "float", "frequence_nominale_hz": "float"},
          False, _skill_asservissement_vitesse, confiance=2),
    Skill("automatisme_grafcet",
          "Équations logiques textuelles d'un Grafcet simple + vérification de déterminisme",
          {"etapes": "str"}, False, _skill_grafcet, confiance=2),
    Skill("automatisme_schema",
          "Lecture simplifiée d'un schéma à relais textuel (auto-maintien, ET/OU/NON)",
          {"description": "str"}, False, _skill_lecture_schema, confiance=2),
    Skill("automatisme_pid_ziegler_nichols",
          "Réglage PID de Ziegler-Nichols (boucle ouverte) : Kp, Ki, Kd, Ti, Td — indicatif (niveau 3)",
          {"ku": "float", "tu": "float"}, False, _skill_pid_ziegler_nichols, confiance=3),
    Skill("automatisme_pid_simuler",
          "Simulation pas à pas d'un asservissement PID (procédé 1er/2nd ordre) — indicatif (niveau 3)",
          {"consigne": "float", "mesure": "float", "kp": "float", "ki": "float", "kd": "float",
           "dt": "float", "t_max": "float", "modele": "str", "gain": "float", "tau": "float",
           "tau1": "float", "tau2": "float"}, False, _skill_pid_simuler, confiance=3),
]
