#!/usr/bin/env python3
"""
Exemple professionnel : Traduction de documents avec fallback

Ce script montre comment traduire un document en utilisant :
1. Le cache local exact puis flou, par chunk (si déjà traduit)
2. Ollama (local)
3. Argos Translate (local, hors ligne)
4. API Mistral (dernier recours, opt-in)
Les documents longs sont découpés en chunks (ia_manager.translate_document).

Utilisation :
    python traduction_document.py --fichier document.txt --lang fr-en
    python traduction_document.py --fichier document.pdf --lang en-fr --sortie output.txt
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

# Ajouter le parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Console Windows (cp1252) : forcer UTF-8 pour éviter les UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from hermes_local.core.ia_local import ia_manager, IACache
from hermes_local.core.hermes_integration import bridge, TaskConfig, TaskType


def lire_fichier(fichier: Path) -> str:
    """Lit le contenu d'un fichier (texte ou PDF)"""
    try:
        if fichier.suffix.lower() == '.pdf':
            # Essayer de lire le PDF
            try:
                import pymupdf
                doc = pymupdf.open(fichier)
                return "\n".join([page.get_text() for page in doc.pages])
            except ImportError:
                print("Erreur : pymupdf non installé. Installation : uv pip install pymupdf")
                return ""
        elif fichier.suffix.lower() in ['.docx', '.doc']:
            try:
                import docx
                doc = docx.Document(fichier)
                return "\n".join([p.text for p in doc.paragraphs])
            except ImportError:
                print("Erreur : python-docx non installé. Installation : uv pip install python-docx")
                return ""
        else:
            # Fichier texte
            return fichier.read_text(encoding='utf-8')
    except Exception as e:
        print(f"Erreur lors de la lecture du fichier : {e}")
        return ""


def traduire_par_chunks(texte: str, from_lang: str, to_lang: str,
                       taille_chunk: int = None) -> str:
    """
    Traduit un long texte par chunks (délègue à ia_manager.translate_document :
    découpage + traduction chunk par chunk, cache exact/flou par chunk).
    """
    traduction, sources = ia_manager.translate_document(
        texte, from_lang, to_lang, chunk_size=taille_chunk,
        progress=lambda i, n, _c: print(f"Traduction du chunk {i}/{n}..."),
    )
    for source in sources:
        print(f"  → Source : {source}")
    return traduction


def main():
    parser = argparse.ArgumentParser(
        description="Traduction de documents avec fallback intelligent"
    )
    parser.add_argument('--fichier', '-f', type=str, required=True,
                       help="Fichier à traduire (txt, pdf, docx)")
    parser.add_argument('--lang', '-l', type=str, default='fr-en',
                       help="Paire de langues (ex: fr-en, en-fr)")
    parser.add_argument('--sortie', '-o', type=str, 
                       help="Fichier de sortie (optionnel)")
    parser.add_argument('--local-only', action='store_true',
                       help="Utiliser uniquement les méthodes locales (pas d'API)")
    parser.add_argument('--force', action='store_true',
                       help="Forcer la traduction même si le cache existe")
    parser.add_argument('--verbose', '-v', action='store_true',
                       help="Afficher les détails")
    
    args = parser.parse_args()
    
    # Analyser la paire de langues
    if '-' not in args.lang:
        print("Erreur : la paire de langues doit être au format 'fr-en' ou 'en-fr'")
        sys.exit(1)
    
    from_lang, to_lang = args.lang.split('-')
    
    # Lire le fichier
    fichier = Path(args.fichier)
    if not fichier.exists():
        print(f"Erreur : le fichier {fichier} n'existe pas")
        sys.exit(1)
    
    print(f"Lecture du fichier {fichier}...")
    texte = lire_fichier(fichier)
    
    if not texte:
        print("Erreur : impossible de lire le fichier")
        sys.exit(1)
    
    print(f"Texte source : {len(texte)} caractères")
    
    # Configurer le mode local-only
    if args.local_only:
        from hermes_local.core.ia_local import IAConfig
        IAConfig.API_MISTRAL_KEY = None
        print("Mode local-only activé (pas d'appel API)")
    
    # Vérifier l'état des services
    status = ia_manager.get_status()
    print("\nÉtat des services :")
    print(f"  Ollama : {'✓' if status['ollama']['available'] else '✗'}")
    print(f"  Argos Translate : {'✓' if status['argos']['available'] else '✗'}")
    print(f"  API Mistral : {'✓' if status['mistral']['available'] else '✗'}")
    
    # Traduire
    print(f"\nTraduction de {args.lang}...")
    
    if args.force:
        # Forcer la traduction sans cache
        traduction = traduire_par_chunks(texte, from_lang, to_lang)
    else:
        # Vérifier si déjà en cache
        cache = IACache()
        cache_key = f"translate:{from_lang}:{to_lang}:{texte}"
        cached = cache.get_text(cache_key, "translation")
        
        if cached:
            print("Traduction trouvée en cache !")
            traduction = cached
        else:
            traduction = traduire_par_chunks(texte, from_lang, to_lang)
            # Mettre en cache le résultat
            cache.set_text(cache_key, traduction, "translation", "batch")
    
    # Afficher ou sauvegarder
    if args.sortie:
        sortie_path = Path(args.sortie)
        sortie_path.write_text(traduction, encoding='utf-8')
        print(f"\nTraduction sauvegardée dans {sortie_path}")
    else:
        print("\n" + "="*80)
        print("TRADUCTION :")
        print("="*80)
        print(traduction)
        print("="*80)
    
    # Statistiques
    if args.verbose:
        print("\nStatistiques :")
        print(f"  Caractères source : {len(texte)}")
        print(f"  Caractères traduit : {len(traduction)}")


if __name__ == "__main__":
    main()
