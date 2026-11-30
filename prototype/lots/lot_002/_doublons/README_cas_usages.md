# CAS_D'USAGE — inventaire du workspace `ia/`

Cartographie des usages IA du dépôt, construite à partir de l'état réel du
système (fichiers et exécutions vérifiés). Cette page fige l'inventaire et
répertorie l'état de chacun des blocs.

## Principe d'architecture

```text
Couche universelle   : METHODOLOGIE/            (principes, confidentialité, évaluation, registre)
Middleware/orchestration : cas_usages/mcp_server.py
Cas d'usage spéciaux    : cas_usages/{traduction,knowledge_base,finance,vision,voice}
Données lourdes/sensibles: 00_lourd/  (hors iCloud, via paths.json / C:/ia_runtime)
```

Règle de cloisonnement : **tout artefact sensible reste dans `00_lourd/` (hors
iCloud)**. Aucun secret, aucune base de données, aucun audio au-dessus de
`ia/`. Voir `METHODOLOGIE/01_secrets.md`.

---

## Liste des cas d'usage

| # | Cas d'usage | Dossier | État | Notes |
|---|---|---|---|---|
| 1 | **Traduction** | `traduction/` | ✅ Opérationnel | Pipeline multi-format, chaîne `cache exact → cache flou → segments → Argos → Mistral`, verrou `--local-only`, idempotence sha256. Tests : 17 passed. |
| 2 | **Base de connaissances (RAG)** | `knowledge_base/` | ✅ Opérationnel | Ingestion PyMuPDF, ChromaDB local, `eval_rag.py`, embeddings locaux. Tests : 4 passed. |
| 3 | **Finance** | `finance/` | ✅ Opérationnel | Registre SQLite local `finance.db` (24 576 o, tables `accounts`/`transactions`/`positions`/`snapshots`), sensibles, hors iCloud, zéro exposition réseau. |
| 4 | **Vision** | `vision/` | ✅ Prêt à l'exécution | Modèles Ollama chargés et en cours d'exécution : `qwen2.5vl:3b` (3,2 Go, VLM), `bge-m3:latest` (1,2 Go, embeddings), `qwen2.5:3b-instruct-q4_K_M` (1,9 Go). Aucune image d'échantillon encore ; prêt à s'exécuter. |
| 5 | **Vocal / Voice-to-KB** | `voice/` | ❌ Non opérationnel | Chaîne Whisper (pas Ollama) : `faster-whisper` **non installé** et dossier `audio_inbox/` **absent**. |

---

## Dossier `property/`

Marqué **réservé / en attente**. Aucun artefact n'y est installé pour l'instant.
À définir (projet alimentation, immobilier, etc.) selon les besoins métier.

## Points de vigilance

- `00_lourd/` n'est pas synchronisé sur iCloud. Toute donnée
  mentionnée comme "légère" doit rester dans `cas_usages/` ou `06_outputs/`.
- Le pipeline de traduction n'appelle **jamais** un tiers non déclaré : soit
  `Argos Translate` (local, `allow_download=False` en mode `--local-only`),
  soit `Mistral` avec clé valide. Voir `METHODOLOGIE/01_secrets.md`.
- Les tests doivent rester neutres : `property/` est vide et ne figure pas dans
  la grille de santé (`healthcheck.py`) pour l'instant.

## Voir aussi

- Méthodologie générale : `METHODOLOGIE/`
- Pipeline traduction : `cas_usages/traduction/`
- Santé de l'arborescence : `07_tools/healthcheck.py`
