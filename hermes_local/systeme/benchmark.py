#!/usr/bin/env python3
"""
Benchmark local réel des modèles Ollama (Hermes Local).

Objectif premium : mesurer la performance EFFECTIVE de chaque modèle sur
CETTE machine (tokens/seconde, temps de chargement, RAM consommée) plutôt
que de la déduire de la taille. Deux machines avec la même RAM mais l'une
avec GPU obtiennent ainsi des propositions différentes, basées sur des
chiffres mesurés.

Méthode : POST /api/generate (stream=False) sur un prompt de référence
standardisé, température 0 — Ollama renvoie eval_count / eval_duration
(tokens générés / durée, en nanosecondes) et load_duration. La RAM consommée
vient de GET /api/ps après génération (taille résidente du modèle).

Chaque modèle est mesuré `Config.BENCH_RUNS` fois (défaut 3) et c'est la
MÉDIANE des tok/s qui est retenue (robustesse à un run aberrant). Le cache
est horodaté : `bench_perime()` signale quand il a plus de
`Config.BENCH_MAX_AGE_JOURS` jours (défaut 7) et un conseil invite alors à
relancer `cli.py ressources bench`.

Résultats mis en cache dans `Config.BENCH_MODELES_FICHIER` (JSON local,
horodaté) et utilisés par `catalogue_modeles.meilleur_modele()` : à qualité
égale, le modèle le plus RAPIDE mesuré gagne (les non-mesurés sont triés
après les mesurés, puis par taille).

Réseau : AUCUN — tout se passe contre le serveur Ollama local (127.0.0.1).

Compatibilité : Python 3.12+. Dépendances : requests (déjà requis).
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

# Prompt de référence standardisé (court, reproductible, température 0)
PROMPT_REFERENCE = (
    "Résume en trois phrases : un système local d'IA doit organiser des "
    "documents professionnels et privés, tout en respectant la "
    "confidentialité des données."
)


def _client(host: Optional[str] = None) -> str:
    return (host or Config.OLLAMA_HOST).rstrip("/")


def bench_modele(nom: str, host: Optional[str] = None,
                 max_tokens: int = 128,
                 timeout: int = 120,
                 runs: Optional[int] = None) -> Optional[Dict[str, Any]]:
    """Mesure un modèle installé : tok/s (médiane de `runs` runs), chargement, RAM.

    `runs` vaut `Config.BENCH_RUNS` par défaut. Retourne None si le modèle
    n'est pas installé ou si tous les runs échouent.
    """
    runs = max(1, runs if runs else Config.BENCH_RUNS)
    tok_s_runs: List[float] = []
    tokens = 0
    chargement_s: Optional[float] = None
    for _ in range(runs):
        try:
            r = requests.post(
                f"{_client(host)}/api/generate",
                json={"model": nom, "prompt": PROMPT_REFERENCE,
                      "stream": False, "options": {"temperature": 0,
                                                   "num_predict": max_tokens}},
                timeout=timeout,
            )
            if r.status_code != 200:
                continue
            data = r.json()
            eval_count = data.get("eval_count") or 0
            eval_duration = data.get("eval_duration") or 0  # nanosecondes
            load_duration = data.get("load_duration") or 0
            if eval_count < 5 or eval_duration <= 0:
                continue
            if chargement_s is None and load_duration > 0:
                chargement_s = round(load_duration / 1e9, 2)  # premier chargement (à froid)
            tok_s_runs.append(eval_count / (eval_duration / 1e9))
            tokens = eval_count
        except Exception as e:
            logger.warning("Benchmark %s : %s", nom, e)
    if not tok_s_runs:
        return None
    tok_s_runs.sort()
    n = len(tok_s_runs)
    mediane = tok_s_runs[n // 2] if n % 2 else (tok_s_runs[n // 2 - 1] + tok_s_runs[n // 2]) / 2
    return {
        "tok_s": round(mediane, 2),
        "tokens": tokens,
        "chargement_s": chargement_s if chargement_s is not None else 0.0,
        "runs": n,
        "ram_go": None,  # rempli par _ram_modele si possible
    }


def _ram_modele(nom: str, host: Optional[str] = None) -> Optional[float]:
    """RAM résidente (Go) du modèle chargé, via GET /api/ps."""
    try:
        r = requests.get(f"{_client(host)}/api/ps", timeout=10)
        if r.status_code != 200:
            return None
        for m in r.json().get("models", []):
            if m.get("name", "").startswith(nom):
                return round(m.get("size", 0) / 1e9, 2) or None
    except Exception:
        pass
    return None


def charger_bench(chemin: Optional[Path] = None) -> Dict[str, Dict[str, Any]]:
    """Résultats de benchmark en cache : {modèle: {tok_s, chargement_s, ram_go}}."""
    cible = Path(chemin) if chemin is not None else Config.BENCH_MODELES_FICHIER
    try:
        with open(cible, "r", encoding="utf-8") as f:
            data = json.load(f)
        res = data.get("resultats", {})
        return {k: v for k, v in res.items() if isinstance(v, dict) and "tok_s" in v}
    except (OSError, ValueError):
        return {}


def bench_catalogue(modeles: Optional[List[str]] = None,
                    host: Optional[str] = None,
                    chemin: Optional[Path] = None,
                    runs: Optional[int] = None) -> Dict[str, Any]:
    """Benchmarke les modèles de génération installés (ou la liste fournie).

    Par défaut, TOUS les modèles de génération installés du catalogue sont
    mesurés (pas seulement le modèle conseillé). Écrit le cache local
    horodaté. Retourne {date, resultats, ignores}.
    """
    from hermes_local.core.ia_local import OllamaClient

    client = OllamaClient(host=host or Config.OLLAMA_HOST)
    if not client.is_available():
        return {"date": None, "resultats": {}, "ignores": [],
                "erreur": "Ollama injoignable (démarrer le serveur puis relancer)"}
    installes = client.list_models()
    if modeles is None:
        from hermes_local.systeme.catalogue_modeles import charger_catalogue
        cible = {m["nom"] for m in charger_catalogue()
                 if m.get("role") == "generation" and m.get("actif", True)}
        modeles = [m for m in installes if m in cible]
    resultats: Dict[str, Dict[str, Any]] = {}
    ignores: List[str] = []
    for nom in modeles:
        kwargs = {"runs": runs} if runs else {}
        res = bench_modele(nom, host=host, **kwargs)
        if res is None:
            ignores.append(nom)
            continue
        res["ram_go"] = _ram_modele(nom, host=host)
        resultats[nom] = res
    cible_fichier = Path(chemin) if chemin is not None else Config.BENCH_MODELES_FICHIER
    cible_fichier.parent.mkdir(parents=True, exist_ok=True)
    with open(cible_fichier, "w", encoding="utf-8") as f:
        json.dump({"date": datetime.now().isoformat(timespec="seconds"),
                   "resultats": resultats}, f, ensure_ascii=False, indent=2)
    return {"date": datetime.now().isoformat(timespec="seconds"),
            "resultats": resultats, "ignores": ignores}


def perf_mesuree(nom: str, chemin: Optional[Path] = None) -> float:
    """Tok/s mesuré pour un modèle (0 si non mesuré). Utilisé par le tri."""
    return float(charger_bench(chemin).get(nom, {}).get("tok_s") or 0)


def date_cache_bench(chemin: Optional[Path] = None) -> Optional[datetime]:
    """Date du cache de benchmark (None si absent/illisible)."""
    cible = Path(chemin) if chemin is not None else Config.BENCH_MODELES_FICHIER
    try:
        with open(cible, "r", encoding="utf-8") as f:
            return datetime.fromisoformat(json.load(f)["date"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def age_bench_jours(chemin: Optional[Path] = None,
                    maintenant: Optional[datetime] = None) -> Optional[float]:
    """Âge du cache de benchmark en jours (None si pas de cache)."""
    d = date_cache_bench(chemin)
    if d is None:
        return None
    now = maintenant or datetime.now()
    return round((now - d).total_seconds() / 86400.0, 2)


def bench_perime(chemin: Optional[Path] = None,
                 max_age_jours: Optional[float] = None) -> bool:
    """True si aucun cache de benchmark ou si son âge dépasse `max_age_jours`."""
    max_age = Config.BENCH_MAX_AGE_JOURS if max_age_jours is None else max_age_jours
    age = age_bench_jours(chemin)
    return age is None or age > max_age


def infos_bench(chemin: Optional[Path] = None) -> Dict[str, Any]:
    """État du cache de benchmark : date, âge en jours, péremption."""
    d = date_cache_bench(chemin)
    return {
        "date": d.isoformat(timespec="seconds") if d else None,
        "age_jours": age_bench_jours(chemin),
        "max_age_jours": Config.BENCH_MAX_AGE_JOURS,
        "perime": bench_perime(chemin),
    }
