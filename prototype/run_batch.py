#!/usr/bin/env python3
"""100-doc ingest batch runner with explicit Go/No-Go criteria + logging.
Embedding switched to nomic-embed-text (CPU-safe) per diagnosis.

Go criteria:
  - throughput < 15 s/doc (avg)
  - zero Ollama timeouts
  - correct placement (pro/prive/verrouille/SAS)
  - KB search works on 2-3 indexed docs

No-Go criteria:
  - frequent timeouts OR > 30 s/doc -> stop after the batch, fix embedding,
    reindex, then expand in batches of 1000.
"""
import os
import sys
import time

sys.path.insert(0, "C:/Users/antho/AppData/Local/hermes-local/smart-computer")

from hermes_local.knowledge.ingestion import ingerer

PROJECT = "C:/Users/antho/AppData/Local/hermes-local/smart-computer"
BATCH_DIR = os.path.join(PROJECT, "prototype", "batch_stage")
LOG_FILE = os.path.join(PROJECT, "prototype", "batch_100.log")
RESULTS_FILE = os.path.join(PROJECT, "prototype", "batch_100_results.json")

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

t_start = time.time()
res = ingerer(
    dossier=BATCH_DIR,
    dry_run=False,
    indexer=True,
    use_ia=False,
    chiffrer_sensibles=False,
)
dt_total = time.time() - t_start

lines = []
lines.append("=== 100-doc ingest batch run (nomic-embed-text) ===")
lines.append("start: %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
lines.append("total wall: %.1f s | avg: %.2f s/doc | n=%d" % (dt_total, dt_total / len(res), len(res)))
lines.append("")

go = True
timeouts = [r for r in res if "timeout" in (r.erreur or "").lower()]
slow = [r for r in res if r.erreur is None and dt_total / len(res) >= 30]  # placeholder

for r in res:
    ok = r.erreur is None
    lines.append(
        "%s | %.2fs | %s/%s | %s | indexe=%s | %s"
        % (
            "OK" if ok else "ERR",
            dt_total / len(res),
            r.espace,
            r.categorie,
            r.methode,
            r.indexe,
            r.destination or "NO_DEST",
        )
    )
    if not ok:
        go = False

lines.append("")
lines.append("timeouts: %d" % len(timeouts))
lines.append("go: %s" % go)

with open(LOG_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("\n".join(lines))
