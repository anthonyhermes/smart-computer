# Arborescence de ia\

Centre unique de l'activite IA. Tout ce qui est vivant est ici ; le lourd est
encapsule ; le reste est archive avec manifeste.

```
ia/
├── ARBORESCENCE.md            ce fichier
├── README.md                  principes et demarrage rapide
│
├── cas_usages/
│   ├── traduction/            cas d'usage actif
│   │   ├── code/
│   │   │   ├── bulk_translate.py       pipeline (26 717 o)
│   │   │   └── core/                   privacy.py, router.py
│   │   ├── configs/           config.json, config.example.json, glossary.txt
│   │   ├── inputs/            entrees legeres
│   │   ├── outputs/           sorties
│   │   └── README.md
│   │
│   ├── knowledge_base/        base de connaissance technique (RAG)
│   │   ├── code/
│   │   │   ├── kb_router.py            routage kb_public / kb_prive (teste, 9 cas)
│   │   │   ├── ingest_pdf.py           extraction PDF -> chunks -> ChromaDB
│   │   │   ├── ingest_document.py      DOCX/PPTX/XLSX/TXT -> ChromaDB
│   │   │   ├── query_kb.py             requete + rerank cross-encoder
│   │   │   ├── ask_kb.py               recherche JSON (deux collections)
│   │   │   ├── build_index.py          upsert depuis parsed_json
│   │   │   ├── eval_rag.py             Hit Rate / MRR
│   │   │   └── route_email.py          routage emails entrants
│   │   ├── configs/kb_config.json
│   │   └── tests/
│   │
│   ├── finance/               registre financier (finance_ledger.py)
│   ├── knowledge_assistant/   assistant RAG (code/core.py)
│   ├── travail/               inbox courrier pro
│   ├── vision/                extraction image -> texte
│   ├── voice/                 transcription audio
│   └── mcp_server.py          serveur MCP (search_knowledge_base)
│
├── Scripts KB a la racine (hors cas_usages/, par heritage) :
│   kb_worker.py            worker persistant d'ingestion
│   kb_batch_ingest.py      batch nocturne avec timeout par fichier
│   kb_gros_ingest.py       gros PDF par tranches de 300 pages
│   kb_rebuild_index.py     reconstruction depuis parsed_json
│   kb_clean_chunks.py      nettoyage des titres de section aberrants
│   kb_nettoyage.py         dedup reingestions + fragments < 200 car
│   kb_split_collections.py scinde kb_technique -> kb_public / kb_prive
│   kb_migrate_bgem3.py     migration vers bge-m3 (Ollama, 1024d)
│   kb_memento_docx.py      re-ingestion du Memento depuis le .docx natif
│   eval_embed_compare.py   benchmark comparatif d'embeddings
│   dispatch.py             routage des entrees
│   orchestrator.py         orchestration des pipelines
│   cash_flow_import.py     import releves -> finance.db
│   finance_dashboard.py    tableau de bord financier
│
├── METHODOLOGIE/              transversal, tous usages
│   ├── 00_principes.md
│   ├── 01_secrets.md          dont la regle de sensibilite pro/perso
│   ├── 02_versionnement.md
│   ├── 03_prompts.md
│   ├── 04_evaluation.md
│   ├── glossaries/
│   └── methods/
│
├── 07_tools/healthcheck.py    validation de la structure (exit 0 = OK)
├── 07_tools/ia.sh             lanceur officiel (venv projet, chemins C:/)
├── 08_env/                    env.ps1 + paths.json
├── 09_backup/                 sauvegardes datees
├── 10_archive/
│   ├── professionnel-20261105/   ancienne structure (18 fichiers, 8.55 Mo)
│   └── professionnel-20261105_MANIFEST.json
├── registry/                  historique d'evaluation (119 entrees)
└── 06_outputs/                sorties transverses
```

## Regles

1. **Leger ici, lourd dans `C:\ia_runtime\00_lourd\`** — rien de volumineux a la
   racine. Les donnees lourdes sont **hors iCloud** : le demon de sync
   verrouille les `.db` a chaque ecriture.
2. **`METHODOLOGIE/` est universel** — pas specifique a la traduction.
3. **Le code et la doc restent sur iCloud** — seul le lourd est rapatrie en
   local (`C:\ia_runtime\`) ; les chemins sont declares dans `08_env/paths.json`.
4. **Donnees pro/perso sensibles** — soit local (`00_lourd/local/`), soit
   Mistral declare ; sinon alerte et arret.
5. **Suppression interdite sans copie verifiee** — empreinte SHA-256 comparee
   avant tout `rmtree`.

## Outils externes (non deplaces, declares dans `08_env/paths.json`)

| Outil | Chemin |
|---|---|
| Argos Translate | `C:/Users/antho/.local/share/argos-translate` |
| OmegaT | `C:/Users/antho/AppData/Roaming/OmegaT` |
| Hermes | `C:/Users/antho/AppData/Local/hermes` |
| Ollama | `C:/Users/antho/.ollama` |
