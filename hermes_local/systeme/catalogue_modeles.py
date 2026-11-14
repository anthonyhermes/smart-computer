#!/usr/bin/env python3
"""
Catalogue vivant des modèles Ollama (Hermes Local).

Objectif : proposer le meilleur modèle de génération **actuellement
disponible** selon la machine, sans valeur figée. Si une nouvelle génération
sort (ex. qwen10) ou qu'un modèle concurrent est plus léger/réactif
(ex. mistral), il suffit d'ajouter une entrée au catalogue — ou de mettre à
jour le fichier local via `cli.py ressources catalogue --actualiser`.

Deux sources de vérité :
1. **Catalogue embarqué** (défaut ci-dessous) : candidats par rôle avec
   taille estimée, score de qualité (1-5) et contexte. 100 % hors-ligne.
2. **Registre Ollama** (registry.ollama.ai, API OCI publique) : sur appel
   EXPLICITE uniquement (`catalogue --actualiser`), vérifie l'existence
   réelle des modèles du catalogue et leur taille de téléchargement
   actuelle ; le résultat est mis en cache dans
   `Config.CATALOGUE_MODELES_FICHIER` (JSON local).

Sélection (`meilleur_modele()`) : budget RAM déduit de la mesure machine,
candidats filtrés par taille, tri par qualité décroissante puis taille
croissante (à qualité égale, le plus léger/réactif gagne).

Compatibilité : Python 3.12+. Dépendances : requests (déjà requis).
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

REGISTRE_OLLAMA = "https://registry.ollama.ai/v2/library"

# Catalogue par défaut (embarqué). Champs par entrée :
#   nom          : tag Ollama (library:tag)
#   role         : "generation" | "embedding" | "vision"
#   taille_go    : taille de téléchargement estimée (Go) — remplacée par la
#                  taille réelle du registre après `catalogue --actualiser`
#   qualite      : score 1-5 (capacité : raisonnement, multilingue, RAG)
#   contexte     : fenêtre de contexte maximale (tokens)
#   actif        : False pour retirer un candidat sans le supprimer
CATALOGUE_DEFAUT: List[Dict[str, Any]] = [
    # --- Génération (texte) : plusieurs versions par famille, tailles réelles
    #     vérifiées au registre Ollama. Axé "ordinateur standard" (<= ~15 Go) ;
    #     les plus gros (mistral 24b, gpt-oss 20b) ne seront proposés que sur
    #     machine confort (le budget RAM filtre automatiquement).
    # Qwen 3.5 (2026, multimodal, contexte 256K)
    {"nom": "qwen3.5:0.8b", "role": "generation", "taille_go": 1.32, "qualite": 2, "contexte": 262144, "actif": True},
    {"nom": "qwen3.5:2b", "role": "generation", "taille_go": 2.68, "qualite": 3, "contexte": 262144, "actif": True},
    {"nom": "qwen3.5:4b", "role": "generation", "taille_go": 3.32, "qualite": 4, "contexte": 262144, "actif": True},
    {"nom": "qwen3.5:9b", "role": "generation", "taille_go": 6.55, "qualite": 5, "contexte": 262144, "actif": True},
    # Qwen 3 (2025, contexte 40K)
    {"nom": "qwen3:0.6b", "role": "generation", "taille_go": 0.52, "qualite": 1, "contexte": 40960, "actif": True},
    {"nom": "qwen3:1.7b", "role": "generation", "taille_go": 1.36, "qualite": 2, "contexte": 40960, "actif": True},
    {"nom": "qwen3:4b", "role": "generation", "taille_go": 2.5, "qualite": 3, "contexte": 40960, "actif": True},
    {"nom": "qwen3:8b", "role": "generation", "taille_go": 5.23, "qualite": 4, "contexte": 40960, "actif": True},
    {"nom": "qwen3:14b", "role": "generation", "taille_go": 9.28, "qualite": 5, "contexte": 40960, "actif": True},
    # Qwen 2.5 (2024, texte, léger)
    {"nom": "qwen2.5:1.5b-instruct-q4_K_M", "role": "generation", "taille_go": 0.99, "qualite": 1, "contexte": 32768, "actif": True},
    {"nom": "qwen2.5:3b-instruct-q4_K_M", "role": "generation", "taille_go": 1.93, "qualite": 2, "contexte": 32768, "actif": True},
    {"nom": "qwen2.5:7b-instruct-q4_K_M", "role": "generation", "taille_go": 4.68, "qualite": 3, "contexte": 32768, "actif": True},
    # Meta Llama
    {"nom": "llama3.2:1b", "role": "generation", "taille_go": 1.32, "qualite": 1, "contexte": 131072, "actif": True},
    {"nom": "llama3.2:3b", "role": "generation", "taille_go": 2.02, "qualite": 2, "contexte": 131072, "actif": True},
    {"nom": "llama3.1:8b", "role": "generation", "taille_go": 4.92, "qualite": 3, "contexte": 131072, "actif": True},
    # Google Gemma
    {"nom": "gemma3:1b", "role": "generation", "taille_go": 0.81, "qualite": 1, "contexte": 65536, "actif": True},
    {"nom": "gemma3:4b", "role": "generation", "taille_go": 3.35, "qualite": 3, "contexte": 131072, "actif": True},
    {"nom": "gemma3:12b", "role": "generation", "taille_go": 8.16, "qualite": 4, "contexte": 131072, "actif": True},
    # Microsoft Phi
    {"nom": "phi4-mini:3.8b", "role": "generation", "taille_go": 2.49, "qualite": 3, "contexte": 32768, "actif": True},
    {"nom": "phi4:14b", "role": "generation", "taille_go": 9.05, "qualite": 4, "contexte": 32768, "actif": True},
    # DeepSeek R1 (raisonnement)
    {"nom": "deepseek-r1:1.5b", "role": "generation", "taille_go": 1.12, "qualite": 1, "contexte": 32768, "actif": True},
    {"nom": "deepseek-r1:7b", "role": "generation", "taille_go": 4.68, "qualite": 3, "contexte": 131072, "actif": True},
    # Mistral
    {"nom": "mistral:7b", "role": "generation", "taille_go": 4.37, "qualite": 3, "contexte": 32768, "actif": True},
    {"nom": "mistral-nemo:12b", "role": "generation", "taille_go": 7.07, "qualite": 4, "contexte": 131072, "actif": True},
    {"nom": "mistral-small3.2:24b", "role": "generation", "taille_go": 15.18, "qualite": 5, "contexte": 128000, "actif": True},
    # OpenAI gpt-oss (MoE : 20B totaux, ~3.6B actifs par token -> réactif)
    {"nom": "gpt-oss:20b", "role": "generation", "taille_go": 13.79, "qualite": 5, "contexte": 131072, "actif": True},
    # --- Embeddings (RAG) ---
    {"nom": "bge-m3", "role": "embedding", "taille_go": 1.16, "qualite": 4, "contexte": 8192, "actif": True},
    # --- Vision / OCR documents ---
    {"nom": "glm-ocr", "role": "vision", "taille_go": 2.66, "qualite": 5, "contexte": 32768, "actif": True},
]


def charger_catalogue(chemin: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Catalogue effectif : fichier local (cache actualisé) sinon défaut embarqué."""
    cible = Path(chemin) if chemin is not None else Config.CATALOGUE_MODELES_FICHIER
    try:
        with open(cible, "r", encoding="utf-8") as f:
            data = json.load(f)
        entrees = data.get("modeles", []) if isinstance(data, dict) else []
        if entrees:
            return [e for e in entrees if isinstance(e, dict) and "nom" in e]
    except (OSError, ValueError):
        pass
    return [dict(e) for e in CATALOGUE_DEFAUT]


