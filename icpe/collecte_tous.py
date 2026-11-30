#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Orchestrateur : lance collecte_icpe.py pour TOUS les départements français.

- Séquentiel (un département à la fois, délai anti rate-limit Géorisques).
- Reprise idempotente : un département dont le log contient "TERMINÉ dept XX"
  est sauté ; les PDF déjà téléchargés ne sont pas retéléchargés.
- Garde-fou disque : arrêt propre si l'espace libre passe sous --garde-go (Go).
- Résumé final JSON : <sortie>/collecte_tous_resume.json

Usage :
    python icpe/collecte_tous.py --sortie C:/icpe
    python icpe/collecte_tous.py --sortie C:/icpe --depts 38 01 2A   # sous-ensemble
    python icpe/collecte_tous.py --sortie C:/icpe --garde-go 8
"""

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collecte_icpe import collecte, log  # noqa: E402

# Métropole (01-95 avec Corse 2A/2B) + DROM/COM (971-978, 986-988)
TOUS_DEPTS = [f"{i:02d}" for i in range(1, 20)] + [f"{i:02d}" for i in range(21, 96)] \
    + ["2A", "2B"] \
    + ["971", "972", "973", "974", "976", "977", "978", "986", "987", "988"]


def dept_termine(sortie_dept: Path, dept: str) -> bool:
    logf = sortie_dept / "collecte_icpe.log"
    return logf.exists() and f"TERMINÉ dept {dept}" in logf.read_text(encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser(description="Collecte ICPE de tous les départements")
    ap.add_argument("--sortie", default="C:/icpe", help="dossier racine de sortie")
    ap.add_argument("--depts", nargs="*", default=None, help="sous-ensemble de départements (ex: 38 01)")
    ap.add_argument("--garde-go", type=float, default=8.0, help="arrêt si disque < ce seuil (Go)")
    ap.add_argument("--delai", type=float, default=0.2, help="délai entre requêtes par département")
    args = ap.parse_args()

    racine = Path(args.sortie)
    racine.mkdir(parents=True, exist_ok=True)
    log_global = racine / "collecte_tous.log"
    resume_path = racine / "collecte_tous_resume.json"
    depts = args.depts if args.depts else TOUS_DEPTS

    resume = {"debut": time.strftime("%Y-%m-%d %H:%M:%S"), "departements": {}, "termine": False}
    if resume_path.exists():
        try:
            old = json.loads(resume_path.read_text(encoding="utf-8"))
            resume["departements"] = old.get("departements", {})
        except Exception:
            pass

    log(f"=== collecte TOUS départements: {len(depts)} départements -> {racine} ===", log_global)
    for dept in depts:
        sortie_dept = racine / f"dept_{dept}"
        if dept_termine(sortie_dept, dept) or dept in resume["departements"]:
            log(f"dept {dept}: déjà terminé, sauté", log_global)
            continue
        libre_go = shutil.disk_usage(str(racine)).free / (1 << 30)
        if libre_go < args.garde_go:
            log(f"ARRÊT garde-fou disque: {libre_go:.1f} Go libres < {args.garde_go} Go", log_global)
            break
        log(f"--- dept {dept} (disque libre {libre_go:.1f} Go) ---", log_global)
        try:
            nb_inst, nb_docs, nb_err = collecte(dept, sortie_dept, tout=False, delai=args.delai)
            resume["departements"][dept] = {"installations": nb_inst, "documents": nb_docs,
                                             "erreurs": nb_err, "etat": "ok"}
        except Exception as e:
            resume["departements"][dept] = {"etat": "erreur", "message": str(e)}
            log(f"dept {dept} ERREUR: {e}", log_global)
        resume_path.write_text(json.dumps(resume, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(1)

    resume["termine"] = True
    resume["fin"] = time.strftime("%Y-%m-%d %H:%M:%S")
    total_inst = sum(v.get("installations", 0) for v in resume["departements"].values())
    total_docs = sum(v.get("documents", 0) for v in resume["departements"].values())
    total_err = sum(v.get("erreurs", 0) for v in resume["departements"].values())
    resume["totaux"] = {"departements": len(resume["departements"]), "installations": total_inst,
                        "documents": total_docs, "erreurs": total_err}
    resume_path.write_text(json.dumps(resume, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"=== FIN: {len(resume['departements'])} depts, {total_inst} installations A/E, "
        f"{total_docs} documents, {total_err} erreurs. Résumé: {resume_path} ===", log_global)


if __name__ == "__main__":
    main()
