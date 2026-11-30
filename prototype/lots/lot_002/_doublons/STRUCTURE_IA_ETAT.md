# Structure IA en place — état au 2026-11-11

Export de la structure réelle, généré depuis la machine. Tout ce qui suit a été
vérifié par exécution, pas recopié d'une documentation antérieure.

## 1. Racine

```
C:\Users\antho\iCloudDrive\ia\        code, doc, configs (synchronisé iCloud)
C:\ia_runtime\                        données lourdes (hors iCloud)
C:\ia_runtime\00_lourd\               bases, modèles, PDF, JSON parsés
C:\ia_runtime\09_backup\              sauvegardes de la base vectorielle
```

Règle : le lourd ne va jamais sur iCloud. Le démon de synchronisation verrouille
les `.db` à chaque écriture et gonfle le quota.

## 2. Dossiers de `ia/`

| Dossier | Rôle | État |
|---|---|---|
| `METHODOLOGIE/` | principes transversaux, glossaires, méthodes | 5 fichiers `.md` |
| `cas_usages/traduction/` | pipeline de traduction par lots | opérationnel |
| `cas_usages/knowledge_base/` | base de connaissance technique (RAG) | opérationnel |
| `cas_usages/finance/` | registre financier | opérationnel |
| `cas_usages/knowledge_assistant/` | assistant RAG | opérationnel |
| `cas_usages/property/` | suivi des travaux (documenté) | README seul |
| `cas_usages/travail/` | inbox courrier pro | au repos |
| `cas_usages/vision/` | extraction image → texte | prêt |
| `cas_usages/voice/` | transcription audio | prêt |
| `07_tools/` | `healthcheck.py`, `ia.sh` | OK |
| `08_env/` | `env.ps1`, `paths.json` | OK |
| `09_backup/` | scripts de sauvegarde | OK |
| `10_archive/` | archives datées avec manifeste | 2 archives |
| `registry/` | journal d'exécution | 119 entrées |
| `06_outputs/` | sorties transverses | logs, rapports |

## 3. Environnements Python

| Env | Python | Contenu | Usage |
|---|---|---|---|
| `ia/.venv` | 3.12.10 | **166 distributions** (argostranslate, pypdf, pymupdf, chromadb, openpyxl, rapidfuzz, oletools, pytesseract…) | **tous les pipelines** |
| env Hermes | 3.14.9 | aucune dépendance du pipeline | orchestration uniquement |

Le venv est souverain et isolé (`include-system-site-packages = false`). Hermes
l'appelle comme un exécutable externe via `07_tools/ia.sh`, qui convertit les
chemins MSYS (`/c/...`) en natif (`C:/...`).

## 4. Base de connaissance

```
C:/ia_runtime/00_lourd/kb/
    raw_pdfs/                 0 en attente
    raw_pdfs_processed/       103 PDF traités
    parsed_json/              115 JSON (263 Mo)
    vector_db/                ChromaDB — 3,5 Go
    vector_db_bgem3/          migration en cours
    doublons/                 16 copies écartées
    gros_fichiers/            5 PDF > 40 Mo
    non_pdf/                  8 fichiers non-PDF (dont 2 fichiers métier)
    rejets/                   fichiers de test
```

### Collections

| Collection | Chunks | Contenu |
|---|---|---|
| `kb_public` | 124 836 | 90 ouvrages techniques publics (Metcalf & Eddy, Nalco, Degrémont, FNDAE, EPA, Rodier, Kurita, Kemira…) |
| `kb_prive` | 201 | 2 fichiers métier (NDD BAE `.xlsm`, Refresco `.xlsx`) |
| `kb_technique` | 123 390 | secours, à supprimer après validation |

### Routage public / privé

`cas_usages/knowledge_base/code/kb_router.py` — une seule règle, appliquée à
l'ingestion **et** à la requête :

```
scope='pro' et category ∉ {confidentiel, interne, client, rh, finance, test}  → kb_public
tout le reste                                                                  → kb_prive
```

