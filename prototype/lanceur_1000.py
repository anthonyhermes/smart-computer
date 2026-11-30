"""Lanceur lot 1000-doc (checkpoint).
Selectionne 1000 docs NON DEJA TRAITES par la masse : les 97 places du lot precedent
(batch_100.txt moins les 3 scans) sont exclus; les 3 scans sont gérés separement
dans _ocr_lourd/. Copie dans prototype/lots/lot_XXX/, lance ingerer(use_ia=False,
indexer=True), ecrit lot_XXX.done.
"""
import os, sys, time, shutil
from pathlib import Path
sys.path.insert(0, "C:/Users/antho/AppData/Local/hermes-local/smart-computer")
from hermes_local.knowledge.ingestion import ingerer

PROJECT = Path("C:/Users/antho/AppData/Local/hermes-local/smart-computer")
TRIO = Path("C:/Users/antho/.hermes_local/tri/input")
LOTS_DIR = PROJECT / "prototype" / "lots"
LOTS_DIR.mkdir(parents=True, exist_ok=True)
os.chmod(LOTS_DIR, 0o755)

PLACED_3SCAN = {"wastewater_engineering_treatment_and_reu__4.pdf",
                "Wastewater_Engineering_Treatment_Resource_Recovery_Metcalf_Eddy_5th-unlocked__1.pdf",
                "Wastewater_Engineering_Treatment_Resource_Recovery_Metcalf_Eddy_5th-unlocked__2.pdf"}

# batch_100.txt = les 100 fichiers du lot precedent
all_prev = [l.strip() for l in (PROJECT/"prototype"/"batch_100.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
placed_mass = [os.path.basename(p) for p in all_prev if p.strip() and os.path.basename(p) not in PLACED_3SCAN]
print(f"journal precedent: {len(all_prev)} fichiers (incl. 3 scans) ; mass places: {len(placed_mass)}")

all_docs = sorted([p for p in TRIO.iterdir() if p.is_file() and "_artifacts" not in p.parts],
                  key=lambda p: p.stat().st_mtime, reverse=True)
sel = [p for p in all_docs if p.name not in placed_mass][:1000]
print(f"selection lot 1000 (excl. {len(placed_mass)} places): {len(sel)}")
assert len(sel) == 1000, f"{len(sel)} != 1000"

lotnum = 1
while (LOTS_DIR/f"lot_{lotnum:03d}.done").exists():
    lotnum += 1
LOT_DIR = LOTS_DIR/f"lot_{lotnum:03d}"
if LOT_DIR.exists(): shutil.rmtree(LOT_DIR)
LOT_DIR.mkdir()
for p in sel:
    shutil.copy2(p, LOT_DIR/p.name)
print(f"copie lot {lotnum} -> {LOT_DIR} ({len(sel)} fichiers)")

t0 = time.time()
res = ingerer(dossier=str(LOT_DIR), dry_run=False, indexer=True, use_ia=False, chiffrer_sensibles=False)
elapsed = time.time()-t0
print(f"\nLOT {lotnum} {len(res)} fichiers en {elapsed:.0f}s (use_ia=False)")
(LOTS_DIR/f"lot_{lotnum:03d}.done").write_text(
    f"lot {lotnum}: {len(res)} fichiers, {elapsed:.0f}s, {len(sel)} places\n", encoding="utf-8")
print("marqueur:", (LOTS_DIR/f"lot_{lotnum:03d}.done").resolve())