def sauvegarder_catalogue(modeles: List[Dict[str, Any]], chemin: Optional[Path] = None) -> Path:
    """Écrit le catalogue (avec date d'actualisation) dans le fichier local."""
    cible = Path(chemin) if chemin is not None else Config.CATALOGUE_MODELES_FICHIER
    cible.parent.mkdir(parents=True, exist_ok=True)
    with open(cible, "w", encoding="utf-8") as f:
        json.dump({"modeles": modeles}, f, ensure_ascii=False, indent=2)
    return cible


def taille_reelle(nom: str, timeout: int = 15) -> Optional[float]:
    """Taille de téléchargement réelle (Go) d'un tag Ollama via le registre.

    Réseau : appel explicite uniquement (catalogue --actualiser).
    Retourne None si le modèle n'existe pas (404) ou en cas d'erreur.
    """
    if ":" not in nom:
        nom = f"{nom}:latest"
    repo, tag = nom.rsplit(":", 1)
    try:
        r = requests.get(
            f"{REGISTRE_OLLAMA}/{repo}/manifests/{tag}",
            headers={"Accept": "application/vnd.docker.distribution.manifest.v2+json"},
            timeout=timeout,
        )
        if r.status_code != 200:
            return None
        total = sum(l.get("size", 0) for l in r.json().get("layers", []))
        return round(total / 1e9, 2) if total > 0 else None
    except Exception as e:
        logger.warning("Registre Ollama (%s) : %s", nom, e)
        return None


