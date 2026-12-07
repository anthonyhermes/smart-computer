#!/usr/bin/env python3
"""
CLI du package « eaux » (hermes-eaux).

Point d'entrée autonome de l'atelier traitement des eaux : expose les mêmes
commandes que la CLI `hermes` (sous-commandes `eaux ...`, `parcours-eaux`,
ingestion labo) en déléguant 100 % des calculs à `hermes_local.espaces.eaux*`
— aucun code métier n'est dupliqué ici.

Exemples :
    hermes-eaux depassement --parametre S --mesure 2.3 --limite 0.5 --json
    hermes-eaux bilan --debit 1000 --concentrations DCO=450,S=2.3
    hermes-eaux dim decanteur_hazen --params debit_m3_h=50
    hermes-eaux parcours-eaux mesures.csv --apply
    hermes-eaux labo parser export_labo.csv
    python -m eaux --help

Compatibilité : Python 3.12+
"""

import argparse
import json
import sys
from typing import Any, Dict, List, Optional


def _print_json(data: Any) -> None:
    """Affiche un résultat en JSON indenté (UTF-8, sans perte)."""
    print(json.dumps(data, indent=2, ensure_ascii=False))


def _parse_kv_float(texte: str) -> Dict[str, float]:
    """Parse 'k=v,k2=v2' en dictionnaire de flottants."""
    res: Dict[str, float] = {}
    for paire in (texte or "").split(","):
        if "=" in paire:
            k, v = paire.split("=", 1)
            res[k.strip()] = float(v.strip())
    return res


def _parse_kv(texte: str) -> Dict[str, Any]:
    """Parse 'k=v,k2=v2' en dictionnaire (valeur numérique si possible, sinon texte)."""
    res: Dict[str, Any] = {}
    for paire in (texte or "").split(","):
        if "=" in paire:
            k, v = paire.split("=", 1)
            v = v.strip()
            try:
                res[k.strip()] = float(v)
            except ValueError:
                res[k.strip()] = v
    return res


def _sortir(args, res: Dict[str, Any], lignes: List[str]) -> int:
    """Affiche le résultat : JSON si --json, sinon les lignes texte."""
    if getattr(args, "json", False):
        _print_json(res)
        return 0
    print("\n".join(lignes))
    return 0


# ---------------------------------------------------------------------------
# Handlers (délèguent aux modules hermes_local.espaces.eaux*)
# ---------------------------------------------------------------------------


def cmd_depassement(args) -> int:
    """Compare une mesure à une limite de rejet."""
    from hermes_local.espaces.eaux import EauxError, depassement
    try:
        res = depassement(args.parametre, args.mesure, args.limite, formule=args.formule or "")
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{res['parametre']} : {res['mesure_mg_l']} mg/L (limite {res['limite_mg_l']} mg/L)",
              f"Ratio x{res['ratio']} — {'DÉPASSEMENT' if res['depasse'] else 'conforme'}"]
    if "ecart_mmol_l" in res:
        lignes.append(f"Écart : {res['ecart_mg_l']} mg/L = {res['ecart_mmol_l']} mmol/L")
    return _sortir(args, res, lignes)


def cmd_bilan(args) -> int:
    """Charges polluantes journalières (kg/j)."""
    from hermes_local.espaces.eaux import EauxError, bilan_charges
    try:
        res = bilan_charges(args.debit, _parse_kv_float(args.concentrations))
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Débit : {res['debit_m3_j']} m3/j"] + [
        f"  {p} : {v} kg/j" for p, v in res["charges_kg_j"].items()
    ] + [f"Total : {res['total_kg_j']} kg/j"]
    return _sortir(args, res, lignes)


def cmd_dose(args) -> int:
    """Dose théorique de réactif (kg/j) via stœchiométrie vérifiée."""
    from hermes_local.espaces.eaux import EauxError, dose_reactif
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
    return _sortir(args, res, lignes)


