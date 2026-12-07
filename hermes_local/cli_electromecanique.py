"""Commandes électromécanique : pompes, ventilateurs, réducteurs, moteurs, accouplements.

Calculs scientifiques déterministes 100 % local (stdlib uniquement, chantier C26 lot 9),
extraits dans leur propre module comme cli_chimie_eaux.py : cli.py importera ces
handlers et appellera register(sub) à l'intégration — l'interface CLI reste identique.
Le module doit s'importer sans erreur SANS être câblé dans cli.py.
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _json_ou_texte(args, res, lignes) -> int:
    """Affiche le résultat en JSON (--json) ou en lignes texte. res doit être un dict."""
    if getattr(args, "json", False):
        _print_json(res)
        return 0
    for ligne in lignes:
        print(ligne)
    return 0


def _parse_courbe(texte: str):
    """Parse 'Q:H,Q:H,...' en liste de tuples (float, float)."""
    try:
        pts = []
        for paire in texte.split(","):
            q, h = paire.split(":")
            pts.append((float(q.strip()), float(h.strip())))
        if len(pts) < 2:
            raise ValueError("au moins 2 points requis")
        return pts
    except (ValueError, TypeError) as e:
        raise ValueError(f"--courbe-pompe invalide (attendu 'Q:H,Q:H,...') : {e}")


def cmd_electromec_pompe(args) -> int:
    """Puissance hydraulique, à l'arbre et moteur choisi pour une pompe."""
    from hermes_local.espaces.electromecanique import (
        ElectromecaniqueError, puissance_arbre, puissance_hydraulique, puissance_moteur)
    try:
        p_hyd = puissance_hydraulique(args.debit, args.hmt, args.rho)
        lignes = [f"Puissance hydraulique : {p_hyd:.4f} kW"]
        res = {"debit_m3_h": args.debit, "hmt_m": args.hmt, "rho_kg_m3": args.rho,
               "puissance_hydraulique_kw": p_hyd}
        if args.rendement is not None:
            p_arbre = puissance_arbre(args.debit, args.hmt, args.rendement, args.rho)
            res["puissance_arbre_kw"] = p_arbre
            res["rendement_pompe"] = args.rendement
            lignes.append(f"Puissance à l'arbre (eta={args.rendement}) : {p_arbre:.4f} kW")
            moteur = puissance_moteur(args.debit, args.hmt, args.rendement, args.marge, args.rho)
            res["moteur"] = moteur
            lignes.append(f"Moteur choisi (marge demandée {args.marge} %) : {moteur['moteur_kw']} kW "
                          f"(marge disponible {moteur['marge_disponible_pct']:.2f} %)")
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, lignes)


def cmd_electromec_npsh(args) -> int:
    """NPSH disponible en aspiration et comparaison au NPSH requis."""
    from hermes_local.espaces.electromecanique import (
        ElectromecaniqueError, npsh_disponible, npsh_evaluation)
    try:
        dispo = npsh_disponible(args.patm, args.aspiration, args.pertes, args.pvapeur)
        res = {"patm_m": args.patm, "hauteur_aspiration_m": args.aspiration,
               "pertes_charge_aspiration_m": args.pertes, "pvapeur_m": args.pvapeur,
               "npsh_disponible_m": dispo}
        lignes = [f"NPSH disponible : {dispo:.4f} mCE"]
        if args.npsh_requis is not None:
            eval_npsh = npsh_evaluation(dispo, args.npsh_requis, args.marge_securite)
            res["evaluation"] = eval_npsh
            lignes.append(f"NPSH requis : {args.npsh_requis} mCE — marge {eval_npsh['marge_m']:.4f} m "
                          f"(sécurité {eval_npsh['marge_securite_m']} m) → "
                          f"{'OK' if eval_npsh['marge_ok'] else 'INSUFFISANT (risque de cavitation)'}")
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, lignes)


def cmd_electromec_point_fonctionnement(args) -> int:
    """Point de fonctionnement : intersection courbe pompe et courbe réseau H0 + k Q^2."""
    from hermes_local.espaces.electromecanique import ElectromecaniqueError, point_fonctionnement
    try:
        courbe = _parse_courbe(args.courbe_pompe)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    try:
        res = point_fonctionnement(courbe, args.h0, args.k)
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    res = dict(res, courbe_pompe=[list(p) for p in courbe], h0_m=args.h0, k_reseau=args.k)
    lignes = [f"Point de fonctionnement : Q* = {res['debit_m3_h']:.4f} m3/h, H* = {res['hmt_m']:.4f} m"]
    return _json_ou_texte(args, res, lignes)


