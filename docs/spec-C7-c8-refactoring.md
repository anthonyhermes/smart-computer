# Spécification technique — C7/C8 : découpage de `cli.py` et `ia_local.py`

Chantiers C7/C8 du [plan de développement](plan-developpement.md) (Lot 3).

## 1. C7 — `cli.py` (~3 500 lignes) en couche mince

- `hermes_local/cli/` package : un module par domaine (`chat.py`, `kb.py`, `espaces.py`, `eaux.py`, `systeme.py`, `vault.py`, `backup.py`, `scheduler.py`, `pro.py`, `prive.py`, `securite.py`), chacun expose `register(subparsers)`.
- `cli.py` racine (~100 lignes) = assembleur des sous-commandes. **Interface CLI inchangée**.

## 2. C8 — `ia_local.py` (1 017 lignes)

- `core/router.py` (chaînes de fallback), `core/cache.py` (SQLite + flou, reprend `IACache`), `core/providers/{ollama,mistral,argos}.py`.
- Objectif : chaque composant testable isolément.

## 3. Garde-fou non-régression (indicateur transversal)

Avant refactoring : établir la **référence des commandes CLI** (liste + sorties + codes de retour + effets fichiers) ; conserver des tests de compatibilité ; comparer avant/après ; aucune suppression d'ancienne interface avant une période de compatibilité validée (dépréciation annoncée, pas de casse).

## 4. Critères d'acceptation

`git diff` fonctionnel nul sur les commandes existantes (preuve : suite de compatibilité verte) ; boucle de tests < 30 s maintenue.