def actualiser_catalogue(chemin: Optional[Path] = None,
                         timeout: int = 15) -> Dict[str, Any]:
    """Vérifie chaque modèle du catalogue contre le registre Ollama (réseau).

    Met à jour les tailles réelles, marque `actif=False` les modèles
    disparus, écrit le cache local. Retourne un récapitulatif.
    """
    modeles = charger_catalogue(chemin)
    absents: List[str] = []
    for m in modeles:
        t = taille_reelle(m["nom"], timeout=timeout)
        if t is None:
            absents.append(m["nom"])
            m["actif"] = False
        else:
            m["taille_go"] = t
            m["actif"] = True
    cible = sauvegarder_catalogue(modeles, chemin)
    return {"fichier": str(cible), "verifies": len(modeles), "absents": absents}


def meilleur_modele(snap: Optional[Dict[str, Any]] = None,
                    role: str = "generation",
                    budget_go: Optional[float] = None,
                    chemin: Optional[Path] = None) -> Dict[str, Any]:
    """Meilleur candidat du catalogue pour ce rôle et cette machine.

    Budget RAM : par défaut min(75 % de la RAM libre, 40 % de la RAM totale)
    (marge pour KV cache, OS et applications) ; 4 Go si RAM indéterminable.
    Tri : qualité décroissante, puis taille croissante (à qualité égale,
    le plus léger/réactif gagne — ex. mistral vs qwen à score égal).
    """
    from hermes_local.systeme.ressources import ram_libre_go, ram_totale_go

    snap = snap if snap is not None else {}
    if budget_go is None:
        libre = ram_libre_go(snap)
        totale = ram_totale_go(snap)
        if libre is not None and totale is not None:
            budget_go = min(libre * 0.75, totale * 0.4)
        elif libre is not None:
            budget_go = libre * 0.75
        elif totale is not None:
            budget_go = totale * 0.4
        else:
            budget_go = 4.0

    candidats = [
        m for m in charger_catalogue(chemin)
        if m.get("role") == role and m.get("actif", True)
        and float(m.get("taille_go", 99)) <= budget_go
    ]
    candidats.sort(key=lambda m: (-int(m.get("qualite", 1)), float(m.get("taille_go", 99))))
    if not candidats:
        return {"nom": None, "budget_go": round(budget_go, 1), "alternatives": [],
                "raison": f"Aucun modèle '{role}' sous {budget_go:.1f} Go dans le catalogue."}
    return {
        "nom": candidats[0]["nom"],
        "budget_go": round(budget_go, 1),
        "alternatives": [c["nom"] for c in candidats[1:3]],
        "raison": (
            f"qualité {candidats[0].get('qualite')}/5, "
            f"{candidats[0].get('taille_go')} Go <= budget {budget_go:.1f} Go ; "
            + (f"alternatives plus légères : {', '.join(c['nom'] for c in candidats[1:3])}"
               if len(candidats) > 1 else "seul candidat dans le budget")
        ),
    }
