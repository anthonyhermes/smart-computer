#!/usr/bin/env python3
"""dashboard.py — D107 : dashboard HTML statique « temps réel » (régénérable à
chaque passage) : health courant (score, RAM, disque, temp), sparkline RAM
depuis l'historique, stats KB et tri. Lecture seule.

Usage : python scripts/dashboard.py [--historique rapports/health_history.jsonl]
                                       [--out rapports/dashboard.html]
"""
import argparse
import datetime as dt
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Dashboard HTML (lecture seule)")
    ap.add_argument("--historique", default=str(ROOT / "rapports" / "health_history.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "rapports" / "dashboard.html"))
    ap.add_argument("--no-live", action="store_true")
    args = ap.parse_args(argv)

    import health_check as hc
    if args.no_live:
        ram, disque, ollama, temp = None, None, True, None
    else:
        ram, disque, ollama = hc.collecter()
        temp = hc.collecter_temp_cpu()
    score = hc.score_sante(ram, disque, ollama, temp)

    hist = []
    hp = Path(args.historique)
    if hp.exists():
        try:
            hist = [json.loads(l) for l in hp.read_text(encoding="utf-8").splitlines() if l.strip()]
        except (ValueError, OSError):
            hist = []
    rams = [h["ram_libre_mo"] for h in hist if h.get("ram_libre_mo") is not None]
    spark = hc.sparkline(rams, largeur=40)

    kb_stats = tri_stats = ""
    try:
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        st = KnowledgeBase().stats()
        kb_stats = (f"{st['documents']} docs / {st['chunks']} chunks / {st['taille_mo']} Mo "
                    f"(top ext: {', '.join(f'{k}={v}' for k, v in list(st['top_ext'].items())[:5])})")
    except Exception as e:
        kb_stats = f"indisponible ({e})"
    try:
        from hermes_local.knowledge.ingestion import stats_decisions
        st = stats_decisions()
        tri_stats = f"{st['total']} décisions, {st['sensibles']} sensibles, {st['doublons_hash']} doublons hash"
    except Exception as e:
        tri_stats = f"indisponible ({e})"

    doc = f"""<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="60">
<title>Dashboard HERMES</title>
<style>body{{font-family:sans-serif;margin:2em}} .ok{{color:#2a7}} .ko{{color:#c33}}
.card{{border:1px solid #ccc;border-radius:8px;padding:1em;margin:.5em 0}}
.spark{{font-size:1.4em;letter-spacing:2px}}</style>
<h1>Dashboard HERMES — {html.escape(dt.datetime.now().isoformat(timespec='seconds'))}</h1>
<div class="card"><b>Score santé : <span class="{'ok' if (score or 0) >= 70 else 'ko'}">{score}/100</span></b>
— RAM libre {ram} Mo · disque C: {disque} % · Ollama {'up' if ollama else 'DOWN'} · temp {temp} °C</div>
<div class="card">RAM (historique 30 j) : <span class="spark">{spark}</span></div>
<div class="card"><b>KB</b> : {html.escape(kb_stats)}</div>
<div class="card"><b>Tri</b> : {html.escape(tri_stats)}</div>
<p><a href="runbook.html">Runbook</a> · régénéré toutes les 60 s (meta refresh)</p>
"""
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(doc, encoding="utf-8")
    print(f"Dashboard -> {args.out} (score {score})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
