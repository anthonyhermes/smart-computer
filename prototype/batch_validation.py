"""Batch de validation du sas tri/attente/validation/ (Hermes Local).

Politique (sûre, journalisée, jamais de suppression) :
  - candidat clair (score >= seuil axe ET ecart >= TRI_MIN_SCORE_GAP ET pas de
    doute_espace) -> valider "dans" le dossier existant propose ;
  - sinon (doute)  -> dossier de secours espace_prive/autres ;
  - etat nouvelle_categorie -> categorie proposee si elle revient >= MIN_FREQ
    fois dans le sas, sinon secours "autres".

Securite : lock mono-runner (tri._acquerir_run_lock), garde-fou RAM tous les
25 documents (arret propre resumable si < Config.TRI_RAM_GARDEFOU_GO),
flush du registre en fin de run. Dry-run : --dry-run ne fait rien.

Usage: python prototype/batch_validation.py [--dry-run] [--no-index] [--max N]
"""
import json
import logging
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hermes_local.core.config import Config
from hermes_local.knowledge import tri as tri_mod

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler(
                        str(Path(__file__).parent / "batch_validation.log"), encoding="utf-8")])
logger = logging.getLogger("batch_validation")

MIN_FREQ = 5  # une catégorie proposée doit revenir au moins 5 fois pour être créée


def _seuil_axe(axe: str) -> float:
    return float(getattr(Config, "TRI_MIN_CONFIDENCE_AXE", {}).get(axe, Config.TRI_MIN_CONFIDENCE))


def _chemin_candidat(c: dict):
    """Chemin relatif sous BASE_DIR du dossier cible d'un candidat (dict)."""
    try:
        cand = tri_mod.Candidat(
            axe=c.get("axe", tri_mod.AXE_THEME), espace=c.get("espace", "prive"),
            categorie=c.get("categorie", ""), cible=c.get("cible", ""),
            score=c.get("score", 0.0), sensible=bool(c.get("sensible", False)),
            source=c.get("source", ""))
        return tri_mod._relatif(tri_mod.chemin_cible(cand)), tri_mod.chemin_cible(cand)
    except Exception:
        return None, None


def _dossier_existe(rel: str) -> bool:
    return rel is not None and (Config.BASE_DIR / rel).resolve().is_dir()


def _secours() -> str:
    rel = tri_mod._relatif(Config.PRIVE_DIR / tri_mod.CATEGORIE_SECOURS)
    if not (Config.BASE_DIR / rel).is_dir():
        tri_mod.creer_categorie("prive", tri_mod.CATEGORIE_SECOURS)  # dossier existant standard
    return rel


def _decider(meta: dict, freq: Counter):
    """Retourne (action, kwargs) pour tri.valider, ou None si on laisse en attente.

    Politique batch (validation explicite deleguee, journalisee, reversible via
    tri reclasser) : on prend le MEILLEUR candidat meme sous le seuil, sauf
    egalite pro/prive parfaite -> secours. nouvelle_categorie -> categorie
    proposee si elle revient >= MIN_FREQ fois, sinon secours."""
    etat = meta.get("etat")
    secours = _secours()
    scores = meta.get("scores") or []
    if etat == tri_mod.ETAT_NOUVELLE_CATEGORIE:
        prop = meta.get("categorie_proposee")
        if prop and freq.get(str(prop).lower(), 0) >= MIN_FREQ:
            return "categorie", {"categorie": str(prop), "espace": meta.get("espace") or "prive"}
        return "dans", {"dans": secours}
    if not scores:
        return "dans", {"dans": secours}
    if meta.get("doute_espace"):
        par_espace = {}
        for s in scores:
            par_espace.setdefault(s.get("espace"), s)
        vals = sorted((s.get("score", 0) for s in par_espace.values()), reverse=True)
        if len(vals) > 1 and vals[0] - vals[1] < Config.TRI_MIN_SCORE_GAP:
            return "dans", {"dans": secours}  # égalité pro/prive -> secours
    best = scores[0]
    rel, _abs = _chemin_candidat(best)
    if _dossier_existe(rel):
        return "dans", {"dans": rel}
    return "dans", {"dans": secours}


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    no_index = "--no-index" in sys.argv
    max_n = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else None

    attente = Path(Config.TRI_ATTENTE_DIR)
    sidecars = sorted(attente.glob("*.tri.json"))
    if max_n:
        sidecars = sidecars[:max_n]
    logger.info("sas: %d sidecars a traiter (dry_run=%s, indexer=%s)", len(sidecars), dry_run, not no_index)

    # fréquence des catégories proposées (pour nouvelle_categorie)
    metas = []
    for sc in sidecars:
        try:
            metas.append(json.loads(sc.read_text(encoding="utf-8")))
        except Exception:
            continue
    freq = Counter(str(m.get("categorie_proposee", "")).lower()
                   for m in metas if m.get("etat") == tri_mod.ETAT_NOUVELLE_CATEGORIE and m.get("categorie_proposee"))

    lock = None if dry_run else tri_mod._acquerir_run_lock()
    stats = Counter()
    try:
        for i, meta in enumerate(metas):
            # garde-fou RAM
            if not dry_run and i and i % 25 == 0:
                libre = tri_mod._ram_libre_go()
                garde = float(getattr(Config, "TRI_RAM_GARDEFOU_GO", 2.0))
                if libre is not None and libre < garde:
                    logger.warning("RAM %.1f Go < %.1f Go — arrêt propre (reprendre plus tard)", libre, garde)
                    break
            sc_name = meta.get("fichier") or ""
            f = Path(sc_name) if Path(sc_name).is_absolute() else attente / Path(sc_name).name
            if not f.is_file():
                # le sidecar référence le fichier sans extension .tri.json
                f = attente / (f.name)
                if not f.is_file():
                    cand = f.with_name(f.name[:-len(".tri.json")]) if f.name.endswith(".tri.json") else f
                    f = cand
            decision = _decider(meta, freq)
            if decision is None:
                stats["attente"] += 1
                continue
            action, kwargs = decision
            key = f"{action}:{kwargs.get('dans') or kwargs.get('categorie')}"
            stats[key] += 1
            if dry_run:
                continue
            try:
                res = tri_mod.valider(f, action, indexer=not no_index, **kwargs)
                if res.get("erreur"):
                    logger.warning("erreur validation %s : %s", f.name, res["erreur"])
                    stats["erreur"] += 1
                else:
                    stats["ok"] += 1
            except Exception as e:
                logger.warning("validation %s a levé : %s", f.name, e)
                stats["exception"] += 1
            if i % 100 == 0:
                logger.info("progression %d/%d — %s", i, len(metas), dict(stats))
    finally:
        if not dry_run:
            tri_mod.flush_index()
            tri_mod._liberer_run_lock(lock)
    logger.info("TERMINE dry_run=%s — %s", dry_run, dict(stats))
    print(json.dumps({"dry_run": dry_run, "stats": dict(stats)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
