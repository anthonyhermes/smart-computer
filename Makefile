# C168 : raccourcis de développement (make test / make lint / make doc / make check)
PY := .venv/Scripts/python.exe

.PHONY: test test-quick lint format doc check

test:  ## tous les tests
	$(PY) -m pytest tests/ -q

test-quick:  ## tests hors smoke (rapide, sans Ollama)
	$(PY) -m pytest tests/ -q -m "not smoke"

lint:  ## ruff (check)
	$(PY) -m ruff check hermes_local tests scripts 2>/dev/null || ruff check hermes_local tests scripts

format:  ## ruff format
	$(PY) -m ruff format hermes_local tests scripts 2>/dev/null || ruff format hermes_local tests scripts

doc:  ## régénère docs/CLI.md
	$(PY) scripts/gen_cli_doc.py

check:  ## check_all complet (tests sélection + sécurité + doc)
	$(PY) scripts/check_all.py --quick --with-releases
