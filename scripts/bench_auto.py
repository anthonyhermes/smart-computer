#!/usr/bin/env python3
"""bench_auto.py — relance le benchmark des modèles UNIQUEMENT si le cache est périmé.

À appeler périodiquement (watchdog / boucle) : si ~/.hermes_local/bench_modeles.json
a plus de --max-jours (défaut 7), lance `cli.py ressources bench --json` et logue
le résultat dans rapports/bench_auto.log. Sinon, ne fait rien (exit 0, "skip").

Usage:
  python scripts/bench_auto.py                 # max 7 jours
  python scripts/bench_auto.py --max-jours 3 --dry-run
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = ROOT / ".venv" / "Scripts" / "python.exe"
if not PY.exists():
    PY = Path(sys.executable)
DEFAULT_BENCH = Path(r"C:/Users/antho/.hermes_local/bench_modeles.json")
DEFAULT_LOG = ROOT / "rapports" / "bench_auto.log"


def age_bench_jours(bench_path: Path, maintenant=None):
    """Âge du fichier bench en jours (None si absent)."""
    if not bench_path.exists():
        return None
    maintenant = maintenant or dt.datetime.now().timestamp()
    return (maintenant - bench_path.stat().st_mtime) / 86400.0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Bench auto si périmé (pour watchdog/boucle)")
    ap.add_argument("--bench", default=str(DEFAULT_BENCH), help="Chemin du cache bench_modeles.json")
    ap.add_argument("--max-jours", type=float, default=7.0, help="Relance si le bench a plus de N jours (défaut 7)")
    ap.add_argument("--log", default=str(DEFAULT_LOG))
    ap.add_argument("--dry-run", action="store_true", help="Décide sans lancer le bench")
    args = ap.parse_args(argv)

    bench = Path(args.bench)
    age = age_bench_jours(bench)
    perime = age is None or age > args.max_jours
    ligne = {"ts": dt.datetime.now().isoformat(timespec="seconds"),
             "bench": str(bench), "age_jours": None if age is None else round(age, 2),
             "perime": perime, "action": "skip" if not perime else ("dry-run" if args.dry_run else "bench")}
    if not perime:
        print(f"skip : bench récent ({ligne['age_jours']} j <= {args.max_jours} j)")
    elif args.dry_run:
        print(f"dry-run : relancerait le bench (âge {ligne['age_jours']} j > {args.max_jours} j)")
    else:
        r = subprocess.run([str(PY), str(ROOT / "cli.py"), "ressources", "bench", "--json"],
                           capture_output=True, cwd=ROOT)
        ligne["exit"] = r.returncode
        ligne["action"] = "bench"
        print(f"bench lancé (exit {r.returncode}) — cache {bench}")
    log = Path(args.log)
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