def cmd_comparer(args) -> int:
    """Compare les filières biologiques (poids des critères)."""
    from hermes_local.espaces.eaux import CRITERES, EauxError, comparer_filieres
    try:
        res = comparer_filieres(_parse_kv_float(args.poids))
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Critères : {', '.join(CRITERES)}", "Classement (score /5) :"] + [
        f"  {i + 1}. {f} : {res['scores'][f]}" for i, f in enumerate(res["classement"])
    ]
    return _sortir(args, res, lignes)


def cmd_boues(args) -> int:
    """Production de boues (kg MS/j)."""
    from hermes_local.espaces.eaux import EauxError, production_boues
    try:
        res = production_boues(args.debit, args.mes_in, args.mes_out, args.dco_in, args.dco_out,
                               rendement_y=args.rendement)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"MES retenues : {res['mes_retenues_kg_j']} kg/j, DCO éliminée : {res['dco_eliminee_kg_j']} kg/j",
              f"Boues produites : {res['boues_ms_kg_j']} kg MS/j"]
    return _sortir(args, res, lignes)


def cmd_coagulation(args) -> int:
    """Consommation de coagulant (kg/j)."""
    from hermes_local.espaces.eaux import EauxError, dose_coagulant
    try:
        res = dose_coagulant(args.debit, args.dose, reactif=args.reactif)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{res['reactif']} (M = {res['masse_molaire_g_mol']} g/mol) à {res['dose_mg_l']} mg/L : {res['conso_kg_j']} kg/j"]
    return _sortir(args, res, lignes)


def cmd_gac(args) -> int:
    """Dimensionnement charbon actif (Freundlich)."""
    from hermes_local.espaces.eaux import EauxError, gac_freundlich
    try:
        res = gac_freundlich(args.debit, args.c0, args.ce, k=args.k, n=args.n)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"qe = {res['qe_g_kg']} g/kg, charge {res['charge_kg_j']} kg/j",
              f"Masse GAC : {res['masse_gac_kg']} kg, lit {res['volume_lit_m3']} m3, durée de vie {res['duree_vie_j']} j"]
    return _sortir(args, res, lignes)


def cmd_tour(args) -> int:
    """Tour de refroidissement : évaporation, purge, appoint."""
    from hermes_local.espaces.eaux import EauxError, tour_refroidissement
    try:
        res = tour_refroidissement(args.debit, args.delta_t, pertes_evap_pct=args.pertes,
                                   cycles=args.cycles)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Évaporation : {res['evaporation_m3_h']} m3/h, purge : {res['purge_m3_h']} m3/h, "
              f"appoint : {res['appoint_m3_h']} m3/h ({res['cycles']} cycles)"]
    return _sortir(args, res, lignes)


def cmd_chaudiere(args) -> int:
    """Eau de chaudière : sels, purge."""
    from hermes_local.espaces.eaux import EauxError, chaudiere
    try:
        res = chaudiere(durete_th_mmol=args.durete, salinite_eau_mg_l=args.salinite,
                         purge_pct=args.purge, debit_vapeur_t_h=args.debit)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"TH entrée : {res['dureté_entree_th_mmol']} mmol/L, sels apportés : {res['sels_apportes_kg_j']} kg/j",
              f"Purge : {res['purge_pct']} % = {res['debit_purge_t_h']} t/h — {res['rappel']}"]
    return _sortir(args, res, lignes)


_FONCTIONS_DIM = [
    "decanteur_hazen", "daf", "floculation", "pertes_charge", "pompage", "npsh",
    "lsi_rsi", "solubilite_metal", "ratio_fe_p", "membrane_uf", "permeabilite",
    "ct_desinfection", "breakpoint_chlore", "dose_uv", "sor_depuis_aor", "opex_m3",
    "bpe_elevation", "bilan_evaporation", "mbbr", "filtres_plantes", "sbr",
    "bassin_tampon", "stress_dtg", "equilibre_phreeqc", "fractionnement_dco", "filiere"]


