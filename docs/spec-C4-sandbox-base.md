# Spécification technique — C4 (niveau P0) : protections de base de la sandbox

Chantier C4 du [plan de développement](plan-developpement.md), partie P0 (le confinement OS strict bwrap/nsjail/Job Object reste en P2).

## 1. Constat

`hermes_local/securite/sandbox.py` isole déjà par sous-processus : répertoire temporaire, environnement réduit (pas de secrets), réseau bloqué (`socket` remplacé), timeout (`Config.SANDBOX_TIMEOUT=10s`). Il manque des **limites de ressources** et une **validation d'entrée**.

## 2. Mesures P0

1. **Limites de ressources** : dans le wrapper du sous-processus, `resource.setrlimit(RLIMIT_AS, ...)` et `RLIMIT_CPU` (Linux/macOS) ; sur Windows, Job Object avec `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` via `ctypes` côté lanceur. Valeurs : `SANDBOX_MAX_RAM_MO` (défaut 512), `SANDBOX_MAX_CPU_S` (défaut 5).
2. **Validation AST légère** : avant `exec`, parser le code (`ast.parse`) et rejeter les imports/ appels dangereux (`ctypes`, `subprocess`, `os.system`, `socket` déjà bloqué, `__import__`). **L'AST n'est PAS une frontière de sécurité** (contournements possibles) : elle sert de filtre rapide, le confinement réel reste le sous-processus + rlimits (+ OS strict en P2).
3. **Deux classes de code** : `run_code(code, source="user"|"llm")` — le code généré par un LLM exige `source="llm"` et déclenche le niveau strict quand il existera ; par défaut tout code est traité comme non fiable.
4. **Aucune exécution implicite** : la sandbox n'est invoquée que via un appel explicite ; aucune chaîne de fallback ne l'appelle automatiquement.

## 3. Fichiers concernés

- `hermes_local/securite/sandbox.py` : rlimits dans `_WRAPPER`, validation AST, paramètre `source`.
- `hermes_local/core/config.py` : `SANDBOX_MAX_RAM_MO`, `SANDBOX_MAX_CPU_S`, `SANDBOX_LEVEL` (`basic` P0 / `strict` P2).

## 4. Scénarios de tests

- Code allouant > limite RAM → tué, `ok=False`, `timeout/limite` indiqué.
- Code avec `import ctypes` → rejeté avant exécution.
- Code réseau (`socket.create_connection`) → OSError, jamais de connexion.
- Code bouclant > timeout → tué à `SANDBOX_TIMEOUT`.

## 5. Critères d'acceptation

Aucun test de ressource ne dépasse les limites ; 0 import dangereux exécuté ; les tests existants de sandbox passent inchangés.
