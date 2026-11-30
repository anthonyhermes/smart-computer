# knowledge_assistant

Moteur RAG local pour la recherche/synthèse sur documents (PDF principalement).

**Objectif** : remplacer les prototypes lourds (LangChain/FAISS) par un moteur
autonome, probablement local, traçable et aligné sur la méthodologie du dépôt
`ia/`. Il ne dépend d'aucun service externe pour le cœur de la recherche ;
une option Mistral (API) n'est activée que si explicite.

## Pile

| Couche | Choix | Pourquoi |
|---|---|---|
| Extraction | PyMuPDF (`fitz`) structuré (titres/tableaux) | léger, fiable, complete |
| Fragmentation | hachage de titres (`chunk_by_headers`) | contexte structuré, citation fine |
| Stockage | ChromaDB PersistentClient | DB autonome, hors iCloud (00_lourd) |
| Recherche | vecteur + re-rank cross-encoder | plus de pertinence que le vecteur seul |
| Reponse | option Ollama locale / Mistral (option) | ici-pile d'abord |
| Evaluation | LLM-as-a-Judge + registry | traçabilité (METHODOLOGIE/04_evaluation) |

> Pas de `langchain`, pas de `FAISS`, pas de secret dans iCloud.

## Arborescence

```
knowledge_assistant/
├── README.md
├── config.json / config.example.json
└── code/
    ├── __init__.py
    ├── __main__.py
    ├── core.py       # extraction, fragmentation, vecteurs, query, eval
    └── cli.py        # CLI : ingest / query / chat / evaluate
└── tests/
    └── test_rag.py   # extraction, fragmentation, e2e ingest+query
```

Les données lourdes (JSON parsés, vecteur DB) vivent dans `C:/ia_runtime/00_lourd/`
(type `00_lourd/kb/...`) — **hors iCloud**, conformément à `08_env/paths.json`.

## Usage

```bash
# 1. Indexer des PDFs
python -m knowledge_assistant.code.cli ingest --pdfs C:/ia_runtime/00_lourd/kb/raw_pdfs

# 2. Chercher / repondre
python -m knowledge_assistant.code.cli query "quel est le taux de fidélité ?" --llm

# 3. Interface interactive
python -m knowledge_assistant.code.cli chat --llm

# 4. Evaluation
python -m knowledge_assistant.code.cli evaluate --n 3
```

La configuration se fait dans `config.json` (chemins, model d'embedding,
rerankeur, mode LLM, secrets via variables d'environnement).

## Regles de confidentialite

- `.env`, cles API en clair : **jamais** dans iCloud. Les secrets (MISTRAL_API_KEY)
  sont charge par variable d'environnement, ou en ligne de commande `--api-key`.
- Mode `confidential: true` (dans config) : tout traitement est force en local
  (Reponse limitée aux extraits, aucun appel externe).
- Pas de backup automatique : les données sensibles restent sur disque local.

## Evaluation

`evaluate` lance un juge LLM (Ollama par defaut) pour mesurer fidelite/pertinence
sur un echantillon d'index ; les resultats sont loges dans `registry/`.
"""

__version__ = "1.0.0"
