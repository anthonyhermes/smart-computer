#!/usr/bin/env python3
"""kb_rapport.py — rapport HTML STATIQUE de la base de connaissances (lecture seule).

Stats globales, répartition par extension et par année (annees_json), top 10
documents les plus récents, taille. Aucune écriture dans la KB.

Usage:
  python scripts/kb_rapport.py --espace pro                 # rapports/kb_rapport_pro_YYYY-MM-DD_HHMM.html
  python scripts/kb_rapport.py --espace prive --out rapports/kb_prive.html
  python scripts/kb_rapport.py --persist-dir <dir> --backend sqlite --collection t --out /tmp/r.html   # tests
"""
import argparse
import datetime as dt
import html
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def collecter_stats(kb) -> dict:
    docs = kb.list_documents()
    st = kb.stats()
    par_ext = Counter((d.get("metadata") or {}).get("file_ext", "?") for d in docs)
    par_annee = Counter()
    for d in docs:
        md = d.get("metadata") or {}
        try:
            for a in json.loads(md.get("annees_json") or "[]"):
                par_annee[str(a)] += 1
        except (ValueError, TypeError):
            pass
    top_recents = sorted(docs, key=lambda d: d.get("added_at") or 0, reverse=True)[:10]
    return {"stats": st, "nb_docs": len(docs), "par_ext": par_ext.most_common(15),
            "par_annee": sorted(par_annee.items()), "top_recents": top_recents}


def generer_html(data: dict, espace: str, date_str: str) -> str:
    st = data["stats"]
    h = ["<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>",
         f"<title>Rapport KB — {espace} — {date_str}</title>",
         "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:2em;background:#fafafa}"
         "table{border-collapse:collapse;margin:1em 0;background:#fff}"
         "th,td{border:1px solid #ccc;padding:4px 10px;font-size:13px}th{background:#e8e8e8}</style>",
         "</head><body>",
         f"<h1>Rapport KB — espace {html.escape(espace)} — {html.escape(date_str)}</h1>",
         "<p>Lecture seule (aucune écriture dans la KB). Collection "
         f"<code>{html.escape(str(st.get('collection')))}</code>, backend "
         f"<code>{html.escape(str(st.get('backend')))}</code>.</p>",
         "<h2>Vue d'ensemble</h2><table>",
         f"<tr><td>documents</td><td>{st.get('documents')}</td></tr>",
         f"<tr><td>chunks</td><td>{st.get('chunks')}</td></tr>",
         f"<tr><td>taille</td><td>{st.get('taille_mo')} Mo</td></tr>",
         "</table>"]
    for titre, items in [("Par extension", data["par_ext"]), ("Par année (annees_json)", data["par_annee"])]:
        h.append(f"<h2>{titre}</h2><table><tr><th>Valeur</th><th>Nb docs</th></tr>")
        for k, v in items:
            h.append(f"<tr><td>{html.escape(str(k))}</td><td>{v}</td></tr>")
        h.append("</table>")
    h.append("<h2>10 documents les plus récents</h2><table><tr><th>source</th><th>chunks</th><th>ext</th><th>ajouté le</th></tr>")
    for d in data["top_recents"]:
        md = d.get("metadata") or {}
        h.append("<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            html.escape(str(d.get("source", ""))[:120]), d.get("chunks", ""),
            html.escape(str(md.get("file_ext", ""))),
            html.escape(dt.datetime.fromtimestamp(d.get("added_at") or 0).strftime("%Y-%m-%d %H:%M") if d.get("added_at") else "")))
    h.append("</table></body></html>")
    return "\n".join(h)


def main(argv=None) -> int:
    from hermes_local.core.config import Config
    from hermes_local.espaces.espaces import collection_pour_espace
    from hermes_local.knowledge.knowledge_base import KnowledgeBase

    ap = argparse.ArgumentParser(description="Rapport HTML statique de la KB (lecture seule)")
    ap.add_argument("--espace", choices=["pro", "prive"], default="pro")
    ap.add_argument("--collection", default=None, help="Forcer une collection (défaut: selon --espace)")
    ap.add_argument("--persist-dir", default=str(Config.VECTOR_DB_DIR))
    ap.add_argument("--backend", default="auto", choices=["auto", "chromadb", "sqlite"])
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    col = args.collection or collection_pour_espace(args.espace)
    kb = KnowledgeBase(collection=col, persist_dir=Path(args.persist_dir), backend=args.backend)
    data = collecter_stats(kb)
    now = dt.datetime.now()
    out = Path(args.out) if args.out else ROOT / "rapports" / f"kb_rapport_{args.espace}_{now:%Y-%m-%d_%H%M}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(generer_html(data, args.espace, now.strftime("%Y-%m-%d %H:%M")), encoding="utf-8")
    print(f"KB '{col}' : {data['stats'].get('documents')} docs, {data['stats'].get('chunks')} chunks, "
          f"{data['stats'].get('taille_mo')} Mo -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
