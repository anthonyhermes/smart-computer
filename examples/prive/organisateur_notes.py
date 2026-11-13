#!/usr/bin/env python3
"""
Exemple privé : Organisateur de notes intelligent

Ce script aide à organiser et structurer des notes personnelles en utilisant :
1. Classification automatique par catégories
2. Extraction de tâches et rappels
3. Génération de résumés
4. Recherche sémantique dans les notes

Utilisation :
    python organisateur_notes.py --dossier ~/Notes
    python organisateur_notes.py --fichier notes.txt --classifier
    python organisateur_notes.py --recherche "réunion importante"
"""

import argparse
import sys
import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from collections import defaultdict

# Ajouter le parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Console Windows (cp1252) : forcer UTF-8 pour éviter les UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from hermes_local.core.ia_local import ia_manager
from hermes_local.core.hermes_integration import bridge, TaskConfig, TaskType, HermesWorkflow


class Note:
    """Représente une note avec ses métadonnées"""
    
    def __init__(self, content: str, path: Path = None, 
                 categories: List[str] = None, tags: List[str] = None):
        self.content = content
        self.path = path
        self.categories = categories or []
        self.tags = tags or []
        self.created_at = datetime.now().isoformat()
        self.embedding = None
    
    def to_dict(self) -> Dict:
        return {
            "content": self.content,
            "path": str(self.path) if self.path else None,
            "categories": self.categories,
            "tags": self.tags,
            "created_at": self.created_at
        }


