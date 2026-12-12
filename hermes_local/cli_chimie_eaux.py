"""Commandes chimie et eaux : calculs scientifiques déterministes 100 % local (ChemPy/RDKit/WaterTAP) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import math
import sys

def _parse_paires_float(texte: str, label: str = "paramètre") -> dict:
    """Parse 'A=1.5,B=2' en floats finis ; lève ValueError avec message clair."""
    out = {}
    for paire in (texte or "").split(","):
        if "=" not in paire:
            continue
        k, v = paire.split("=", 1)
        k, v = k.strip(), v.strip()
        try:
            f = float(v)
        except ValueError as e:
            raise ValueError(f"{label} : valeur non numérique pour {k!r} : {v!r}") from e
        if not math.isfinite(f):
            raise ValueError(f"{label} : valeur finie requise pour {k!r} (reçu : {v!r})")
        out[k] = f
    return out

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _sauvegarder_fiche_si_demande(args, res) -> None:
    """--fiche : archive la fiche_calcul en JSON dans le dossier configuré."""
    if not getattr(args, "fiche", False) or not isinstance(res, dict):
        return
    if "id_fiche" not in res:
        return
    from hermes_local.core.config import get_runtime_config
    import json as _json, os as _os
    cfg = get_runtime_config({"sortie_fiche": True})
    dossier = cfg["dossier_fiches"]
    _os.makedirs(dossier, exist_ok=True)
    chemin = _os.path.join(dossier, f"{res['id_fiche']}.json")
    with open(chemin, "w", encoding="utf-8") as f:
        _json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"Fiche archivée : {chemin}")


def _appliquer_strict(args, res) -> int:
    """--strict : échoue si la confiance de la fiche est < --confiance-min."""
    if not getattr(args, "strict", False):
        return 0
    from hermes_local.core.config import get_runtime_config
    seuil = getattr(args, "confiance_min", None) or get_runtime_config()["confiance_min"]
    confiance = res.get("confiance") if isinstance(res, dict) else None
    if confiance is not None and confiance < seuil:
        print(f"--strict : confiance {confiance} < seuil {seuil} — calcul refusé", file=sys.stderr)
        return 2
    return 0


def _chimie_json_ou_texte(args, res, lignes):
    rc = _appliquer_strict(args, res)
    if rc:
        return rc
    _sauvegarder_fiche_si_demande(args, res)
    if getattr(args, "json", False):
        _print_json(res)
        return 0
    print("\n".join(lignes))
    return 0


def cmd_chimie_masse(args) -> int:
    from hermes_local.core.chimie import masse_molaire, ChimieError
    try:
        res = masse_molaire(args.formule)
    except ChimieError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _chimie_json_ou_texte(args, res, [
        f"Formule : {res['formule']} ({res['nom']})",
        f"Masse molaire : {res['masse_molaire_g_mol']} g/mol",
    ])


def cmd_chimie_equilibrer(args) -> int:
    from hermes_local.core.chimie import equilibrer, ChimieError
    try:
        res = equilibrer(args.equation)
    except ChimieError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _chimie_json_ou_texte(args, res, [f"Équilibrée : {res['equilibree']}"])


def cmd_chimie_limitant(args) -> int:
    from hermes_local.core.chimie import reactif_limitant, ChimieError
    try:
        q = _parse_paires_float(args.quantites, "quantites")
        res = reactif_limitant(args.equation, q, unite=args.unite)
    except (ChimieError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Réactif limitant : {res['reactif_limitant']}",
        f"Avancement max : {res['avancement_max_mol']} mol",
    ]
    lignes += [f"Reste {f} : {r} mol" for f, r in res["restes_mol"].items()]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_chimie_smiles(args) -> int:
    from hermes_local.core.chimie import smiles_info, ChimieError
    try:
        res = smiles_info(args.smiles)
    except ChimieError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _chimie_json_ou_texte(args, res, [
        f"SMILES canonique : {res['smiles_canonique']}",
        f"Formule : {res['formule']}",
        f"Masse molaire : {res['masse_molaire_g_mol']} g/mol",
        f"Atomes : {res['nb_atomes']}, liaisons : {res['nb_liaisons']}",
    ])


def cmd_eaux_depassement(args) -> int:
    from hermes_local.espaces.eaux import depassement, EauxError
    try:
        res = depassement(args.parametre, args.mesure, args.limite, formule=args.formule or "")
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{res['parametre']} : {res['mesure_mg_l']} mg/L (limite {res['limite_mg_l']} mg/L)",
              f"Ratio x{res['ratio']} — {'DÉPASSEMENT' if res['depasse'] else 'conforme'}"]
    if "ecart_mmol_l" in res:
        lignes.append(f"Écart : {res['ecart_mg_l']} mg/L = {res['ecart_mmol_l']} mmol/L")
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_bilan(args) -> int:
    from hermes_local.espaces.eaux import bilan_charges, EauxError
    try:
        c = _parse_paires_float(args.concentrations, "concentrations")
        res = bilan_charges(args.debit, c)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Débit : {res['debit_m3_j']} m3/j"] + [
        f"  {p} : {v} kg/j" for p, v in res["charges_kg_j"].items()
    ] + [f"Total : {res['total_kg_j']} kg/j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_dose(args) -> int:
    from hermes_local.espaces.eaux import dose_reactif, EauxError
    try:
        res = dose_reactif(args.equation, args.cible, args.reactif,
                           args.mesure, args.limite, args.debit)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Équation : {res.get('equation', '')}",
              f"Dose théorique de {args.reactif} : {res['dose_theorique_kg_j']} kg/j"]
    if res.get("remarque"):
        lignes.append(res["remarque"])
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_comparer(args) -> int:
    from hermes_local.espaces.eaux import comparer_filieres, CRITERES, EauxError
    try:
        p = _parse_paires_float(args.poids, "poids")
        res = comparer_filieres(p)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Critères : {', '.join(CRITERES)}",
              "Classement (score /5) :"] + [
        f"  {i+1}. {f} : {res['scores'][f]}" for i, f in enumerate(res["classement"])
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_osmose(args) -> int:
    from hermes_local.espaces.eaux_watertap import osmose_inverse
    from hermes_local.espaces.eaux import EauxError
    try:
        res = osmose_inverse(debit_kg_s=args.debit, salinite_g_l=args.salinite,
                             pression_feed_bar=args.pression, aire_m2=args.aire)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Récupération massique : {res['recuperation_massique']*100:.1f} %",
        f"Perméat : {res['permeat_kg_s']} kg/s à {res['permeat_nacl_g_l']} g/L NaCl",
        f"Rétentat : {res['retentat_kg_s']} kg/s à {res['retentat_nacl_g_l']} g/L NaCl",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_nanofiltration(args) -> int:
    from hermes_local.espaces.eaux_watertap import nanofiltration
    from hermes_local.espaces.eaux import EauxError
    try:
        res = nanofiltration(debit_kg_s=args.debit, salinite_g_l=args.salinite,
                             pression_feed_bar=args.pression, recovery=args.recovery,
                             aire_m2=args.aire, rejet_nacl=args.rejet)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Récupération solvant : {res['recovery_solvant']*100:.1f} %, rejet NaCl : {res['rejet_nacl']*100:.0f} %",
        f"Perméat : {res['permeat_kg_s']} kg/s à {res['permeat_nacl_g_l']} g/L NaCl",
        f"Rétentat à {res['retentat_nacl_g_l']} g/L NaCl",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_digestion(args) -> int:
    from hermes_local.espaces.eaux_watertap import digestion_anaerobie
    from hermes_local.espaces.eaux import EauxError
    try:
        res = digestion_anaerobie(debit_m3_j=args.debit, volume_liquide_m3=args.volume_liquide,
                                  volume_gaz_m3=args.volume_gaz, temperature_c=args.temperature)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Biogaz CH4 : {res['biogaz_ch4_kg_s']} kg/s ≈ {res['biogaz_ch4_m3_j']} m3/j",
        f"DCO soluble en sortie : {res['dco_soluble_sortie_kg_m3']} kg/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_aeration(args) -> int:
    from hermes_local.espaces.eaux_watertap import bassin_aeration
    from hermes_local.espaces.eaux import EauxError
    try:
        res = bassin_aeration(debit_m3_j=args.debit, volume_m3=args.volume,
                              o2_injecte_g_m3s=args.o2, temperature_c=args.temperature)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"DCO soluble sortie : {res['dco_soluble_sortie_g_m3']} g/m3",
        f"NH4 sortie : {res['nh4_sortie_g_m3']} g/m3, O2 sortie : {res['o2_sortie_g_m3']} g/m3",
        f"Biomasse X_BH sortie : {res['biomasse_xbh_sortie_g_m3']} g/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_clarification(args) -> int:
    from hermes_local.espaces.eaux_watertap import clarification
    from hermes_local.espaces.eaux import EauxError
    try:
        res = clarification(debit_m3_j=args.debit, fraction_soluble=args.frac_soluble,
                            fraction_particulaire=args.frac_particulaire)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Effluent : DCO {res['effluent_dco_soluble_g_m3']} g/m3, NH4 {res['effluent_nh4_g_m3']} g/m3, MES {res['effluent_mes_g_m3']} g/m3",
        f"Underflow (boues) : MES {res['underflow_mes_g_m3']} g/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_echange_ions(args) -> int:
    from hermes_local.espaces.eaux_watertap import echange_ions
    from hermes_local.espaces.eaux import EauxError
    try:
        res = echange_ions(debit_m3_s=args.debit, conc_cible_kg_m3=args.conc,
                           nombre_colonnes=args.colonnes)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Modèle : {res['modele']} (solveur : {res['solveur']})",
              f"Capacité résine eq : {res['capacite_resine_eq']}, inutilisée : {res['capacite_resine_inutilisee']}, BV : {res['bv']}"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_boues(args) -> int:
    from hermes_local.espaces.eaux import production_boues, EauxError
    try:
        res = production_boues(args.debit, args.mes_in, args.mes_out, args.dco_in, args.dco_out,
                               rendement_y=args.rendement)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"MES retenues : {res['mes_retenues_kg_j']} kg/j, DCO éliminée : {res['dco_eliminee_kg_j']} kg/j",
              f"Boues produites : {res['boues_ms_kg_j']} kg MS/j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_coagulation(args) -> int:
    from hermes_local.espaces.eaux import dose_coagulant, EauxError
    try:
        res = dose_coagulant(args.debit, args.dose, reactif=args.reactif)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{res['reactif']} (M = {res['masse_molaire_g_mol']} g/mol) à {res['dose_mg_l']} mg/L : {res['conso_kg_j']} kg/j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_gac(args) -> int:
    from hermes_local.espaces.eaux import gac_freundlich, EauxError
    try:
        res = gac_freundlich(args.debit, args.c0, args.ce, k=args.k, n=args.n)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"qe = {res['qe_g_kg']} g/kg, charge {res['charge_kg_j']} kg/j",
              f"Masse GAC : {res['masse_gac_kg']} kg, lit {res['volume_lit_m3']} m3, durée de vie {res['duree_vie_j']} j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_tour(args) -> int:
    from hermes_local.espaces.eaux import tour_refroidissement, EauxError
    try:
        res = tour_refroidissement(args.debit, args.delta_t, pertes_evap_pct=args.pertes,
                                   cycles=args.cycles)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Évaporation : {res['evaporation_m3_h']} m3/h, purge : {res['purge_m3_h']} m3/h, appoint : {res['appoint_m3_h']} m3/h ({res['cycles']} cycles)"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_chaudiere(args) -> int:
    from hermes_local.espaces.eaux import chaudiere, EauxError
    try:
        res = chaudiere(durete_th_mmol=args.durete, salinite_eau_mg_l=args.salinite,
                         purge_pct=args.purge, debit_vapeur_t_h=args.debit)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"TH entrée : {res['dureté_entree_th_mmol']} mmol/L, sels apportés : {res['sels_apportes_kg_j']} kg/j",
              f"Purge : {res['purge_pct']} % = {res['debit_purge_t_h']} t/h — {res['rappel']}"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_dim(args) -> int:
    import hermes_local.espaces.eaux_dim as dim
    from hermes_local.espaces.eaux import EauxError
    fonc = getattr(dim, args.fonction, None)
    if fonc is None:
        print(f"Erreur : fonction inconnue {args.fonction}", file=sys.stderr)
        return 1
    params = {}
    for paire in (args.params or "").split(","):
        if "=" in paire:
            k, v = paire.split("=", 1)
            k, v = k.strip(), v.strip()
            try:
                f = float(v)
                if not math.isfinite(f):
                    raise ValueError
                params[k] = f
            except ValueError:
                params[k] = v
    try:
        res = fonc(**params)
    except (EauxError, TypeError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{args.fonction} :"] + [f"  {k} = {v}" for k, v in res.items()]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_aeration_asm2d(args) -> int:
    from hermes_local.espaces.eaux_watertap import bassin_aeration_asm2d
    from hermes_local.espaces.eaux import EauxError
    try:
        res = bassin_aeration_asm2d(debit_m3_j=args.debit, volume_m3=args.volume,
                                     o2_injecte_g_m3s=args.o2, temperature_c=args.temperature)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"PO4 sortie : {res['po4_sortie_g_m3']} g/m3, NH4 : {res['nh4_sortie_g_m3']} g/m3, NO3 : {res['no3_sortie_g_m3']} g/m3",
        f"O2 : {res['o2_sortie_g_m3']} g/m3, X_PAO : {res['x_pao_sortie_g_m3']} g/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("chimie", help="Vérifications chimiques déterministes (ChemPy/RDKit, 100 %% local)")
    ch_sub = p.add_subparsers(dest="chimie_cmd", required=True)
    ch_m = ch_sub.add_parser("masse", help="Masse molaire (g/mol) d'une formule chimique")
    ch_m.add_argument("--formule", required=True, help="ex: H2SO4, FeCl3")
    ch_m.add_argument("--json", action="store_true")
    ch_m.set_defaults(func=cmd_chimie_masse)
    ch_e = ch_sub.add_parser("equilibrer", help="Équilibrer une équation 'A + B -> C'")
    ch_e.add_argument("equation")
    ch_e.add_argument("--json", action="store_true")
    ch_e.set_defaults(func=cmd_chimie_equilibrer)
    ch_l = ch_sub.add_parser("limitant", help="Réactif limitant et avancement max")
    ch_l.add_argument("--equation", required=True, help="ex: 'Fe + Cl2 -> FeCl3'")
    ch_l.add_argument("--quantites", required=True, help="formule=valeur,... ex: 'Fe=5,Cl2=2'")
    ch_l.add_argument("--unite", choices=["mol", "g"], default="mol")
    ch_l.add_argument("--json", action="store_true")
    ch_l.set_defaults(func=cmd_chimie_limitant)
    ch_s = ch_sub.add_parser("smiles", help="Valider un SMILES (formule, masse, structure)")
    ch_s.add_argument("--smiles", required=True)
    ch_s.add_argument("--json", action="store_true")
    ch_s.set_defaults(func=cmd_chimie_smiles)

    p = sub.add_parser("eaux", help="Traitement des eaux : bilans, dépassements, doses, filières (100 %% local)")
    ea_sub = p.add_subparsers(dest="eaux_cmd", required=True)
    ea_d = ea_sub.add_parser("depassement", help="Comparer une mesure à une limite de rejet")
    ea_d.add_argument("--parametre", required=True)
    ea_d.add_argument("--mesure", type=float, required=True, help="mg/L")
    ea_d.add_argument("--limite", type=float, required=True, help="mg/L")
    ea_d.add_argument("--formule", help="formule chimique pour l'écart en mmol/L (ex: S, Cu)")
    ea_d.add_argument("--json", action="store_true")
    ea_d.set_defaults(func=cmd_eaux_depassement)
    ea_b = ea_sub.add_parser("bilan", help="Charges polluantes journalières (kg/j)")
    ea_b.add_argument("--debit", type=float, required=True, help="m3/j")
    ea_b.add_argument("--concentrations", required=True, help="param=valeur,... en mg/L (ex: 'DCO=450,S=2.3')")
    ea_b.add_argument("--json", action="store_true")
    ea_b.set_defaults(func=cmd_eaux_bilan)
    ea_dose = ea_sub.add_parser("dose", help="Dose théorique de réactif (kg/j) via stœchiométrie vérifiée")
    ea_dose.add_argument("--equation", required=True, help="ex: 'Fe + S -> FeS'")
    ea_dose.add_argument("--cible", required=True, help="polluant à abattre (formule)")
    ea_dose.add_argument("--reactif", required=True, help="formule du réactif dosé")
    ea_dose.add_argument("--mesure", type=float, required=True, help="mg/L")
    ea_dose.add_argument("--limite", type=float, required=True, help="mg/L")
    ea_dose.add_argument("--debit", type=float, required=True, help="m3/j")
    ea_dose.add_argument("--json", action="store_true")
    ea_dose.set_defaults(func=cmd_eaux_dose)
    ea_c = ea_sub.add_parser("comparer", help="Comparer les filières biologiques (poids des critères)")
    ea_c.add_argument("--poids", required=True, help="critere=poids,... (ex: 'cout_exploitation=3,qualite_rejet=5')")
    ea_c.add_argument("--json", action="store_true")
    ea_c.set_defaults(func=cmd_eaux_comparer)
    ea_o = ea_sub.add_parser("osmose", help="Modèle d'osmose inverse 0D (WaterTAP, solveur IPOPT requis)")
    ea_o.add_argument("--debit", type=float, default=1.0, help="débit d'alimentation (kg/s)")
    ea_o.add_argument("--salinite", type=float, default=35.0, help="TDS alimentation (g/L)")
    ea_o.add_argument("--pression", type=float, default=50.0, help="pression d'alimentation (bar)")
    ea_o.add_argument("--aire", type=float, default=50.0, help="aire membranaire (m2)")
    ea_o.add_argument("--json", action="store_true")
    ea_o.set_defaults(func=cmd_eaux_osmose)
    ea_n = ea_sub.add_parser("nanofiltration", help="Modèle de nanofiltration 0D (WaterTAP, IPOPT requis)")
    ea_n.add_argument("--debit", type=float, default=1.0, help="débit d'alimentation (kg/s)")
    ea_n.add_argument("--salinite", type=float, default=10.0, help="TDS alimentation (g/L)")
    ea_n.add_argument("--pression", type=float, default=10.0, help="pression d'alimentation (bar)")
    ea_n.add_argument("--recovery", type=float, default=0.5, help="taux de récupération solvent (0-1)")
    ea_n.add_argument("--aire", type=float, default=500.0, help="aire membranaire (m2)")
    ea_n.add_argument("--rejet", type=float, default=0.5, help="rejet NaCl [0-1[")
    ea_n.add_argument("--json", action="store_true")
    ea_n.set_defaults(func=cmd_eaux_nanofiltration)
    ea_ad = ea_sub.add_parser("digestion", help="Digesteur anaérobie ADM1 (WaterTAP, IPOPT requis) : biogaz CH4, DCO sortie")
    ea_ad.add_argument("--debit", type=float, default=170.0, help="débit alimentation (m3/j)")
    ea_ad.add_argument("--volume-liquide", type=float, default=3400.0, help="volume liquide (m3)")
    ea_ad.add_argument("--volume-gaz", type=float, default=300.0, help="volume gaz (m3)")
    ea_ad.add_argument("--temperature", type=float, default=35.0, help="température (°C)")
    ea_ad.add_argument("--json", action="store_true")
    ea_ad.set_defaults(func=cmd_eaux_digestion)
    ea_ae = ea_sub.add_parser("aeration", help="Bassin d'aération ASM1 (WaterTAP, IPOPT requis)")
    ea_ae.add_argument("--debit", type=float, default=20648.0, help="débit (m3/j)")
    ea_ae.add_argument("--volume", type=float, default=500.0, help="volume du bassin (m3)")
    ea_ae.add_argument("--o2", type=float, default=2e-3, help="O2 injecté (g/m3/s)")
    ea_ae.add_argument("--temperature", type=float, default=35.0, help="température (°C)")
    ea_ae.add_argument("--json", action="store_true")
    ea_ae.set_defaults(func=cmd_eaux_aeration)
    ea_cl = ea_sub.add_parser("clarification", help="Clarificateur ASM1 (WaterTAP, IPOPT requis)")
    ea_cl.add_argument("--debit", type=float, default=18446.0, help="débit (m3/j)")
    ea_cl.add_argument("--frac-soluble", type=float, default=0.993)
    ea_cl.add_argument("--frac-particulaire", type=float, default=0.5192)
    ea_cl.add_argument("--json", action="store_true")
    ea_cl.set_defaults(func=cmd_eaux_clarification)
    ea_a2 = ea_sub.add_parser("aeration-asm2d", help="Bassin d'aération ASM2d Bio-P (WaterTAP, IPOPT requis)")
    ea_a2.add_argument("--debit", type=float, default=20648.0, help="m3/j")
    ea_a2.add_argument("--volume", type=float, default=1000.0, help="m3")
    ea_a2.add_argument("--o2", type=float, default=2e-3, help="g/m3/s")
    ea_a2.add_argument("--temperature", type=float, default=20.0, help="°C")
    ea_a2.add_argument("--json", action="store_true")
    ea_a2.set_defaults(func=cmd_eaux_aeration_asm2d)
    ea_ix = ea_sub.add_parser("echange-ions", help="Résine échangeuse d'ions 0D Freundlich (WaterTAP, IPOPT requis)")
    ea_ix.add_argument("--debit", type=float, default=0.5, help="débit (m3/s)")
    ea_ix.add_argument("--conc", type=float, default=1e-6, help="concentration ion cible (kg/m3)")
    ea_ix.add_argument("--colonnes", type=int, default=16)
    ea_ix.add_argument("--json", action="store_true")
    ea_ix.set_defaults(func=cmd_eaux_echange_ions)
    ea_bo = ea_sub.add_parser("boues", help="Production de boues (kg MS/j)")
    ea_bo.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    ea_bo.add_argument("--mes-in", type=float, default=300.0, help="g/m3")
    ea_bo.add_argument("--mes-out", type=float, default=20.0, help="g/m3")
    ea_bo.add_argument("--dco-in", type=float, default=450.0, help="g/m3")
    ea_bo.add_argument("--dco-out", type=float, default=50.0, help="g/m3")
    ea_bo.add_argument("--rendement", type=float, default=0.45, help="kg MS/kg DCO")
    ea_bo.add_argument("--json", action="store_true")
    ea_bo.set_defaults(func=cmd_eaux_boues)
    ea_cg = ea_sub.add_parser("coagulation", help="Consommation de coagulant (kg/j)")
    ea_cg.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    ea_cg.add_argument("--dose", type=float, default=30.0, help="mg/L")
    ea_cg.add_argument("--reactif", default="FeCl3")
    ea_cg.add_argument("--json", action="store_true")
    ea_cg.set_defaults(func=cmd_eaux_coagulation)
    ea_g = ea_sub.add_parser("gac", help="Dimensionnement charbon actif (Freundlich)")
    ea_g.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    ea_g.add_argument("--c0", type=float, default=10.0, help="g/m3 en entrée")
    ea_g.add_argument("--ce", type=float, default=1.0, help="g/m3 visée en sortie")
    ea_g.add_argument("--k", type=float, default=5.0)
    ea_g.add_argument("--n", type=float, default=2.5)
    ea_g.add_argument("--json", action="store_true")
    ea_g.set_defaults(func=cmd_eaux_gac)
    ea_t = ea_sub.add_parser("tour", help="Tour de refroidissement : évaporation, purge, appoint")
    ea_t.add_argument("--debit", type=float, default=500.0, help="m3/h circulation")
    ea_t.add_argument("--delta-t", type=float, default=10.0, help="°C")
    ea_t.add_argument("--pertes", type=float, default=1.0, help="%% évaporation")
    ea_t.add_argument("--cycles", type=float, default=5.0)
    ea_t.add_argument("--json", action="store_true")
    ea_t.set_defaults(func=cmd_eaux_tour)
    ea_ch = ea_sub.add_parser("chaudiere", help="Eau de chaudière : sels, purge")
    ea_ch.add_argument("--durete", type=float, default=0.0, help="TH entrée (mmol/L)")
    ea_ch.add_argument("--salinite", type=float, default=100.0, help="mg/L")
    ea_ch.add_argument("--purge", type=float, default=5.0, help="%% purge")
    ea_ch.add_argument("--debit", type=float, default=1.0, help="vapeur t/h")
    ea_ch.add_argument("--json", action="store_true")
    ea_ch.set_defaults(func=cmd_eaux_chaudiere)
    ea_dim = ea_sub.add_parser("dim",
        help="Namespace « couche physique » (niveau 3-4) : eaux dim <fonction> --params k=v,... "
             "(Hazen, DAF, G.t, LSI, UF, UV, SOR, ZLD, MBBR, DTG, PHREEQC, filiere...)")
    ea_dim.add_argument("fonction", choices=[
        "decanteur_hazen", "daf", "floculation", "pertes_charge", "pompage", "npsh",
        "lsi_rsi", "solubilite_metal", "ratio_fe_p", "membrane_uf", "permeabilite",
        "ct_desinfection", "breakpoint_chlore", "dose_uv", "sor_depuis_aor", "opex_m3",
        "bpe_elevation", "bilan_evaporation", "mbbr", "filtres_plantes", "sbr",
        "bassin_tampon", "stress_dtg", "equilibre_phreeqc", "fractionnement_dco", "filiere"])
    ea_dim.add_argument("--params", default="", help="k=v,k2=v2 (valeurs numériques)")
    ea_dim.add_argument("--json", action="store_true")
    ea_dim.set_defaults(func=cmd_eaux_dim)

    # Flags transverses Phase 4 sur toutes les sous-commandes chimie/eaux
    for _sub in (ch_sub, ea_sub):
        for _nom, _sp in _sub.choices.items():
            if "--strict" not in _sp._option_string_actions:
                _sp.add_argument("--strict", action="store_true",
                                 help="échoue si la confiance du résultat < --confiance-min")
                _sp.add_argument("--confiance-min", type=int, default=None,
                                 help="seuil de confiance pour --strict (défaut: config)")
                _sp.add_argument("--fiche", action="store_true",
                                 help="archive la fiche_calcul en JSON (dossier config)")
