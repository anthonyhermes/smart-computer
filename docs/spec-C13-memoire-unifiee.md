# Spécification technique — C13 : mémoire unifiée

Chantier C13 du [plan de développement](plan-developpement.md) (Lot 4).

## 1. Quatre types de mémoire

Conversationnelle (sessions), projet (RAG par dossier), permanente (`memoire.json` + RAG `memoire/`), documentaire (KB avec sources).

## 2. Fonctions

Détection des informations importantes, proposition de mémorisation, dédoublonnage, mise à jour des entrées obsolètes, détection des contradictions, suppression avec conservation de la source, de la date et du niveau de fiabilité.

## 3. Budget

Tâche `scheduler/` : quand la mémoire persistante approche ~2 000 caractères, archiver les entrées les plus anciennes vers le RAG `memoire/`. **Séparation pro/privé** appliquée à la mémoire, aux caches et aux recherches documentaires.

## 4. Fichiers

`hermes_local/espaces/memoire.py`, `espaces/sessions.py`, `espaces/scheduler.py`, `knowledge/knowledge_base.py`.

## 5. Critères d'acceptation

0 fuite inter-espaces dans la mémoire ; archivage automatique testé ; budget respecté.
