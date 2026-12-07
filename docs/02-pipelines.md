# 02 — Pipelines et chaînes de fallback (état vérifié dans le code)

Toutes les chaînes commencent par le **cache SQLite** (clé SHA-256 du contenu, `ia_local.py:194` `_hash_text`) : une répétition coûte 0 appel et 0 euro. L'**API Mistral n'est jamais appelée en premier** : c'est le dernier recours, et `--local-only` (CLI `translate`) l'interdit totalement.

## Génération / chat

`ia_local.py:556` (`IAManager.chat`) :

```
Cache SQLite (SHA-256 des messages) -> Ollama local (qwen3.5:2b) -> API Mistral (dernier recours)
```

Source retournée : `cache`, `ollama` ou `mistral`.

## Traduction

`hermes_local/core/ia_local.py` (`IAManager.translate`) :

```
Cache exact (SHA-256) -> cache flou (similarité >= 0.97, par chunk) -> Ollama local -> Argos Translate (hors ligne) -> API Mistral (dernier recours, opt-in)
```

Source retournée : `cache`, `cache_fuzzy`, `ollama`, `argos` ou `mistral`.

- **Cache flou borné** (`IACache.get_fuzzy` / `set_fuzzy`) : scan limité aux `FUZZY_SCAN_LIMIT` entrées les plus récentes par paire de langues, pré-filtre sur la longueur (`ratio <= 2*min/(n+m)`) avant tout `SequenceMatcher`, colonne `timestamp` + éviction LRU au-delà de `FUZZY_MAX_ENTRIES` entrées par paire de langues.
- **Documents longs** : découpés en chunks d'environ `Config.TRANSLATION_CHUNK_SIZE` (2000 car.) par `IAManager.translate_document` / `chunk_text` — utilisé par `cli.py translate`, `POST /api/translate` et le skill `translate` ; le cache flou s'applique alors **par chunk**, pas par document entier.
- **`cli.py translate --sensible`** : local-only + sans cache — rien n'est écrit en clair dans `ia_cache.db`.
- **Politique de cache (C1)** : `HERMES_CACHE_POLICY=clear|encrypted|ephemeral` (défaut `encrypted`). En `encrypted`, toute entrée détectée sensible (PII, mots-clés confidentiels, origine `espace_prive/`) est chiffrée champ par champ (Fernet, préfixe `ENC:`, colonne `enc`) ; `ephemeral` n'écrit rien ; `clear` (opt-in) laisse tout en clair. La politique active est exposée dans `cli.py status` (`cache.policy`).

## Embeddings

`ia_local.py:687` (`IAManager.embeddings`) :

```
Cache SQLite (SHA-256 du texte, modèle bge-m3) -> Ollama local (bge-m3) -> indisponible
```

## Knowledge Base (RAG)

`hermes_local/knowledge/knowledge_base.py` :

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

## Garde-fou API externe (C2)

L'API Mistral n'est appelée que si **les deux** opt-ins sont présents : `HERMES_ALLOW_API_FALLBACK=1` **et** `--allow-api` sur la commande (`chat`, `translate`). En contexte **sensible** (`--sensible`, `--local-only`, collection `kb_prive`, document de `espace_prive/`) l'appel est **interdit techniquement**, indépendamment de toute configuration. Chaque appel autorisé est journalisé (hash SHA-256 du prompt, jamais le contenu) dans `espace_prive/veille/api_calls.jsonl`, avec un compteur journalier exposé dans `cli.py status` (`api_externe_jour`) et une alerte dans le rapport du dashboard.

## Coût

| Couche | Coût | Quand |
|---|---|---|
| Cache exact (SHA-256) | 0 | toujours en premier |
| Ollama local | 0 | génération, traduction, embeddings |
| Argos Translate | 0 | traduction hors ligne |
| API Mistral | payant | dernier recours uniquement |
