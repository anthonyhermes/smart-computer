"""Go/No-Go 100-doc battery (canvas step 9). Fix-6 double layer applied.
Runs 100 sha-unique docs from a staging dir with ingerer(indexer=True, use_ia=False,
chiffrer_sensibles=False); logs per-doc wall time, totals, timeouts, placement tally.
"""
import sys, os, time, json, logging, traceback
from pathlib import Path
BASE = Path(r"C:\Users\antho\AppData\Local\hermes-local\smart-computer")
sys.path.insert(0, str(BASE))
LOG = BASE / "prototype" / "logs_battery"
LOG.mkdir(parents=True, exist_ok=True)
logging.basicConfig(level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG / "go_no_go_$(date +%H%M%S).log".replace("$(date +%H%M%S)", time.strftime("%H%M%S")), encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("gonogo")
from hermes_local.knowledge.ingestion import ingerer

def main():
    stage = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "prototype" / "batch_stage"
    out = {"started": time.time(), "files": [], "per_doc_s": [], "timeouts": 0, "placed": 0, "doublons": 0, "err": 0}
    files = sorted([p for p in stage.iterdir() if p.is_file() and p.name != "_doublons"])
    log.info(f"battery: {len(files)} docs, stage={stage}")
    for i, f in enumerate(files, 1):
        t0 = time.time()
        try:
            res = ingerer(dossier=str(f.parent), dry_run=False, indexer=True,
                          use_ia=False, chiffrer_sensibles=False)
            dt = time.time() - t0
            if dt > 60: log.warning(f"{i}/{len(files)} {f.name} took {dt:.1f}s")
            out["per_doc_s"].append(dt)
            out["placed"] += 1
            out["files"].append({"name": f.name, "rc": "ok", "s": round(dt, 2)})
            log.info(f"[{i}/{len(files)}] OK {f.name} {dt:.1f}s")
        except Exception as e:
            out["err"] += 1
            out["timeouts"] += 1
            log.exception(f"[{i}/{len(files)}] ERR {f.name} {e!r}")
            out["files"].append({"name": f.name, "rc": "ERR", "s": round(time.time()-t0, 2)})
    out["wall"] = round(time.time() - out["started"], 1)
    out["avg"] = round(sum(out["per_doc_s"]) / len(out["per_doc_s"]), 2) if out["per_doc_s"] else 0
    out["files"] = out["files"][:100]
    json.dump(out, open(LOG / "go_no_go_result.json", "w"), ensure_ascii=False, indent=1)
    log.info(f"=== BATTERY DONE wall={out['wall']}s avg={out['avg']}s/doc timeouts={out['timeouts']} "
             f"placed={out['placed']} err={out['err']} ===")
    # fs truth at .done: placement dirs + registry + a-trier
    from pathlib import Path as P
    pro = sum(1 for p in (P(r"C:\Users\antho\.hermes_local\espace_pro").rglob("*")) if p.is_file())
    prv = sum(1 for p in (P(r"C:\Users\antho\.hermes_local\espace_prive").rglob("*")) if p.is_file())
    import subprocess
    reg = json.load(open(r"C:\Users\antho\.hermes_local\tri\indexes.json"))
    print(f"FS_PRO={pro} FS_PRIVE={prv} REGISTRY={len(reg)}")

if __name__ == "__main__":
    main()
