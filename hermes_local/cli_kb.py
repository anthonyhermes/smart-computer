"""Commandes kb (base de connaissances locale) extraites de cli.py (chantier C7).

cli.py importe ces handlers : l'interface CLI reste identique.
"""

import json
import sys

from hermes_local.core.ia_local import ia_manager


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _get_kb(args):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    espace = getattr(args, "espace", None)
    if espace:
        from hermes_local.espaces.espaces import collection_pour_espace
        return KnowledgeBase(collection=collection_pour_espace(espace))
    return KnowledgeBase(collection=args.collection)


def cmd_kb_add(args) -> int:
    kb = _get_kb(args)
    for fichier in args.fichiers:
        try:
            res = kb.add_file(fichier)
            print(f"✓ {fichier} -> {res['chunks']} chunk(s) [doc_id={res['doc_id']}]")
        except (FileNotFoundError, ValueError, RuntimeError) as e:
            print(f"✗ {fichier} : {e}", file=sys.stderr)
            return 1
    return 0


def cmd_kb_search(args) -> int:
    kb = _get_kb(args)
    mode_rerank = getattr(args, "rerank", None)
    if getattr(args, "expand", False) or mode_rerank == "cross":
        from hermes_local.knowledge.recherche import (
            expansion_requete, rerank_cross_encoder, rerank_local,
        )
        requetes = [args.requete]
        if getattr(args, "expand", False):
            requetes += expansion_requete(args.requete)
        pool = []
        for q in requetes:
            for r in kb.search(q, top_k=max(args.top_k * 3, args.top_k)):
                r.setdefault("text", "")
                pool.append({"score": r.get("score", 0.0), "text": r.get("text", ""),
                             "source": r.get("source", ""), "chunk_index": r.get("chunk_index", 0)})
        if mode_rerank == "cross":
            results = rerank_cross_encoder(args.requete, pool, top_k=args.top_k)
        else:
            results = rerank_local(args.requete, pool, top_k=args.top_k)
    else:
        results = kb.search(args.requete, top_k=args.top_k)
    if args.json:
        _print_json(results)
        return 0
    if not results:
        print("Aucun résultat.")
        return 0
    for r in results:
        print(f"[{r['score']:.3f}] {r['source']} (chunk {r['chunk_index']})")
        print(f"  {r['text'][:300]}{'...' if len(r['text']) > 300 else ''}\n")
    return 0


def cmd_kb_ask(args) -> int:
    kb = _get_kb(args)
    if getattr(args, "sensible", False):
        ia_manager.mistral.api_key = None
        print("[mode sensible : pas de fallback API externe]", file=sys.stderr)
    response, source = kb.ask(args.question, top_k=args.top_k)
    if response is None:
        print("Aucun contexte trouvé dans la base.", file=sys.stderr)
        return 1
    print(response)
    print(f"\n[source: {source}]", file=sys.stderr)
    return 0


def cmd_kb_stats(args) -> int:
    _print_json(_get_kb(args).stats())
    return 0


def cmd_kb_list(args) -> int:
    docs = _get_kb(args).list_documents()
    if args.json:
        _print_json(docs)
        return 0
    for d in docs:
        print(f"{d['doc_id']}  {d['chunks']:>4} chunk(s)  {d['source']}")
    return 0


def cmd_kb_rm(args) -> int:
    kb = _get_kb(args)
    # Lot 8d (C6 finition) : --preuve <chemin> supprime le document puis écrit
    # une preuve de suppression signée couvrant chunks + embeddings + index
    # vectoriel (vérifiée via l'API publique de knowledge_base après suppression).
    chemin_preuve = getattr(args, "preuve", None)
    if chemin_preuve:
        from hermes_local.systeme.suppression import supprimer_document_avec_preuve
        res = supprimer_document_avec_preuve(kb, args.doc_id, chemin_preuve=chemin_preuve)
        print("Document supprimé." if res["ok"] else "Document introuvable ou suppression incomplète.")
        _print_json({"doc_id": args.doc_id, "ok": res["ok"], "preuve": res["preuve"]})
        return 0 if res["ok"] else 1
    ok = kb.delete_document(args.doc_id)
    print("Document supprimé." if ok else "Document introuvable.")
    return 0 if ok else 1


def cmd_kb_dedup(args) -> int:
    kb = _get_kb(args)
    n = kb.deduplicate(threshold=args.threshold)
    print(f"{n} chunk(s) en double supprimé(s).")
    return 0


def cmd_kb_clear(args) -> int:
    _get_kb(args).clear()
    print("Base vidée.")
    return 0


def _get_graph(args):
    from hermes_local.knowledge.graphe import KnowledgeGraph
    return KnowledgeGraph(db_path=getattr(args, "db", None))


def cmd_kb_graph_link(args) -> int:
    g = _get_graph(args)
    rel = g.add_relation(args.sujet, args.predicat, args.objet)
    print(f"✓ {rel['sujet']} --[{rel['predicat']}]--> {rel['objet']}")
    return 0


def cmd_kb_graph_show(args) -> int:
    g = _get_graph(args)
    ent = g.get_entite(args.entite)
    if not ent:
        print(f"Entité inconnue : {args.entite}", file=sys.stderr)
        return 1
    if args.json:
        _print_json({"entite": ent, "relations": g.relations_de(args.entite),
                     "voisins": g.voisins(args.entite, profondeur=args.profondeur, sens=args.sens)})
        return 0
    print(f"[{ent['nom']}] ({ent['type']})")
    for r in g.relations_de(args.entite):
        fleche = "-->" if r["sens"] == "sortant" else "<--"
        print(f"  {fleche} [{r['predicat']}] {r['cible']}")
    return 0


def cmd_kb_graph_stats(args) -> int:
    _print_json(_get_graph(args).stats())
    return 0
