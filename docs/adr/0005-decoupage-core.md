# ADR-0005 — Découpage du cœur IA (chantier C8) et de la CLI (C7)

Statut : accepté. Date : Lot 3.

## Contexte
`ia_local.py` (1 017 lignes) et `cli.py` (~3 500 lignes) concentraient trop de responsabilités.

## Décision
- C8 : `core/ia_config.py` (IAConfig), `core/cache.py` (IACache), `core/providers.py` (Ollama/Argos/Mistral) ; `ia_local.py` réassemble et **ré-exporte** tous les noms (API publique inchangée).
- C7 : la CLI reste un point d'entrée unique ; les domaines sont extraits par modules (`cli_secops.py` en premier : encrypt/decrypt/grep_enc/privacy/backup), `cli.py` importe les handlers. Un harnais de compatibilité (`tests/test_cli_compat.py`) fige les commandes avant tout refactoring ultérieur.

## Conséquences
Aucun import existant ne casse (`from hermes_local.core.ia_local import IACache` toujours valide) ; la suite complète fait foi.
