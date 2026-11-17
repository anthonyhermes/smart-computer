# HARMES-LOT-2 WORKFLOW — BLOCKED ON CONSENT (canvas step 4 duplicate purge)

## Verified live state when blocked
- **FS placement files: 2,094** (pro: eglise 802 · documents 581 (reunions 250 / contrats 124 / rapports 110 / devis-factures 78 / projets 14 / clients 5) · finances 55 · notes 40 · voyages 16 · administratif 30 · autres 109 · a-trier 163 | prive: verrouille 298)
- **a-trier share 7.8%** — below the 20% alert threshold ✅
- **Registry (indexes.json): 1,007 sha keys**, all pointing at existing files (0 missing); 1,087 FS files not yet in the registry (rebuild snapshot partial) — FS authoritative at .done per user rule
- **Duplicates: 92 sha clusters = 173 extra copies** — 3 files deleted + backed up to `.hermes_local/kb_backup_duplicates/` (verified gone); deletion paused awaiting explicit consent per canvas step 4
- **Fix 1b idempotence: VERIFIED** (0.01 s → `_doublons`, no OCR/embedding)
- **Fix 6 batch embedding: VERIFIED** (10 docs in 0.46 s = 46 ms/doc; 768-dim assert; LOCAL_ONLY gating; vs lot-1 baseline 7.45 s/doc 100-doc / 25–30 s/doc)
- **git: 1 commit** (2026-11-17 fixes 1–6 +_ia_local reconstruction+2 fixes)

## Canvas checklist — where we stand
1. git init + commit ✅ (done, 1 clean commit)
2. ia_local.py validation ✅ 768-dim asserted, e2e, 14/14 test files (local_only + ingestion)
3. Fix-1b idempotence test ✅ `_doublons` in 0.01 s, no OCR/embedding
4. Purge 174 lot-1 duplicates (FS copies + ChromaDB vectors) ⛔ PAUSED — awaiting explicit consent (92 clusters → 173 copies to drop; one per sha kept)
5. lot 1 reliquat: 13 giant scans → `prototype/_ocr_lourd/` (read-only, night sequential OCR) · 9 remaining → re-ingest (Fix-1b protected) — next after step 4
6. Fix-6 double-layer (sub-lot `_store_document` ≤1000 chunks + sub-batch 32 embeddings) — code verified ✅
7. Fix-3/4: schtasks detached runner + powercfg 0 + ollama models stopped — ready to register/run
8. lot 2 sha-dedup staging (lot_003: 1000 unique) — staged; runner launch pending
9. Go/No-Go 100-doc battery (embedding <15 s/doc, zero Ollama timeouts, placement + a-trier<20%, kb search, chmod 700 spot-check, registry/FS reconciliation)

## Filesystem truth at block time (2026-11-17T17:5x–18:0x UTC)
placement dirs: espace_pro (1796 files incl. a-trier 163) + espace_prive/verrouille (298)
registry: 1007 entries, all destinations exist; 1087 FS files not covered

## Pending user confirmation
"Purge 174 lot-1 duplicates (canvas item 4): delete one extra copy per sha (92 clusters, 173 files) and purge their ChromaDB vectors; keep one copy per hash."
