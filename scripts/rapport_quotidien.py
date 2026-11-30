#!/usr/bin/env python3
"""rapport_quotidien.py — D115 : rapport quotidien (health + tri + KB + git),
une ligne JSONL appendée + snapshot JSON daté. Lecture seule côté système.

Usage : python scripts/rapport_quotidien.py [--no-live] [--out-dir rapports/quotidien]
       appelé typiquement par le watchdog ou une tâche planifiée.
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Rapport quotidien HERMES (lecture seule)")
    ap.add_argument("--no-live", action="store_true")
    ap.add_argument("--out-dir", default=str(ROOT / "rapports" / "quotidien"))
    args = ap.parse_args(argv)

    import health_check as hc
    if args.no_live:
        ram, disque, ollama, temp = None, None, True, None
    else:
        ram, disque, ollama = hc.collecter()
        temp = hc.collecter_temp_cpu()
    alertes = hc.evaluer(ram, disque, ollama, 1024, 5.0, ollama_requis=not args.no_live)
    if temp is not None and temp > 80:
        alertes.append(f"Température CPU {temp} °C > 80 °C")

    try:
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        kb = KnowledgeBase().stats()
    except Exception as e:
        kb = {"erreur": str(e)}
    try:
        from hermes_local.knowledge.ingestion import stats_decisions
        tri = stats_decisions()
    except Exception as e:
        tri = {"erreur": str(e)}
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "log", "--since=1 day ago",
                            "--pretty=format:%h %s"], capture_output=True, text=True)
        commits = [l for l in (r.stdout or "").splitlines() if l.strip()]
    except Exception:
        commits = []

    jour = dt.date.today().isoformat()
    rapport = {"date": jour, "ts": dt.datetime.now().isoformat(timespec="seconds"),
               "ram_libre_mo": ram, "disque_pct": disque, "ollama_up": ollama,
               "temp_cpu_c": temp, "score_sante": hc.score_sante(ram, disque, ollama, temp),
               "alertes": alertes, "kb": kb, "tri": {k: tri.get(k) for k in ("total", "sensibles", "doublons_hash")},
               "commits_1j": commits}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{jour}.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1, default=str),
                                          encoding="utf-8")
    with (out_dir / "quotidien.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(rapport, ensure_ascii=False, default=str) + "\n")
    print(f"[{jour}] score={rapport['score_sante']} alertes={len(alertes)} -> {out_dir}/{jour}.json")
    for a in alertes:
        print(f"  ALERTE: {a}", file=sys.stderr)
    return 1 if alertes else 0


if __name__ == "__main__":
    sys.exit(main())
