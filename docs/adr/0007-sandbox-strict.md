# ADR-0007 — Sandbox d'exécution : niveau « strict » avec confinement OS (C4, P2)

Statut : proposé (P2). Date : Lot 7a. Fichier : `hermes_local/securite/sandbox.py`.

## Contexte

Le niveau P0 de la sandbox (C4) isole le code exécuté dans un sous-processus :
rlimits RAM/CPU, socket bloqué, filtre AST, env réduit. Le code généré par un
LLM (`source="llm"`) était accepté en niveau `basic` avec un simple warning.
Un LLM compromis (prompt injection via un document ingéré) peut générer du
code contournant le filtre AST : le sous-processus + rlimits limitent les
dégâts, mais un processus local « normal » peut encore lire des fichiers
lisibles par l'utilisateur.

## Décision

- **Niveau `strict`** = `basic` + **confinement OS** :
  - Linux : `bwrap` (préféré : `--ro-bind / /`, `--unshare-net`,
    `--tmpfs` sur le répertoire de travail, `--die-with-parent`), puis
    `nsjail` si disponible ;
  - Windows : **Job Object** avec `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`
    (ctypes, stdlib) ;
  - macOS : `sandbox-exec` (profil Seatbelt : `deny network*`, écritures
    limitées au répertoire temporaire).
  - **Fallback gracieux** : si aucun binaire de confinement n'est présent,
    repli sur `basic` + log WARNING (jamais d'échec brutal).
- **Code LLM** (`source="llm"`) : **refusé hors niveau `strict`**
  (`SandboxError`), sauf opt-in explicite documenté
  `HERMES_SANDBOX_STRICT_OPTIN=1`.
- Niveau lu via `getattr(Config, "SANDBOX_LEVEL", None) or
  os.environ.get("HERMES_SANDBOX_LEVEL", "basic")` — `core/config.py` est
  inchangé (P3 pourra y brancher un réglage par profil).
- API publique préservée : `run_code` / `run_file` gardent leur signature ;
  le dictionnaire de résultat gagne deux clés (`niveau`, `confinement`).

## Alternatives envisagées

- **Firejail / systemd-run / Docker** : trop lourds ou non disponibles par
  défaut sur toutes les plateformes cibles ; bwrap/nsjail/sandbox-exec/Job
  Object couvrent Linux/macOS/Windows sans dépendance externe.
- **Accepter le code LLM en basic avec warning** (statut quo P0) : rejeté,
  un prompt injection ne doit pas pouvoir lancer un processus local libre.
- **Interdire totalement le code LLM** : rejeté, l'exécution confinée en
  `strict` reste utile (analyses de données locales, etc.).

## Conséquences

- Le code LLM n'est exécuté que dans un processus confiné par l'OS (ou
  explicitement opt-in, à vos risques).
- Sans binaire de confinement installé, `strict` se comporte comme `basic`
  **avec un log** : l'utilisateur doit installer `bubblewrap` (Linux) pour
  bénéficier du confinement fort.
- Le résultat de `run_code` indique `niveau` et `confinement`
  (`basic`, `bwrap`, `nsjail`, `sandbox-exec`, `job-object`,
  `basic-fallback`) : auditable.

## Rappel important

**Le filtre AST n'est PAS une frontière de sécurité** : il est contournable
(`eval`, encodages, etc.). Le confinement réel reste le sous-processus +
rlimits +, en niveau `strict`, le confinement OS. La sandbox n'est pas une
prison absolue : voir les limites (accès physique, root, side-channels) dans
`docs/securite/modele-de-menace.md`.
