"""Passe 2 : indexer dans la KB les documents du registre absents de ChromaDB
(ex. batch de validation lance avec --no-index).

Pour chaque hash -> destination du registre tri/indexes.json :
  - si le fichier existe et n'est pas deja dans Chroma (metadata.source),
    kb.add_file(dest, metadata={...}) puis marquer_indexe.
Securite : lock mono-runner, garde-fou RAM tous les 25 docs (arret propre
resumable), sous-lot embeddings = HERMES_EMBED_SUB_BATCH (16 conseille).

Usage: python prototype/index_registre.py [--dry-run] [--max N] [--collection NAME]
"""
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hermes_local.core.config import Config
from hermes_local.knowledge import tri as tri_mod

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler(
                        str(Path(__file__).parent / "index_registre.log"), encoding="utf-8")])
logger = logging.getLogger("index_registre")


def _attendre_ollama(max_minutes: int = 10) -> None:
    """Au démarrage (ex. tâche planifiée au boot) : attendre qu'Ollama réponde,
    sinon les embeddings échouent et les docs seraient marqués en erreur."""
    import requests
    from hermes_local.core.ia_local import IAConfig
    url = f"{IAConfig.OLLAMA_HOST}/api/ps"
    import time as _t
    deadline = _t.time() + max_minutes * 60
    while _t.time() < deadline:
        try:
            if requests.get(url, timeout=5).status_code == 200:
                logger.info("Ollama disponible (%s)", url)
                return
        except Exception:
            pass
        _t.sleep(15)
    logger.warning("Ollama indisponible après %d min — on continue quand même", max_minutes)


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    if not dry_run:
        _attendre_ollama()
    max_n = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else None
    collection = None
    if "--collection" in sys.argv:
        collection = sys.argv[sys.argv.index("--collection") + 1]

    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    from hermes_local.espaces.espaces import collection_pour_espace

    reg = tri_mod._charger_index()
    items = [(h, e) for h, e in reg.items() if e.get("destination")]
    # petits fichiers d'abord (meilleur débit ressenti ; resumable via sha256)
    def _taille(e):
        try:
            return Path(e["destination"]).stat().st_size
        except OSError:
            return 1 << 62
    items.sort(key=lambda kv: _taille(kv[1]))
    if max_n:
        items = items[:max_n]
    logger.info("registre: %d entrees avec destination (dry_run=%s)", len(items), dry_run)

    kbs = {}
    hashes_kb = {}
    def kb_pour(espace):
        col = collection or collection_pour_espace(espace or "prive")
        if col not in kbs:
            kbs[col] = KnowledgeBase(collection=col)
            if col not in hashes_kb:
                # list_documents() plante sur les grosses collections Chroma
                # ("too many SQL variables") : on lit les sha256 en SQLite direct
                import sqlite3
                db = Path(Config.VECTOR_DB_DIR) / "chroma.sqlite3"
                hs = set()
                try:
                    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
                    # schéma Chroma : métadonnées en clé-valeur (key='sha256')
                    for (hv,) in conn.execute(
                            "SELECT DISTINCT string_value FROM embedding_metadata "
                            "WHERE key = 'sha256'"):
                        if hv:
                            hs.add(hv)
                    conn.close()
                except Exception as e:
                    logger.warning("lecture sha256 KB %s: %s", col, e)
                hashes_kb[col] = {h for h in hs if h}
                logger.info("KB %s: %d sha256 connus", col, len(hashes_kb[col]))
        return kbs[col], col

    lock = None if dry_run else tri_mod._acquerir_run_lock()
    stats = {"ok": 0, "deja": 0, "absent": 0, "erreur": 0}
    try:
        for i, (h, e) in enumerate(items):
            if not dry_run and i and i % 25 == 0:
                libre = tri_mod._ram_libre_go()
                garde = float(getattr(Config, "TRI_RAM_GARDEFOU_GO", 2.0))
                if libre is not None and libre < garde:
                    logger.warning("RAM %.1f Go < %.1f Go — arrêt propre (reprendre plus tard)", libre, garde)
                    break
            dest = Path(e["destination"])
            if not dest.is_file():
                stats["absent"] += 1
                continue
            espace = e.get("espace") or "prive"
            kb, col = kb_pour(espace)
            if h in hashes_kb.get(col, ()):
                stats["deja"] += 1
                continue
            if dry_run:
                stats["a_indexer"] = stats.get("a_indexer", 0) + 1
                continue
            try:
                kb.add_file(dest, metadata={"espace": espace, "categorie": e.get("categorie"),
                                            "sensible": False, "sha256": h,
                                            "nom_original": e.get("nom_original"),
                                            "date_source": e.get("date_source"),
                                            "valide_par": "index_registre (passe 2)"})
                tri_mod.marquer_indexe(h, dest, {"indexe_kb": True})
                stats["ok"] += 1
            except Exception as ex:
                logger.warning("indexation %s : %s", dest.name, ex)
                stats["erreur"] += 1
            if i % 50 == 0:
                logger.info("progression %d/%d — %s", i, len(items), stats)
    finally:
        if not dry_run:
            tri_mod.flush_index()
            tri_mod._liberer_run_lock(lock)
    logger.info("TERMINE dry_run=%s — %s", dry_run, stats)
    print(json.dumps({"dry_run": dry_run, "stats": stats}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
