#!/usr/bin/env python3
"""
Exemple professionnel : Analyse complète d'un document

Ce script analyse un document professionnel (PDF, texte, etc.) et :
1. Extrait le texte
2. Génère un résumé
3. Identifie les points clés
4. Propose des actions
5. Traduit si nécessaire

Utilisation :
    python analyser_document.py --fichier rapport.pdf
    python analyser_document.py --fichier contrat.txt --lang fr-en
    python analyser_document.py --url https://exemple.com/document.pdf
"""

import argparse
import sys
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime

# Ajouter le parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Console Windows (cp1252) : forcer UTF-8 pour éviter les UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from hermes_local.core.ia_local import ia_manager
from hermes_local.core.hermes_integration import HermesWorkflow, TaskConfig, TaskType, bridge

# Taille maximale de téléchargement pour --url (évite le remplissage disque)
MAX_DOWNLOAD_SIZE = 50 * 1024 * 1024  # 50 Mo


class DocumentAnalyzer:
    """Analyseur de documents professionnels"""
    
    def __init__(self):
        self.bridge = bridge
    
    def extraire_texte(self, source: str) -> str:
        """Extrait le texte depuis une source (fichier ou URL)"""
        source_lower = source.lower()
        
        # Si c'est une URL
        if source_lower.startswith('http://') or source_lower.startswith('https://'):
            return self._extraire_texte_url(source)
        
        # Sinon, c'est un fichier
        fichier = Path(source)
        if not fichier.exists():
            print(f"Fichier {fichier} introuvable")
            return ""
        
        return self._extraire_texte_fichier(fichier)
    
    def _extraire_texte_url(self, url: str) -> str:
        """Extrait le texte d'une URL (téléchargement plafonné à MAX_DOWNLOAD_SIZE)"""
        try:
            import requests
            from bs4 import BeautifulSoup
            
            response = requests.get(url, timeout=30, stream=True)
            response.raise_for_status()
            
            content = b""
            for chunk in response.iter_content(chunk_size=8192):
                content += chunk
                if len(content) > MAX_DOWNLOAD_SIZE:
                    raise ValueError(f"Document trop volumineux (> {MAX_DOWNLOAD_SIZE // (1024*1024)} Mo)")
            
            # Si c'est un PDF
            if url.lower().endswith('.pdf'):
                # Essayer de télécharger et lire le PDF
                import tempfile
                import pymupdf
                
                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                    tmp.write(content)
                    tmp_path = tmp.name
                
                try:
                    doc = pymupdf.open(tmp_path)
                    return "\n".join([page.get_text() for page in doc.pages])
                finally:
                    Path(tmp_path).unlink(missing_ok=True)
            else:
                # HTML
                text = content.decode(response.encoding or 'utf-8', errors='replace')
                soup = BeautifulSoup(text, 'html.parser')
                # Retirer les scripts, styles, etc.
                for element in soup(['script', 'style', 'nav', 'footer']):
                    element.decompose()
                return soup.get_text(separator='\n')
                
        except ImportError as e:
            print(f"Module manquant : {e}")
            return ""
        except Exception as e:
            print(f"Erreur lors de l'extraction de l'URL : {e}")
            return ""
    
    def _extraire_texte_fichier(self, fichier: Path) -> str:
        """Extrait le texte d'un fichier"""
        try:
            if fichier.suffix.lower() == '.pdf':
                import pymupdf
                doc = pymupdf.open(fichier)
                return "\n".join([page.get_text() for page in doc.pages])
            elif fichier.suffix.lower() == '.docx':
                import docx
                doc = docx.Document(fichier)
                return "\n".join([p.text for p in doc.paragraphs])
            elif fichier.suffix.lower() == '.pptx':
                import python_pptx
                prs = python_pptx.Presentation(fichier)
                text = []
                for slide in prs.slides:
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            text.append(shape.text)
                return "\n".join(text)
            else:
                # Fichier texte
                return fichier.read_text(encoding='utf-8')
        except ImportError as e:
            print(f"Module manquant : {e}")
            return ""
        except Exception as e:
            print(f"Erreur lors de la lecture de {fichier} : {e}")
            return ""
    
    def resumer(self, texte: str, ratio: float = 0.2) -> str:
        """Génère un résumé du texte"""
        prompt = f"""
        Résume ce document professionnel en conservant les points essentiels.
        Le résumé doit faire environ {int(len(texte) * ratio)} caractères.
        Structure le résumé avec des titres et des listes à puces si nécessaire.
        
        Document :
        {texte[:4000]}
        """
        
        response, source = ia_manager.generate(prompt, temperature=0.3)
        return response or ""
    
    def extraire_points_cles(self, texte: str, nombre: int = 5) -> List[str]:
        """Extrait les points clés du document"""
        prompt = f"""
        Extrais exactement {nombre} points clés de ce document professionnel.
        Retourne UNIQUEMENT une liste JSON de {nombre} chaînes de caractères.
        Chaque point doit être concis et informatif.
        
        Document :
        {texte[:4000]}
        """
        
        response, source = ia_manager.generate(prompt, temperature=0.3)
        
        try:
            import re
            json_match = re.search(r'\[.*\]', response)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        # Si l'extraction JSON échoue, retourner une liste simple
        return [f"Point {i+1}" for i in range(nombre)]
    
    def identifier_actions(self, texte: str) -> List[Dict[str, str]]:
        """Identifie les actions à entreprendre"""
        prompt = f"""
        Analyse ce document et identifie les actions à entreprendre.
        Pour chaque action, indique :
        - description : description de l'action
        - priorite : haute, moyenne, basse
        - echeance : si mentionnée dans le document
        - responsable : si mentionné dans le document
        
        Retourne UNIQUEMENT un tableau JSON d'actions.
        
        Document :
        {texte[:4000]}
        """
        
        response, source = ia_manager.generate(prompt, temperature=0.3)
        
        try:
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            print(f"Erreur lors de l'analyse JSON : {e}")
        
        return []
    
    def traduire(self, texte: str, from_lang: str = 'fr', to_lang: str = 'en') -> str:
        """Traduit le document"""
        traduction, source = ia_manager.translate(texte, from_lang, to_lang)
        return traduction or ""
    
    def analyser_complet(self, source: str, lang: str = None, 
                         traduire: bool = False) -> Dict[str, Any]:
        """
        Analyse complète d'un document
        
        Args:
            source: Fichier ou URL du document
            lang: Paire de langues pour la traduction (ex: 'fr-en')
            traduire: Si True, traduire le document
            
        Returns:
            Dictionnaire avec tous les résultats d'analyse
        """
        print(f"Analyse du document : {source}")
        
        # Étape 1 : Extraction du texte
        print("1. Extraction du texte...")
        texte = self.extraire_texte(source)
        
        if not texte:
            return {"erreur": "Impossible d'extraire le texte du document"}
        
        print(f"   → {len(texte)} caractères extraits")
        
        resultats = {
            "source": source,
            "texte_original": texte,
            "date_analyse": datetime.now().isoformat(),
            "statistiques": {
                "caracteres": len(texte),
                "mots": len(texte.split())
            }
        }
        
        # Étape 2 : Résumé
        print("2. Génération du résumé...")
        resume = self.resumer(texte)
        resultats["resume"] = resume
        print(f"   → Résumé généré ({len(resume)} caractères)")
        
        # Étape 3 : Points clés
        print("3. Extraction des points clés...")
        points_cles = self.extraire_points_cles(texte)
        resultats["points_cles"] = points_cles
        print(f"   → {len(points_cles)} points clés identifiés")
        
        # Étape 4 : Actions à entreprendre
        print("4. Identification des actions...")
        actions = self.identifier_actions(texte)
        resultats["actions"] = actions
        print(f"   → {len(actions)} actions identifiées")
        
        # Étape 5 : Traduction (si demandée)
        if traduire and lang:
            print("5. Traduction...")
            from_lang, to_lang = lang.split('-')
            traduction = self.traduire(texte, from_lang, to_lang)
            resultats["traduction"] = {
                "langue": lang,
                "texte": traduction
            }
            print(f"   → Traduction générée ({len(traduction)} caractères)")
        
        # Étape 6 : Analyse supplémentaire
        print("6. Analyse supplémentaire...")
        resultats["analyse"] = self._analyse_supplementaire(texte, resume)
        
        return resultats
    
    def _analyse_supplementaire(self, texte: str, resume: str) -> Dict[str, Any]:
        """Analyse supplémentaire du document"""
        
        # Détecter le type de document
        prompt_type = f"""
        Quel est le type de ce document professionnel ?
        Choisis parmi : contrat, rapport, présentation, email, facture, proposition, autre
        Retourne UNIQUEMENT le type.
        
        Texte :
        {texte[:1000]}
        """
        
        doc_type, _ = ia_manager.generate(prompt_type, temperature=0.1)
        
        # Détecter les entités nommées
        prompt_entites = f"""
        Extrais les entités nommées importantes de ce texte (personnes, organisations, dates, montants).
        Retourne UNIQUEMENT un objet JSON avec les catégories :
        {{
            "personnes": [],
            "organisations": [],
            "dates": [],
            "montants": []
        }}
        
        Texte :
        {texte[:2000]}
        """
        
        entites_response, _ = ia_manager.generate(prompt_entites, temperature=0.3)
        
        try:
            import re
            json_match = re.search(r'\{.*\}', entites_response, re.DOTALL)
            if json_match:
                entites = json.loads(json_match.group())
            else:
                entites = {}
        except:
            entites = {}
        
        return {
            "type_document": doc_type or "inconnu",
            "entites": entites
        }
    
    def sauvegarder_rapport(self, resultats: Dict[str, Any], fichier: str):
        """Sauvegarde les résultats dans un fichier"""
        
        # Créer un rapport lisible
        rapport = f"""
# Rapport d'analyse de document

**Date** : {resultats.get('date_analyse', '')}
**Source** : {resultats.get('source', '')}

## Statistiques
- Caractères : {resultats['statistiques']['caracteres']}
- Mots : {resultats['statistiques']['mots']}
- Type de document : {resultats.get('analyse', {}).get('type_document', 'inconnu')}

## Résumé
{resultats.get('resume', '')}

## Points clés
"""
        
        for i, point in enumerate(resultats.get('points_cles', []), 1):
            rapport += f"{i}. {point}\n"
        
        rapport += "\n## Actions à entreprendre\n"
        for action in resultats.get('actions', []):
            rapport += f"- **{action.get('description', '')}**"
            if action.get('priorite'):
                rapport += f" (Priorité: {action['priorite']})"
            if action.get('echeance'):
                rapport += f" - Échéance: {action['echeance']}"
            if action.get('responsable'):
                rapport += f" - Responsable: {action['responsable']}"
            rapport += "\n"
        
        if 'traduction' in resultats:
            rapport += f"\n## Traduction ({resultats['traduction']['langue']})\n"
            rapport += resultats['traduction']['texte']
        
        # Sauvegarder en texte
        Path(fichier).write_text(rapport, encoding='utf-8')
        
        # Sauvegarder aussi en JSON
        json_fichier = Path(fichier).with_suffix('.json')
        json_fichier.write_text(json.dumps(resultats, indent=2, ensure_ascii=False), encoding='utf-8')
        
        print(f"Rapport sauvegardé dans {fichier} et {json_fichier}")


