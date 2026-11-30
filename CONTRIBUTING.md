# Contribuer à hermes-local

## Dev local

```bash
.venv/Scripts/python.exe -m pip install -r requirements.txt  # ou uv pip install
make test-quick    # tests hors smoke (rapide)
make test          # tous les tests
make check         # check_all --quick --with-releases (comme la CI)
make doc           # régénère docs/CLI.md (ne pas oublier : le CI vérifie avec --check)
```

## Règles

- **Jamais de commit de secrets** : `.env` est gitignoré, `scripts/security_check.py` et
  `detect-secrets` (pre-commit) veillent.
- **Tests obligatoires** pour toute nouvelle commande (`tests/test_iterNN.py` ou `test_chantier_*.py`).
- **docs/CLI.md à jour** : `python scripts/gen_cli_doc.py` après toute nouvelle option CLI
  (vérifié en CI via `--check`).
- **Local-first** : aucune dépendance réseau à l'exécution ; Ollama en local.
- **Garde-fous** : toute action destructive a un `--dry-run` et/ou exige `--confirmer`.
- **Pas de git commit automatique** : les changements restent non commités tant que non demandé.

## Hooks

```bash
pip install pre-commit && pre-commit install   # ruff + detect-secrets + whitespace
```
