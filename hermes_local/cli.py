#!/usr/bin/env python3
"""
CLI unifiée de Hermes Local.

Point d'entrée unique pour toutes les fonctionnalités :
    python cli.py status
    python cli.py init               # crée l'arborescence des espaces pro/privé
    python cli.py espaces            # affiche l'arborescence (pro/privé + communs)
    python cli.py classer rapport.pdf   # classe par le contenu, sans déplacer
    python cli.py scan                  # scanne le dossier utilisateur (lecture seule) : fichiers utiles KB + suivi perso
    python cli.py scan --dossier ~/Documents --usage kb --nouveaux --json
    python cli.py scan --copier-inbox   # COPIE (jamais de déplacement) les fichiers trouvés vers tri/input
    python cli.py addin manifest --app word --sortie hermes-word.xml   # complément Office (volet Word, loopback)
    python cli.py chat "Bonjour"
    python cli.py translate --text "Hello" --lang en-fr
    python cli.py analyse --fichier rapport.pdf --sortie analyse.md
    python cli.py kb add document.pdf
    python cli.py kb search "clause de résiliation"
    python cli.py kb ask "Quelles sont les échéances du contrat ?"
    python cli.py taches add "Préparer la réunion" --priorite haute --echeance 2025-01-15
    python cli.py taches list --statut a_faire
    python cli.py taches extract --fichier compte_rendu.txt
    python cli.py notes --dossier ~/Notes --recherche "idée projet"
    python cli.py encrypt --fichier secret.txt
    python cli.py decrypt --fichier secret.txt.enc
    python cli.py decrypt --fichier secret.txt.enc --stdout   # clair vers stdout, aucun fichier créé
    python cli.py grep-enc "cholestérol"        # recherche dans les .enc (déchiffrement en mémoire)
    python cli.py decrypt-dir --dossier ~/.hermes_local/espace_prive/medical   # tout déchiffrer vers un dossier de travail 0700
    python cli.py encrypt-dir --dossier /tmp/hermes_session_x --supprimer-clair  # rechiffrer le dossier de travail

Compatibilité : Python 3.12+
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hermes_local.core.ia_local import ia_manager


def _print_json(data) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


from hermes_local.cli_secops import (  # C7 : domaine securite/backup extrait
    cmd_encrypt, cmd_privacy, cmd_decrypt, cmd_grep_enc, cmd_decrypt_dir,
    cmd_encrypt_dir, cmd_backup_run, cmd_backup_list, cmd_backup_restore,
)
from hermes_local.cli_chat import (  # C7 : domaine chat/sessions extrait
    cmd_chat, _get_sessions, cmd_sessions_list, cmd_sessions_show, cmd_sessions_rm,
)
from hermes_local.cli_kb import (  # C7 : domaine kb (base de connaissances) extrait
    _get_kb, cmd_kb_add, cmd_kb_search, cmd_kb_ask, cmd_kb_stats,
    cmd_kb_list, cmd_kb_rm, cmd_kb_dedup, cmd_kb_clear,
    cmd_kb_graph_link, cmd_kb_graph_show, cmd_kb_graph_stats,
)
from hermes_local.cli_profils import (  # C20 P3 : profils multi-utilisateurs (ADR-0006)
    cmd_profil_add, cmd_profil_list, cmd_profil_use,
)
from hermes_local.cli_skills import cmd_skill_pack, cmd_skill_verify  # lot7c2 : skills signés Ed25519 (C10 P3)


from hermes_local import (  # lot8a (C7) : modules de domaines extraits (handlers + register(sub))
    cli_agenda, cli_chimie_eaux, cli_contacts, cli_contexte, cli_dashboard, cli_daemon,
    cli_espaces, cli_feedback, cli_finances, cli_gen, cli_habitudes, cli_import, cli_ingest,
    cli_journal, cli_mail, cli_mcp, cli_memoire, cli_photos, cli_projets, cli_skills_exec,
    cli_systeme, cli_taches, cli_tri, cli_vault, cli_veille, cli_vision, cli_voix, cli_web
)
from hermes_local import (  # lot9 : domaines industriels (handlers + register(sub))
    cli_automatisme, cli_electricite, cli_electromecanique, cli_maintenance, cli_materiaux,
)
from hermes_local.cli_systeme import (  # lot8a : handlers importés depuis leur module
    cmd_doctor, cmd_status, cmd_ressources, cmd_ressources_modele, cmd_ressources_bench,
    cmd_ressources_catalogue, cmd_ressources_surveiller, cmd_serve, cmd_addin_manifest,
    cmd_addin_test, cmd_addin_office_js, cmd_cache_purge, cmd_purge,
)
from hermes_local.cli_espaces import (  # lot8a : handlers importés depuis leur module
    cmd_init, cmd_espaces,
)
from hermes_local.cli_tri import (  # lot8a : handlers importés depuis leur module
    cmd_classer, cmd_tri,
)
from hermes_local.cli_taches import (  # lot8a : handlers importés depuis leur module
    _get_taches, cmd_taches_add, cmd_taches_list, cmd_taches_done, cmd_taches_rm,
    cmd_taches_extract, cmd_taches_export, cmd_taches_stats, cmd_notes,
)
from hermes_local.cli_web import (  # lot8a : handlers importés depuis leur module
    cmd_search, cmd_run_code, cmd_web_fetch, cmd_web_search, cmd_web_resume,
)
from hermes_local.cli_memoire import (  # lot8a : handlers importés depuis leur module
    _get_memoire, cmd_memoire_add, cmd_memoire_recall, cmd_memoire_list, cmd_memoire_forget,
    cmd_memoire_stats, cmd_memoire_consolider, cmd_memoire_sync, _get_scheduler,
    cmd_scheduler_add_rappel, cmd_scheduler_add_recurrent,
    cmd_scheduler_add_echeances, cmd_scheduler_list, cmd_scheduler_rm, cmd_scheduler_run,
    cmd_scheduler_notifs,
)
from hermes_local.cli_skills_exec import (  # lot8a : handlers importés depuis leur module
    cmd_skills_list, cmd_skills_run,
)
from hermes_local.cli_agenda import (  # lot8a : handlers importés depuis leur module
    _get_agenda, cmd_agenda_add, cmd_agenda_list, cmd_agenda_next, cmd_agenda_rm,
    cmd_agenda_ics_export, cmd_agenda_ics_import,
)
from hermes_local.cli_projets import (  # lot8a : handlers importés depuis leur module
    _get_projets, cmd_projets_add, cmd_projets_list, cmd_projets_show, cmd_projets_rm,
    cmd_projets_task, cmd_projets_move, cmd_projets_jalon, cmd_projets_budget,
)
from hermes_local.cli_contacts import (  # lot8a : handlers importés depuis leur module
    _get_contacts, cmd_contacts_add, cmd_contacts_list, cmd_contacts_search, cmd_contacts_rm,
)
from hermes_local.cli_vision import (  # lot8a : handlers importés depuis leur module
    cmd_ner, cmd_vision,
)
from hermes_local.cli_gen import (  # lot8a : handlers importés depuis leur module
    cmd_diff, cmd_gen_list, cmd_gen_template, cmd_gen_pdf,
)
from hermes_local.cli_mail import (  # lot8a : handlers importés depuis leur module
    cmd_mail_lire,
)
from hermes_local.cli_vault import (  # lot8a : handlers importés depuis leur module
    _get_vault, cmd_vault_add, cmd_vault_get, cmd_vault_list, cmd_vault_search, cmd_vault_rm,
    cmd_vault_gen, cmd_key_rotate, cmd_backup_verify,
)
from hermes_local.cli_finances import (  # lot8a : handlers importés depuis leur module
    _get_finances, cmd_finances_add, cmd_finances_list, cmd_finances_import, cmd_finances_budget,
    cmd_finances_stats,
)
from hermes_local.cli_habitudes import (  # lot8a : handlers importés depuis leur module
    _get_habitudes, cmd_habitudes_add, cmd_habitudes_list, cmd_habitudes_check,
    cmd_habitudes_streak, cmd_habitudes_stats,
)
from hermes_local.cli_journal import (  # lot8a : handlers importés depuis leur module
    cmd_journal_ecrire, cmd_journal_lire, cmd_journal_list,
)
from hermes_local.cli_veille import (  # lot8a : handlers importés depuis leur module
    _get_veille, cmd_veille_flux, cmd_veille_signet, cmd_veille_list, cmd_veille_rm, cmd_veille_kb,
    cmd_veille_sujet_add, cmd_veille_sujet_list, cmd_veille_sujet_rm, _veille_collection,
    cmd_veille_run, cmd_veille_chercher, cmd_veille_source_add, cmd_veille_source_list,
    cmd_veille_source_rm, cmd_veille_source_run, cmd_veille_planifier,
)
from hermes_local.cli_voix import (  # lot8a : handlers importés depuis leur module
    cmd_voix_transcrire, cmd_voix_dire, cmd_voix_dispo,
)
from hermes_local.cli_import import (  # lot8a : handlers importés depuis leur module
    cmd_import_obsidian, cmd_import_todoist, cmd_import_csv,
)
from hermes_local.cli_dashboard import (  # lot8a : handlers importés depuis leur module
    cmd_dashboard, cmd_dashboard_hebdo,
)
from hermes_local.cli_ingest import (  # lot8a : handlers importés depuis leur module
    cmd_ingest, cmd_scan, cmd_relecture,
)
from hermes_local.cli_chimie_eaux import (  # lot8a : handlers importés depuis leur module
    _sauvegarder_fiche_si_demande, _appliquer_strict, _chimie_json_ou_texte, cmd_chimie_masse,
    cmd_chimie_equilibrer, cmd_chimie_limitant, cmd_chimie_smiles, cmd_eaux_depassement,
    cmd_eaux_bilan, cmd_eaux_dose, cmd_eaux_comparer, cmd_eaux_osmose, cmd_eaux_nanofiltration,
    cmd_eaux_digestion, cmd_eaux_aeration, cmd_eaux_clarification, cmd_eaux_echange_ions,
    cmd_eaux_boues, cmd_eaux_coagulation, cmd_eaux_gac, cmd_eaux_tour, cmd_eaux_chaudiere,
    cmd_eaux_dim, cmd_eaux_aeration_asm2d,
)
from hermes_local.cli_materiaux import (  # lot9 : handlers importés depuis leur module
    cmd_materiaux_compat, cmd_materiaux_limites, cmd_materiaux_poids, cmd_materiaux_epaisseur,
    cmd_materiaux_choix_filiere,
)
from hermes_local.cli_electricite import (  # lot9 : handlers importés depuis leur module
    cmd_electricite_section, cmd_electricite_chute, cmd_electricite_disjoncteur,
    cmd_electricite_moteur, cmd_electricite_neutre, cmd_electricite_ip, cmd_electricite_batterie,
    cmd_electricite_icc, cmd_electricite_table,
)
from hermes_local.cli_automatisme import (  # lot9 : handlers importés depuis leur module
    cmd_automatisme_capteur, cmd_automatisme_pid_regler, cmd_automatisme_pid_simuler,
    cmd_automatisme_grafcet, cmd_automatisme_modbus_crc, cmd_automatisme_modbus_convert,
    cmd_automatisme_modbus_registres, cmd_automatisme_variateur, cmd_automatisme_schema,
)
from hermes_local.cli_maintenance import (  # lot9 : handlers importés depuis leur module
    cmd_maintenance_mtbf, cmd_maintenance_weibull, cmd_maintenance_preventif,
    cmd_maintenance_vibration, cmd_maintenance_lubrification, cmd_maintenance_plan,
    cmd_maintenance_gmao,
)
from hermes_local.cli_electromecanique import (  # lot9 : handlers importés depuis leur module
    cmd_electromec_pompe, cmd_electromec_npsh, cmd_electromec_point_fonctionnement,
    cmd_electromec_similitude, cmd_electromec_ventilateur, cmd_electromec_reducteur,
    cmd_electromec_moteur, cmd_electromec_accouplement,
)

def cmd_mission(args) -> int:
    """C12 : exécute une mission via l'orchestrateur (dry-run par défaut)."""
    from hermes_local.core.orchestrateur import Orchestrateur, NIVEAU_AUTONOME
    orch = Orchestrateur()
    rapport = orch.executer(args.demande, niveau_max=args.niveau,
                            dry_run=not args.apply, confirmed=args.apply)
    _print_json(rapport.to_dict())
    return 0 if rapport.ok else 1


