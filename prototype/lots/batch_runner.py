"""Lot runner (detached via schtasks): one 1000-doc batch, use_ia=False, indexer=True."""
import os, sys, time
from pathlib import Path

sys.path.insert(0, "C:/Users/antho/AppData/Local/hermes-local/smart-computer")
from hermes_local.knowledge.ingestion import ingerer

PROJECT = Path("C:/Users/antho/AppData/Local/hermes-local/smart-computer")
LOTS_DIR = PROJECT / "prototype" / "lots"


def run_lot(lot_dir_name, tag=None):
    t_start = time.time()
    lot_dir = LOTS_DIR / lot_dir_name
    log_path = PROJECT / "prototype" / "batches" / f"{tag or lot_dir_name}_{lot_dir_name}.run"
    log = open(log_path, "w", encoding="utf-8")
    log.write(f"=== run_lot {lot_dir_name} start {time.strftime('%Y-%m-%dT%H:%M:%S')} pid={os.getpid()}\n")
    try:
        res = ingerer(dossier=str(lot_dir), dry_run=False, indexer=True,
                      use_ia=False, chiffrer_sensibles=False)
        dt = time.time() - t_start
        log.write(f"=== finish {time.strftime('%Y-%m-%dT%H:%M:%S')} n={len(res)} wall={dt:.1f}s\n")
        if res:
            log.write(f"summary: {len(res)} placed, avg={dt/len(res):.3f}s/doc\n")
        else:
            log.write("summary: 0 placed (all duplicates of registry)\n")
    except Exception as e:
        dt = time.time() - t_start
        log.write(f"=== FAIL {time.strftime('%Y-%m-%dT%H:%M:%S')} wall={dt:.1f}s error={e!r}\n")
        raise
    finally:
        log.close()


if __name__ == "__main__":
    run_lot(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
