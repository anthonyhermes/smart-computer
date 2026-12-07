# ADR-0004 — Chaîne de fournisseurs IA : cache → Ollama → API opt-in

Statut : accepté. Date : v0.6.

## Contexte
Coût, confidentialité, disponibilité hors ligne.

## Décision
Toute chaîne commence par le cache SQLite (SHA-256), puis Ollama local, puis Argos (traduction hors ligne), l'API Mistral n'étant atteinte qu'en **dernier recours avec double opt-in** (`HERMES_ALLOW_API_FALLBACK=1` + `--allow-api`), et **jamais** en contexte sensible (C2). `HERMES_LOCAL_ONLY=1` bloque tout externe.

## Conséquences
Aucune donnée ne quitte la machine sans consentement explicite ; chaque appel API autorisé est journalisé (hash du prompt uniquement).
