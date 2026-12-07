#!/usr/bin/env python3
"""
Preuve de suppression cross-stores (chantier C6, finition lot 8d).

Toute suppression réelle de données (document de la base de connaissances,
purge du cache IA, ...) peut être accompagnée d'une PREUVE de suppression :
un objet JSON signé par un hash chaîné, écrit en annexe dans
`Config.LOGS_DIR/suppressions.jsonl` (une preuve par ligne).

Structure d'une preuve :
    {
      "ts": <epoch>, "profil": <nom du profil actif ou null>,
      "quoi": {... description de ce qui a été supprimé ...},
      "stores": [{"store": ..., "cible": ..., "avant_hash": ...,
                  "apres": ..., "supprime": bool}, ...],
      "prev": <hash de la dernière ligne du journal d'audit events.jsonl
               si disponible, sinon GENESIS>,
      "hash_preuve": sha256(prev + contenu_canonique)
    }

Le hash est chaîné avec le journal d'audit (observabilite.events.jsonl) quand
celui-ci existe : la preuve ne peut pas être réécrite sans casser la chaîne.
Aucun contenu supprimé n'est jamais écrit dans la preuve : seulement des hash
SHA-256 et des compteurs.

API publique :
    preuve_suppression(quoi, stores, profil=None, chemin=None) -> Dict
    verifier_preuve(preuve) -> bool
    lire_preuves(chemin=None) -> List[Dict]
    verifier_fichier_suppressions(chemin=None) -> Dict
    stats_suppressions(chemin=None) -> Dict
    capturer_etat_document(kb, doc_id) -> Dict
    verifier_suppression_document(kb, doc_id, etat_avant=None, cache=None) -> List[Dict]
    supprimer_document_avec_preuve(kb, doc_id, chemin_preuve=None, cache=None) -> Dict
    purger_cache_avec_preuve(cache, ...) -> Dict

Compatibilité : Python 3.12+
"""

import hashlib
import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

logger = logging.getLogger(__name__)

# Nom du fichier journal des preuves dans Config.LOGS_DIR
SUPPRESSIONS_FICHIER = "suppressions.jsonl"

# Modèle d'embeddings par défaut (les entrées du cache IA sont hachées texte + modèle)
MODELE_EMBEDDING_DEFAUT = "bge-m3"


def _serialise(obj: Any) -> str:
    """Sérialisation JSON canonique (clés triées) utilisée pour les hash."""
    return json.dumps(obj, ensure_ascii=False, default=str, sort_keys=True)


def _h(obj: Any) -> str:
    """SHA-256 de la sérialisation canonique d'un objet."""
    return hashlib.sha256(_serialise(obj).encode("utf-8")).hexdigest()


def _hash_texte(texte: str, modele: str = MODELE_EMBEDDING_DEFAUT) -> str:
    """Hash d'une entrée d'embeddings du cache IA (identique à IACache._hash_text)."""
    return hashlib.sha256((texte + modele).encode("utf-8")).hexdigest()


def _chemin_journal(chemin: Optional[Union[str, Path]] = None) -> Path:
    """Chemin du journal des preuves (Config.LOGS_DIR/suppressions.jsonl par défaut)."""
    if chemin is not None:
        return Path(chemin)
    from hermes_local.core.config import Config
    return Config.LOGS_DIR / SUPPRESSIONS_FICHIER


def _prev_audit() -> str:
    """Hash de chaînage : dernière ligne du journal d'audit events.jsonl si
    disponible (champ "hash", sinon sha256 de la ligne brute), sinon GENESIS."""
    from hermes_local.core.config import Config
    from hermes_local.systeme.observabilite import GENESIS
    chemin = Config.LOGS_DIR / "events.jsonl"
    try:
        with open(chemin, "rb") as f:
            f.seek(0, 2)
            taille = f.tell()
            fenetre = min(taille, 65536)
            f.seek(taille - fenetre)
            bloc = f.read().decode("utf-8", errors="replace")
        lignes = [l for l in bloc.splitlines() if l.strip()]
        if lignes:
            derniere = lignes[-1]
            try:
                entry = json.loads(derniere)
                if isinstance(entry, dict) and entry.get("hash"):
                    return str(entry["hash"])
            except ValueError:
                pass
            return hashlib.sha256(derniere.encode("utf-8")).hexdigest()
    except OSError:
        pass
    return GENESIS


