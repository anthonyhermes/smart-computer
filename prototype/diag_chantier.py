#!/usr/bin/env python
# Diagnostic de performance du chantier de tri smart-computer (à exécuter à la fin).
# Usage: .venv/Scripts/python.exe diag_chantier.py
import json, sys, glob, os
from datetime import datetime
from pathlib import Path

BASE = Path(r"C:\Users\antho\.hermes_local")
TRI = BASE / "tri"
PROJ = Path(r"C:\Users\antho\AppData\Local\hermes-local\smart-computer")
DEBUT_CHANTIER = datetime(2026, 11, 17, 22, 0)  # lancement run 1

rows = [json.loads(l) for l in open(TRI/"decisions.jsonl", encoding="utf-8") if l.strip()]
rows = [r for r in rows if datetime.fromisoformat(r["ts"]) >= DEBUT_CHANTIER]
ts = [datetime.fromisoformat(r["ts"]) for r in rows]
dur = (ts[-1]-ts[0]).total_seconds() if len(ts) > 1 else 0

print("=== VOLUME ===")
restants = len([p for p in glob.glob(str(TRI/"input"/"*")) if os.path.isfile(p)])
print(f"decisions chantier: {len(rows)} | restants input: {restants} | total initial ~4944")
print(f"duree ecoulee (run1+run2): {dur/3600:.2f} h | debit global: {len(rows)/(dur/60):.1f} f/min")

print("\n=== REPARTITION ===")
from collections import Counter
met = Counter((r.get("methode") or "?").split(" (")[0].split(" —")[0] for r in rows)
for m, c in met.most_common(8): print(f"  {c:5d}  {m}")
et = Counter(r.get("etat") for r in rows)
print("  etats:", dict(et))
doublons = sum(1 for r in rows if "doublon" in (r.get("methode") or ""))
print(f"  doublons SHA (copie directe): {doublons} ({doublons/len(rows)*100:.0f}%)")

print("\n=== TEMPS PAR FICHIER (top 12 plus lents) ===")
gaps = sorted((( (ts[i+1]-ts[i]).total_seconds(), (rows[i].get("nom_original") or "?")[:70]) for i in range(len(ts)-1)), reverse=True)
lent = [(g,n) for g,n in gaps if g > 30]
print(f"  fichiers >30s: {len(lent)} = {sum(g for g,_ in lent)/60:.0f} min ({sum(g for g,_ in lent)/dur*100:.0f}% du temps)")
for g, n in gaps[:12]: print(f"  {g/60:7.1f} min  {n}")
med = sorted(g for g,_ in gaps)[len(gaps)//2]
print(f"  mediane: {med:.1f}s | moyenne: {dur/len(rows):.1f}s")

print("\n=== INDEXATION / KB ===")
reg = json.load(open(TRI/"indexes.json", encoding="utf-8"))
print(f"  registre: {len(reg)} hashes")
sas = len(glob.glob(str(TRI/"attente"/"validation"/"*.tri.json")))
print(f"  sas attente/validation: {sas} documents")
sys.path.insert(0, str(PROJ))
os.chdir(PROJ)
try:
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import sqlite3
    c = sqlite3.connect(str(BASE/".hermes_cache"/"ia_cache.db"))
    n_emb = c.execute("SELECT COUNT(*) FROM embeddings").fetchone()[0]
    print(f"  cache embeddings: {n_emb} entrees")
    for col in ("hermes_kb_pro", "hermes_kb_prive"):
        kb = KnowledgeBase(collection=col)
        s = kb.stats()
        print(f"  KB {col}: backend={s['backend']} docs={s['documents']} chunks={s['chunks']}")
except Exception as e:
    print("  KB stats indispo:", e)

print("\n=== ERREURS LOG ===")
log = (PROJ/"prototype"/"chantier_tri.log").read_text(encoding="utf-8", errors="replace")
for pat in ("Traceback", "exit 137", "EXIT:137", "garde-fou", "arrêt propre", "tags"):
    print(f"  '{pat}': {log.count(pat)}")

print("\n=== RECOMMANDATIONS (auto) ===")
print(f"  - {len(lent)} fichiers >30s concentrent {sum(g for g,_ in lent)/dur*100:.0f}% du temps -> pre-tri par taille/extension, OCR en file séparée avec workers bornes")
print(f"  - doublons {doublons/len(rows)*100:.0f}% -> hash prealable en parallele I/O borne avant toute extraction (deja en place, garder)")
print(f"  - sas {sas} documents -> batch de validation manuel ou regles perso (regles_classement.json) pour vider le sas")
print(f"  - embeddings: cache batch actif; si re-run prevu, hit-rate attendu eleve (103k+ entrees)")