def cmd_parcours_eaux(args) -> int:
    """C19 : parcours automatisé d'analyse de rejet industriel (dry-run par défaut)."""
    from hermes_local.espaces.eaux_parcours import executer_parcours
    _print_json(executer_parcours(args.fichier, dry_run=not args.apply,
                                  niveau_max=args.niveau))
    return 0


def cmd_translate(args) -> int:
    sensible = getattr(args, "sensible", False)
    if args.local_only or sensible:
        ia_manager.mistral.api_key = None
    if sensible:
        print("[mode sensible : local-only, sans cache]", file=sys.stderr)
    if args.text:
        texte = args.text
    elif args.fichier:
        texte = Path(args.fichier).read_text(encoding="utf-8")
    else:
        print("Précisez --text ou --fichier", file=sys.stderr)
        return 2
    from_lang, to_lang = args.lang.split("-")
    if args.dry_run:
        from hermes_local.core.config import Config
        nb_chunks = max(1, -(-len(texte) // Config.TRANSLATION_CHUNK_SIZE))
        _print_json({
            "mode": "dry-run",
            "entree": args.fichier or "--text",
            "lang": args.lang,
            "caracteres": len(texte),
            "chunks_estimes": nb_chunks,
            "effets": "aucun appel backend, aucune écriture, aucun cache modifié",
        })
        return 0
    if args.simulate:
        traduction = f"[SIMULATION {from_lang}->{to_lang}] {texte}"
        source = "simulate"
    else:
        from hermes_local.core.config import Config
        use_cache = not args.no_cache and not sensible
        progress = None
        if args.verbose:
            progress = lambda i, n, _c: print(f"Traduction du chunk {i}/{n}...", file=sys.stderr)
        if getattr(args, "allow_api", False):
            from hermes_local.core.ia_local import IAConfig
            IAConfig.ALLOW_API_FALLBACK = True
        traduction, sources = ia_manager.translate_document(
            texte, from_lang, to_lang,
            chunk_size=Config.TRANSLATION_CHUNK_SIZE,
            use_cache=use_cache,
            progress=progress,
            sensitive=sensible or args.local_only,
        )
        source = ",".join(sources) if sources else "unavailable"
        if sources and all(s == "unavailable" for s in sources):
            traduction = None
    if traduction is None:
        print("Échec de la traduction.", file=sys.stderr)
        return 1
    if args.sortie:
        Path(args.sortie).write_text(traduction, encoding="utf-8")
        print(f"Traduction sauvegardée dans {args.sortie} [source: {source}]")
    else:
        print(traduction)
        if args.verbose:
            print(f"\n[source: {source}]", file=sys.stderr)
    return 0


def cmd_analyse(args) -> int:
    from examples.professionnel.analyser_document import DocumentAnalyzer
    analyzer = DocumentAnalyzer()
    resultats = analyzer.analyser_complet(
        args.fichier, lang=args.lang, traduire=args.traduire
    )
    if "erreur" in resultats:
        print(f"Erreur : {resultats['erreur']}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(resultats)
    elif args.sortie:
        analyzer.sauvegarder_rapport(resultats, args.sortie)
    else:
        print(f"Résumé :\n{resultats.get('resume', '')}\n")
        print("Points clés :")
        for i, point in enumerate(resultats.get("points_cles", []), 1):
            print(f"  {i}. {point}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hermes",
        description="Hermes Local - CLI unifiée (IA locale, connaissance, tâches, chiffrement)"
    )
    sub = parser.add_subparsers(dest="commande", required=True)

    cli_systeme.register(sub)  # lot8a : status, doctor, ressources, serve, addin, cache, purge

    p = sub.add_parser("mission", help="C12 : mission complète via l'orchestrateur (dry-run par défaut)")
    p.add_argument("demande")
    p.add_argument("--niveau", type=int, default=1, choices=[1, 2, 3],
                   help="Niveau d'autonomie max (1 autonome, 2 supervisé, 3 validation)")
    p.add_argument("--apply", action="store_true", help="Exécuter (sinon dry-run)")
    p.set_defaults(func=cmd_mission)


    p = sub.add_parser("parcours-eaux", help="C19 : parcours analyse de rejet industriel (dry-run par défaut)")
    p.add_argument("fichier", help="CSV de mesures")
    p.add_argument("--niveau", type=int, default=1, choices=[1, 2, 3])
    p.add_argument("--apply", action="store_true")
    p.set_defaults(func=cmd_parcours_eaux)


    cli_espaces.register(sub)  # lot8a : init, espaces

    cli_tri.register(sub)  # lot8a : classer, tri

    p = sub.add_parser("chat", help="Discuter avec le modèle local")
    p.add_argument("message")
    p.add_argument("--system", help="Prompt système")
    p.add_argument("--model", help="Modèle Ollama (ou 'auto' : choisi selon les ressources machine, voir `ressources`)")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--verbose", "-v", action="store_true")
    p.add_argument("--session", help="ID de session existante à reprendre")
    p.add_argument("--new-session", action="store_true", help="Crée une session neuve (par défaut)")
    p.add_argument("--memoire", action="store_true", help="Injecte les mémoires pertinentes dans le contexte")
    p.add_argument("--sensible", action="store_true",
                   help="Sujet sensible (fiscal/bancaire/médical) : local-only, sans cache, session non persistée")
    p.add_argument("--allow-api", action="store_true",
                   help="Autorise le fallback API Mistral pour CETTE commande (double opt-in : HERMES_ALLOW_API_FALLBACK=1 requis aussi ; jamais en mode --sensible)")
    p.set_defaults(func=cmd_chat)


    p = sub.add_parser("translate", help="Traduire un texte")
    p.add_argument("--text", help="Texte à traduire")
    p.add_argument("--fichier", help="Fichier à traduire")
    p.add_argument("--lang", default="en-fr", help="Paire de langues (ex: en-fr)")
    p.add_argument("--sortie", help="Fichier de sortie")
    p.add_argument("--local-only", action="store_true", help="Jamais d'appel API externe")
    p.add_argument("--sensible", action="store_true",
                   help="Sujet sensible (fiscal/bancaire/médical) : local-only, sans cache (rien d'écrit en clair)")
    p.add_argument("--dry-run", action="store_true", help="Affiche le plan sans aucun appel backend ni écriture")
    p.add_argument("--simulate", action="store_true", help="Traduction simulée : aucun backend, aucune écriture dans le cache")
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--allow-api", action="store_true",
                   help="Autorise le fallback API Mistral pour CETTE commande (double opt-in : HERMES_ALLOW_API_FALLBACK=1 requis aussi ; jamais en mode --sensible/--local-only)")
    p.add_argument("--verbose", "-v", action="store_true")
    p.set_defaults(func=cmd_translate)


    p = sub.add_parser("analyse", help="Analyser un document professionnel")
    p.add_argument("--fichier", required=True)
    p.add_argument("--lang", help="Paire de langues pour traduction (ex: fr-en)")
    p.add_argument("--traduire", action="store_true")
    p.add_argument("--sortie", help="Fichier rapport de sortie")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_analyse)


    p = sub.add_parser("kb", help="Base de connaissances locale (RAG)")
    kb_sub = p.add_subparsers(dest="kb_cmd", required=True)
    kb_add = kb_sub.add_parser("add", help="Ingérer un ou plusieurs fichiers")
    kb_add.add_argument("fichiers", nargs="+")
    kb_add.add_argument("--collection", default="hermes_kb")
    kb_add.set_defaults(func=cmd_kb_add)
    kb_search = kb_sub.add_parser("search", help="Recherche sémantique")
    kb_search.add_argument("requete")
    kb_search.add_argument("--top-k", type=int, default=5)
    kb_search.add_argument("--collection", default="hermes_kb")
    kb_search.add_argument("--json", action="store_true")
    kb_search.add_argument("--expand", action="store_true",
                           help="Élargir la requête en sous-requêtes (modèle local) puis re-classer")
    kb_search.add_argument("--rerank", choices=["local", "cross"], default=None,
                           help="cross = rerank par cross-encoder local (Ollama /api/rerank, "
                                "repli lexical si indisponible) sur un pool élargi")
    kb_search.set_defaults(func=cmd_kb_search)
    kb_ask = kb_sub.add_parser("ask", help="Poser une question à la base (RAG)")
    kb_ask.add_argument("question")
    kb_ask.add_argument("--top-k", type=int, default=3)
    kb_ask.add_argument("--collection", default="hermes_kb")
    kb_ask.add_argument("--sensible", action="store_true",
                        help="Sujet sensible : aucun fallback API externe pour cette question")
    kb_ask.set_defaults(func=cmd_kb_ask)
    kb_stats = kb_sub.add_parser("stats", help="Statistiques de la base")
    kb_stats.add_argument("--collection", default="hermes_kb")
    kb_stats.set_defaults(func=cmd_kb_stats)
    kb_list = kb_sub.add_parser("list", help="Lister les documents indexés")
    kb_list.add_argument("--collection", default="hermes_kb")
    kb_list.add_argument("--json", action="store_true")
    kb_list.set_defaults(func=cmd_kb_list)
    kb_rm = kb_sub.add_parser("rm", help="Supprimer un document par doc_id")
    kb_rm.add_argument("doc_id")
    kb_rm.add_argument("--collection", default="hermes_kb")
    kb_rm.set_defaults(func=cmd_kb_rm)
    kb_dedup = kb_sub.add_parser("dedup", help="Supprimer les chunks en double")
    kb_dedup.add_argument("--threshold", type=float, default=0.95)
    kb_dedup.add_argument("--collection", default="hermes_kb")
    kb_dedup.set_defaults(func=cmd_kb_dedup)
    kb_clear = kb_sub.add_parser("clear", help="Vider la base")
    kb_clear.add_argument("--collection", default="hermes_kb")
    kb_clear.set_defaults(func=cmd_kb_clear)
    kb_graph = kb_sub.add_parser("graph", help="Graphe de connaissances local (entités/relations)")
    graph_sub = kb_graph.add_subparsers(dest="graph_cmd", required=True)
    g_link = graph_sub.add_parser("link", help="Créer une relation sujet --[prédicat]--> objet")
    g_link.add_argument("sujet")
    g_link.add_argument("predicat")
    g_link.add_argument("objet")
    g_link.add_argument("--db")
    g_link.set_defaults(func=cmd_kb_graph_link)
    g_show = graph_sub.add_parser("show", help="Montrer une entité et ses relations")
    g_show.add_argument("entite")
    g_show.add_argument("--profondeur", type=int, default=1)
    g_show.add_argument("--sens", choices=["sortant", "entrant", "mixte"], default="mixte")
    g_show.add_argument("--json", action="store_true")
    g_show.add_argument("--db")
    g_show.set_defaults(func=cmd_kb_graph_show)
    g_stats = graph_sub.add_parser("stats", help="Statistiques du graphe")
    g_stats.add_argument("--db")
    g_stats.set_defaults(func=cmd_kb_graph_stats)
    for _sp in (kb_add, kb_search, kb_ask, kb_stats, kb_list, kb_rm, kb_dedup, kb_clear):
        _sp.add_argument("--espace", choices=["pro", "prive"],
                         help="Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive")


    cli_taches.register(sub)  # lot8a : taches, notes

    p = sub.add_parser("encrypt", help="Chiffrer un fichier (clé maître locale ou --password)")
    p.add_argument("--fichier", required=True)
    p.add_argument("--sortie")
    p.add_argument("--password", help="Chiffrer avec un mot de passe (PBKDF2) au lieu de la clé maître")
    p.set_defaults(func=cmd_encrypt)


    p = sub.add_parser("decrypt", help="Déchiffrer un fichier .enc")
    p.add_argument("--fichier", required=True)
    p.add_argument("--sortie")
    p.add_argument("--stdout", action="store_true",
                   help="Écrire le clair sur stdout (aucun fichier créé ; texte uniquement)")
    p.add_argument("--password")
    p.set_defaults(func=cmd_decrypt)


    p = sub.add_parser("grep-enc", help="Rechercher dans les fichiers chiffrés .enc "
                                        "(déchiffrement en mémoire, aucun clair écrit)")
    p.add_argument("requete")
    p.add_argument("--dossier", help="Dossier à scanner (défaut: espace privé ~/.hermes_local/espace_prive)")
    p.add_argument("--password")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_grep_enc)


    p = sub.add_parser("decrypt-dir", help="Déchiffrer tous les .enc d'un dossier vers un répertoire de travail")
    p.add_argument("--dossier", required=True)
    p.add_argument("--sortie", help="Répertoire de sortie (défaut: dossier temporaire 0700)")
    p.add_argument("--force", action="store_true", help="Autoriser une --sortie existante non vide")
    p.add_argument("--password")
    p.set_defaults(func=cmd_decrypt_dir)


    p = sub.add_parser("encrypt-dir", help="Rechiffrer en .enc tous les fichiers d'un dossier (répertoire de travail)")
    p.add_argument("--dossier", required=True)
    p.add_argument("--supprimer-clair", action="store_true",
                   help="Supprimer chaque fichier en clair après chiffrement réussi")
    p.add_argument("--password")
    p.set_defaults(func=cmd_encrypt_dir)


    cli_web.register(sub)  # lot8a : search, run-code, web

    cli_memoire.register(sub)  # lot8a : memoire, scheduler

    cli_contexte.register(sub)  # contexte conversationnel (budget + compaction + archivage)

    cli_daemon.register(sub)  # boucle autonome locale (jobs dus du scheduler, état persisté)

    cli_photos.register(sub)  # tri de photos local (scan/doublons/plan/apply/visages)

    cli_feedback.register(sub)  # boucle de qualité (feedback hashé + éval RAG périodique)

    p = sub.add_parser("sessions", help="Sessions de conversation persistantes")
    s_sub = p.add_subparsers(dest="sessions_cmd", required=True)
    s_list = s_sub.add_parser("list", help="Lister les sessions")
    s_list.add_argument("--dir")
    s_list.set_defaults(func=cmd_sessions_list)
    s_show = s_sub.add_parser("show", help="Voir les messages d'une session")
    s_show.add_argument("id")
    s_show.add_argument("--dir")
    s_show.set_defaults(func=cmd_sessions_show)
    s_rm = s_sub.add_parser("rm", help="Supprimer une session")
    s_rm.add_argument("id")
    s_rm.add_argument("--dir")
    s_rm.set_defaults(func=cmd_sessions_rm)


    cli_skills_exec.register(sub)  # lot8a : skills

    cli_mcp.register(sub)  # façade MCP Patron A (deux méta-outils, stdio local)

    cli_agenda.register(sub)  # lot8a : agenda

    cli_projets.register(sub)  # lot8a : projets

    cli_contacts.register(sub)  # lot8a : contacts

    cli_vision.register(sub)  # lot8a : ner, vision

    cli_gen.register(sub)  # lot8a : diff, gen

    cli_mail.register(sub)  # lot8a : mail

    cli_vault.register(sub)  # lot8a : vault, key

    p = sub.add_parser("backup", help="Sauvegarde chiffrée de ~/.hermes_local")
    b_sub = p.add_subparsers(dest="backup_cmd", required=True)
    b_run = b_sub.add_parser("run", help="Créer une sauvegarde chiffrée")
    b_run.add_argument("--dest", help="Dossier de destination (défaut: backups/<timestamp>)")
    b_run.set_defaults(func=cmd_backup_run)
    b_list = b_sub.add_parser("list", help="Lister les sauvegardes")
    b_list.add_argument("--dest")
    b_list.set_defaults(func=cmd_backup_list)
    b_restore = b_sub.add_parser("restore", help="Restaurer une sauvegarde")
    b_restore.add_argument("dossier")
    b_restore.add_argument("--cible", help="Destination (défaut: BASE_DIR)")
    b_restore.set_defaults(func=cmd_backup_restore)
    b_verify = b_sub.add_parser("verify", help="C5 : vérifier une sauvegarde par restauration à blanc")
    b_verify.add_argument("dossier")
    b_verify.set_defaults(func=cmd_backup_verify)


    p = sub.add_parser("profil", help="C20 P3 : profils multi-utilisateurs locaux (ADR-0006) — données et clé maître isolées par profil")
    pr_sub = p.add_subparsers(dest="profil_cmd", required=True)
    pr_add = pr_sub.add_parser("add", help="Créer un profil (dossier 0700 + clé maître dédiée 0600)")
    pr_add.add_argument("nom")
    pr_add.set_defaults(func=cmd_profil_add)
    pr_list = pr_sub.add_parser("list", help="Lister les profils (* = actif)")
    pr_list.add_argument("--json", action="store_true")
    pr_list.set_defaults(func=cmd_profil_list)
    pr_use = pr_sub.add_parser("use", help="Activer un profil (écrit profils/actif.json ; HERMES_PROFIL reste prioritaire)")
    pr_use.add_argument("nom")
    pr_use.set_defaults(func=cmd_profil_use)


    cli_finances.register(sub)  # lot8a : finances

    cli_habitudes.register(sub)  # lot8a : habitudes

    cli_journal.register(sub)  # lot8a : journal

    cli_veille.register(sub)  # lot8a : veille

    cli_voix.register(sub)  # lot8a : voix

    cli_import.register(sub)  # lot8a : import

    cli_dashboard.register(sub)  # lot8a : dashboard

    cli_ingest.register(sub)  # lot8a : relecture, ingest, scan

    p = sub.add_parser("privacy", help="Détecter les PII et classer un fichier comme confidentiel")
    p.add_argument("--fichier", help="Fichier à analyser")
    p.add_argument("--text", help="Texte à analyser")
    p.add_argument("--redact", action="store_true", help="Afficher aussi le texte redacté")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_privacy)


    cli_chimie_eaux.register(sub)  # lot8a : chimie, eaux

    cli_materiaux.register(sub)  # lot9 : matériaux (compat, limites, poids, epaisseur, choix-filiere)
    cli_electricite.register(sub)  # lot9 : électricité industrielle (section, chute, disjoncteur, moteur, ...)
    cli_automatisme.register(sub)  # lot9 : automatisme (capteur, pid, grafcet, modbus, variateur, schema)
    cli_maintenance.register(sub)  # lot9 : maintenance (mtbf, weibull, preventif, vibration, gmao)
    cli_electromecanique.register(sub)  # lot9 : électromécanique (pompe, npsh, moteur, reducteur, ...)

    p = sub.add_parser("skill", help="C10 P3 : registre de skills signé Ed25519 (pack/verify)")
    sk_sub = p.add_subparsers(dest="skill_cmd", required=True)
    sk_ver = sk_sub.add_parser("verify", help="Vérifier le registre (contrat + signatures Ed25519)")
    sk_ver.add_argument("--registre", default=None,
                        help="chemin du registre JSON (ou d'un pack signé) — défaut : registre embarqué")
    sk_ver.add_argument("--strict", action="store_true",
                        help="rejette les entrées non signées (défaut : mode legacy tolérant)")
    sk_ver.add_argument("--json", action="store_true", help="sortie JSON structurée")
    sk_ver.set_defaults(func=cmd_skill_verify)
    sk_pack = sk_sub.add_parser("pack", help="Empaqueter le registre en pack signé (dépôt externe hermes-skills)")
    sk_pack.add_argument("--registre", default=None,
                         help="chemin du registre JSON à empaqueter — défaut : registre embarqué")
    sk_pack.add_argument("--sortie", default="-",
                         help="fichier pack de sortie ('-' = stdout) ; clé privée : HERMES_SKILLS_PRIVATE_KEY")
    sk_pack.set_defaults(func=cmd_skill_pack)

    return parser

def main() -> int:
    # Console Windows en cp1252 : forcer UTF-8 avec repli pour éviter les
    # UnicodeEncodeError sur les caractères non-ASCII (✓, é, …) dans les prints.
    for _flux in (sys.stdout, sys.stderr):
        if hasattr(_flux, "reconfigure"):
            try:
                _flux.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
