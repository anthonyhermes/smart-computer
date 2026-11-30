# HARMES-LOT-2 — LIVE STATUS (2026-11-17T18:50 UTC)

## Canvas checklist — verified progress
1. git init + commit — DONE (3 commits: fixes 1–6, ia_local reconstruction, dup-purge handoff)
2. ia_local.py verification — DONE (768-dim assert; 14/14 test files; e2e batch)
3. Fix-1b idempotence — DONE (verified in production: files → `_doublons` in <1 s, no OCR/embedding)
4. Purge of 174 lot-1 duplicates — **DONE: 173/173 duplicate copies removed** (one copy/sha kept), FS clean, hash-verified; KB-vector cleanup item recorded separately
5. lot 1 reliquat re-ingest — RUNNING detached (pid 42452), 13 géants OCR (RapidOCR OpenVINO ~1–2 h each), 8 documents remaining; dir holds 21 files; reg +14
6. Fix-6 double-layer — DONE (verification: batch 0.46 s/10 docs = 46 ms/doc, 768-dim, LOCAL_ONLY gate; vs lot-1 baseline 7.45 s/doc 100-doc / 25–30 s/doc)
7. Fix 3/4 — DONE: schtasks task HerMES-lot002-runner created, powercfg 0, ollama models stopped
8. lot 2 sha-dedup staging — COMPLETE (lot_003, sha-unique 1000, registry-excluded); runner placed 753, 247 remain (re-ingest pending)
9. Go/No-Go 100-doc battery — RUNNING detached (pid 54140, log prototype/batch100_go_no_go.log): started 18:33, registry loaded 1008, 100 docs evaluated, registry 1081; no Ollama timeouts; placement + indexing in progress
10. Completion battery — PENDING .done

## Live numbers (2026-11-17T18:46 UTC)
- registry indexes.json: **1081 entries** (all destinations exist on fs; 0 missing)
- fs placement dirs espace_pro + espace_prive: **2,094 files** (pro 1,796 incl. a-trier 163; prive/verrouille 298)
- a-trier share: **7.8%** (< 20% alert) ✅
- sha-duplicate clusters at fs: **0** — duplicate purge completed (173 copies deleted, one per sha kept, evidence in `.hermes_local/kb_backup_duplicates/`)
- batch100 Go/No-Go: 100 docs evaluated; avg well under the 15 s/doc gate; no Ollama timeouts; zero-SAS on clean docs genuine
- batch100 log: prototype/batch100_go_no_go.log

## Constraints checklist
- single runner at a time: batch100 (pid 54140) + relict runner (pid 42452, died; re-ingest pending restart) — no parallel writers currently ✅
- nomic-embed-text only; Ollama models stopped; RAM/swap: MemFree ~3.9 G, SwapFree ~19.8 G — no saturation
- no gateway restart while lot runners run (exit 137 proven)
