# Phased import plan

**Scope:** tri/input now holds 4,965 real documents (12,051 JSON artifacts moved to tri/input/_artifacts).
**Machine:** i7-1255U, 15.7GB RAM. Full KB index ~>30s/doc -> infeasible in one pass.

## Phase 1 (running now, background)
- Classify all 4,965 real docs, rules only (use_ia=False), no index.
- Goal: quality distribution of the actual document set, no side effects.
- Speed: ~1.5s/scanned-PDF, ~0.1s/docx.

## Phase 2
- Batch full ingest (OCR preview + classification + move + KB index) in small
  batches (e.g. 100 docs), monitor errors/time, iterate.

## Notes
- use_ia=True (Ollama generation + bge-m3 embedding) is the slow path; keep off
  for bulk, enable only where high quality is needed.
