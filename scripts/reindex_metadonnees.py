#!/usr/bin/env python3
"""reindex_metadonnees.py — A31 : réindexe les métadonnées (file_ext, file_mtime,
annees_json, montant_max_eur) EN PLACE, sans ré-embedding (texte des chunks relu).

Usage:
  python scripts/reindex_metadonnees.py --espace pro --dry-run --max 20   # compte
  python scripts/reindex_metadonnees.py --espace pro                     # applique
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main(argv=None) -> int:
    from hermes_local.core.config import Config
    from hermes_local.espaces.espaces import collection_pour_espace
    from hermes_local.knowledge.knowledge_base import KnowledgeBase

    ap = argparse.ArgumentParser(description="Réindexe les métadonnées en place (sans ré-embedding)")
    ap.add_argument("--espace", choices=["pro", "prive"], default="pro")
    ap.add_argument("--collection", default=None)
    ap.add_argument("--persist-dir", default=str(Config.VECTOR_DB_DIR))
    ap.add_argument("--backend", default="auto", choices=["auto", "chromadb", "sqlite"])
    ap.add_argument("--dry-run", action="store_true", help="Compte sans rien modifier")
    ap.add_argument("--max", type=int, default=0, help="Limiter à N documents (0 = tous)")
    ap.add_argument("--resume", action="store_true",
                    help="Reprendre là où le dernier run s'est arrêté (état dans tri/reindex_state.json)")
    ap.add_argument("--only-nouveaux", action="store_true",
                    help="Ne traiter que les documents modifiés depuis le dernier run (file_mtime > last_run)")
    args = ap.parse_args(argv)

    col = args.collection or collection_pour_espace(args.espace)
    kb = KnowledgeBase(collection=col, persist_dir=Path(args.persist_dir), backend=args.backend)

    # A158/A159 : état persistant du run précédent
    import time as _t
    state_path = Path(Config.TRI_DIR) / "reindex_state.json"
    state = {}
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except Exception:
            state = {}
    only = None
    if args.resume or args.only_nouveaux:
        docs = kb.list_documents()
        if args.resume:
            faits = set(state.get("done_doc_ids") or [])
            only = {d["doc_id"] for d in docs} - faits
        else:
            last = state.get("last_run_ts") or 0
            only = {d["doc_id"] for d in docs
                    if ((d.get("metadata") or {}).get("file_mtime") or "") >= _t.strftime("%Y-%m-%dT%H:%M:%S", _t.gmtime(last))}
    rapport = kb.reindex_metadonnees(dry_run=args.dry_run, max_docs=args.max, only_doc_ids=only)
    if not args.dry_run:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        faits = set(state.get("done_doc_ids") or [])
        # marque comme faits les docs vus et à jour (ou modifiés) de ce run
        for d in kb.list_documents():
            md = d.get("metadata") or {}
            if md.get("file_ext") and md.get("file_mtime"):
                faits.add(d["doc_id"])
        state = {"last_run_ts": _t.time(), "last_run": _t.strftime("%Y-%m-%dT%H:%M:%S"),
                 "done_doc_ids": sorted(faits), "collection": col}
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    rapport["resume"] = bool(args.resume)
    rapport["only_nouveaux"] = bool(args.only_nouveaux)
    print(json.dumps(rapport, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
