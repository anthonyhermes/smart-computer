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
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

REGISTRE_OLLAMA = "https://registry.ollama.ai/v2/library"
BIBLIOTHEQUE_OLLAMA = "https://ollama.com/library"
_TAGS_BASE = re.compile(r"\d+(?:\.\d+)?b")
# Familles spécialisées exclues de la DÉCOUVERTE (le catalogue curé peut les
# contenir manuellement) : coder, math, vision, embedding, etc.
_FAMILLES_EXCLUES = re.compile(
    r"(?:-|\d)(coder|math|vl|vision|embed|embedding|reasoning|tool|chatqa|gradient|chinese|uncensored)$")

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


def _qualite_heuristique(tag: str) -> int:
    """Score de qualité heuristique (1-5) pour un tag découvert, par taille.

    Les entrées curées du catalogue gardent leur score ; celui-ci ne sert
    qu'aux nouveautés, en attendant curation humaine.
    """
    m = re.fullmatch(r"(\d+(?:\.\d+)?)b", tag)
    if not m:
        return 1
    p = float(m.group(1))
    if p <= 1:
        return 1
    if p <= 2:
        return 2
    if p <= 4:
        return 3
    if p <= 9:
        return 4
    return 5


def _famille(nom: str) -> str:
    return nom.rsplit(":", 1)[0] if ":" in nom else nom


def _suit_famille(famille: str, prefixes: List[str]) -> bool:
    """Famille suivie : égale à un préfixe, ou préfixe + suffixe commençant par un
    chiffre (ex. 'qwen' couvre 'qwen3', 'qwen3.5', 'qwen10', pas 'codeqwen').
    """
    for p in prefixes:
        if famille == p or (famille.startswith(p) and famille[len(p):len(p) + 1].isdigit()):
            return True
    return False


def _version_famille(famille: str, prefixe: str) -> Optional[tuple]:
    """Version numérique d'une famille après un préfixe ('qwen3.5'/'qwen' -> (3, 5)).

    Retourne None si la suite du préfixe n'est pas une version numérique
    (ex. 'mistral-nemo', 'glm-ocr').
    """
    if not famille.startswith(prefixe):
        return None
    m = re.match(r"[\d.]+", famille[len(prefixe):])
    if not m:
        return None
    try:
        return tuple(int(x) for x in m.group(0).strip(".").split("."))
    except ValueError:
        return None


def familles_disponibles(timeout: int = 15) -> List[str]:
    """Familles visibles sur la bibliothèque ollama.com/library (réseau explicite)."""
    r = requests.get(BIBLIOTHEQUE_OLLAMA, timeout=timeout)
    r.raise_for_status()
    return sorted(set(re.findall(r'href="/library/([a-z0-9\-._]+)"', r.text)))


def tags_disponibles(famille: str, timeout: int = 15) -> List[str]:
    """Tags d'une famille sur ollama.com/library/<famille>/tags (réseau explicite)."""
    r = requests.get(f"{BIBLIOTHEQUE_OLLAMA}/{famille}/tags", timeout=timeout)
    r.raise_for_status()
    return sorted(set(re.findall(
        rf'href="/library/{re.escape(famille)}:([a-z0-9\-._]+)"', r.text)))


