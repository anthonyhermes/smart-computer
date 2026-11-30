"""Stage lot N (sha-unique): only docs whose sha is NOT in the registry,
deduplicating the corpus on the fly (keep first encountered)."""
import hashlib, os, sys, shutil
from pathlib import Path
sys.path.insert(0, "C:/Users/antho/AppData/Local/hermes-local/smart-computer")
import json
from hermes_local.knowledge.ingestion import ingerer

PROJECT = Path("C:/Users/antho/AppData/Local/hermes-local/smart-computer")
TRIO = Path("C:/Users/antho/.hermes_local/tri/input")
LOTS_DIR = PROJECT / "prototype" / "lots"


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


reg = json.load(open(r"C:\Users\antho\.hermes_local\tri\indexes.json"))
if isinstance(reg, list):
    reg = {h: None for h in reg}
REGISTRY_SHA = set(reg.keys())
print("registry entries:", len(reg), "| unique sha to exclude:", len(REGISTRY_SHA))

placed_names = set()
for lot in sorted(LOTS_DIR.iterdir()):
    if not lot.is_dir():
        continue
    for p in lot.iterdir():
        if p.is_file() and not p.name.startswith('~$'):
            placed_names.add(p.name)
print("names already staged:", len(placed_names))

sel = []
seen = set()
for p in sorted(TRIO.iterdir(), key=lambda q: q.stat().st_mtime, reverse=True):
    if not p.is_file() or p.name.endswith(".json") or p.name.startswith("_") or p.name in placed_names:
        continue
    h = _sha(p)
    if h in REGISTRY_SHA or h in seen:
        continue
    seen.add(h)
    sel.append(p)
    if len(sel) >= 1000:
        break
print("staged sha-unique:", len(sel))
if len(sel) != 1000:
    print("WARNING: less than 1000 unique sha remaining:", len(sel))

lotnum = 3
while (LOTS_DIR / f"lot_{lotnum:03d}.done").exists():
    lotnum += 1
LOT_DIR = LOTS_DIR / f"lot_{lotnum:03d}"
if LOT_DIR.exists():
    shutil.rmtree(LOT_DIR)
LOT_DIR.mkdir()
for p in sel:
    shutil.copy2(p, LOT_DIR / p.name)
print("staged lot_003 ->", LOT_DIR)
