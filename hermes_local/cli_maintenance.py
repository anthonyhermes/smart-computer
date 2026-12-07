"""Commandes maintenance industrielle (C25, GMAO) : calculs déterministes 100 % local, extraits selon le pattern lot8a.

cli.py importera ces handlers et appellera register(sub) à l'intégration :
l'interface CLI reste identique. Le module s'importe sans erreur SANS être
câblé dans cli.py (test : python -c "import hermes_local.cli_maintenance").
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


def cmd_maintenance_mtbf(args) -> int:
    from hermes_local.espaces.maintenance import mtbf_mttr, MaintenanceError
    try:
        res = mtbf_mttr(args.fonctionnement, args.pannes, args.reparation)
    except (MaintenanceError, ValueError, TypeError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, [
        f"MTBF : {res['mtbf']} h",
        f"MTTR : {res['mttr']} h",
        f"Disponibilité : {res['disponibilite_pct']} % ({res['nb_pannes']} pannes)",
    ])


def cmd_maintenance_weibull(args) -> int:
    from hermes_local.espaces.maintenance import weibull, MaintenanceError
    try:
        res = weibull(args.beta, args.eta, args.t)
    except (MaintenanceError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, [
        f"Weibull beta={res['beta']}, eta={res['eta_h']} h — t={res['t_h']} h",
        f"Densité f(t) : {res['f_t']} 1/h",
        f"Probabilité de panne avant t F(t) : {res['F_t']}",
        f"Survie R(t) : {res['R_t']}",
        f"MTTF : {res['mttf_h']} h",
    ])


def cmd_maintenance_preventif(args) -> int:
    from hermes_local.espaces.maintenance import remplacement_preventif_optimal, MaintenanceError
    try:
        res = remplacement_preventif_optimal(args.cout_panne, args.cout_preventif,
                                             args.beta, args.eta, args.horizon)
    except (MaintenanceError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, [
        f"Âge optimal de remplacement préventif : {res['age_optimal_h']} h (horizon {res['horizon_h']} h)",
        f"Coût moyen : {res['cout_moyen']} {res['cout_moyen_unite']}",
        f"(panne {res['cout_panne_eur']} EUR, préventif {res['cout_preventif_eur']} EUR, "
        f"beta={res['beta']}, eta={res['eta_h']} h)",
    ])


def cmd_maintenance_vibration(args) -> int:
    from hermes_local.espaces.maintenance import vibration, MaintenanceError
    try:
        res = vibration(args.classe, args.vitesse)
    except (MaintenanceError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, [
        f"Classe ISO 10816-1 : {res['classe']} — vitesse {res['vitesse_mm_s_rms']} mm/s RMS",
        f"Zone vibratoire : {res['zone']}",
        f"Conduite à tenir : {res['conduite_a_tenir']}",
    ])


def cmd_maintenance_lubrification(args) -> int:
    from hermes_local.espaces.maintenance import lubrification_roulement, MaintenanceError
    try:
        res = lubrification_roulement(args.diametre, args.largeur, args.vitesse,
                                  graisse=args.graisse)
    except (MaintenanceError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _json_ou_texte(args, res, [
        f"Roulement D={res['diametre_mm']} mm, B={res['largeur_mm']} mm, {res['vitesse_tr_min']} tr/min, graisse {res['graisse']}",
        f"Quantité de relubrification : {res['quantite_g']} g ({res['formule']})",
        f"Intervalle de relubrification : {res['intervalle_h']} h",
    ])


def cmd_maintenance_plan(args) -> int:
    from hermes_local.espaces.maintenance import plan_preventif, MaintenanceError
    try:
        composants = json.loads(args.composants)
        res = plan_preventif(args.equipement, composants)
    except (MaintenanceError, ValueError, TypeError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Plan préventif de '{res['equipement']}' : {res['nb_echeances']} échéance(s)"]
    for e in res["echeances"]:
        lignes.append(f"  - {e['echeance_h']} h : {e['composant']} → {e['action']} (occurrence {e['occurrence']})")
    if res["prochaine_echeance"]:
        p = res["prochaine_echeance"]
        lignes.append(f"Prochaine échéance : {p['echeance_h']} h ({p['composant']} → {p['action']})")
    else:
        lignes.append("Aucune échéance (durées de vie nulles).")
    return _json_ou_texte(args, res, lignes)


def cmd_maintenance_gmao(args) -> int:
    from hermes_local.espaces.maintenance import structure_gmao, MaintenanceError
    try:
        res = structure_gmao(args.equipement_id)
    except (MaintenanceError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Ordre de travail GMAO pour l'équipement '{res['equipement_id']}' — champs :"]
    for c in res["champs"]:
        valeurs = f" valeurs={c['valeurs']}" if "valeurs" in c else ""
        lignes.append(f"  - {c['nom']} ({c['type']}{valeurs}) : {c['description']}")
    return _json_ou_texte(args, res, lignes)


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("maintenance", help="Maintenance industrielle (C25, GMAO) : calculs déterministes 100 %% local")
    m_sub = p.add_subparsers(dest="maintenance_cmd", required=True)

    m_mtbf = m_sub.add_parser("mtbf", help="MTBF, MTTR et disponibilité à partir d'un historique")
    m_mtbf.add_argument("--fonctionnement", type=float, required=True, help="temps de fonctionnement cumulé (h)")
    m_mtbf.add_argument("--pannes", type=int, required=True, help="nombre de pannes (> 0)")
    m_mtbf.add_argument("--reparation", type=float, required=True, help="temps de réparation total (h)")
    m_mtbf.add_argument("--json", action="store_true")
    m_mtbf.set_defaults(func=cmd_maintenance_mtbf)

    m_w = m_sub.add_parser("weibull", help="Loi de Weibull à 2 paramètres : f(t), F(t), R(t), MTTF")
    m_w.add_argument("--beta", type=float, required=True, help="paramètre de forme (> 0)")
    m_w.add_argument("--eta", type=float, required=True, help="paramètre d'échelle (h, > 0)")
    m_w.add_argument("--t", type=float, required=True, help="instant d'évaluation (h, >= 0)")
    m_w.add_argument("--json", action="store_true")
    m_w.set_defaults(func=cmd_maintenance_weibull)

    m_p = m_sub.add_parser("preventif", help="Âge optimal de remplacement préventif (coût moyen EUR/h)")
    m_p.add_argument("--cout-panne", type=float, required=True, help="coût d'une panne (EUR)")
    m_p.add_argument("--cout-preventif", type=float, required=True, help="coût d'un remplacement préventif (EUR)")
    m_p.add_argument("--beta", type=float, required=True, help="paramètre de forme de Weibull")
    m_p.add_argument("--eta", type=float, required=True, help="paramètre d'échelle (h)")
    m_p.add_argument("--horizon", type=float, required=True, help="horizon d'étude (h)")
    m_p.add_argument("--json", action="store_true")
    m_p.set_defaults(func=cmd_maintenance_preventif)

    m_v = m_sub.add_parser("vibration", help="Zone vibratoire A/B/C/D selon l'ISO 10816-1")
    m_v.add_argument("--classe", required=True, help="classe de machine : I, II, III ou IV")
    m_v.add_argument("--vitesse", type=float, required=True, help="vitesse vibratoire efficace (mm/s RMS)")
    m_v.add_argument("--json", action="store_true")
    m_v.set_defaults(func=cmd_maintenance_vibration)

    m_l = m_sub.add_parser("lubrification", help="Relubrification d'un roulement : quantité (g) et intervalle (h)")
    m_l.add_argument("--diametre", type=float, required=True, help="diamètre du roulement D (mm, extérieur pour la formule)")
    m_l.add_argument("--largeur", type=float, required=True, help="largeur du roulement B (mm)")
    m_l.add_argument("--vitesse", type=float, required=True, help="vitesse de rotation (tr/min)")
    m_l.add_argument("--graisse", default="lgmt2", help="désignation de la graisse (défaut: lgmt2)")
    m_l.add_argument("--json", action="store_true")
    m_l.set_defaults(func=cmd_maintenance_lubrification)

    m_pl = m_sub.add_parser("plan", help="Plan préventif : échéances triées d'un équipement")
    m_pl.add_argument("--equipement", required=True, help="identifiant de l'équipement")
    m_pl.add_argument("--composants", required=True,
                      help="liste JSON : [{\"nom\":\"roulement\",\"duree_vie_h\":8000,\"intervalle_h\":2000,\"action\":\"remplacer\"}]")
    m_pl.add_argument("--json", action="store_true")
    m_pl.set_defaults(func=cmd_maintenance_plan)

    m_g = m_sub.add_parser("gmao", help="Structure des champs d'un ordre de travail (OT) GMAO")
    m_g.add_argument("--equipement-id", required=True, help="identifiant de l'équipement")
    m_g.add_argument("--json", action="store_true")
    m_g.set_defaults(func=cmd_maintenance_gmao)
