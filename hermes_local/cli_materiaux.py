"""Commandes « matériaux & compatibilité produits » (chantier C22, lot 9).

Handlers déterministes 100 % local, extraits dans ce module selon le pattern
de cli_chimie_eaux.py : cli.py importera ces handlers et appellera
register(sub) à l'intégration — l'interface CLI reste identique.

Le module s'importe sans erreur SANS être câblé dans cli.py :
    python -c "import hermes_local.cli_materiaux"

Compatibilité : Python 3.12+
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


def cmd_materiaux_compat(args) -> int:
    """materiaux compat --materiau X --produit Y [--conc PCT] [--temperature C]."""
    from hermes_local.espaces.materiaux import compatibilite, MateriauxError
    try:
        res = compatibilite(args.materiau, args.produit,
                            concentration_pct=args.conc, temperature_c=args.temperature)
    except (MateriauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Matériau : {res['materiau']}  —  Produit : {res['produit']}",
        f"Conditions : {res['concentration_pct']} % massique, {res['temperature_c']} °C",
        f"Note : {res['note']} ({res['note_libelle']})",
        f"Commentaire : {res['commentaire']}",
    ]
    lignes += [f"Règle : {r}" for r in res["regles_appliquees"]]
    lignes.append(f"Source : {res['source_table']}")
    return _json_ou_texte(args, res, lignes)


def cmd_materiaux_limites(args) -> int:
    """materiaux limites <materiau>."""
    from hermes_local.espaces.materiaux import limites, MateriauxError
    try:
        res = limites(args.materiau)
    except MateriauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Matériau : {res['materiau']} — {res['commentaire']}",
        f"T_max : {res['t_max_c']} °C",
        f"P_max à 20 °C : {res['p_max_bar_20c']} bar",
        f"Rm (résistance à la traction) : {res['rm_mpa']} MPa",
        f"Masse volumique : {res['densite_kg_m3']} kg/m3",
    ]
    return _json_ou_texte(args, res, lignes)


def cmd_materiaux_poids(args) -> int:
    """materiaux poids {tuyau|tole|profile} ..."""
    from hermes_local.espaces.materiaux import poids, MateriauxError
    forme = getattr(args, "forme", "")
    try:
        if forme == "tuyau":
            res = poids(args.materiau, "tuyau", {
                "diametre_exterieur_mm": args.de,
                "epaisseur_mm": args.ep,
                "longueur_m": args.longueur,
            })
            lignes = [
                f"Tuyau {res['materiau']} : De {res['diametre_exterieur_mm']} mm, "
                f"épaisseur {res['epaisseur_mm']} mm, longueur {res['longueur_m']} m",
                f"Volume : {res['volume_m3']:.6f} m3 — Masse : {res['masse_kg']:.3f} kg",
            ]
        elif forme == "tole":
            res = poids(args.materiau, "tole", {
                "longueur_m": args.longueur,
                "largeur_m": args.largeur,
                "epaisseur_mm": args.ep,
            })
            lignes = [
                f"Tôle {res['materiau']} : {res['longueur_m']} x {res['largeur_m']} m, "
                f"épaisseur {res['epaisseur_mm']} mm",
                f"Volume : {res['volume_m3']:.6f} m3 — Masse : {res['masse_kg']:.3f} kg",
            ]
        elif forme == "profile":
            res = poids(args.materiau, "profile", {
                "profil": args.profil,
                "longueur_m": args.longueur,
            })
            lignes = [
                f"Profilé {res['profil']} ({res['materiau']}) : "
                f"{res['masse_lineaire_kg_m_acier']} kg/m acier x {res['longueur_m']} m",
                f"Masse : {res['masse_kg']:.3f} kg",
            ]
        else:
            print(f"Erreur : forme inconnue {forme!r} (tuyau|tole|profile)", file=sys.stderr)
            return 1
    except (MateriauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, lignes)


def cmd_materiaux_epaisseur(args) -> int:
    """materiaux epaisseur --pn BAR --dn DN [--materiau X] [--fluide F] [--coef-securite CS]."""
    from hermes_local.espaces.materiaux import epaisseur_tuyau, MateriauxError
    try:
        res = epaisseur_tuyau(args.pn, args.dn, args.materiau,
                              fluide=args.fluide, coef_securite=args.coef_securite)
    except (MateriauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Tuyauterie DN{res['dn']} (De {res['diametre_exterieur_mm']} mm), "
        f"matériau {res['materiau']} (Rm {res['rm_mpa']} MPa), fluide {res['fluide']}",
        f"Pression de service : {res['pn_bar']} bar ({res['pression_mpa']} MPa), "
        f"coef. sécurité {res['coef_securite']} -> contrainte admissible "
        f"{res['sigma_admissible_mpa']:.1f} MPa",
        f"Épaisseur minimale (Barlow simplifié) : {res['epaisseur_min_mm']:.3f} mm",
        f"Schedule recommandé : {res['schedule_recommande']} "
        f"({res['epaisseur_schedule_mm']} mm, marge {res['marge_mm']:.3f} mm)",
        f"PN recommandé : {res['pn_recommande']}",
    ]
    lignes += [f"Avertissement : {a}" for a in res["avertissements"]]
    return _json_ou_texte(args, res, lignes)


def cmd_materiaux_choix_filiere(args) -> int:
    """materiaux choix-filiere --produits 'cl2=100=20,...' --pression BAR."""
    from hermes_local.espaces.materiaux import choix_materiau_filiere, parse_filiere, MateriauxError
    try:
        res = choix_materiau_filiere(parse_filiere(args.produits), args.pression)
    except (MateriauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        "Produits analysés : " + ", ".join(
            f"{p['produit']} à {p['concentration_pct']} % et {p['temperature_c']} °C"
            for p in res["produits"]),
        f"Pression de service : {res['pression_bar']} bar",
        f"Matériau recommandé : {res['materiau_recommande']} "
        f"(note minimale {res['note_minimale']})",
    ]
    lignes += [f"Justification : {j}" for j in res["justification"]]
    if res["materiaux_rejetes"]:
        lignes.append(f"Matériaux rejetés ({len(res['materiaux_rejetes'])}) : "
                      + ", ".join(r["materiau"] for r in res["materiaux_rejetes"]))
    lignes.append(f"Avertissement : {res['avertissement']}")
    return _json_ou_texte(args, res, lignes)


def register(sub) -> None:
    """Enregistre les sous-commandes du domaine matériaux sur le parser principal."""
    p = sub.add_parser("materiaux",
                       help="Matériaux & compatibilité produits (tables embarquées, 100 %% local, données indicatives)")
    m_sub = p.add_subparsers(dest="materiaux_cmd", required=True)

    c = m_sub.add_parser("compat", help="Compatibilité matériau x produit (note A-D)")
    c.add_argument("--materiau", required=True, help="ex: inox_316l, pvc, ptfe, acier")
    c.add_argument("--produit", required=True, help="ex: h2so4, hcl, javel, chlore, eau")
    c.add_argument("--conc", type=float, default=100.0, help="concentration massique %% (défaut 100)")
    c.add_argument("--temperature", type=float, default=20.0, help="température °C (défaut 20)")
    c.add_argument("--json", action="store_true")
    c.set_defaults(func=cmd_materiaux_compat)

    l = m_sub.add_parser("limites", help="Limites d'un matériau (T_max, P_max 20 °C, Rm, densité)")
    l.add_argument("materiau", help="ex: pvdf, inox_316l, acier_carbone")
    l.add_argument("--json", action="store_true")
    l.set_defaults(func=cmd_materiaux_limites)

    pw = m_sub.add_parser("poids", help="Poids d'un tuyau, d'une tôle ou d'un profilé IPE/HEA/UPN")
    pw_sub = pw.add_subparsers(dest="forme", required=True)
    t = pw_sub.add_parser("tuyau", help="Poids d'un tronçon de tuyau")
    t.add_argument("--materiau", required=True)
    t.add_argument("--de", type=float, required=True, help="diamètre extérieur (mm)")
    t.add_argument("--ep", type=float, required=True, help="épaisseur (mm)")
    t.add_argument("--longueur", type=float, required=True, help="longueur (m)")
    t.add_argument("--json", action="store_true")
    t.set_defaults(func=cmd_materiaux_poids)
    to = pw_sub.add_parser("tole", help="Poids d'une tôle rectangulaire")
    to.add_argument("--materiau", required=True)
    to.add_argument("--longueur", type=float, required=True, help="longueur (m)")
    to.add_argument("--largeur", type=float, required=True, help="largeur (m)")
    to.add_argument("--ep", type=float, required=True, help="épaisseur (mm)")
    to.add_argument("--json", action="store_true")
    to.set_defaults(func=cmd_materiaux_poids)
    pr = pw_sub.add_parser("profile", help="Poids d'un profilé acier (IPE/HEA/UPN)")
    pr.add_argument("--materiau", required=True)
    pr.add_argument("--profil", required=True, help="ex: IPE200, HEA300, UPN100")
    pr.add_argument("--longueur", type=float, required=True, help="longueur (m)")
    pr.add_argument("--json", action="store_true")
    pr.set_defaults(func=cmd_materiaux_poids)

    e = m_sub.add_parser("epaisseur", help="Épaisseur minimale d'un tuyau (Barlow simplifié) + schedule/PN")
    e.add_argument("--pn", type=float, required=True, help="pression de service (bar)")
    e.add_argument("--dn", required=True, help="diamètre nominal (ex: 100 ou DN100)")
    e.add_argument("--materiau", default="acier_carbone", help="matériau du tuyau (défaut acier_carbone)")
    e.add_argument("--fluide", default="eau", help="fluide véhiculé (vérifié en compatibilité)")
    e.add_argument("--coef-securite", type=float, default=3.0, help="coefficient de sécurité sur Rm (défaut 3)")
    e.add_argument("--json", action="store_true")
    e.set_defaults(func=cmd_materiaux_epaisseur)

    cf = m_sub.add_parser("choix-filiere",
                          help="Choix de matériau pour une filière multi-produits (meilleure note compat + limites T/P)")
    cf.add_argument("--produits", required=True,
                    help="produit=conc%%=T°C,... (ex: 'cl2=100=20,h2so4=98=40')")
    cf.add_argument("--pression", type=float, required=True, help="pression de service (bar)")
    cf.add_argument("--json", action="store_true")
    cf.set_defaults(func=cmd_materiaux_choix_filiere)
