# 06 — Intégration du prototype PC dans le dépôt (version propre)

Le prototype opérationnel (`C:\Users\antho\iCloudDrive\ia\`, 51 `.py` + `ia.sh`) est intégré au dépôt à **deux niveaux**, sans casser le cœur propre existant :

## Niveau 1 — cœur propre (racine du dépôt, testé, CI)

Les modules existants (`hermes_local/core/ia_local.py`, `hermes_local/knowledge/knowledge_base.py`, `cli.py`, ...) restent le système propre. Les fonctionnalités du prototype qui manquaient y ont été portées proprement :

| Fonctionnalité du prototype | Port dans le dépôt |
|---|---|
| Cache flou traduction (ratio ≥ 0.97) de `bulk_translate.py` | `IACache.get_fuzzy` / `set_fuzzy` + étape « cache flou » dans `IAManager.translate` (`hermes_local/core/ia_local.py`), seuil `IAConfig.FUZZY_THRESHOLD = 0.97` ; chaque traduction réussie alimente aussi le cache flou |
| `--dry-run` / `--simulate` de `bulk_translate.py` | `python cli.py translate ... --dry-run` (plan JSON : caractères, chunks estimés, **aucun** appel backend ni écriture) et `--simulate` (traduction simulée, aucun backend, aucun cache modifié) |
| `core/privacy.py` (regex PII, `redact_pii`, `is_confidential`) | nouveau module `hermes_local/securite/privacy.py` + `python cli.py privacy --fichier ...` (PII masquées, jamais en clair ; `--redact` pour le texte redacté ; `--json`) |
| Lanceur `ia.sh` (venv 3.12, conversion `/c/...` → `C:/...`) | `prototype/07_tools/ia.sh` (voir niveau 2) |

Chaîne de traduction résultante dans le dépôt :

```
cache exact (SHA-256) -> cache flou (>= 0.97) -> Ollama -> Argos -> Mistral (dernier recours)
```

## Niveau 2 — `prototype/` : miroir versionné du dossier `ia/` du PC

`prototype/` reproduit l'arborescence de `C:\Users\antho\iCloudDrive\ia\` (voir `prototype/README.md`) : les scripts du PC y sont **copiés** selon la procédure iCloud-safe (copier → SHA-256 → vérifier → supprimer la source → `git add`), jamais déplacés. Les données d'exécution (`ia_runtime/`, `parsed_json/`, `*.jsonl`, `*_state.json`, `*.db`) sont ignorées par `prototype/.gitignore`.

```bash
prototype/07_tools/ia.sh cas_usages/traduction/code/bulk_translate.py --dry-run
```

Le lanceur choisit le venv 3.12 (`$IA_VENV`, puis `.venv` du dépôt, puis le venv PC `C:/Users/antho/iCloudDrive/ia/.venv`) et convertit les chemins MSYS `/c/...` en `C:/...`.

## Règles de conduite pour cette intégration

- Tout nouveau code du prototype, une fois synchronisé dans `prototype/`, doit rester compatible Python 3.12, POSIX pour les `.sh`, sans dépendance à `pip` ni au module `ollama`.
- Les pipelines du cœur propre restent la référence pour les nouvelles fonctionnalités ; `prototype/` accueille le code historique tel quel.
- Toute modification de pipeline est accompagnée de tests (`tests/`, sans Ollama ni ChromaDB) et la PR inclut une preuve `--dry-run`/`--simulate`.
- Aucun secret, aucune donnée privée, aucun `.db` dans git (`.gitignore` racine + `prototype/.gitignore`).