def cmd_dim(args) -> int:
    """Namespace « couche physique » (niveau 3-4) : eaux dim <fonction> --params k=v,..."""
    import hermes_local.espaces.eaux_dim as dim
    from hermes_local.espaces.eaux import EauxError
    fonc = getattr(dim, args.fonction, None)
    if fonc is None:
        print(f"Erreur : fonction inconnue {args.fonction}", file=sys.stderr)
        return 1
    try:
        res = fonc(**_parse_kv(args.params))
    except (EauxError, TypeError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{args.fonction} :"] + [f"  {k} = {v}" for k, v in res.items()]
    return _sortir(args, res, lignes)


def cmd_osmose(args) -> int:
    """Modèle d'osmose inverse 0D (WaterTAP, solveur IPOPT requis)."""
    from hermes_local.espaces.eaux import EauxError
    from hermes_local.espaces.eaux_watertap import osmose_inverse
    try:
        res = osmose_inverse(debit_kg_s=args.debit, salinite_g_l=args.salinite,
                             pression_feed_bar=args.pression, aire_m2=args.aire)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Récupération massique : {res['recuperation_massique'] * 100:.1f} %",
        f"Perméat : {res['permeat_kg_s']} kg/s à {res['permeat_nacl_g_l']} g/L NaCl",
        f"Rétentat : {res['retentat_kg_s']} kg/s à {res['retentat_nacl_g_l']} g/L NaCl",
    ]
    return _sortir(args, res, lignes)


def cmd_nanofiltration(args) -> int:
    """Modèle de nanofiltration 0D (WaterTAP, IPOPT requis)."""
    from hermes_local.espaces.eaux import EauxError
    from hermes_local.espaces.eaux_watertap import nanofiltration
    try:
        res = nanofiltration(debit_kg_s=args.debit, salinite_g_l=args.salinite,
                             pression_feed_bar=args.pression, recovery=args.recovery,
                             aire_m2=args.aire, rejet_nacl=args.rejet)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Récupération solvant : {res['recovery_solvant'] * 100:.1f} %, rejet NaCl : {res['rejet_nacl'] * 100:.0f} %",
        f"Perméat : {res['permeat_kg_s']} kg/s à {res['permeat_nacl_g_l']} g/L NaCl",
        f"Rétentat à {res['retentat_nacl_g_l']} g/L NaCl",
    ]
    return _sortir(args, res, lignes)


def cmd_digestion(args) -> int:
    """Digesteur anaérobie ADM1 (WaterTAP, IPOPT requis)."""
    from hermes_local.espaces.eaux import EauxError
    from hermes_local.espaces.eaux_watertap import digestion_anaerobie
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
    return _sortir(args, res, lignes)


def cmd_aeration(args) -> int:
    """Bassin d'aération ASM1 (WaterTAP, IPOPT requis)."""
    from hermes_local.espaces.eaux import EauxError
    from hermes_local.espaces.eaux_watertap import bassin_aeration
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
    return _sortir(args, res, lignes)


def cmd_clarification(args) -> int:
    """Clarificateur ASM1 (WaterTAP, IPOPT requis)."""
    from hermes_local.espaces.eaux import EauxError
    from hermes_local.espaces.eaux_watertap import clarification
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
    return _sortir(args, res, lignes)


def cmd_aeration_asm2d(args) -> int:
    """Bassin d'aération ASM2d Bio-P (WaterTAP, IPOPT requis)."""
    from hermes_local.espaces.eaux import EauxError
    from hermes_local.espaces.eaux_watertap import bassin_aeration_asm2d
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
    return _sortir(args, res, lignes)


def cmd_echange_ions(args) -> int:
    """Résine échangeuse d'ions 0D Freundlich (WaterTAP, IPOPT requis)."""
    from hermes_local.espaces.eaux import EauxError
    from hermes_local.espaces.eaux_watertap import echange_ions
    try:
        res = echange_ions(debit_m3_s=args.debit, conc_cible_kg_m3=args.conc,
                           nombre_colonnes=args.colonnes)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Modèle : {res['modele']} (solveur : {res['solveur']})",
              f"Capacité résine eq : {res['capacite_resine_eq']}, inutilisée : {res['capacite_resine_inutilisee']}, BV : {res['bv']}"]
    return _sortir(args, res, lignes)


