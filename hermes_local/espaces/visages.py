"""
Reconnaissance faciale 100 % locale (Hermes Local) — domaine `photos`, chantier visages.

- embeddings_fichier() : détection + embedding 128-D via `face_recognition` (dlib,
  licence MIT) en import DIFFÉRÉ — le module reste importable/testable sans le paquet.
- cluster_visages() : regroupement des embeddings par union-find sur distance
  cosinus (seuil par défaut 0.6), 100 % pur Python, déterministe.
- Le cache visages (chemin -> liste d'embeddings) est un JSON local ; les clusters
  nommés (G1 -> "Alice") sont stockés à part. Données biométriques : restent en
  local (espace privé recommandé), jamais envoyées en ligne.

Compatibilité : Python 3.12+
"""

import json
import logging
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

SEUIL_COSINUS_DEFAUT = 0.6  # distance cosinus max pour même personne (face_recognition recommande ~0.6)


def cosine_distance(a: List[float], b: List[float]) -> float:
    """Distance cosinus (1 - similarité) en pur Python."""
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 1.0
    return 1.0 - dot / (na * nb)


def embeddings_fichier(path) -> List[List[float]]:
    """Embeddings 128-D de tous les visages détectés dans l'image (liste, peut être vide).
    Import différé de face_recognition : lève ImportError si l'extra `visages` absent."""
    import face_recognition
    img = face_recognition.load_image_file(str(path))
    return [list(map(float, e)) for e in face_recognition.face_encodings(img)]


def scanner_visages(paths: List[str], out: str, workers: int = 4) -> Dict[str, Any]:
    """Calcule les embeddings des fichiers donnés, written dans out (JSON).
    Incrémental : un chemin déjà présent avec embeddings n'est pas retraité."""
    from concurrent.futures import ThreadPoolExecutor
    out = Path(out)
    cache: Dict[str, Any] = {}
    if out.exists():
        try:
            cache = json.loads(out.read_text(encoding='utf-8'))
        except Exception:
            cache = {}
    todo = [p for p in paths if p not in cache or not cache[p].get('embeddings')]
    done = err = 0

    def one(p):
        try:
            return p, {"embeddings": embeddings_fichier(p), "error": None}
        except Exception as e:
            return p, {"embeddings": [], "error": str(e)}

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        for p, res in ex.map(one, todo):
            cache[p] = res
            done += 1
            if res["error"]:
                err += 1
            if done % 200 == 0:
                out.write_text(json.dumps(cache), encoding='utf-8')
    out.write_text(json.dumps(cache), encoding='utf-8')
    return {"total": len(cache), "traites": done, "erreurs": err, "out": str(out)}


def cluster_visages(cache: Dict[str, Any], seuil: float = SEUIL_COSINUS_DEFAUT,
                    n_tables: int = 4, n_plans: int = 8, seed: int = 42
                    ) -> Tuple[List[List[str]], Dict[str, str]]:
    """Union-find sur les embeddings : deux visages à distance cosinus <= seuil sont
    réunis (transitivité). Retourne (clusters de chemins triés par taille décroissante,
    path -> id cluster Pxxxx).

    Pour passer à l'échelle (centaines de milliers de photos), les paires ne sont
    comparées que si elles partagent un bucket dans au moins une table LSH
    (n_tables hyperplans aléatoires de n_plans dimensions, seed fixe = déterministe) ;
    sinon la comparaison serait O(n²)."""
    import random
    parent: List[int] = []

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    noeuds: List[Tuple[str, int]] = []
    for p, rec in cache.items():
        for i in range(len(rec.get('embeddings') or [])):
            noeuds.append((p, i))
    embs = [cache[p]['embeddings'][i] for p, i in noeuds]
    dim = len(embs[0]) if embs else 0
    parent = list(range(len(noeuds)))
    rng = random.Random(seed)
    tables = [[[rng.gauss(0, 1) for _ in range(dim)] for _ in range(n_plans)]
              for _ in range(n_tables)]
    for table in tables:
        buckets: Dict[Tuple[int, ...], List[int]] = {}
        for idx, v in enumerate(embs):
            key = tuple(1 if sum(h * x for h, x in zip(hp, v)) >= 0 else 0 for hp in table)
            buckets.setdefault(key, []).append(idx)
        for lst in buckets.values():
            for a in range(len(lst)):
                for b in range(a + 1, len(lst)):
                    if cosine_distance(embs[lst[a]], embs[lst[b]]) <= seuil:
                        union(lst[a], lst[b])
    groupes: Dict[int, set] = {}
    for idx, (p, _i) in enumerate(noeuds):
        groupes.setdefault(find(idx), set()).add(p)
    clusters = sorted((sorted(s) for s in groupes.values() if len(s) > 1), key=len, reverse=True)
    path2cid = {}
    for ci, c in enumerate(clusters, 1):
        for p in c:
            path2cid[p] = f'P{ci:04d}'
    return clusters, path2cid


def charger_clusters(out: str) -> Dict[str, Any]:
    return json.loads(Path(out).read_text(encoding='utf-8')) if Path(out).exists() else {}


def ecrire_clusters(clusters: List[List[str]], noms: Dict[str, str], out: str) -> Path:
    """Écrit clusters.json : [{id, nom, membres}] — noms = {"P0001": "Alice"}."""
    out = Path(out)
    data = [{"id": f'P{i:04d}', "nom": noms.get(f'P{i:04d}', ""), "membres": c}
            for i, c in enumerate(clusters, 1)]
    out.write_text(json.dumps({"clusters": data}, indent=2, ensure_ascii=False), encoding='utf-8')
    return out