Le défaut est le privé : un document non classé ne part jamais vers un service
externe. Branché dans `ingest_pdf.py`, `ingest_document.py`,
`knowledge_assistant/core.py`, `query_kb.py`, `ask_kb.py`, `mcp_server.py`.
Testé sur 9 cas (`python kb_router.py` → `RESULTAT : OK`).

### Embedding

| Modèle | Dimension | Hit Rate @5 | Statut |
|---|---|---|---|
| ONNX ChromaDB (actuel) | 384 | 10,9 % | en production |
| bge-m3 (Ollama) | 1024 | 77,5 % | migration en cours |

Mesure sur 138 questions françaises visant des chunks anglais (golden dataset
figé). Gain : +66,7 points. Migration : 52/90 documents, ~62 h restantes à
~31 chunks/min sur i7-1255U.

## 5. Scripts du pipeline KB (racine de `ia/`)

| Script | Rôle |
|---|---|
| `kb_worker.py` | worker persistant d'ingestion |
| `kb_batch_ingest.py` | batch nocturne, timeout par fichier |
| `kb_gros_ingest.py` | gros PDF par tranches de 300 pages |
| `kb_rebuild_index.py` | reconstruction depuis `parsed_json/` |
| `kb_clean_chunks.py` | nettoyage des titres de section aberrants |
| `kb_nettoyage.py` | dédup des réingestions + fragments < 200 car |
| `kb_split_collections.py` | scinde `kb_technique` → `kb_public` / `kb_prive` |
| `kb_migrate_bgem3.py` | migration vers bge-m3 (LOT=8) |
| `kb_memento_docx.py` | ré-ingestion du Memento depuis le `.docx` natif |
| `eval_embed_compare.py` | benchmark comparatif d'embeddings |

## 6. Autres pipelines

**Traduction** — `cas_usages/traduction/code/bulk_translate.py`
Chaîne : cache exact → cache flou → segments → Argos Translate (local) → API
Mistral. Option `--local-only` verrouille l'absence d'appel réseau.

**Finance** — `finance_ledger.py`, base `C:/ia_runtime/00_lourd/finance/finance.db`
736 transactions, 2 chantiers de travaux ventilés (St Jacques des Arrêts
3 254,07 EUR / Oullins 8 172,27 EUR).

**Vision** — `vision_extract.py` (qwen2.5vl:3b via Ollama)
**Voice** — `process_inbox.py`
**Ollama** — `127.0.0.1:11434`, modèles : `bge-m3`, `qwen2.5:3b-instruct-q4_K_M`,
`qwen2.5vl:3b`

## 7. Sauvegardes

```
C:/ia_runtime/09_backup/kb/kb_20261111_163001_light/   3,24 Go + MANIFEST.txt
```

`09_backup/backup_kb.py --light|--full|--list`, rotation sur 3. Utilise l'API
`sqlite3.Connection.backup()` : une copie brute échoue en `WinError 32` quand la
migration tient la base ouverte.

## 8. Vérifications passées

| Contrôle | Résultat |
|---|---|
| `./07_tools/ia.sh 07_tools/healthcheck.py` | exit 0, `RESULTAT : OK` |
| `kb_router.py` (9 cas) | `RESULTAT : OK` |
| Intersection IDs `kb_public` / `kb_technique` | 0 (pas de doublon de copie) |
| Chunks < 200 caractères dans `kb_public` | 0 |
| Embeddings orphelins (sans métadonnées) | 0 |

## 9. Limites connues

1. Migration bge-m3 non terminée — la production tourne encore sur l'embedding
   384d (10,9 % de Hit Rate).
2. `kb_technique` conservée en secours, double le volume de `vector_db`.
3. Aucune sauvegarde automatique planifiée.
4. `00_lourd/local/` vide — la voie « traitement strictement local » n'est pas
   outillée.
5. Le Memento Degrémont n'a pas de pagination (ré-ingéré depuis `.docx`), les
   citations se font par section.
6. `cas_usages/property/` ne contient qu'un README : la source de vérité des
   travaux est `finance.db`.
