#!/usr/bin/env python3
"""
Scores de qualité live (Hermes Local) — piste D.

Objectif : remplacer le score heuristique des modèles DÉCOUVERTS par un
signal réel et actuel. llm-stats et consorts n'exposent pas d'API stable ;
on utilise donc l'API officielle Hugging Face (JSON, stable) dont les
**téléchargements** mesurent la validation communautaire en continu :
une nouvelle génération très adoptée (ex. qwen10) obtiendra un score live
élevé dès sa sortie, sans attendre la curation.

Règle : `score_live()` ne s'applique qu'aux entrées découvertes
(`source: decouverte`) ; les scores curés du catalogue embarqué ne sont
JAMAIS écrasés. En cas d'échec réseau ou de mapping inconnu, le score
heuristique est conservé (best-effort, jamais bloquant).

Réseau : appel explicite uniquement (renouvellement du catalogue).

Compatibilité : Python 3.12+. Dépendances : requests (déjà requis).
"""

import logging
import re
from typing import Any, Dict, Optional

import requests

logger = logging.getLogger(__name__)

API_HF = "https://huggingface.co/api/models"

# Mapping famille Ollama -> gabarit de repo Hugging Face ({v} = version,
# {s} = taille en milliards, sans le 'b'). Best-effort : mapping inconnu ->
# None -> score heuristique conservé.
_GABARITS_HF = {
    "qwen": "Qwen/Qwen{v}-{s}B",
    "llama": "meta-llama/Llama-{v}-{s}B-Instruct",
    "gemma": "google/gemma-{v}-{s}b-it",
    "phi": "microsoft/phi-{v}",
    "gpt-oss": "openai/gpt-oss-{s}b",
    "glm": "zai-org/GLM-{v}-{s}B",
}

# Familles à cas particulier (pas de gabarit générique)
_MAPPINGS_PARTICULIERS = {
    "mistral:7b": "mistralai/Mistral-7B-Instruct-v0.3",
    "mistral-nemo:12b": "mistralai/Mistral-Nemo-Instruct-2407",
    "mistral-small3.2:24b": "mistralai/Mistral-Small-3.2-24B-Instruct-2506",
    "phi4-mini:3.8b": "microsoft/Phi4-mini-instruct",
    "phi4:14b": "microsoft/phi-4",
    "glm-ocr": None,
}


def _decouper(nom: str) -> Optional[Dict[str, str]]:
    """Décompose 'qwen3.5:2b' -> {famille, version, taille}."""
    m = re.match(r"^([a-z\-]+?)([\d.]*):(\d+(?:\.\d+)?)b$", nom)
    if not m:
        return None
    return {"famille": m.group(1), "version": m.group(2) or "", "taille": m.group(3)}


def repo_huggingface(nom: str) -> Optional[str]:
    """Repo Hugging Face correspondant à un tag Ollama (best-effort)."""
    if nom in _MAPPINGS_PARTICULIERS:
        return _MAPPINGS_PARTICULIERS[nom]
    if nom.startswith("deepseek-r1:"):
        taille = nom.split(":")[1]
        if "." in taille or float(taille.replace("b", "")) <= 32:
            return f"deepseek-ai/DeepSeek-R1-Distill-Qwen-{taille.replace('b', '')}B"
        return "deepseek-ai/DeepSeek-R1"
    d = _decouper(nom)
    if not d:
        return None
    fam = d["famille"].rstrip("-")
    if fam in _GABARITS_HF:
        return _GABARITS_HF[fam].format(v=d["version"] or "4", s=d["taille"])
    return None


def score_depuis_downloads(downloads: int) -> int:
    """Validation communautaire -> score 1-5 (échelle logarithmique)."""
    if downloads >= 1_000_000:
        return 5
    if downloads >= 100_000:
        return 4
    if downloads >= 10_000:
        return 3
    if downloads >= 1_000:
        return 2
    return 1


def score_live(nom: str, timeout: int = 15) -> Optional[Dict[str, Any]]:
    """Score live d'un modèle via les téléchargements Hugging Face.

    Retourne {"score": 1-5, "downloads": n, "repo": "..."} ou None
    (mapping inconnu, HTTP != 200, erreur réseau — jamais bloquant).
    """
    repo = repo_huggingface(nom)
    if repo is None:
        return None
    try:
        r = requests.get(f"{API_HF}/{repo}", timeout=timeout)
        if r.status_code != 200:
            return None
        downloads = int(r.json().get("downloads") or 0)
        return {"score": score_depuis_downloads(downloads),
                "downloads": downloads, "repo": repo}
    except Exception as e:
        logger.warning("Score live %s (%s) : %s", nom, repo, e)
        return None
