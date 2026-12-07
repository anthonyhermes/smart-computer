"""Commandes électricité industrielle : calculs déterministes 100 % local (lot 9, chantier C23).

cli.py importera ces handlers et appellera register(sub) à l'intégration :
l'interface CLI reste identique. Le module doit s'importer sans erreur SANS être
câblé dans cli.py (test : python -c "import hermes_local.cli_electricite").

Avertissement : dimensionnement préliminaire (niveau de confiance 3) — à valider
par un bureau d'études selon la NFC 15-100 en vigueur.
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _electricite_json_ou_texte(args, res, lignes) -> int:
    if getattr(args, "json", False):
        _print_json(res)
        return 0
    print("\n".join(lignes))
    return 0


def cmd_electricite_section(args) -> int:
    """electricite section : section de câble minimale (chute de tension + ampacité)."""
    from hermes_local.espaces.electricite import section_minimale, ElectriciteError
    try:
        res = section_minimale(
            puissance_w=args.puissance, tension_v=args.tension, longueur_m=args.longueur,
            cosphi=args.cosphi, chute_max_pct=args.chute_max, triphase=args.tri,
            mode_pose=args.mode, cuivre=not args.alu)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Charge : {res['puissance_w']} W à {res['tension_v']} V "
        f"({'triphasé' if res['triphase'] else 'monophasé'}, cosφ={res['cosphi']})",
        f"Courant d'emploi : {res['courant_a']} A",
        f"Section minimale retenue : {res['section_mm2']} mm2 ({res['materiau']}, pose {res['mode_pose']})",
        f"  intensité admissible : {res['intensite_admissible_a']} A",
        f"  chute de tension sur {args.longueur} m : {res['chute_tension_v']} V "
        f"({res['chute_tension_pct']} %, max {res['chute_max_pct']} %)",
        f"  section théorique minimale (chute seule) : {res['section_min_theorique_mm2']} mm2",
        "Dimensionnement préliminaire — à valider selon NFC 15-100.",
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_chute(args) -> int:
    """electricite chute : chute de tension d'un câble."""
    from hermes_local.espaces.electricite import chute_tension, ElectriciteError
    try:
        res = chute_tension(section_mm2=args.section, longueur_m=args.longueur,
                            intensite_a=args.intensite, cuivre=not args.alu,
                            triphase=not args.mono, cosphi=args.cosphi)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Câble {res['section_mm2']} mm2 {res['materiau']}, {args.longueur} m, {args.intensite} A "
        f"({'triphasé' if res['triphase'] else 'monophasé'}, cosφ={res['cosphi']})",
        f"Chute de tension : {res['delta_u_v']} V, soit {res['delta_u_pct']} % "
        f"(réf. {res['tension_reference_v']} V)",
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_disjoncteur(args) -> int:
    """electricite disjoncteur : calibre, courbe et Icu mini."""
    from hermes_local.espaces.electricite import disjoncteur, ElectriciteError
    try:
        res = disjoncteur(courant_emploi_a=args.intensite, type_recepteur=args.type,
                          icc_ka=args.icc_ka)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Récepteur {res['type_recepteur']} : courant d'emploi {res['courant_emploi_a']} A",
        f"Disjoncteur : calibre {res['calibre_In_a']} A, courbe {res['courbe']}",
        f"Pouvoir de coupure : Icu >= {res['Icu_min_ka']} kA"
        + (f" (valeur standard conseillée : {res['Icu_standard_conseille_ka']} kA)"
           if res['Icu_standard_conseille_ka'] is not None else " (hors standards usuels)"),
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_moteur(args) -> int:
    """electricite moteur : courants nominal et de démarrage direct."""
    from hermes_local.espaces.electricite import moteur, ElectriciteError
    try:
        res = moteur(puissance_meca_kw=args.puissance_kw, tension_v=args.tension,
                     rendement=args.rendement, cosphi=args.cosphi, triphase=not args.mono)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Moteur {res['puissance_meca_kw']} kW méca à {res['tension_v']} V "
        f"({'triphasé' if res['triphase'] else 'monophasé'}, η={res['rendement']}, cosφ={res['cosphi']})",
        f"Puissance absorbée : {res['P_absorbee_w']} W",
        f"Courant nominal I_n : {res['I_n_a']} A",
        f"Démarrage direct : I_dém ≈ {res['I_demarrage_direct_a']} A "
        f"(plage 5-7 × I_n : {res['I_demarrage_plage_a'][0]} à {res['I_demarrage_plage_a'][1]} A)",
        f"Démarrage étoile-triangle possible : {'oui' if res['etoile_triangle_possible'] else 'non'}",
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_neutre(args) -> int:
    """electricite neutre : description d'un régime de neutre."""
    from hermes_local.espaces.electricite import regime_neutre, ElectriciteError
    try:
        res = regime_neutre(args.regime)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Régime de neutre {res['regime']}",
        f"Description : {res['description']}",
        f"Protection différentielle : {res['protection_differentiel']}",
        f"Utilisation : {res['utilisation']}",
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_ip(args) -> int:
    """electricite ip : indices IP / IK minimaux d'un local."""
    from hermes_local.espaces.electricite import indice_protection, ElectriciteError
    try:
        res = indice_protection(args.local)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Local « {res['local']} » : IP min {res['ip_min']}, IK min {res['ik_min']}",
        res["commentaire"],
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_batterie(args) -> int:
    """electricite batterie : capacité (Ah) d'un banc batteries."""
    from hermes_local.espaces.electricite import batterie, ElectriciteError
    try:
        res = batterie(autonomie_h=args.autonomie_h, puissance_w=args.puissance_w,
                       rendement=args.rendement, dod=args.dod, tension_v=args.tension)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Charge {res['puissance_w']} W pendant {res['autonomie_h']} h "
        f"(banc {res['tension_v']} V, η={res['rendement']}, DoD={res['dod']})",
        f"Énergie utile requise : {res['energie_utile_wh']} Wh",
        f"Capacité du banc : {res['capacite_ah']} Ah",
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_icc(args) -> int:
    """electricite icc : courant de court-circuit simplifié Icc = U / Z."""
    from hermes_local.espaces.electricite import court_circuit, ElectriciteError
    try:
        res = court_circuit(tension_v=args.tension, impedance_amont_ohm=args.impedance)
    except ElectriciteError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Icc = {res['tension_v']} V / {res['impedance_amont_ohm']} Ω = "
        f"{res['icc_a']} A ({res['icc_ka']} kA)",
    ]
    return _electricite_json_ou_texte(args, res, lignes)