class NotesOrganizer:
    """Organisateur de notes avec IA locale"""
    
    CATEGORIES_COMMUNES = [
        "Travail", "Projets", "Idées", "À faire", "Rappels",
        "Réunions", "Courses", "Santé", "Finances", "Voyages",
        "Lecture", "Apprentissage", "Contacts", "Recettes", "Autre"
    ]
    
    def __init__(self, base_dir: Path = None):
        self.base_dir = base_dir or Path.home() / "Notes"
        self.notes: List[Note] = []
        self.workflows = {}
    
    def charger_notes(self, dossier: Path = None) -> List[Note]:
        """Charge toutes les notes depuis un dossier"""
        dossier = dossier or self.base_dir
        
        if not dossier.exists():
            print(f"Dossier {dossier} introuvable")
            return []
        
        self.notes = []
        
        for fichier in dossier.rglob("*.txt"):
            try:
                content = fichier.read_text(encoding='utf-8')
                note = Note(content, fichier)
                self.notes.append(note)
                print(f"Chargé : {fichier.name}")
            except Exception as e:
                print(f"Erreur lors du chargement de {fichier} : {e}")
        
        return self.notes
    
    def classer_note(self, note: Note) -> Note:
        """Classe une note dans des catégories"""
        if note.categories:
            return note  # Déjà classée
        
        prompt = f"""
        Classe cette note dans les catégories suivantes : {', '.join(self.CATEGORIES_COMMUNES)}.
        Retourne UNIQUEMENT une liste JSON de catégories pertinentes (1 à 3 maximum).
        Ne retourne rien d'autre.
        
        Note :
        {note.content[:2000]}
        """
        
        response, source = ia_manager.generate(prompt, temperature=0.3)
        
        if response:
            try:
                # Extraire la liste JSON
                import re
                json_match = re.search(r'\[.*\]', response)
                if json_match:
                    categories = json.loads(json_match.group())
                    note.categories = [c for c in categories if c in self.CATEGORIES_COMMUNES]
            except:
                # Si l'extraction JSON échoue, essayer une approche simple
                categories = [c.strip() for c in response.split(',') if c.strip() in self.CATEGORIES_COMMUNES]
                note.categories = categories[:3]
        
        # Si aucune catégorie trouvée, mettre "Autre"
        if not note.categories:
            note.categories = ["Autre"]
        
        return note
    
    def extraire_taches(self, note: Note) -> List[str]:
        """Extrait les tâches d'une note"""
        prompt = f"""
        Extrais toutes les tâches ou actions à faire de cette note.
        Retourne UNIQUEMENT une liste JSON de tâches (chaînes de caractères).
        Une tâche commence souvent par "À faire", "Todo", "Faire", "Acheter", etc.
        
        Note :
        {note.content[:2000]}
        """
        
        response, source = ia_manager.generate(prompt, temperature=0.3)
        
        try:
            import re
            json_match = re.search(r'\[.*\]', response)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        return []
    
    def generer_tags(self, note: Note) -> List[str]:
        """Génère des tags pour une note"""
        prompt = f"""
        Génère 3 à 5 tags pertinents pour cette note.
        Retourne UNIQUEMENT une liste JSON de tags.
        
        Note :
        {note.content[:2000]}
        """
        
        response, source = ia_manager.generate(prompt, temperature=0.5)
        
        try:
            import re
            json_match = re.search(r'\[.*\]', response)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        return []
    
    def resumer_note(self, note: Note) -> str:
        """Génère un résumé pour une note"""
        prompt = f"""
        Résume cette note en 2-3 phrases maximum.
        
        Note :
        {note.content[:2000]}
        """
        
        response, source = ia_manager.generate(prompt, temperature=0.3)
        return response or ""
    
    def traiter_note(self, note: Note) -> Note:
        """Traite complètement une note (classification, tags, tâches)"""
        print(f"Traitement de la note : {note.path.name if note.path else 'nouvelle note'}")
        
        # Classer
        note = self.classer_note(note)
        print(f"  Catégories : {note.categories}")
        
        # Générer des tags
        note.tags = self.generer_tags(note)
        print(f"  Tags : {note.tags}")
        
        # Extraire les tâches
        taches = self.extraire_taches(note)
        print(f"  Tâches : {taches}")
        
        # Générer un résumé
        resume = self.resumer_note(note)
        print(f"  Résumé : {resume}")
        
        return note
    
    def traiter_toutes(self):
        """Traite toutes les notes chargées"""
        for note in self.notes:
            self.traiter_note(note)
            print()
    
    def rechercher_notes(self, requete: str, top_k: int = 5) -> List[Tuple[Note, float]]:
        """
        Recherche des notes sémantiquement similaires à la requête
        
        Utilise les embeddings pour une recherche vectorielle
        """
        # Générer l'embedding de la requête
        requete_embedding, source = ia_manager.embeddings(requete)
        
        if not requete_embedding:
            print("Impossible de générer l'embedding de la requête")
            return []
        
        # Calculer les similarités
        resultats = []
        for note in self.notes:
            if not note.embedding:
                # Générer l'embedding de la note
                note.embedding, _ = ia_manager.embeddings(note.content[:500])
            
            if note.embedding:
                similarity = self._cosine_similarity(requete_embedding, note.embedding)
                resultats.append((note, similarity))
        
        # Trier par similarité
        resultats.sort(key=lambda x: x[1], reverse=True)
        
        return resultats[:top_k]
    
    @staticmethod
    def _cosine_similarity(a: List[float], b: List[float]) -> float:
        """Calcule la similarité cosinus entre deux embeddings"""
        import math
        
        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot_product / (norm_a * norm_b)
    
    def generer_rapport_journalier(self) -> str:
        """Génère un rapport journalier basé sur les notes"""
        # Compter les notes par catégorie
        par_categorie = defaultdict(int)
        for note in self.notes:
            for cat in note.categories:
                par_categorie[cat] += 1
        
        # Compter les tâches
        toutes_taches = []
        for note in self.notes:
            toutes_taches.extend(self.extraire_taches(note))
        
        rapport = f"""
# Rapport Journalier - {datetime.now().strftime('%Y-%m-%d')}

## Statistiques
- Notes totales : {len(self.notes)}
- Catégories :
"""
        
        for cat, count in sorted(par_categorie.items()):
            rapport += f"  - {cat} : {count}\n"
        
        rapport += f"\n## Tâches à faire ({len(toutes_taches)})\n"
        for i, tache in enumerate(toutes_taches, 1):
            rapport += f"{i}. {tache}\n"
        
        # Ajouter des insights
        if self.notes:
            rapport += "\n## Insights\n"
            prompt = f"""
            Analyse ces statistiques de notes et génère 2-3 insights utiles.
            
            Statistiques :
            {json.dumps(dict(par_categorie), ensure_ascii=False)}
            Tâches : {len(toutes_taches)}
            """
            insight, _ = ia_manager.generate(prompt, temperature=0.5)
            rapport += f"{insight}\n"
        
        return rapport


