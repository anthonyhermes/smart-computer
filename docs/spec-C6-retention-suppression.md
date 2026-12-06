# Spécification technique — C6 : rétention et suppression des données

Chantier C6 du [plan de développement](plan-developpement.md) (Lot 1).

## 1. Principe

La suppression d'une donnée se propage à **tous les supports dérivés** : fichier source, chunks, embeddings, cache, sauvegardes, journaux dérivés, index RAG. Toute purge est en **dry-run par défaut** (C6 + règle du dépôt : preuve avant action).

## 2. Mesures

1. **TTL du cache flou** : `HERMES_FUZZY_TTL_JOURS` (défaut 14) ; éviction LRU existante + purge par âge.
2. **Commandes** : `cli.py cache purge --fuzzy [--age N]` ; `cli.py purge --age 365d --espace prive` (fichiers, cache, index RAG, journaux dérivés) — toujours `--dry-run` d'abord, `--apply` ensuite.
3. **Historique de traduction** : purge des entrées `text_responses`/`fuzzy_cache` de traduction **sans** toucher aux embeddings bge-m3 (réutilisés).
4. **Réutilisation de `backup.py`** pour les opérations de purge (traçabilité, hash avant/après).
5. **Preuve de suppression** : rapport JSON par purge (quoi, où, hash supprimés, horodatage) — définit les délais de rétention et exceptions (ex. obligations légales fiscales conservées chiffrées hors purge automatique).
6. **Documentation** : procédure « suppression complète des données » dans `docs/` (désinstallation incluse).

## 3. Fichiers concernés

- `hermes_local/core/ia_local.py` (`IACache.purge_fuzzy(age_jours)`, `purge_translations()`).
- `hermes_local/knowledge/knowledge_base.py` : suppression des chunks/embeddings d'un document (`delete_document` existe) + purge par âge.
- `hermes_local/cli.py` : sous-commandes `cache purge`, `purge`.
- `hermes_local/securite/backup.py` : aide de traçabilité réutilisée.

## 4. Scénarios de tests

- Purge dry-run → aucun fichier supprimé, rapport complet ; `--apply` → suppression effective + preuve écrite.
- TTL flou : entrée de 20 j purgée avec `HERMES_FUZZY_TTL_JOURS=14`, entrée récente conservée.
- Purge traduction : embeddings bge-m3 intacts.

## 5. Critères d'acceptation

0 donnée supprimée sans dry-run préalable ; preuve de suppression produite à chaque purge ; non-régression des tests cache/KB.
