#!/usr/bin/env python3
"""resume_hebdo.py — D170 : résumé des changements de la semaine depuis git log
(lecture seule : `git log --since` ne modifie rien).

Usage : python scripts/resume_hebdo.py [--jours 7] [--json]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Résumé git des N derniers jours (lecture seule)")
    ap.add_argument("--jours", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    r = subprocess.run(
        ["git", "-C", str(ROOT), "log", f"--since={args.jours} days ago",
         "--pretty=format:%h|%ad|%s", "--date=short"],
        capture_output=True, text=True)
    commits = []
    for line in (r.stdout or "").splitlines():
        if "|" in line:
            h, d, s = line.split("|", 2)
            commits.append({"hash": h, "date": d, "sujet": s})
    out = {"jours": args.jours, "nb_commits": len(commits), "commits": commits}
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        print(f"--- {len(commits)} commit(s) sur {args.jours} j ---")
        for c in commits:
            print(f"  {c['hash']}  {c['date']}  {c['sujet']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