def renouveler_catalogue(chemin: Optional[Path] = None,
                         timeout: int = 15) -> Dict[str, Any]:
    """Renouvelle le catalogue selon l'OFFRE Ollama (réseau explicite).

    1. Vérifie les entrées existantes (comme `actualiser_catalogue`) :
       tailles réelles, disparus désactivés.
    2. Découvre les nouvelles versions des familles suivies
       (`Config.CATALOGUE_FAMILLES_SUIVIES` — le préfixe 'qwen' couvrira
       'qwen10' demain) via la bibliothèque ollama.com et les pages de tags ;
       les nouveaux tags de taille (ex. '14b') sont ajoutés avec leur taille
       réelle au registre et un score heuristique en attendant curation.

    Retourne {fichier, familles, verifies, ajoutes, desactives}.
    """
    modeles = charger_catalogue(chemin)
    familles_catalogue = {_famille(m["nom"]) for m in modeles}

    desactives: List[str] = []
    for m in modeles:
        t = taille_reelle(m["nom"], timeout=timeout)
        if t is None:
            m["actif"] = False
            desactives.append(m["nom"])
        else:
            m["taille_go"] = t
            m["actif"] = True

    prefixes = [p.strip() for p in Config.CATALOGUE_FAMILLES_SUIVIES if p.strip()]
    try:
        page = familles_disponibles(timeout=timeout)
    except Exception as e:
        logger.warning("Bibliothèque Ollama indisponible : %s", e)
        page = []
    # Découverte : familles générationnelles suivies, hors familles
    # spécialisées (coder/math/vision/...) ; seules les familles AUSSI RÉCENTES
    # ou plus récentes que la plus récente du catalogue sont découvertes
    # (les vieilles générations déjà couvertes ne s'accumulent pas) ; les
    # familles déjà au catalogue (curées) gardent leurs nouveaux tags
    versions_max: Dict[str, tuple] = {}
    for fam in familles_catalogue:
        for p in prefixes:
            v = _version_famille(fam, p)
            if v is not None:
                if p not in versions_max or v > versions_max[p]:
                    versions_max[p] = v
    suivies = set()
    for f in page:
        if not _suit_famille(f, prefixes) or _FAMILLES_EXCLUES.search(f):
            continue
        p_famille = next((p for p in prefixes
                          if f == p or (f.startswith(p) and f[len(p):len(p) + 1].isdigit())), None)
        v = _version_famille(f, p_famille) if p_famille else None
        v_max = versions_max.get(p_famille) if p_famille else None
        # sans version lisible : conservée si le préfixe n'a pas de version
        # connue au catalogue (ex. 'mistral'), sinon considérée plus ancienne
        if v is None:
            v = (0,)
        if v_max is None or v >= v_max:
            suivies.add(f)
    cibles = sorted(familles_catalogue | suivies)

    existants = {m["nom"] for m in modeles}
    ajoutes: List[str] = []
    for fam in cibles:
        try:
            tags = tags_disponibles(fam, timeout=timeout)
        except Exception as e:
            logger.warning("Tags de %s indisponibles : %s", fam, e)
            continue
        for tag in tags:
            if not _TAGS_BASE.fullmatch(tag):
                continue
            nom = f"{fam}:{tag}"
            if nom in existants:
                continue
            t = taille_reelle(nom, timeout=timeout)
            if t is None or t > Config.CATALOGUE_TAILLE_MAX_GO:
                continue
            # Score : live (validation communautaire Hugging Face) si
            # disponible, sinon heuristique par taille — jamais bloquant
            from hermes_local.systeme.scores_live import score_live
            live = score_live(nom, timeout=timeout)
            if live:
                qualite, source_score = live["score"], f"live ({live['downloads']} dl HF)"
            else:
                qualite, source_score = _qualite_heuristique(tag), "heuristique"
            modeles.append({
                "nom": nom, "role": "generation", "taille_go": t,
                "qualite": qualite, "contexte": 32768,
                "actif": True, "source": "decouverte",
                "source_score": source_score,
            })
            existants.add(nom)
            ajoutes.append(nom)

    cible_fichier = sauvegarder_catalogue(modeles, chemin)
    return {
        "fichier": str(cible_fichier),
        "familles": len(cibles),
        "verifies": len(modeles) - len(ajoutes),
        "ajoutes": ajoutes,
        "desactives": desactives,
    }


def ram_runtime_estimee(m: Dict[str, Any]) -> float:
    """RAM estimée en cours d'exécution pour une entrée du catalogue (Go).

    La taille disque ne compte que les poids ; en RAM s'ajoutent le cache KV
    (qui croît avec le contexte) et le overhead d'Ollama : on applique
    `Config.RAM_RUNTIME_FACTOR` (défaut 1,3, surchargeable via
    HERMES_RAM_RUNTIME_FACTOR).
    """
    return round(float(m.get("taille_go", 99)) * Config.RAM_RUNTIME_FACTOR, 2)