def preuve_suppression(quoi: Any, stores: List[Dict[str, Any]],
                       profil: Optional[str] = None,
                       chemin: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Construit, signe et journalise une preuve de suppression.

    quoi   : description de ce qui a été supprimé (dict quelconque, ex.
             {"type": "kb_document", "doc_id": ...}) — jamais de contenu.
    stores : liste de {"store", "cible", "avant_hash", "apres", "supprime"}.
    profil : nom du profil actif (défaut : Config.profil_actif()).
    chemin : si fourni, la preuve JSON est aussi écrite à ce chemin.

    Retourne la preuve {ts, profil, quoi, stores, prev, hash_preuve} et l'ajoute
    en une ligne JSON dans Config.LOGS_DIR/suppressions.jsonl (chmod 600 POSIX).
    """
    from hermes_local.core.config import Config
    if profil is None:
        try:
            profil = Config.profil_actif()
        except Exception:
            profil = None
    stores_norm: List[Dict[str, Any]] = []
    for s in (stores or []):
        stores_norm.append({
            "store": str(s.get("store", "")),
            "cible": s.get("cible"),
            "avant_hash": s.get("avant_hash"),
            "apres": s.get("apres"),
            "supprime": bool(s.get("supprime", False)),
        })
    ts = time.time()
    contenu = {"ts": ts, "profil": profil, "quoi": quoi, "stores": stores_norm}
    prev = _prev_audit()
    hash_preuve = hashlib.sha256((prev + _serialise(contenu)).encode("utf-8")).hexdigest()
    preuve: Dict[str, Any] = dict(contenu)
    preuve["prev"] = prev
    preuve["hash_preuve"] = hash_preuve

    journal = _chemin_journal()
    try:
        journal.parent.mkdir(parents=True, exist_ok=True)
        with open(journal, "a", encoding="utf-8") as f:
            f.write(json.dumps(preuve, ensure_ascii=False, default=str) + "\n")
        if os.name == "posix":
            try:
                os.chmod(journal, 0o600)
            except OSError:
                pass
    except OSError as e:
        logger.warning("Journal des preuves de suppression illisible (%s)", e)

    if chemin is not None:
        chemin = Path(chemin)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(json.dumps(preuve, indent=2, ensure_ascii=False, default=str),
                          encoding="utf-8")
    return preuve


def verifier_preuve(preuve: Dict[str, Any]) -> bool:
    """Vérifie l'intégrité d'une preuve : hash_preuve == sha256(prev + contenu)."""
    if not isinstance(preuve, dict) or "hash_preuve" not in preuve:
        return False
    contenu = {k: preuve.get(k) for k in ("ts", "profil", "quoi", "stores")}
    attendu = hashlib.sha256(
        (str(preuve.get("prev", "")) + _serialise(contenu)).encode("utf-8")
    ).hexdigest()
    return attendu == preuve.get("hash_preuve")


def lire_preuves(chemin: Optional[Union[str, Path]] = None) -> List[Dict[str, Any]]:
    """Lit toutes les preuves du journal (liste de dicts, ordre du fichier)."""
    journal = _chemin_journal(chemin)
    out: List[Dict[str, Any]] = []
    try:
        texte = journal.read_text(encoding="utf-8")
    except OSError:
        return out
    for ligne in texte.splitlines():
        if not ligne.strip():
            continue
        try:
            entry = json.loads(ligne)
        except ValueError:
            continue
        if isinstance(entry, dict):
            out.append(entry)
    return out


def verifier_fichier_suppressions(chemin: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Vérifie le hash de chaque ligne du journal des preuves.

    Retourne {"ok": bool, "lignes": int, "rompue_a": Optional[int]} (numéro
    1-based de la première preuve dont le hash est invalide).
    """
    journal = _chemin_journal(chemin)
    resultat: Dict[str, Any] = {"ok": True, "lignes": 0, "rompue_a": None}
    preuves = lire_preuves(journal)
    resultat["lignes"] = len(preuves)
    for i, p in enumerate(preuves, start=1):
        if not verifier_preuve(p):
            resultat.update(ok=False, rompue_a=i)
            break
    return resultat


def stats_suppressions(chemin: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Résumé du journal des preuves : nombre, dernière preuve, vérification hash."""
    journal = _chemin_journal(chemin)
    preuves = lire_preuves(journal)
    verification = verifier_fichier_suppressions(journal)
    derniere: Optional[Dict[str, Any]] = None
    if preuves:
        p = preuves[-1]
        derniere = {
            "ts": p.get("ts"),
            "quoi": p.get("quoi"),
            "hash_preuve": p.get("hash_preuve"),
            "prev": p.get("prev"),
            "ok": verifier_preuve(p),
            "stores": p.get("stores"),
        }
    return {
        "fichier": str(journal),
        "existe": journal.exists(),
        "nombre": len(preuves),
        "derniere": derniere,
        "verification": verification,
    }


# ---------------------------------------------------------------------------
# Preuve cross-stores : document de la base de connaissances (knowledge/)
# ---------------------------------------------------------------------------

def _chunks_du_doc(kb, doc_id: str) -> Optional[List[Dict[str, Any]]]:
    """Chunks d'un document via l'API publique de knowledge_base (search).

    Retourne None si la recherche échoue (ex. embeddings indisponibles) :
    l'appelant se replie alors sur stats()/list_documents().
    """
    try:
        stats = kb.stats()
        top_k = max(1000, int(stats.get("chunks", 0)) + 10)
        resultats = kb.search(f"doc_id:{doc_id}", top_k=top_k)
    except Exception as e:
        logger.debug("chunks du doc %s indisponibles via search (%s)", doc_id, e)
        return None
    out: List[Dict[str, Any]] = []
    for r in resultats:
        cid = str(r.get("chunk_id") or "")
        meta = r.get("metadata") or {}
        if cid.startswith(f"{doc_id}:") or meta.get("doc_id") == doc_id:
            out.append({
                "chunk_id": cid,
                "text": r.get("text", ""),
                "chunk_index": r.get("chunk_index"),
            })
    return out


def capturer_etat_document(kb, doc_id: str) -> Dict[str, Any]:
    """Capture l'état d'un document AVANT suppression via l'API publique de kb."""
    docs = kb.list_documents()
    doc = next((d for d in docs if d.get("doc_id") == doc_id), None)
    stats = kb.stats()
    chunks = _chunks_du_doc(kb, doc_id)
    return {
        "present": doc is not None,
        "doc": doc,
        "source": (doc or {}).get("source"),
        "stats": stats,
        "chunks": chunks,
        "chunks_hash": _h([c.get("chunk_id") for c in chunks]) if chunks is not None else None,
        "chunks_textes": [c.get("text", "") for c in chunks] if chunks is not None else [],
    }


def verifier_suppression_document(kb, doc_id: str,
                                  etat_avant: Optional[Dict[str, Any]] = None,
                                  cache=None,
                                  modele: str = MODELE_EMBEDDING_DEFAUT
                                  ) -> List[Dict[str, Any]]:
    """Vérifie, APRÈS suppression, l'absence réelle du document dans chaque store
    via l'API publique de knowledge_base (+ cache IA des embeddings si fourni).

    Retourne la liste des stores de la preuve [{store, cible, avant_hash, apres, supprime}].
    Aucun effet de bord (ne supprime rien).
    """
    if etat_avant is None:
        etat_avant = capturer_etat_document(kb, doc_id)
    docs_apres = kb.list_documents()
    stats_apres = kb.stats()
    present_apres = any(d.get("doc_id") == doc_id for d in docs_apres)
    chunks_apres = _chunks_du_doc(kb, doc_id)
    collection = getattr(kb, "collection", "?")

    stores: List[Dict[str, Any]] = []
    stats_avant = etat_avant.get("stats") or {}

    # 1. Index vectoriel (registre des documents de la collection)
    stores.append({
        "store": "kb.index_vectoriel",
        "cible": f"{collection}:{doc_id}",
        "avant_hash": _h({
            "doc_present": etat_avant.get("present"),
            "documents": stats_avant.get("documents"),
            "chunks": stats_avant.get("chunks"),
        }),
        "apres": {"present": present_apres, "documents": len(docs_apres),
                  "chunks": stats_apres.get("chunks")},
        "supprime": not present_apres,
    })

    # 2. Chunks du document
    n_avant = len(etat_avant.get("chunks") or []) if etat_avant.get("chunks") is not None \
        else (etat_avant.get("doc") or {}).get("chunks", 0)
    if chunks_apres is not None:
        supprime_chunks = len(chunks_apres) == 0
        apres_chunks: Any = len(chunks_apres)
    else:
        avant_total = (etat_avant.get("stats") or {}).get("chunks", 0)
        apres_chunks = int(stats_apres.get("chunks", 0)) - (int(avant_total) - int(n_avant))
        supprime_chunks = (int(stats_apres.get("chunks", 0)) == int(avant_total) - int(n_avant)) \
            and not present_apres
    stores.append({
        "store": "kb.chunks",
        "cible": doc_id,
        "avant_hash": etat_avant.get("chunks_hash") or _h({"doc_id": doc_id, "chunks": n_avant}),
        "apres": apres_chunks,
        "supprime": bool(supprime_chunks),
    })

    # 3. Embeddings du cache IA associés aux chunks du document
    if cache is not None and etat_avant.get("chunks_textes"):
        textes = etat_avant["chunks_textes"]
        restant = sum(1 for t in textes if t and cache.get_embedding(t, modele) is not None)
        stores.append({
            "store": "cache.embeddings",
            "cible": doc_id,
            "avant_hash": _h([_hash_texte(t, modele) for t in textes]),
            "apres": restant,
            "supprime": restant == 0,
        })
    return stores


def supprimer_document_avec_preuve(kb, doc_id: str,
                                   chemin_preuve: Optional[Union[str, Path]] = None,
                                   cache=None,
                                   profil: Optional[str] = None) -> Dict[str, Any]:
    """Supprime un document de la base et écrit la preuve cross-stores.

    La preuve couvre l'index vectoriel, les chunks et les embeddings (cache IA
    des chunks quand `cache` est fourni — défaut : ia_manager.cache). L'absence
    réelle est vérifiée via l'API publique de knowledge_base après suppression.
    """
    etat_avant = capturer_etat_document(kb, doc_id)
    ok = bool(kb.delete_document(doc_id))
    if cache is None:
        try:
            from hermes_local.core.ia_local import ia_manager
            cache = getattr(ia_manager, "cache", None)
        except Exception:
            cache = None
    # Purge cross-store des embeddings du cache IA associés aux chunks supprimés
    if cache is not None and etat_avant.get("chunks_textes"):
        try:
            cache.purge_embeddings_textes(etat_avant["chunks_textes"])
        except Exception as e:
            logger.warning("Purge des embeddings du cache pour %s impossible (%s)", doc_id, e)
    stores = verifier_suppression_document(kb, doc_id, etat_avant=etat_avant, cache=cache)
    quoi = {
        "type": "kb_document",
        "doc_id": doc_id,
        "collection": getattr(kb, "collection", None),
        "backend": getattr(kb, "backend", None),
        "source": etat_avant.get("source"),
        "chunks_avant": len(etat_avant.get("chunks") or [])
        if etat_avant.get("chunks") is not None else (etat_avant.get("doc") or {}).get("chunks"),
        "suppression_demandee": ok,
    }
    preuve = preuve_suppression(quoi, stores, profil=profil, chemin=chemin_preuve)
    return {
        "ok": ok and all(s.get("supprime") for s in stores),
        "doc_id": doc_id,
        "stores": stores,
        "preuve": preuve,
    }


# ---------------------------------------------------------------------------
# Preuve cross-stores : purge du cache IA (core/cache.py)
# ---------------------------------------------------------------------------

def purger_cache_avec_preuve(cache, fuzzy_age_jours: Optional[int] = None,
                             translations: bool = True,
                             quoi: Optional[Any] = None,
                             profil: Optional[str] = None,
                             chemin: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Purge le cache IA (historique de traduction et/ou entrées floues par TTL)
    puis écrit la preuve de suppression dans le journal suppressions.jsonl.

    Retourne {"ok", "stores", "preuve"}.
    """
    stores: List[Dict[str, Any]] = []
    if translations:
        res = cache.purge_translations()
        for e in res.get("entrees", []):
            cible = e.get("hash") or e.get("source_hash")
            stores.append({
                "store": f"cache.{e.get('table', 'text_responses')}",
                "cible": cible,
                "avant_hash": cible,
                "apres": None,
                "supprime": bool(e.get("supprime", False)),
            })
    if fuzzy_age_jours is not None:
        res = cache.purge_fuzzy(age_jours=fuzzy_age_jours)
        for e in getattr(res, "entrees", []) or []:
            cible = e.get("source_hash")
            stores.append({
                "store": "cache.fuzzy_cache",
                "cible": cible,
                "avant_hash": cible,
                "apres": None,
                "supprime": bool(e.get("supprime", False)),
            })
    if quoi is None:
        quoi = {
            "type": "cache_purge",
            "translations": bool(translations),
            "fuzzy_age_jours": fuzzy_age_jours,
            "nb_entrees": len(stores),
        }
    preuve = preuve_suppression(quoi, stores, profil=profil, chemin=chemin)
    return {"ok": all(s.get("supprime") for s in stores), "stores": stores, "preuve": preuve}
