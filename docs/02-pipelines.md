# 02 — Pipelines et chaînes de fallback (état vérifié dans le code)

Toutes les chaînes commencent par le **cache SQLite** (clé SHA-256 du contenu, `ia_local.py:194` `_hash_text`) : une répétition coûte 0 appel et 0 euro. L'**API Mistral n'est jamais appelée en premier** : c'est le dernier recours, et `--local-only` (CLI `translate`) l'interdit totalement.

## Génération / chat

`ia_local.py:556` (`IAManager.chat`) :

```
Cache SQLite (SHA-256 des messages) -> Ollama local (qwen2.5:3b-instruct-q4_K_M) -> API Mistral (dernier recours)
```

Source retournée : `cache`, `ollama` ou `mistral`.

## Traduction

`ia_local.py:624` (`IAManager.translate`) :

```
Cache exact (SHA-256) -> Ollama local -> Argos Translate (hors ligne) -> API Mistral (dernier recours)
```

Source retournée : `cache`, `ollama`, `argos` ou `mistral`.

Note factuelle : le schéma SQLite contient une table `fuzzy_cache` (`ia_local.py:108-110`) mais elle n'est utilisée par aucune méthode à ce jour — il n'y a pas de réutilisation floue dans ce dépôt.

Traduction de documents longs par chunks : `examples/professionnel/traduction_document.py` (`traduire_par_chunks`, chunk de 2000 caractères, `Config.TRANSLATION_CHUNK_SIZE`).

## Embeddings

`ia_local.py:687` (`IAManager.embeddings`) :

```
Cache SQLite (SHA-256 du texte, modèle bge-m3) -> Ollama local (bge-m3) -> indisponible
```

## Knowledge Base (RAG)

`knowledge_base.py` :

```
extract_text_from_file (PDF, DOCX, PPTX, HTML, TXT, MD — knowledge_base.py:74)
  -> chunk_text (800 caractères, recouvrement 100 — knowledge_base.py:36-37)
  -> embeddings bge-m3 via ia_manager.embeddings (cache -> Ollama)
  -> stockage : ChromaDB (PersistentClient, Config.VECTOR_DB_DIR) si installé,
     sinon SQLiteVectorStore (fallback automatique, knowledge_base.py:261-273)
  -> recherche par similarité cosinus (search) ou question-réponse avec contexte (ask)
```

## Commandes CLI (point d'entrée unique, `cli.py`)

```bash
python cli.py status                                  # état Ollama / Argos / Mistral / cache
python cli.py chat "Explique la photosynthèse"
python cli.py translate --text "Hello world" --lang en-fr
python cli.py translate --fichier contrat.pdf --lang fr-en --local-only
python cli.py analyse --fichier rapport.pdf --sortie analyse.md
python cli.py kb add document.pdf                     # kb search / ask / stats / list / rm / dedup / clear
python cli.py taches add|list|done|rm|extract|export|stats
python cli.py notes --dossier ~/Notes --recherche "..."
python cli.py encrypt --fichier secret.txt            # decrypt --fichier secret.txt.enc
```

## Coût

| Couche | Coût | Quand |
|---|---|---|
| Cache exact (SHA-256) | 0 | toujours en premier |
| Ollama local | 0 | génération, traduction, embeddings |
| Argos Translate | 0 | traduction hors ligne |
| API Mistral | payant | dernier recours uniquement |
