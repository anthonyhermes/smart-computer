# CHANGELOG — traduction (cas_usages/traduction)

Suivi des évolutions de sémantique du pipeline de traduction. À compléter à
chaque livraison importante.

## [2026-11-05] — Verrou local `--local-only` stabilisé

- Ajout du verrou technique `--local-only` : `LocalOnlyViolation` avant tout
  appel réseau, et `allow_download=False` sur Argos (pas de téléchargement).
- Chaîne de résolution inchangée : cache exact → cache flou → segments →
  Argos Translate → Mistral.
- Alerte et arrêt si un document pro/perso est traité sans préfixe ni étape
  déclarée (traitement local / Mistral).

## [2026-11-09] — Trace, idempotence et environnement vérifiés

- `registry_logger.py` : `ExecutionMetrics` (reuse_rate, fallback_rate,
  db_exact_hits, db_fuzzy_hits, argos_hits, mistral_hits) + JSONL mensuel.
- `.venv` alimenté depuis `requirements.txt` (argostranslate, langdetect,
  rapidfuzz, pypdf) : pipeline et tests exécutables.
- Alignement méthodologie/code : trace dans `registry/`, non plus
  `registry/historique/` (04_evaluation.md, methods/README.md).

## À venir

- Benchmark de traduction sur jeu de données réel : couverture des caches,
  taux de réutilisation des segments, bascule Argos → Mistral.
