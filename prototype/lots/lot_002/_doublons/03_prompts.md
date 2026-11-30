# Bibliothèque de prompts et templates

Ce dossier centralise les gabarits de prompts réutilisables, indépendants du
domaine, pour que tous les usages (traduction, recherche, analyse) les réutilisent.

## Structure suggérée

| Sous-dossier | Rôle |
|---|---|
| `templates/` | Templates génériques (system prompt, extraction, ... ) |
| `traduction/` | Prompts spécifiques à la traduction |
| `evaluation/` | Grilles d'évaluation, instructions d'ancrage |

## Exemple de gabarit (micro-système)

```text
# System prompt générique
Tu es un assistant IA utile et factuel. Réponds en français, utilise les fichiers
d'entrée du dépôt, et écris toujours un jugement de confiance entre 1 et 5 si tu
as des doutes sur la source.

Règles :
- Ne pas inventer de faits : si la réponse n'est pas dans les fichiers fournis,
  dis-le explicitement.
- Préférer la synthèse à la citation brute.
- Indiquer la provenance (nom du fichier, bonne position) pour chaque affirmation
  importante.
```

## Usage

- Importer via `03_prompts/templates/` dans `01_code/` par `importlib` ou copie.
- Traduction : `cas_usages/traduction/code/prompts.py` (ou config) référence le
  gabarit par chemin relatif, pour que le changement d'un gabarit modifie tous
  les usages.
