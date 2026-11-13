#!/usr/bin/env python3
"""
Exemple privé : Gestionnaire de tâches intelligent

Ce script montre comment gérer ses tâches personnelles avec Hermes Local :
1. Ajout manuel de tâches (titre, priorité, échéance, tags)
2. Extraction automatique des tâches depuis un texte (compte-rendu, note)
3. Liste filtrée, complétion, suppression
4. Export Markdown

Utilisation :
    python gestionnaire_taches.py add "Préparer la réunion" --priorite haute --echeance 2025-01-15
    python gestionnaire_taches.py list
    python gestionnaire_taches.py list --statut a_faire
    python gestionnaire_taches.py done <id>
    python gestionnaire_taches.py extract --fichier compte_rendu.txt
    python gestionnaire_taches.py export --sortie taches.md
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from hermes_local.espaces.taches import TaskManager, Statut


def main():
    parser = argparse.ArgumentParser(description="Gestionnaire de tâches (espace privé)")
    sub = parser.add_subparsers(dest="commande", required=True)

    p_add = sub.add_parser("add", help="Ajouter une tâche")
    p_add.add_argument("titre")
    p_add.add_argument("--description", default="")
    p_add.add_argument("--priorite", default="moyenne", choices=["haute", "moyenne", "basse"])
    p_add.add_argument("--echeance", help="AAAA-MM-JJ")
    p_add.add_argument("--tag", action="append")

    p_list = sub.add_parser("list", help="Lister les tâches")
    p_list.add_argument("--statut", choices=[s.value for s in Statut])
    p_list.add_argument("--priorite", choices=["haute", "moyenne", "basse"])
    p_list.add_argument("--tag")

    p_done = sub.add_parser("done", help="Marquer comme faite")
    p_done.add_argument("id")

    p_rm = sub.add_parser("rm", help="Supprimer une tâche")
    p_rm.add_argument("id")

    p_ext = sub.add_parser("extract", help="Extraire les tâches d'un texte (IA locale)")
    p_ext.add_argument("--texte")
    p_ext.add_argument("--fichier")

    p_exp = sub.add_parser("export", help="Exporter en Markdown")
    p_exp.add_argument("--sortie", required=True)

    sub.add_parser("stats", help="Statistiques")

    args = parser.parse_args()
    tm = TaskManager()

    if args.commande == "add":
        t = tm.add(titre=args.titre, description=args.description,
                   priorite=args.priorite, echeance=args.echeance, tags=args.tag or [])
        print(f"✓ [{t.id}] {t.titre} (priorité: {t.priorite.value})")

    elif args.commande == "list":
        taches = tm.list(statut=args.statut, priorite=args.priorite, tag=args.tag)
        if not taches:
            print("Aucune tâche.")
        for t in taches:
            marqueur = {"a_faire": "○", "en_cours": "◐", "faite": "✓", "annulee": "✗"}[t.statut.value]
            ligne = f"{marqueur} [{t.id}] {t.titre} ({t.priorite.value}"
            if t.echeance:
                ligne += f", échéance {t.echeance}"
            if t.tags:
                ligne += f", tags: {', '.join(t.tags)}"
            print(ligne + ")")

    elif args.commande == "done":
        t = tm.complete(args.id)
        print(f"✓ [{t.id}] {t.titre} marquée comme faite." if t else f"Tâche {args.id} introuvable.")
        sys.exit(0 if t else 1)

    elif args.commande == "rm":
        ok = tm.delete(args.id)
        print("Tâche supprimée." if ok else f"Tâche {args.id} introuvable.")
        sys.exit(0 if ok else 1)

    elif args.commande == "extract":
        if args.texte:
            texte = args.texte
        elif args.fichier:
            texte = Path(args.fichier).read_text(encoding="utf-8")
        else:
            print("Précisez --texte ou --fichier")
            sys.exit(2)
        creees = tm.extract_from_text(texte)
        print(f"{len(creees)} tâche(s) extraite(s) :")
        for t in creees:
            print(f"  - [{t.id}] {t.titre} ({t.priorite.value})")

    elif args.commande == "export":
        path = tm.export_markdown(args.sortie)
        print(f"Export : {path}")

    elif args.commande == "stats":
        import json
        print(json.dumps(tm.stats(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
