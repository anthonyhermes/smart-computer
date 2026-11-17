# Méthodes réutilisables

Opérations génériques utilisables par tous les usages IA. Chaque méthode
est documentée, testable et reproductible.

## Méthodes disponibles

| Méthode | Description | Utilisée par |
|---|---|---|
| `extraction` | Extraction de texte de fichiers (txt/md/html/docx/pdf) | Traduction, recherche |
| `chunking` | Découpage en blocs compatibles contexte IA | Traduction, LLM |
| `translation` | Traduction par API (Mistral fallback Argos) | Traduction |
| `evaluation` | Évaluation des sorties selon une grille | Tous les usages |
| `backup` | Sauvegarde datée d'un dossier | Tous les usages |

## Interface commune

Toute méthode suit le schéma : `entrée -> {process} -> sortie -> trace`.
La trace est écrite dans `registry/` sous forme de JSON (un fichier par exécution) et d'un JSONL mensuel (`registry/<YYYY-MM>_registry.jsonl`).
