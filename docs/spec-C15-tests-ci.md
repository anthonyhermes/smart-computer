# Spécification technique — C15 : tests et CI

Chantier C15 du [plan de développement](plan-developpement.md) (Lot 2).

## 1. Extras et jobs CI

- `pyproject.toml` : extras `rag`, `ocr`, `trad`, `voice`, `eaux`, `dev` (ex. `pip install -e .[rag,ocr,trad,eaux]`).
- Workflows `.github/workflows/tests.yml` à 3 niveaux : **minimal** (dépendances actuelles), **full** (tous les extras : ChromaDB, Argos, RapidOCR, phreeqpython), **nightly** (services réels : Ollama en conteneur avec `qwen3.5:2b` pré-téléchargé via cache).

## 2. Boucle rapide

- `pytest-xdist` (`pytest -n auto`), marqueur `@pytest.mark.slow`, `pytest -m "not slow"` en pre-commit ; objectif < 30 s.
- SQLite `:memory:` pour les tests qui n'évaluent pas la persistance disque.

## 3. Tests ciblés

- **Sécurité** : 90 % de couverture visée sur `securite/crypto.py`, `securite/sandbox.py`, `interfaces/server.py`, `knowledge/tri.py` + tests d'attaque (documents malveillants PDF/DOCX, traversée de chemin, accès inter-espaces, token révoqué, backup corrompu) + mutation testing (mutmut).
- **Dégradation** : Ollama arrêté, modèle absent, disque saturé, cache corrompu, clé absente, OCR indisponible, réseau bloqué.
- **Parité backends** : `VectorStoreProtocol` + `@pytest.mark.parametrize("backend", ["sqlite", "chroma"])` (scores cosinus, filtres métadonnées, cohérence RAG) ; le fallback SQLite testé même avec ChromaDB installé.
- **Benchmarks de régression** : latence, tok/s, qualité traduction, précision tri, rappel RAG sur corpus fixes.

## 4. Critères d'acceptation

Boucle rapide < 30 s ; jobs full/nightly verts ; 0 test de sécurité skippé en CI full.