def cmd_electromec_similitude(args) -> int:
    """Lois de similitude : à vitesse variable (--n1/--n2) ou à diamètre variable (--d1/--d2)."""
    from hermes_local.espaces.electromecanique import (
        ElectromecaniqueError, similitude_diametre, similitude_vitesse)
    try:
        if (args.n2 is None) == (args.d2 is None):
            print("Erreur : indiquer exactement un mode : --n1 et --n2 (vitesse) OU --d1 et --d2 (diamètre)",
                  file=sys.stderr)
            return 1
        if args.n2 is not None:
            res = similitude_vitesse(args.q1, args.h1, args.p1, args.n1, args.n2)
            res["mode"] = "vitesse"
            res["n1_tr_min"], res["n2_tr_min"] = args.n1, args.n2
            lignes = [f"Similitude vitesse N {args.n1} → {args.n2} tr/min (rapport {res['rapport_vitesse']:.6f}) :",
                      f"  Q2 = {res['q2_m3_h']:.4f} m3/h",
                      f"  H2 = {res['h2_m']:.4f} m",
                      f"  P2 = {res['p2_kw']:.4f} kW"]
        else:
            res = similitude_diametre(args.q1, args.h1, args.p1, args.d1, args.d2)
            res["mode"] = "diamètre"
            res["d1_mm"], res["d2_mm"] = args.d1, args.d2
            lignes = [f"Similitude diamètre D {args.d1} → {args.d2} mm (rapport {res['rapport_diametre']:.6f}) :",
                      f"  Q2 = {res['q2_m3_h']:.4f} m3/h",
                      f"  H2 = {res['h2_m']:.4f} m",
                      f"  P2 = {res['p2_kw']:.4f} kW"]
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, lignes)


def cmd_electromec_ventilateur(args) -> int:
    """Puissance à l'arbre d'un ventilateur centrifuge."""
    from hermes_local.espaces.electromecanique import ElectromecaniqueError, puissance_ventilateur
    try:
        p = puissance_ventilateur(args.debit, args.pression, args.rendement, args.rho)
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    res = {"debit_m3_h": args.debit, "pression_totale_pa": args.pression,
           "rendement_ventilateur": args.rendement, "rho_kg_m3": args.rho,
           "puissance_arbre_kw": p}
    lignes = [f"Puissance à l'arbre du ventilateur : {p:.4f} kW"]
    return _json_ou_texte(args, res, lignes)


def cmd_electromec_reducteur(args) -> int:
    """Réducteur : rapport i = N_in/N_out, couple sortie = C_in * i * eta."""
    from hermes_local.espaces.electromecanique import ElectromecaniqueError, dimensionner_reducteur
    try:
        res = dimensionner_reducteur(args.n_in, args.n_out, args.couple_in, args.rendement)
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Rapport de réduction i = {res['rapport_i']:.6f} "
              f"({res['vitesse_entree_tr_min']} → {res['vitesse_sortie_tr_min']} tr/min)",
              f"Couple sortie : {res['couple_sortie_nm']:.4f} N.m "
              f"(C_in {res['couple_entree_nm']} N.m × i × eta {res['rendement']})",
              f"Puissance en sortie : {res['puissance_sortie_kw']:.4f} kW"]
    return _json_ou_texte(args, res, lignes)