def main():
    parser = argparse.ArgumentParser(
        description="Analyse complète d'un document professionnel"
    )
    parser.add_argument('--fichier', '-f', type=str,
                       help="Fichier à analyser (txt, pdf, docx, pptx)")
    parser.add_argument('--url', '-u', type=str,
                       help="URL du document à analyser")
    parser.add_argument('--lang', '-l', type=str,
                       help="Paire de langues pour la traduction (ex: fr-en)")
    parser.add_argument('--sortie', '-o', type=str,
                       help="Fichier de sortie pour le rapport")
    parser.add_argument('--traduire', action='store_true',
                       help="Traduire le document")
    parser.add_argument('--json', action='store_true',
                       help="Afficher le résultat au format JSON")
    
    args = parser.parse_args()
    
    if not args.fichier and not args.url:
        print("Veuillez spécifier --fichier ou --url")
        sys.exit(1)
    
    source = args.url or args.fichier
    
    # Initialiser l'analyseur
    analyzer = DocumentAnalyzer()
    
    # Vérifier l'état des services
    print("Vérification des services...")
    status = bridge.get_status()
    print(f"  Ollama : {'✓' if status['services']['ollama']['available'] else '✗'}")
    print(f"  Argos : {'✓' if status['services']['argos']['available'] else '✗'}")
    print(f"  Mistral API : {'✓' if status['services']['mistral']['available'] else '✗'}")
    print()
    
    # Analyser le document
    resultats = analyzer.analyser_complet(
        source,
        lang=args.lang,
        traduire=args.traduire
    )
    
    if 'erreur' in resultats:
        print(f"Erreur : {resultats['erreur']}")
        sys.exit(1)
    
    # Afficher ou sauvegarder les résultats
    if args.json:
        print(json.dumps(resultats, indent=2, ensure_ascii=False))
    elif args.sortie:
        analyzer.sauvegarder_rapport(resultats, args.sortie)
    else:
        # Afficher un résumé à l'écran
        print("\n" + "="*80)
        print("RÉSULTATS DE L'ANALYSE")
        print("="*80)
        print(f"\nSource : {resultats['source']}")
        print(f"Type : {resultats.get('analyse', {}).get('type_document', 'inconnu')}")
        print(f"\nRésumé :\n{resultats.get('resume', '')}")
        print(f"\nPoints clés :")
        for i, point in enumerate(resultats.get('points_cles', []), 1):
            print(f"  {i}. {point}")
        print(f"\nActions ({len(resultats.get('actions', []))}) :")
        for action in resultats.get('actions', []):
            print(f"  - {action.get('description', '')}")
        print("="*80)


if __name__ == "__main__":
    main()
