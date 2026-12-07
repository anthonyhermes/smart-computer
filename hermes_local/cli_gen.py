"""Commandes de génération de documents (diff, gen list/template/pdf) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
from pathlib import Path

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def cmd_diff(args) -> int:
    from hermes_local.knowledge.diff_docs import compare_files, compare_texts
    if args.fichier_a and args.fichier_b:
        res = compare_files(args.fichier_a, args.fichier_b, use_ia=not args.no_ia)
    else:
        res = compare_texts(args.texte_a or "", args.texte_b or "", use_ia=not args.no_ia)
    if args.json:
        _print_json(res)
        return 0
    print(f"Ajouts : {res['nb_ajouts']} ligne(s), suppressions : {res['nb_suppressions']} ligne(s)")
    if res.get("resume_ia"):
        print(f"\nRésumé des changements :\n{res['resume_ia']}")
    if args.diff:
        print(f"\n{res['diff']}")
    return 0


def cmd_gen_list(args) -> int:
    from hermes_local.knowledge.generation_docs import list_templates
    for t in list_templates():
        print(f"- {t}")
    return 0


def cmd_gen_template(args) -> int:
    from hermes_local.knowledge.generation_docs import render_template, generer_document, _vars_from_option
    texte = render_template(args.nom, **_vars_from_option(args.vars or ""))
    if args.sortie:
        path = generer_document(args.nom, args.sortie, **_vars_from_option(args.vars or ""))
        print(f"Document généré : {path}")
    else:
        print(texte)
    return 0


def cmd_gen_pdf(args) -> int:
    from hermes_local.knowledge.generation_docs import markdown_to_pdf
    path = markdown_to_pdf(Path(args.fichier).read_text(encoding="utf-8"), args.sortie)
    print(f"PDF généré : {path}")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("diff", help="Comparer deux documents/textes")
    p.add_argument("--fichier-a")
    p.add_argument("--fichier-b")
    p.add_argument("--texte-a")
    p.add_argument("--texte-b")
    p.add_argument("--no-ia", action="store_true")
    p.add_argument("--diff", action="store_true", help="Afficher le diff brut")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_diff)

    p = sub.add_parser("gen", help="Génération de documents (templates, export PDF)")
    g_sub = p.add_subparsers(dest="gen_cmd", required=True)
    g_list = g_sub.add_parser("list", help="Lister les templates")
    g_list.set_defaults(func=cmd_gen_list)
    g_tpl = g_sub.add_parser("template", help="Rendre un template")
    g_tpl.add_argument("--nom", required=True)
    g_tpl.add_argument("--vars", help="k=v,k2=v2")
    g_tpl.add_argument("--sortie")
    g_tpl.set_defaults(func=cmd_gen_template)
    g_pdf = g_sub.add_parser("pdf", help="Convertir un fichier texte/Markdown en PDF")
    g_pdf.add_argument("--fichier", required=True)
    g_pdf.add_argument("--sortie", required=True)
    g_pdf.set_defaults(func=cmd_gen_pdf)