def cmd_electromec_moteur(args) -> int:
    """Moteur triphasé : courant nominal, démarrage direct, mode de démarrage, section câble."""
    from hermes_local.espaces.electromecanique import (
        ElectromecaniqueError, courant_demarrage_direct, courant_nominal,
        demarrage_etoile_triangle, section_cable_triphase)
    try:
        i_n = courant_nominal(args.puissance, args.tension, args.rendement, args.cos_phi)
        dem = courant_demarrage_direct(i_n)
        res = {"puissance_kw": args.puissance, "tension_v": args.tension,
               "rendement_moteur": args.rendement, "cos_phi": args.cos_phi,
               "courant_nominal_a": i_n, "demarrage_direct": dem}
        lignes = [f"Courant nominal : I_n = {i_n:.4f} A",
                  f"Démarrage direct : I_d ≈ {dem['demarrage_min_a']:.2f} à {dem['demarrage_max_a']:.2f} A "
                  f"(k = {dem['k_min']:.0f} à {dem['k_max']:.0f} × I_n)"]
        if args.limite_demarrage is not None:
            mode = demarrage_etoile_triangle(args.puissance, args.tension, args.rendement,
                                             args.cos_phi, args.limite_demarrage)
            res["demarrage"] = mode
            lignes.append(f"Mode de démarrage retenu : {mode['mode_retenu']} "
                          f"(limite réseau {mode['limite_demarrage_a']} A, "
                          f"I_d max direct {mode['demarrage_direct_max_a']:.2f} A, "
                          f"en étoile {mode['demarrage_etoile_max_a']:.2f} A)")
        if args.longueur is not None:
            sec = section_cable_triphase(i_n, args.longueur, args.chute_tension_pct, args.tension)
            res["cable"] = sec
            lignes.append(f"Section câble triphasé ({args.longueur} m, chute {args.chute_tension_pct} %) : "
                          f"{sec['section_retenue_mm2']} mm2 (calculée {sec['section_calculee_mm2']:.3f} mm2, "
                          f"chute réelle {sec['chute_tension_reelle_pct']:.3f} %)")
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, lignes)


def cmd_electromec_accouplement(args) -> int:
    """Accouplement : couple transmissible et désalignement max selon le diamètre d'arbre."""
    from hermes_local.espaces.electromecanique import (
        ElectromecaniqueError, couple_transmissible_accouplement, desalignement_max)
    try:
        c = couple_transmissible_accouplement(args.couple_moteur, args.facteur_service)
        res = {"couple_moteur_nm": args.couple_moteur, "facteur_service": args.facteur_service,
               "couple_transmissible_nm": c}
        lignes = [f"Couple transmissible par l'accouplement : {c:.4f} N.m "
                  f"(C_moteur × facteur de service {args.facteur_service})"]
        if args.diametre_arbre is not None:
            d = desalignement_max(args.diametre_arbre, args.type_desalignement)
            res["desalignement"] = d
            lignes.append(f"Désalignement {d['type']} max (arbre {d['diametre_arbre_mm']} mm) : "
                          f"{d['desalignement_max']} {d['unite']}")
    except ElectromecaniqueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, lignes)


