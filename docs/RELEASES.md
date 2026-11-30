# Release notes — smart-computer (hermes-local)

Généré automatiquement le 2026-11-29 15:07 depuis `git log` (lecture seule, aucun commit créé).

## 2026-11-27

- `60b2c4f` fix(icpe): guard None elements from Géorisques API (5 dept crashes 'NoneType' subscriptable)
- `be62418` feat: orchestrateur collecte ICPE tous départements (icpe/collecte_tous.py)
- `5abc73b` feat: kit collecte ICPE (icpe/) — script stdlib Géorisques/Géo API + intégration hermes_local

## 2026-11-19

- `4c8eff5` chore: scripts du chantier (batch validation sas, indexation registre resumable, .cmd de relance au boot+5min)
- `a7d7422` chore: index_registre attend Ollama au démarrage (max 10 min) pour les tâches planifiées au boot
- `9dee461` perf: OCR parallèle borné pour les PDF scannés (HERMES_OCR_WORKERS, défaut 1)

## 2026-11-18

- `755b75f` fix: ChromaDB refuse les métadonnées None/listes vides (ex. tags=[]) — _store_document les nettoie avant add (sinon indexation silencieusement en échec)

## 2026-11-17

- `bce8c9c` fix: dry-run ne déplace plus les doublons SHA-256 connus (rapportés sans déplacement ni journal)
- `b760c56` perf: fast+safe tri/ingest/vector pipeline (batch embedding cache, in-memory registry with batched flush, sha-dedup before extraction, mono-runner lock, RAM guard, shared Chroma client, truncated preview extraction)
- `36efe6d` fix: repairs after full audit (registry rebuild, KB orphan purge, argos API 1.10+, UTF-8 CLI, Windows test skips)
- `56b80cb` dup purge step 4 complete: 173/173 duplicate copies removed
- `0433db0` canvas step 4 progress: dup purge worklog + inventory probe + handoff status
- `bf4e3ca` ia_local.py: IaManager.embeddings_batch fixed (self.ollama.timeout), OllamaClient.timeout fixed, Batch embedding 46ms/doc verified
- `22c28ae` chore: remove probe artifacts
- `9252d5f` 2026-11-17 fixes 1-6: atomic registry I/O, idempotency bridge, registry rebuild, batch embedding, key rotation, detached runner scaffold, Ia_local.py reconstruction