def cmd_electricite_table(args) -> int:
    """electricite table : intensités admissibles usuelles par section et mode de pose."""
    from hermes_local.espaces.electricite import TABLE_SECTIONS, MODES_POSE
    if args.mode:
        res = {str(s): TABLE_SECTIONS[s][args.mode] for s in sorted(TABLE_SECTIONS)}
        if args.json:
            _print_json(res)
            return 0
        print(f"Intensités admissibles ({args.mode}) :")
        for s in sorted(TABLE_SECTIONS):
            print(f"  {s} mm2 : {TABLE_SECTIONS[s][args.mode]} A")
        return 0
    res = {str(s): dict(TABLE_SECTIONS[s]) for s in sorted(TABLE_SECTIONS)}
    if args.json:
        _print_json(res)
        return 0
    print("Intensités admissibles usuelles (A), cuivre, 2 conducteurs chargés :")
    print(f"  {'section mm2':>12} | " + " | ".join(f"{m:>8}" for m in MODES_POSE))
    for s in sorted(TABLE_SECTIONS):
        print(f"  {s:>12} | " + " | ".join(f"{TABLE_SECTIONS[s][m]:>8}" for m in MODES_POSE))
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes du domaine électricité sur le parser principal."""
    p = sub.add_parser("electricite",
                       help="Dimensionnement préliminaire électricité industrielle "
                            "(100 %% local, à valider selon NFC 15-100)")
    el_sub = p.add_subparsers(dest="electricite_cmd", required=True)

    el_sec = el_sub.add_parser("section",
                               help="Section de câble minimale (chute de tension + ampacité)")
    el_sec.add_argument("--puissance", type=float, required=True, help="puissance active (W)")
    el_sec.add_argument("--longueur", type=float, required=True, help="longueur du câble (m)")
    el_sec.add_argument("--tension", type=float, default=230.0, help="tension d'alimentation (V, défaut 230)")
    el_sec.add_argument("--cosphi", type=float, default=1.0, help="facteur de puissance (défaut 1.0)")
    el_sec.add_argument("--chute-max", type=float, default=5.0, dest="chute_max",
                        help="chute de tension max admissible (%%, défaut 5)")
    el_sec.add_argument("--tri", action="store_true", help="alimentation triphasée (défaut mono 230 V)")
    el_sec.add_argument("--mode", choices=["perfore", "enterre"], default="perfore",
                        help="mode de pose pour l'ampacité (défaut perfore)")
    el_sec.add_argument("--alu", action="store_true", help="conducteurs aluminium (défaut cuivre)")
    el_sec.add_argument("--json", action="store_true")
    el_sec.set_defaults(func=cmd_electricite_section)

    el_ch = el_sub.add_parser("chute", help="Chute de tension d'un câble (V et %%)")
    el_ch.add_argument("--section", type=float, required=True, help="section d'un conducteur (mm2)")
    el_ch.add_argument("--longueur", type=float, required=True, help="longueur du câble (m)")
    el_ch.add_argument("--intensite", type=float, required=True, help="courant transporté (A)")
    el_ch.add_argument("--mono", action="store_true", help="monophasé 230 V (défaut triphasé 400 V)")
    el_ch.add_argument("--cosphi", type=float, default=1.0, help="facteur de puissance (défaut 1.0)")
    el_ch.add_argument("--alu", action="store_true", help="conducteurs aluminium (défaut cuivre)")
    el_ch.add_argument("--json", action="store_true")
    el_ch.set_defaults(func=cmd_electricite_chute)

    el_dis = el_sub.add_parser("disjoncteur", help="Calibre, courbe et Icu mini d'un disjoncteur")
    el_dis.add_argument("--intensite", type=float, required=True, help="courant d'emploi Ib (A)")
    el_dis.add_argument("--type", choices=["moteur", "chauffage", "eclairage"], default="moteur",
                        help="type de récepteur (défaut moteur)")
    el_dis.add_argument("--icc-ka", type=float, default=6.0, dest="icc_ka",
                        help="courant de court-circuit au point d'installation (kA, défaut 6)")
    el_dis.add_argument("--json", action="store_true")
    el_dis.set_defaults(func=cmd_electricite_disjoncteur)

    el_mot = el_sub.add_parser("moteur", help="Courants nominal et de démarrage d'un moteur")
    el_mot.add_argument("--puissance-kw", type=float, required=True, dest="puissance_kw",
                        help="puissance mécanique utile (kW)")
    el_mot.add_argument("--tension", type=float, default=400.0, help="tension (V, défaut 400)")
    el_mot.add_argument("--rendement", type=float, default=0.9, help="rendement η (défaut 0.9)")
    el_mot.add_argument("--cosphi", type=float, default=0.85, help="cosφ (défaut 0.85)")
    el_mot.add_argument("--mono", action="store_true", help="monophasé (défaut triphasé)")
    el_mot.add_argument("--json", action="store_true")
    el_mot.set_defaults(func=cmd_electricite_moteur)

    el_neu = el_sub.add_parser("neutre", help="Description d'un régime de neutre (TT, TN-S, IT...)")
    el_neu.add_argument("--regime", required=True,
                        choices=["TT", "TN-S", "TN-C", "TN-C-S", "IT"], help="régime de neutre")
    el_neu.add_argument("--json", action="store_true")
    el_neu.set_defaults(func=cmd_electricite_neutre)

    el_ip = el_sub.add_parser("ip", help="Indices IP / IK minimaux selon le local")
    el_ip.add_argument("--local", required=True,
                       choices=["sec", "humide", "exterieur", "poussiereux", "atelier"],
                       help="type de local")
    el_ip.add_argument("--json", action="store_true")
    el_ip.set_defaults(func=cmd_electricite_ip)

    el_bat = el_sub.add_parser("batterie", help="Capacité (Ah) d'un banc batteries")
    el_bat.add_argument("--autonomie-h", type=float, required=True, dest="autonomie_h",
                        help="autonomie souhaitée (h)")
    el_bat.add_argument("--puissance-w", type=float, required=True, dest="puissance_w",
                        help="puissance de la charge secourue (W)")
    el_bat.add_argument("--tension", type=float, default=12.0, help="tension du banc (V, défaut 12)")
    el_bat.add_argument("--rendement", type=float, default=0.9, help="rendement de la chaîne (défaut 0.9)")
    el_bat.add_argument("--dod", type=float, default=0.8, help="profondeur de décharge (défaut 0.8)")
    el_bat.add_argument("--json", action="store_true")
    el_bat.set_defaults(func=cmd_electricite_batterie)

    el_icc = el_sub.add_parser("icc", help="Courant de court-circuit simplifié Icc = U / Z")
    el_icc.add_argument("--tension", type=float, required=True, help="tension au point de défaut (V)")
    el_icc.add_argument("--impedance", type=float, required=True,
                        help="impédance amont de la boucle de défaut (ohm)")
    el_icc.add_argument("--json", action="store_true")
    el_icc.set_defaults(func=cmd_electricite_icc)

    el_tab = el_sub.add_parser("table", help="Table des intensités admissibles par section")
    el_tab.add_argument("--mode", choices=["perfore", "enterre"], default=None,
                        help="n'afficher qu'un mode de pose")
    el_tab.add_argument("--json", action="store_true")
    el_tab.set_defaults(func=cmd_electricite_table)
