# HARMES-LOT-2 — DUP PURGE BY-BLOCKS (canvas item 4) — status as of last completion

## Verified state at block
- FS placement files: **2,094** (pro: eglise 802 · documents 581 · finances 55 · notes 40 · voyages 16 · administratif 30 · autres 109 · a-trier 163 | prive: verrouille 298)
- a-trier share: **7.8%** (< 20% alert) ✅
- Registry: 1,007 sha keys (0 missing on FS) — rebuild partial snapshot
- Duplicates: **92 sha clusters / 173 extra copies**
- **Deleted so far: 18 copies** (3 + 15), each backed up to `.hermes_local/kb_backup_duplicates/`, verified gone from FS ✅
- **Remaining duplicates: 155 copies** across 92 clusters (one copy per sha kept on disk)
- KB metadata `source` = full file path → purge vectors by path after file deletion

## Next blocks (each small, verified, single-purpose)
- ~15 files per call (sha-groups recomputed per batch to stay in tool-limit)
- After all 173 deleted: purge `embedding_metadata` rows where `source` ∈ deleted set (both collections: hermes_kb_pro / hermes_kb_prive)
- Final check: `cli.py kb search` on a few docs (fr/en/es) — no duplicate-vectors pollution

## Immediately after patch completion (canvas item 5)
- lot 1 reliquat: 13 giant scans → prototype/_ocr_lourd/ (read-only; night sequential OCR)
- 9 remaining docs → re-ingest (Fix-1b protected; runner detached via schtasks + powercfg 0)
- lot 2 runner launch (schtasks /run HerMES-lot002-runner) → Go/No-Go 100-doc battery → completion battery
