# 04 — Vigilance et sécurité (règles non négociables)

## Règles de conduite

1. **État réel vérifié** : toute affirmation sur un état (fichier, service, données) doit s'appuyer sur une sortie d'outil réelle. Jamais de donnée fabriquée.
2. **Paralléliser** les opérations indépendantes ; sérialiser uniquement en cas de dépendance.
3. **Jamais de secrets dans le dépôt** : pas de clé API, mot de passe, `.env`, clé maître. `.gitignore` couvre `.hermes_local/`, `*.key`, `config_local.py`, `.env`. La clé API Mistral se passe uniquement via la variable d'environnement `MISTRAL_API_KEY`.
4. **Chiffrement de l'espace privé** : tout fichier sensible passe par `hermes_local/securite/crypto.py` / `python cli.py encrypt --fichier ...` (Fernet/AES, clé maître `<smart-computer>/.hermes_local/.master_key` chmod 600, ou mot de passe PBKDF2).

## Pièges Windows / MSYS (prototype PC)

| Piège | Cause | Règle |
|---|---|---|
| Chemins `/c/...` qui échouent avec les outils natifs (git, python, node) | MSYS vs chemins natifs | Chemins Windows natifs `C:/...` pour tout appel Python natif ; `ia.sh` fait la conversion pour bash |
| `shutil.move()` échoue silencieusement sur `C:\Users\antho\iCloudDrive` | iCloud restaure le fichier à sa place | Procédure obligatoire : **copier → vérifier SHA-256 fichier par fichier → supprimer la source**. Jamais de `move()` seul. C'est ce que font `dispatch.py move_safe`, `orchestrator.py move_to_done`, `kb_worker.py move_verified` (prototype PC) |
| Bases SQLite sur iCloud | verrouillage (WinError 32) | Les bases `.db` vivent dans `C:/ia_runtime/00_lourd` (**hors iCloud**) ; sauvegardes via l'API backup de `sqlite3`, pas de copie à chaud |
| Orchestrateur qui écrirait en production | jobs automatiques | `orchestrator.py` lance toujours `--dry-run` pour `finance/input/` et `traduction/inputs/` (jamais `--apply`, jamais d'appel API) ; seul `kb/raw_pdfs/` et `kb/audio_inbox/` sont en AUTO ; lancé via `pythonw.exe` |
| Deux environnements Python | Hermes : Python 3.14 sans dépendances ; venv projet : Python 3.12 avec toutes les dépendances | Isolation stricte : jamais de dépendances pipeline dans l'environnement Hermes, et tout script pipeline passe par `ia.sh` (venv 3.12). `pip` est absent du venv : utiliser `uv pip install` |
| Service Ollama arrêté | souvent tué par l'updater | Vérifier `curl http://127.0.0.1:11434/api/tags`, sinon relancer `ollama serve` en arrière-plan |
| Module Python `ollama` absent du venv | dépendances volontairement limitées | Appels HTTP directs via `requests` sur `http://127.0.0.1:11434/api/*` (déjà le cas dans `OllamaClient`) |

## Mémoire Hermes (côté interface, 3 couches)

Budget ~2 200 caractères (96 % utilisés côté PC, selon l'état déclaré) : nettoyer/raccourcir avant toute nouvelle entrée.

| Couche | Stockage | Contenu | Persistance |
|---|---|---|---|
| 1. Mémoire persistante | fichiers de mémoire Hermes (injectés à chaque session) | faits stables uniquement, budget ~2 200 caractères | oui — enrichir en supprimant d'abord les entrées obsolètes |
| 2. Skills | profil `AppData\Local\hermes\profiles\default\skills\` | procédures, pièges, workflows par tâche | oui — chargement à la demande (lazy) |
| 3. Contexte de session | historique de conversation | état temporaire de la tâche en cours | non |

Règles de sélection : qui est l'utilisateur / préférences permanentes → mémoire `user` ; environnement, conventions, quirks → mémoire `memory` ; procédures par tâche → skills ; état en cours → session ; données intermédiaires → fichiers.

## Processus de contribution (rappel)

- Toute évolution de pipeline est accompagnée de tests dans `tests/` (`python -m pytest tests/ -q`, sans dépendance à Ollama/ChromaDB).
- Toute PR modifiant un pipeline inclut la preuve d'exécution (`--dry-run` ou `--simulate`) dans sa description.
- `requirements.txt` : planchers `>=` uniquement, jamais de pin `==` (test `tests/test_requirements.py`, CI sur chaque PR).
- Mises à jour non bloquantes : `./scripts/update.sh` (check) puis `./scripts/update.sh --apply`.