def cmd_parcours_eaux(args) -> int:
    """C19 : parcours automatisé d'analyse de rejet industriel (dry-run par défaut)."""
    from hermes_local.espaces.eaux_parcours import executer_parcours
    _print_json(executer_parcours(args.fichier, dry_run=not args.apply,
                                  niveau_max=args.niveau))
    return 0


def cmd_labo_parser(args) -> int:
    """Parse un export labo (CSV SANDRE) sans rien écrire."""
    from hermes_local.espaces.eaux_ingestion import IngestionError, parser_export_labo
    try:
        res = parser_export_labo(args.fichier)
    except (IngestionError, OSError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _sortir(args, {"fichier": args.fichier, "lignes": res}, [
        f"{len(res)} ligne(s) parsée(s) dans {args.fichier}"])


def cmd_labo_ingerer(args) -> int:
    """Ingère un export labo dans la base site (empreinte SHA-256, idempotent)."""
    from hermes_local.espaces.eaux_ingestion import IngestionError, ingerer_labo
    try:
        res = ingerer_labo(args.fichier, id_site=args.site, forcer=args.forcer)
    except (IngestionError, OSError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _sortir(args, res, [
        f"Campagne {res.get('id_campagne', '?')} — {res.get('nb_lignes', '?')} ligne(s), site {res.get('id_site', '?')}"
        + (f", doublon forcé" if res.get("force") else "")])


def cmd_rapport(args) -> int:
    """Génère un rapport HTML (ou PDF si weasyprint installé) depuis une fiche_calcul."""
    from hermes_local.espaces.eaux_report import ReportError, rapport_html, rapport_pdf
    if args.fiche_fichier:
        try:
            fiche_json = open(args.fiche_fichier, encoding="utf-8").read()
        except OSError as e:
            print(f"Erreur : {e}", file=sys.stderr)
            return 1
    else:
        fiche_json = args.fiche
    try:
        res = rapport_html(fiche_json) if args.format == "html" else rapport_pdf(fiche_json)
    except ReportError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    if args.sortie and res.get("html"):
        with open(args.sortie, "w", encoding="utf-8") as f:
            f.write(res["html"])
        res = {k: v for k, v in res.items() if k != "html"}
        res["sortie"] = args.sortie
    return _sortir(args, res, [f"Rapport {res['format']} généré ({res['taille_octets']} octets)"])


# ---------------------------------------------------------------------------
# Construction du parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    """Construit le parser argparse de la CLI hermes-eaux."""
    parser = argparse.ArgumentParser(
        prog="hermes-eaux",
        description="Atelier traitement des eaux de Hermes Local — calculs 100 % déterministes, 100 % local "
                    "(délègue à hermes_local.espaces.eaux*, aucun code dupliqué).",
    )
    sub = parser.add_subparsers(dest="commande", required=True)

    p = sub.add_parser("depassement", help="Comparer une mesure à une limite de rejet")
    p.add_argument("--parametre", required=True)
    p.add_argument("--mesure", type=float, required=True, help="mg/L")
    p.add_argument("--limite", type=float, required=True, help="mg/L")
    p.add_argument("--formule", help="formule chimique pour l'écart en mmol/L (ex: S, Cu)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_depassement)

    p = sub.add_parser("bilan", help="Charges polluantes journalières (kg/j)")
    p.add_argument("--debit", type=float, required=True, help="m3/j")
    p.add_argument("--concentrations", required=True, help="param=valeur,... en mg/L (ex: 'DCO=450,S=2.3')")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_bilan)

    p = sub.add_parser("dose", help="Dose théorique de réactif (kg/j) via stœchiométrie vérifiée")
    p.add_argument("--equation", required=True, help="ex: 'Fe + S -> FeS'")
    p.add_argument("--cible", required=True, help="polluant à abattre (formule)")
    p.add_argument("--reactif", required=True, help="formule du réactif dosé")
    p.add_argument("--mesure", type=float, required=True, help="mg/L")
    p.add_argument("--limite", type=float, required=True, help="mg/L")
    p.add_argument("--debit", type=float, required=True, help="m3/j")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_dose)

    p = sub.add_parser("comparer", help="Comparer les filières biologiques (poids des critères)")
    p.add_argument("--poids", required=True, help="critere=poids,... (ex: 'cout_exploitation=3,qualite_rejet=5')")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_comparer)

    p = sub.add_parser("boues", help="Production de boues (kg MS/j)")
    p.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    p.add_argument("--mes-in", type=float, default=300.0, help="g/m3")
    p.add_argument("--mes-out", type=float, default=20.0, help="g/m3")
    p.add_argument("--dco-in", type=float, default=450.0, help="g/m3")
    p.add_argument("--dco-out", type=float, default=50.0, help="g/m3")
    p.add_argument("--rendement", type=float, default=0.45, help="kg MS/kg DCO")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_boues)

    p = sub.add_parser("coagulation", help="Consommation de coagulant (kg/j)")
    p.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    p.add_argument("--dose", type=float, default=30.0, help="mg/L")
    p.add_argument("--reactif", default="FeCl3")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_coagulation)

    p = sub.add_parser("gac", help="Dimensionnement charbon actif (Freundlich)")
    p.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    p.add_argument("--c0", type=float, default=10.0, help="g/m3 en entrée")
    p.add_argument("--ce", type=float, default=1.0, help="g/m3 visée en sortie")
    p.add_argument("--k", type=float, default=5.0)
    p.add_argument("--n", type=float, default=2.5)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_gac)

    p = sub.add_parser("tour", help="Tour de refroidissement : évaporation, purge, appoint")
    p.add_argument("--debit", type=float, default=500.0, help="m3/h circulation")
    p.add_argument("--delta-t", type=float, default=10.0, help="°C")
    p.add_argument("--pertes", type=float, default=1.0, help="% évaporation")
    p.add_argument("--cycles", type=float, default=5.0)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_tour)

    p = sub.add_parser("chaudiere", help="Eau de chaudière : sels, purge")
    p.add_argument("--durete", type=float, default=0.0, help="TH entrée (mmol/L)")
    p.add_argument("--salinite", type=float, default=100.0, help="mg/L")
    p.add_argument("--purge", type=float, default=5.0, help="% purge")
    p.add_argument("--debit", type=float, default=1.0, help="vapeur t/h")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_chaudiere)

    p = sub.add_parser("dim", help="Namespace « couche physique » (niveau 3-4) : "
                                    "hermes-eaux dim <fonction> --params k=v,...")
    p.add_argument("fonction", choices=_FONCTIONS_DIM)
    p.add_argument("--params", default="", help="k=v,k2=v2 (valeurs numériques ou texte)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_dim)

    p = sub.add_parser("osmose", help="Modèle d'osmose inverse 0D (WaterTAP, solveur IPOPT requis)")
    p.add_argument("--debit", type=float, default=1.0, help="débit d'alimentation (kg/s)")
    p.add_argument("--salinite", type=float, default=35.0, help="TDS alimentation (g/L)")
    p.add_argument("--pression", type=float, default=50.0, help="pression d'alimentation (bar)")
    p.add_argument("--aire", type=float, default=50.0, help="aire membranaire (m2)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_osmose)

    p = sub.add_parser("nanofiltration", help="Modèle de nanofiltration 0D (WaterTAP, IPOPT requis)")
    p.add_argument("--debit", type=float, default=1.0, help="débit d'alimentation (kg/s)")
    p.add_argument("--salinite", type=float, default=10.0, help="TDS alimentation (g/L)")
    p.add_argument("--pression", type=float, default=10.0, help="pression d'alimentation (bar)")
    p.add_argument("--recovery", type=float, default=0.5, help="taux de récupération solvent (0-1)")
    p.add_argument("--aire", type=float, default=500.0, help="aire membranaire (m2)")
    p.add_argument("--rejet", type=float, default=0.5, help="rejet NaCl [0-1[")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_nanofiltration)

    p = sub.add_parser("digestion", help="Digesteur anaérobie ADM1 (WaterTAP, IPOPT requis) : biogaz CH4, DCO sortie")
    p.add_argument("--debit", type=float, default=170.0, help="débit alimentation (m3/j)")
    p.add_argument("--volume-liquide", type=float, default=3400.0, help="volume liquide (m3)")
    p.add_argument("--volume-gaz", type=float, default=300.0, help="volume gaz (m3)")
    p.add_argument("--temperature", type=float, default=35.0, help="température (°C)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_digestion)

    p = sub.add_parser("aeration", help="Bassin d'aération ASM1 (WaterTAP, IPOPT requis)")
    p.add_argument("--debit", type=float, default=20648.0, help="débit (m3/j)")
    p.add_argument("--volume", type=float, default=500.0, help="volume du bassin (m3)")
    p.add_argument("--o2", type=float, default=2e-3, help="O2 injecté (g/m3/s)")
    p.add_argument("--temperature", type=float, default=35.0, help="température (°C)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_aeration)

    p = sub.add_parser("clarification", help="Clarificateur ASM1 (WaterTAP, IPOPT requis)")
    p.add_argument("--debit", type=float, default=18446.0, help="débit (m3/j)")
    p.add_argument("--frac-soluble", type=float, default=0.993)
    p.add_argument("--frac-particulaire", type=float, default=0.5192)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_clarification)

    p = sub.add_parser("aeration-asm2d", help="Bassin d'aération ASM2d Bio-P (WaterTAP, IPOPT requis)")
    p.add_argument("--debit", type=float, default=20648.0, help="m3/j")
    p.add_argument("--volume", type=float, default=1000.0, help="m3")
    p.add_argument("--o2", type=float, default=2e-3, help="g/m3/s")
    p.add_argument("--temperature", type=float, default=20.0, help="°C")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_aeration_asm2d)

    p = sub.add_parser("echange-ions", help="Résine échangeuse d'ions 0D Freundlich (WaterTAP, IPOPT requis)")
    p.add_argument("--debit", type=float, default=0.5, help="débit (m3/s)")
    p.add_argument("--conc", type=float, default=1e-6, help="concentration ion cible (kg/m3)")
    p.add_argument("--colonnes", type=int, default=16)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_echange_ions)

    p = sub.add_parser("parcours-eaux", help="C19 : parcours analyse de rejet industriel (dry-run par défaut)")
    p.add_argument("fichier", help="CSV de mesures")
    p.add_argument("--niveau", type=int, default=1, choices=[1, 2, 3])
    p.add_argument("--apply", action="store_true", help="Exécuter (sinon dry-run)")
    p.set_defaults(func=cmd_parcours_eaux)

    p = sub.add_parser("labo", help="Ingestion des exports laboratoire (CSV SANDRE)")
    labo_sub = p.add_subparsers(dest="labo_cmd", required=True)
    lp = labo_sub.add_parser("parser", help="Parser un export labo sans rien écrire")
    lp.add_argument("fichier", help="CSV export labo")
    lp.add_argument("--json", action="store_true")
    lp.set_defaults(func=cmd_labo_parser)
    li = labo_sub.add_parser("ingerer", help="Ingérer un export labo dans la base site (idempotent)")
    li.add_argument("fichier", help="CSV export labo")
    li.add_argument("--site", required=True, help="identifiant du site (ex: STEP-VALLEE-01)")
    li.add_argument("--forcer", default="false", choices=["true", "false"],
                    help="réingérer même si l'empreinte existe déjà")
    li.add_argument("--json", action="store_true")
    li.set_defaults(func=cmd_labo_ingerer)

    p = sub.add_parser("rapport", help="Rapport HTML/PDF depuis une fiche_calcul JSON")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--fiche", help="fiche_calcul en JSON (chaîne inline)")
    g.add_argument("--fiche-fichier", help="chemin d'un fichier fiche_calcul JSON")
    p.add_argument("--format", choices=["html", "pdf"], default="html")
    p.add_argument("--sortie", help="écrire le HTML dans ce fichier (format html)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_rapport)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Point d'entrée de la CLI hermes-eaux (script console + python -m eaux)."""
    # Console Windows en cp1252 : forcer UTF-8 avec repli pour éviter les
    # UnicodeEncodeError sur les caractères non-ASCII (✓, é, …) dans les prints.
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            try:
                flux.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
