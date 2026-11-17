# Versionnement

## Quoi versionner

| Élément | Où | Pourquoi |
|---|---|---|
| Code, configs, prompts, méthodologie | `ia/` sur iCloud | synchrone, pérenne |
| Données légères d'entrée | `05_inputs/` | petit, précieux |
| Sorties (traduits, logs, rapports) | `06_outputs/` | peu volumineuses |
| Débuggage et journaux | `06_outputs/logs/` | courte durée de vie |
| Contenu lourd | `00_lourd/` | hors sync ou local, avec hash |

## Mécanismes

- **Git** pour le code et la méthodologie (si le dépôt est partagé) — les fichiers
  `.md`, `.py`, `.json`, `.yaml`, `.txt` conviennent.
- **Snapshots datés** pour les données binaires, via `09_backup/backup-YYYYMMDD/`
  (ex: l'archive de `.Trash` migrée).
- **Hachage** pour les artefacts lourds : `sha256` dans `registry/` pour la
  provenance et la détection de modifications.

## Bonnes pratiques

- Éviter de stocker sur iCloud ce qui change beaucoup ou est volumineux.
- Un `CHANGELOG.md` au niveau du projet (`cas_usages/traduction/CHANGELOG.md`)
  pour suivre les évolutions de sémantique.
- Jeter les artefacts obsolètes dans `10_archive/` et garder un lien vers la
  sauvegarde si nécessaire.
