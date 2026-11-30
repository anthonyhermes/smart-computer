# Read-only per-file timing on the 97 placed (mass path) documents
import os, sys, time, json, statistics
from pathlib import Path
sys.path.insert(0, "C:/Users/antho/AppData/Local/hermes-local/smart-computer")
from hermes_local.knowledge.ingestion import classer_fichier, _texte_apercu
from hermes_local.core.config import Config

PROJECT = "C:/Users/antho/AppData/Local/hermes-local/smart-computer"
EMBED_S = 5.45  # nomic-embed-text, measured ~5.45 s/doc

batch_files = [l.strip() for l in open("prototype/batch_100.txt", encoding="utf-8") if l.strip()]
scans = {"wastewater_engineering_treatment_and_reu__4.pdf",
         "Wastewater_Engineering_Treatment_Resource_Recovery_Metcalf_Eddy_5th-unlocked__1.pdf",
         "Wastewater_Engineering_Treatment_Resource_Recovery_Metcalf_Eddy_5th-unlocked__2.pdf"}
files = [p for p in batch_files if not any(p.endswith(s) for s in scans)]
print(f"mass-path documents (100-3 scans): {len(files)}")

rows = []
for p in files:
    t0 = time.perf_counter()
    texte = _texte_apercu(Path(p), max_chars=100000)
    t_extract = time.perf_counter() - t0
    t0 = time.perf_counter()
    res = classer_fichier(p, use_ia=False)
    t_class = time.perf_counter() - t0
    ext = os.path.splitext(p)[1].lower() or "noext"
    rows.append({"file": os.path.basename(p), "ext": ext, "cat": res.get("categorie"),
                 "espace": res.get("espace"), "extract_s": round(t_extract,2),
                 "class_s": round(t_class,2)})

# total per doc: extract + classify + nomic index (EMBED_S) + placement (~1s)
for r in rows:
    r["total_s"] = round(r["extract_s"] + r["class_s"] + EMBED_S + 1.0, 2)

def stats(v):
    v = sorted(r["total_s"] for r in v)
    n = len(v)
    def pq(q):
        k = (n-1)*q; f = int(k); c = v[min(f,n-1)]
        return c if f==k else c+(v[f+1]-c)*(k-f) if f+1<n else c
    return {"median": round(statistics.median(v),2), "p95": round(pq(0.95),2),
            "min": round(min(v),2), "max": round(max(v),2), "avg": round(sum(v)/n,2), "n": n}

by_ext = {}
for r in rows:
    by_ext.setdefault(r["ext"], []).append(r)
print(f"\n{'ext':<8}{'n':>5}{'median':>8}{'p95':>8}{'avg':>8}")
for ext, rs in sorted(by_ext.items()):
    s = stats(rs)
    print(f"{ext:<8}{s['n']:>5}{s['median']:>8}{s['p95']:>8}{s['avg']:>8}")

ALL = sorted(r["total_s"] for r in rows)
n = len(ALL)
def pq(q):
    k=(n-1)*q; f=int(k); c=ALL[min(f,n-1)]; return c if f==k else c+(ALL[f+1]-c)*(k-f) if f+1<n else c
print(f"\nALL-DOC mass path ({n}): median {pq(0.5):.2f}s  p95 {pq(0.95):.2f}s  avg {sum(ALL)/n:.2f}s  max {ALL[-1]:.2f}s")
print(f"  1000 docs @avg {sum(ALL)/n:.2f}s = {1000*sum(ALL)/n/3600:.2f}h")
print(f"  4865 docs @avg {sum(ALL)/n:.2f}s = {4865*sum(ALL)/n/3600:.2f}h")
json.dump({"rows":rows,"ALL":ALL,"median":pq(0.5),"p95":pq(0.95),"avg":sum(ALL)/n},
          open("prototype/timing_analysis.json","w"), indent=1)
print("saved prototype/timing_analysis.json")