def register(sub) -> None:
    """Enregistre les sous-commandes électromécaniques sur le parser principal."""
    p = sub.add_parser("electromec", help="Calculs électromécaniques déterministes "
                                           "(pompes, ventilateurs, réducteurs, moteurs — 100 %% local)")
    em_sub = p.add_subparsers(dest="electromec_cmd", required=True)

    em_p = em_sub.add_parser("pompe", help="Puissances hydraulique / arbre / moteur d'une pompe centrifuge")
    em_p.add_argument("--debit", type=float, required=True, help="débit (m3/h)")
    em_p.add_argument("--hmt", type=float, required=True, help="hauteur manométrique totale (m)")
    em_p.add_argument("--rho", type=float, default=1000.0, help="masse volumique (kg/m3, défaut 1000)")
    em_p.add_argument("--rendement", type=float, help="rendement pompe (ex: 0.7) → arbre + moteur")
    em_p.add_argument("--marge", type=float, default=15.0, help="marge moteur demandée (%%, défaut 15)")
    em_p.add_argument("--json", action="store_true")
    em_p.set_defaults(func=cmd_electromec_pompe)

    em_n = em_sub.add_parser("npsh", help="NPSH disponible en aspiration et marge vs NPSH requis")
    em_n.add_argument("--patm", type=float, required=True, help="pression atmosphérique (mCE, ~10.33)")
    em_n.add_argument("--aspiration", type=float, required=True, help="hauteur géométrique d'aspiration (m)")
    em_n.add_argument("--pertes", type=float, required=True, help="pertes de charge aspiration (m)")
    em_n.add_argument("--pvapeur", type=float, required=True, help="pression de vapeur saturante (mCE)")
    em_n.add_argument("--npsh-requis", type=float, help="NPSH requis constructeur (mCE)")
    em_n.add_argument("--marge-securite", type=float, default=0.5, help="marge de sécurité anti-cavitation (m, défaut 0.5)")
    em_n.add_argument("--json", action="store_true")
    em_n.set_defaults(func=cmd_electromec_npsh)

    em_pf = em_sub.add_parser("point-fonctionnement", help="Intersection courbe pompe et courbe réseau H0 + k Q^2")
    em_pf.add_argument("--courbe-pompe", required=True, help="points 'Q:H,Q:H,...' (Q en m3/h, H en m)")
    em_pf.add_argument("--h0", type=float, required=True, help="hauteur statique du réseau (m)")
    em_pf.add_argument("--k", type=float, required=True, help="coefficient réseau (m/(m3/h)^2)")
    em_pf.add_argument("--json", action="store_true")
    em_pf.set_defaults(func=cmd_electromec_point_fonctionnement)

    em_s = em_sub.add_parser("similitude", help="Lois de similitude (vitesse N ou diamètre roue D)")
    em_s.add_argument("--q1", type=float, required=True, help="débit point 1 (m3/h)")
    em_s.add_argument("--h1", type=float, required=True, help="hauteur point 1 (m)")
    em_s.add_argument("--p1", type=float, required=True, help="puissance point 1 (kW)")
    em_s.add_argument("--n1", type=float, help="vitesse point 1 (tr/min)")
    em_s.add_argument("--n2", type=float, help="vitesse point 2 (tr/min) — mode vitesse")
    em_s.add_argument("--d1", type=float, help="diamètre roue point 1 (mm)")
    em_s.add_argument("--d2", type=float, help="diamètre roue point 2 (mm) — mode diamètre")
    em_s.add_argument("--json", action="store_true")
    em_s.set_defaults(func=cmd_electromec_similitude)

    em_v = em_sub.add_parser("ventilateur", help="Puissance à l'arbre d'un ventilateur centrifuge")
    em_v.add_argument("--debit", type=float, required=True, help="débit (m3/h)")
    em_v.add_argument("--pression", type=float, required=True, help="pression totale (Pa)")
    em_v.add_argument("--rendement", type=float, required=True, help="rendement ventilateur (0..1)")
    em_v.add_argument("--rho", type=float, default=1.2, help="masse volumique air (kg/m3, défaut 1.2)")
    em_v.add_argument("--json", action="store_true")
    em_v.set_defaults(func=cmd_electromec_ventilateur)

    em_r = em_sub.add_parser("reducteur", help="Rapport i = N_in/N_out et couple sortie = C_in * i * eta")
    em_r.add_argument("--n-in", type=float, required=True, help="vitesse arbre rapide (tr/min)")
    em_r.add_argument("--n-out", type=float, required=True, help="vitesse arbre lent (tr/min)")
    em_r.add_argument("--couple-in", type=float, required=True, help="couple en entrée (N.m)")
    em_r.add_argument("--rendement", type=float, required=True, help="rendement du réducteur (0..1)")
    em_r.add_argument("--json", action="store_true")
    em_r.set_defaults(func=cmd_electromec_reducteur)

    em_m = em_sub.add_parser("moteur", help="Moteur triphasé : I_n, démarrage direct/étoile-triangle, section câble")
    em_m.add_argument("--puissance", type=float, required=True, help="puissance utile (kW)")
    em_m.add_argument("--tension", type=float, default=400.0, help="tension composée (V, défaut 400)")
    em_m.add_argument("--rendement", type=float, default=0.9, help="rendement moteur (défaut 0.9)")
    em_m.add_argument("--cos-phi", type=float, default=0.85, help="cos phi (défaut 0.85)")
    em_m.add_argument("--limite-demarrage", type=float, help="courant max admissible au démarrage (A)")
    em_m.add_argument("--longueur", type=float, help="longueur de câble (m) → section par chute de tension")
    em_m.add_argument("--chute-tension-pct", type=float, default=3.0, help="chute de tension max (%%, défaut 3)")
    em_m.add_argument("--json", action="store_true")
    em_m.set_defaults(func=cmd_electromec_moteur)

    em_a = em_sub.add_parser("accouplement", help="Couple transmissible et désalignement max")
    em_a.add_argument("--couple-moteur", type=float, required=True, help="couple nominal du moteur (N.m)")
    em_a.add_argument("--facteur-service", type=float, default=1.5, help="facteur de service (défaut 1.5)")
    em_a.add_argument("--diametre-arbre", type=float, help="diamètre d'arbre (mm) → désalignement max")
    em_a.add_argument("--type-desalignement", choices=["radial", "angulaire"], default="radial")
    em_a.add_argument("--json", action="store_true")
    em_a.set_defaults(func=cmd_electromec_accouplement)