def main():
    parser = argparse.ArgumentParser(
        description="Organisateur de notes intelligent"
    )
    parser.add_argument('--dossier', '-d', type=str, 
                       help="Dossier contenant les notes")
    parser.add_argument('--fichier', '-f', type=str,
                       help="Fichier unique à traiter")
    parser.add_argument('--classifier', action='store_true',
                       help="Classer les notes par catégories")
    parser.add_argument('--tags', action='store_true',
                       help="Générer des tags pour les notes")
    parser.add_argument('--taches', action='store_true',
                       help="Extraire les tâches des notes")
    parser.add_argument('--resumer', action='store_true',
                       help="Générer des résumés pour les notes")
    parser.add_argument('--recherche', '-r', type=str,
                       help="Rechercher dans les notes")
    parser.add_argument('--rapport', action='store_true',
                       help="Générer un rapport journalier")
    parser.add_argument('--tout', '-a', action='store_true',
                       help="Traiter toutes les notes (classer + tags + tâches + résumer)")
    
    args = parser.parse_args()
    
    # Initialiser l'organisateur
    organizer = NotesOrganizer()
    
    # Charger les notes
    if args.dossier:
        dossier = Path(args.dossier)
        organizer.charger_notes(dossier)
    elif args.fichier:
        fichier = Path(args.fichier)
        if fichier.exists():
            content = fichier.read_text(encoding='utf-8')
            note = Note(content, fichier)
            organizer.notes = [note]
        else:
            print(f"Fichier {args.fichier} introuvable")
            sys.exit(1)
    else:
        # Charger depuis le dossier par défaut
        organizer.charger_notes()
    
    if not organizer.notes:
        print("Aucune note trouvée. Utilisez --dossier ou --fichier pour spécifier les notes.")
        sys.exit(1)
    
    print(f"Chargé {len(organizer.notes)} note(s)")
    print()
    
    # Exécuter les actions demandées
    if args.tout or args.classifier:
        for note in organizer.notes:
            organizer.classer_note(note)
            print(f"Classé : {note.path.name if note.path else 'note'} -> {note.categories}")
        print()
    
    if args.tout or args.tags:
        for note in organizer.notes:
            note.tags = organizer.generer_tags(note)
            print(f"Tags : {note.path.name if note.path else 'note'} -> {note.tags}")
        print()
    
    if args.tout or args.taches:
        for note in organizer.notes:
            taches = organizer.extraire_taches(note)
            print(f"Tâches : {note.path.name if note.path else 'note'}")
            for i, tache in enumerate(taches, 1):
                print(f"  {i}. {tache}")
        print()
    
    if args.tout or args.resumer:
        for note in organizer.notes:
            resume = organizer.resumer_note(note)
            print(f"Résumé de {note.path.name if note.path else 'note'} :")
            print(f"  {resume}")
        print()
    
    if args.recherche:
        resultats = organizer.rechercher_notes(args.recherche)
        print(f"Résultats de recherche pour '{args.recherche}' :")
        for note, similarity in resultats:
            print(f"\n  Similarité : {similarity:.3f}")
            print(f"  Fichier : {note.path.name if note.path else 'note'}")
            print(f"  Extrait : {note.content[:200]}...")
        print()
    
    if args.rapport:
        rapport = organizer.generer_rapport_journalier()
        print(rapport)


if __name__ == "__main__":
    main()
