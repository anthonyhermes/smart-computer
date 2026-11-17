"""
Extraction d'entités nommées (NER) locale (Hermes Local, espace pro).

Deux couches :
    - expressions régulières (gratuit, déterministe, toujours dispo) :
      dates, montants, emails, téléphones FR, URLs
    - IA locale optionnelle (Ollama) : personnes, organisations, lieux,
      produits — sortie JSON demandée au modèle

Compatibilité : Python 3.12+
"""

import json
import logging
import re
from typing import Any, Dict, List

from hermes_local.core.ia_local import ia_manager

logger = logging.getLogger(__name__)

RE_DATE = re.compile(
    r"\b(\d{4}-\d{2}-\d{2}|\d{1,2}[/.]\d{1,2}[/.]\d{2,4}"
    r"|\d{1,2}\s+(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+\d{4})\b",
    re.IGNORECASE
)
RE_MONTANT = re.compile(r"(-?\d[\d\s.,]*)\s*(€|EUR|euros?|k€|K€|M€|USD|\$)", re.IGNORECASE)
RE_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
RE_TEL = re.compile(r"\b(?:\+33|0)\s?[1-9](?:[\s.-]?\d{2}){4}\b")
RE_URL = re.compile(r"\bhttps?://[^\s)\]>]+", re.IGNORECASE)

_PROMPT_NER = """
Extrait les entités nommées de ce texte.
Retourne UNIQUEMENT un objet JSON avec les clés :
  "personnes" (noms de personnes), "organisations", "lieux", "produits", "evenements".
Chaque valeur est une liste de chaînes (vide si aucune).

Texte :
{texte}
"""


def _regex_entities(texte: str) -> Dict[str, List[str]]:
    montants = []
    for m in RE_MONTANT.finditer(texte):
        valeur = m.group(1).strip().replace(" ", "")
        montants.append(f"{valeur} {m.group(2)}")
    return {
        "dates": sorted({m.group(1) for m in RE_DATE.finditer(texte)}),
        "montants": sorted(set(montants)),
        "emails": sorted(set(RE_EMAIL.findall(texte))),
        "telephones": sorted(set(RE_TEL.findall(texte))),
        "urls": sorted(set(RE_URL.findall(texte))),
    }


def _ia_entities(texte: str) -> Dict[str, List[str]]:
    reponse, source = ia_manager.generate(_PROMPT_NER.format(texte=texte[:4000]), temperature=0.1)
    if not reponse:
        return {}
    try:
        match = re.search(r"\{.*\}", reponse, re.DOTALL)
        data = json.loads(match.group() if match else reponse)
    except (json.JSONDecodeError, AttributeError):
        logger.warning("NER IA : JSON illisible (source=%s)", source)
        return {}
    out = {}
    for cle in ("personnes", "organisations", "lieux", "produits", "evenements"):
        valeurs = data.get(cle) or []
        out[cle] = sorted({str(v).strip() for v in valeurs if str(v).strip()})
    return out


def extract_entities(texte: str, use_ia: bool = True) -> Dict[str, Any]:
    """
    Extrait les entités d'un texte.
    Retourne {"dates": [...], "montants": [...], ..., "personnes": [...], ...}
    """
    if not texte or not texte.strip():
        return {"dates": [], "montants": [], "emails": [], "telephones": [], "urls": []}
    result = _regex_entities(texte)
    if use_ia:
        result.update(_ia_entities(texte))
    return result


def extract_from_file(path, use_ia: bool = True) -> Dict[str, Any]:
    """Extrait les entités d'un fichier texte (via knowledge_base)."""
    from pathlib import Path
    from hermes_local.knowledge.knowledge_base import extract_text_from_file
    texte = extract_text_from_file(Path(path))
    return extract_entities(texte, use_ia=use_ia)
