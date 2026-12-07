"""Commandes automatisme (lot 9, chantier C24) : calculs déterministes 100 % local (stdlib uniquement).

cli.py importera ces handlers et appellera register(sub) à l'intégration :
l'interface CLI reste identique. Le module doit s'importer sans erreur SANS être câblé :
    python -c "import hermes_local.cli_automatisme"

Sous-commandes :
    automatisme capteur ...        conversion 4-20 mA <-> valeur physique
    automatisme pid regler ...     réglage de Ziegler-Nichols (Ku, Tu)
    automatisme pid simuler ...    simulation pas à pas d'un asservissement PID
    automatisme grafcet ...        équations logiques + déterminisme
    automatisme modbus-crc ...     CRC16 Modbus d'une trame hex
    automatisme modbus-convert ... conversion registre int16/uint16/float32 (big-endian)
    automatisme modbus-registres . mapping d'une table de correspondance
    automatisme variateur ...      asservissement de vitesse (réducteur, codeur, variateur)
    automatisme schema ...         lecture simplifiée d'un schéma à relais
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _json_ou_texte(args, res, lignes) -> int:
    if getattr(args, "json", False):
        _print_json(res)
        return 0
    print("\n".join(lignes))
    return 0


def _erreur(e: Exception) -> int:
    print(f"Erreur : {e}", file=sys.stderr)
    return 1


def _parse_hex(s: str) -> bytes:
    from hermes_local.espaces.automatisme import AutomatismeError
    propre = "".join(s.split()).replace("0x", "").replace("0X", "")
    if len(propre) % 2 or not propre or any(c not in "0123456789abcdefABCDEF" for c in propre):
        raise AutomatismeError(f"trame hex invalide : {s!r}")
    return bytes.fromhex(propre)


def cmd_automatisme_capteur(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, capteur_4_20ma, ma_de_valeur
    try:
        if getattr(args, "inverse", False):
            ma = ma_de_valeur(args.valeur, args.min, args.max)
            res = {"valeur": args.valeur, "etendue_min": args.min, "etendue_max": args.max,
                   "courant_ma": ma}
            lignes = [f"Valeur {args.valeur} dans [{args.min}, {args.max}] -> {ma:.4f} mA"]
        else:
            v = capteur_4_20ma(args.ma, args.min, args.max)
            res = {"courant_ma": args.ma, "etendue_min": args.min, "etendue_max": args.max,
                   "valeur_physique": v}
            lignes = [f"{args.ma} mA dans [{args.min}, {args.max}] -> valeur physique : {v:.6f}"]
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_pid_regler(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, pid_ziegler_nichols
    try:
        res = pid_ziegler_nichols(args.ku, args.tu)
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    lignes = [
        f"Ziegler-Nichols (boucle ouverte) : Ku={res['ku']}, Tu={res['tu']} s",
        f"Kp = {res['kp']:.6f}   Ti = {res['ti']:.6f} s   Td = {res['td']:.6f} s",
        f"Ki = Kp/Ti = {res['ki']:.6f} 1/s   Kd = Kp*Td = {res['kd']:.6f} s",
        "Réglage indicatif (niveau 3) : à affiner sur le procédé réel.",
    ]
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_pid_simuler(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, pid_pas
    try:
        modele = {"type": args.modele, "gain": args.gain}
        if args.modele == "premier_ordre":
            modele["tau"] = args.tau
        else:
            modele["tau1"] = args.tau1
            modele["tau2"] = args.tau2
        points = pid_pas(args.consigne, args.mesure, args.kp, args.ki, args.kd,
                         args.dt, args.t_max, modele)
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    dernier = points[-1]
    res = {
        "nb_points": len(points),
        "t_max_s": args.t_max,
        "dt_s": args.dt,
        "consigne": args.consigne,
        "modele": modele,
        "erreur_finale": dernier["erreur"],
        "mesure_finale": dernier["mesure"],
        "points": points[: args.max_points] if args.max_points > 0 else points,
    }
    lignes = [
        f"Simulation PID ({len(points)} points, dt={args.dt} s, t_max={args.t_max} s, "
        f"modele={args.modele})",
        f"Consigne {args.consigne} -> mesure finale {dernier['mesure']:.6f}, "
        f"erreur finale {dernier['erreur']:.6f}",
    ]
    if args.max_points > 0 and len(points) > args.max_points:
        lignes.append(f"(liste tronquée à {args.max_points} points ; utiliser --json pour tout)")
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_grafcet(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, grafcet_etapes
    try:
        transitions: dict = {}
        for t in args.transition or []:
            if ">" not in t:
                raise AutomatismeError(f"transition mal formée : {t!r} (attendu 'SOURCE>CIBLE:COND')")
            src_cible, cond = t.split(">", 1)
            if ":" in src_cible:
                raise AutomatismeError(f"transition mal formée : {t!r}")
            cible, _, condition = cond.partition(":")
            transitions.setdefault(src_cible.strip(), []).append(
                (cible.strip(), condition.strip() or "1"))
        etapes = [(e, transitions.get(e, [])) for e in args.etape]
        res = grafcet_etapes(etapes)
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    lignes = ["Équations logiques du Grafcet :"]
    lignes += [f"  {eq}" for eq in res["equations"]]
    lignes.append(f"Déterministe : {'oui' if res['deterministe'] else 'NON'}")
    lignes += [f"  problème : {p}" for p in res["problemes"]]
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_modbus_crc(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, crc16_vers_octets, modbus_crc16
    try:
        trame = _parse_hex(args.trame)
        crc = modbus_crc16(trame)
        octets = crc16_vers_octets(crc)
        res = {
            "trame_hex": trame.hex().upper(),
            "crc16": crc,
            "crc16_hex": f"0x{crc:04X}",
            "octets_crc_emission_rtl": list(octets),
            "trame_avec_crc_hex": (trame + octets).hex().upper(),
        }
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    lignes = [
        f"Trame : {trame.hex().upper()}",
        f"CRC16 Modbus : 0x{crc:04X} ({crc})",
        f"Octets émis sur le bus (poids faible d'abord) : {' '.join(f'{o:02X}' for o in octets)}",
    ]
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_modbus_convert(args) -> int:
    from hermes_local.espaces.automatisme import (AutomatismeError, convertir_registre,
                                                  valeur_vers_registres)
    try:
        if getattr(args, "inverse", False):
            octets = valeur_vers_registres(args.valeur, args.type)
            res = {"type": args.type, "valeur": args.valeur,
                   "octets_hex": octets.hex().upper()}
            lignes = [f"{args.valeur} ({args.type}) -> octets big-endian : {octets.hex().upper()}"]
        else:
            octets = _parse_hex(args.octets)
            v = convertir_registre(octets, args.type)
            res = {"type": args.type, "octets_hex": octets.hex().upper(), "valeur": v}
            lignes = [f"Octets {octets.hex().upper()} ({args.type}) -> valeur : {v}"]
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_modbus_registres(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, modbus_liste_registres
    try:
        table = []
        for item in (args.table or "").split(";"):
            item = item.strip()
            if not item:
                continue
            if "=" not in item:
                raise AutomatismeError(f"entrée de table mal formée : {item!r} (attendu 'REG=NOM:TYPE')")
            reg, nom_type = item.split("=", 1)
            nom, _, type_reg = nom_type.partition(":")
            table.append({"registre": int(reg.strip()), "nom": nom.strip(),
                          "type": (type_reg.strip() or "int16")})
        res = modbus_liste_registres(args.adresse, table)
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    lignes = [f"Esclave Modbus {res['adresse_esclave']} :"]
    for r in res["registres"]:
        lignes.append(
            f"  registre {r['registre']} (adresse 4xxxx : {r['adresse_modbus']}) "
            f"-> {r['nom']} [{r['type']}, {r['nb_registres']} reg]")
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_variateur(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, asservissement_vitesse
    try:
        res = asservissement_vitesse(args.consigne, args.ppr, args.rapport,
                                     vitesse_nominale_tr_min=args.n_nom,
                                     frequence_nominale_hz=args.f_nom)
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    lignes = [
        f"Consigne sortie {res['tr_min_sortie']} tr/min, rapport {res['rapport_reducteur']} -> "
        f"moteur {res['tr_min_moteur']:.3f} tr/min",
        f"Variateur : {res['frequence_variateur_hz']:.4f} Hz "
        f"({res['frequence_nominale_hz']} Hz = {res['vitesse_nominale_tr_min']} tr/min)",
        f"Codeur {res['codeur_ppr']} ppr -> {res['frequence_codeur_hz']:.3f} Hz",
    ]
    return _json_ou_texte(args, res, lignes)


def cmd_automatisme_schema(args) -> int:
    from hermes_local.espaces.automatisme import AutomatismeError, lecture_schema
    try:
        res = lecture_schema(args.description)
    except (AutomatismeError, ValueError) as e:
        return _erreur(e)
    lignes = ["Équations :"] + [f"  {eq}" for eq in res["equations"]]
    return _json_ou_texte(args, res, lignes)


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("automatisme",
                       help="Automatisme industriel : capteurs 4-20 mA, PID, Grafcet, Modbus, variateur (100 %% local)")
    au_sub = p.add_subparsers(dest="automatisme_cmd", required=True)

    # --- capteur 4-20 mA ---
    c = au_sub.add_parser("capteur", help="Conversion boucle 4-20 mA <-> valeur physique")
    c.add_argument("--ma", type=float, help="courant brut (mA), ex: 12")
    c.add_argument("--min", type=float, required=True, help="etendue_min (unité physique)")
    c.add_argument("--max", type=float, required=True, help="etendue_max (unité physique)")
    c.add_argument("--inverse", action="store_true",
                   help="avec --valeur : convertit une valeur physique en mA")
    c.add_argument("--valeur", type=float, help="valeur physique (mode --inverse)")
    c.add_argument("--json", action="store_true")
    c.set_defaults(func=cmd_automatisme_capteur)

    # --- PID ---
    pid = au_sub.add_parser("pid", help="Régulateur PID : réglage Ziegler-Nichols et simulation")
    pid_sub = pid.add_subparsers(dest="pid_cmd", required=True)
    pr = pid_sub.add_parser("regler", help="Réglage de Ziegler-Nichols (Ku, Tu)")
    pr.add_argument("--ku", type=float, required=True, help="gain ultime Ku")
    pr.add_argument("--tu", type=float, required=True, help="période ultime Tu (s)")
    pr.add_argument("--json", action="store_true")
    pr.set_defaults(func=cmd_automatisme_pid_regler)
    ps = pid_sub.add_parser("simuler", help="Simulation pas à pas d'un asservissement PID")
    ps.add_argument("--consigne", type=float, required=True, help="consigne (unité physique)")
    ps.add_argument("--mesure", type=float, default=0.0, help="mesure initiale (unité physique)")
    ps.add_argument("--kp", type=float, required=True)
    ps.add_argument("--ki", type=float, required=True, help="gain intégral (1/s)")
    ps.add_argument("--kd", type=float, required=True, help="gain dérivé (s)")
    ps.add_argument("--dt", type=float, default=0.01, help="pas de calcul (s)")
    ps.add_argument("--t-max", type=float, default=30.0, help="horizon de simulation (s)")
    ps.add_argument("--modele", choices=["premier_ordre", "second_ordre"], default="premier_ordre")
    ps.add_argument("--gain", type=float, default=1.0, help="gain statique du procédé")
    ps.add_argument("--tau", type=float, default=1.0, help="constante de temps (s), 1er ordre")
    ps.add_argument("--tau1", type=float, default=1.0, help="constante de temps 1 (s), 2nd ordre")
    ps.add_argument("--tau2", type=float, default=1.0, help="constante de temps 2 (s), 2nd ordre")
    ps.add_argument("--max-points", type=int, default=0,
                    help="tronque la liste des points en sortie texte/JSON (0 = tout)")
    ps.add_argument("--json", action="store_true")
    ps.set_defaults(func=cmd_automatisme_pid_simuler)

    # --- Grafcet ---
    g = au_sub.add_parser("grafcet", help="Équations logiques d'un Grafcet simple + déterminisme")
    g.add_argument("--etape", action="append", required=True,
                   help="identifiant d'étape (répéter), ex: --etape X1 --etape X2")
    g.add_argument("--transition", action="append",
                   help="transition 'SOURCE>CIBLE:CONDITION' (répéter), ex: 'X1>X2:BP1'")
    g.add_argument("--json", action="store_true")
    g.set_defaults(func=cmd_automatisme_grafcet)

    # --- Modbus ---
    mc = au_sub.add_parser("modbus-crc", help="CRC16 Modbus d'une trame (hex)")
    mc.add_argument("--trame", required=True, help="trame hex, ex: '01 03 00 00 00 01'")
    mc.add_argument("--json", action="store_true")
    mc.set_defaults(func=cmd_automatisme_modbus_crc)
    mcv = au_sub.add_parser("modbus-convert",
                            help="Conversion registre big-endian (int16/uint16/float32)")
    mcv.add_argument("--type", choices=["int16", "uint16", "float32"], required=True)
    mcv.add_argument("--octets", help="octets hex (big-endian), ex: '42 48 00 00'")
    mcv.add_argument("--inverse", action="store_true",
                     help="avec --valeur : valeur -> octets big-endian")
    mcv.add_argument("--valeur", type=float, help="valeur à encoder (mode --inverse)")
    mcv.add_argument("--json", action="store_true")
    mcv.set_defaults(func=cmd_automatisme_modbus_convert)
    mr = au_sub.add_parser("modbus-registres",
                           help="Mapping d'une table de correspondance de registres d'un esclave")
    mr.add_argument("--adresse", type=int, required=True, help="adresse esclave Modbus (1..247)")
    mr.add_argument("--table", required=True,
                    help="liste 'REG=NOM:TYPE' séparée par ';', ex: '0=temperature:float32;2=pression:int16'")
    mr.add_argument("--json", action="store_true")
    mr.set_defaults(func=cmd_automatisme_modbus_registres)

    # --- Variateur / asservissement de vitesse ---
    v = au_sub.add_parser("variateur",
                          help="Asservissement de vitesse : tr/min moteur, fréquence variateur, codeur")
    v.add_argument("--consigne", type=float, required=True,
                   help="vitesse de consigne arbre de sortie (tr/min)")
    v.add_argument("--ppr", type=int, required=True, help="impulsions/tour du codeur (arbre moteur)")
    v.add_argument("--rapport", type=float, required=True, help="rapport de réduction N_moteur/N_sortie")
    v.add_argument("--n-nom", type=float, default=1500.0, help="vitesse nominale moteur (tr/min)")
    v.add_argument("--f-nom", type=float, default=50.0, help="fréquence nominale (Hz) correspondant à --n-nom")
    v.add_argument("--json", action="store_true")
    v.set_defaults(func=cmd_automatisme_variateur)

    # --- Schéma électrique textuel ---
    s = au_sub.add_parser("schema", help="Lecture simplifiée d'un schéma à relais (auto-maintien...)")
    s.add_argument("--description", required=True,
                   help="ex: 'KM1 auto + BP1' ou 'KM1 = BP1 ET S1' (';' ou ligne pour plusieurs)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_automatisme_schema)