def draft_pour(modele: str) -> Optional[Dict[str, str]]:
    """Modèle draft conseillé (décodage spéculatif) pour `modele`, si défini.

    Retourne {"cible", "draft", "modelfile", "commande"} — le Modelfile
    utilise la directive DRAFT d'Ollama (`ollama create <nom> -f Modelfile`),
    aucun appel API n'est nécessaire. None si pas de draft connu.
    """
    draft = Config.DRAFT_MODELS.get(modele)
    if not draft:
        return None
    nom = f"{modele}-spec"
    modelfile = f"FROM {modele}\nDRAFT {draft}\n"
    return {
        "cible": modele,
        "draft": draft,
        "nom": nom,
        "modelfile": modelfile,
        "commande": f"ollama create {nom} -f Modelfile",
    }


def meilleur_modele(snap: Optional[Dict[str, Any]] = None,
                    role: str = "generation",
                    budget_go: Optional[float] = None,
                    chemin: Optional[Path] = None) -> Dict[str, Any]:
    """Meilleur candidat du catalogue pour ce rôle et cette machine.

    Budget RAM : min(75 % RAM libre, 40 % RAM totale) moins la marge
    `Config.RAM_HEADROOM_GO` réservée à l'OS (plancher 0,5 Go) ; si un GPU
    dédié avec VRAM est détecté (nvidia-smi/rocm-smi/vulkaninfo/CIM
    Windows/HERMES_VRAM_GO), le budget monte à max(budget RAM, 90 % VRAM).
    Apple Silicon (mémoire unifiée) garde le budget RAM. Un candidat n'est
    retenu que si sa RAM runtime estimée (taille × Config.RAM_RUNTIME_FACTOR,
    qui couvre le cache KV en plus des poids) tient dans le budget.
    Tri : qualité décroissante, puis performance MESURÉE localement
    (benchmark.py, tok/s) décroissante — un modèle mesuré rapide bat un
    non-mesuré à qualité égale — puis taille croissante (proxy de réactivité
    pour les non-mesurés).
    """
    from hermes_local.systeme.benchmark import perf_mesuree
    from hermes_local.systeme.ressources import gpu_info, ram_libre_go, ram_totale_go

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
        budget_go = max(budget_go - Config.RAM_HEADROOM_GO, 0.5)
        gpu = (snap.get("gpu") if isinstance(snap.get("gpu"), dict) else gpu_info())
        vram = gpu.get("vram_go")
        if vram and gpu.get("type") not in ("cpu", "apple_unifiee"):
            budget_go = max(budget_go, vram * 0.9)

    candidats = [
        m for m in charger_catalogue(chemin)
        if m.get("role") == role and m.get("actif", True)
        and ram_runtime_estimee(m) <= budget_go
    ]
    candidats.sort(key=lambda m: (-int(m.get("qualite", 1)),
                                  -perf_mesuree(m["nom"]),
                                  float(m.get("taille_go", 99))))
    if not candidats:
        return {"nom": None, "budget_go": round(budget_go, 1), "alternatives": [],
                "raison": f"Aucun modèle '{role}' ne tient dans le budget RAM estimé "
                          f"de {budget_go:.1f} Go (taille x {Config.RAM_RUNTIME_FACTOR} "
                          f"- marge {Config.RAM_HEADROOM_GO} Go) dans le catalogue."}
    meilleur = candidats[0]
    perf = perf_mesuree(meilleur["nom"])
    perf_txt = f"mesuré à {perf} tok/s sur cette machine, " if perf else ""
    return {
        "nom": meilleur["nom"],
        "budget_go": round(budget_go, 1),
        "alternatives": [c["nom"] for c in candidats[1:3]],
        "perf_tok_s": perf or None,
        "raison": (
            f"qualité {meilleur.get('qualite')}/5, "
            f"RAM estimée {ram_runtime_estimee(meilleur)} Go <= budget {budget_go:.1f} Go ; "
            + perf_txt
            + (f"alternatives : {', '.join(c['nom'] for c in candidats[1:3])}"
               if len(candidats) > 1 else "seul candidat dans le budget")
        ),
    }
