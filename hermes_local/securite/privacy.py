#!/usr/bin/env python3
"""
Détection de données personnelles (PII) et classification de confidentialité.

Port propre de cas_usages/traduction/code/core/privacy.py (prototype PC) :
mêmes familles de PII (email, téléphone, IBAN, SIRET/SIREN, URL, n° de
document) et mêmes idées de classification par nom de fichier / extension /
mots-clés.

Règle de sécurité : les valeurs détectées ne sont jamais affichées en clair,
seulement masquées.

Compatibilité : Python 3.12+
Dépendances : aucune (stdlib uniquement)
"""

import re
from pathlib import Path
from typing import Dict, List, Union

PII_PATTERNS = {
    "email": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "telephone": r"(?:\+33|0)[1-9](?:[\s.\-]?\d{2}){4}",
    "iban": r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){3,6}\b",
    "siret": r"\b\d{3}[\s.]?\d{3}[\s.]?\d{3}[\s.]?\d{5}\b",
    "siren": r"(?<!\d)\d{3}[\s.]?\d{3}[\s.]?\d{3}(?!\d)",
    "url": r"https?://[^\s]+",
    "num_document": r"\b(?:n[o°]|no|num(?:éro)?)\s?[.:]?\s?\d[\d\s.\-]{5,}\d\b",
}

CONFIDENTIAL_KEYWORDS = [
    "confidentiel", "confidentielle", "secret", "privé", "prive", "interne",
    "ne pas diffuser", "diffusion restreinte", "rh", "salaire",
]

CONFIDENTIAL_EXTENSIONS = {".enc"}


def _mask(value: str) -> str:
    """Masque une valeur : conserve seulement les 2 premiers et 2 derniers cars."""
    if len(value) <= 4:
        return "***"
    return value[:2] + "***" + value[-2:]


def detect_pii(text: str) -> List[Dict[str, object]]:
    """Détecte les PII dans un texte.

    Retourne une liste de {"type", "valeur_masquee", "position"}.
    Les valeurs en clair ne figurent jamais dans le résultat.
    """
    findings: List[Dict[str, object]] = []
    for kind, pattern in PII_PATTERNS.items():
        for m in re.finditer(pattern, text, flags=re.IGNORECASE if kind == "num_document" else 0):
            findings.append({
                "type": kind,
                "valeur_masquee": _mask(m.group(0)),
                "position": m.start(),
            })
    findings.sort(key=lambda f: f["position"])
    return findings


def redact_pii(text: str) -> str:
    """Remplace chaque PII par sa version masquée."""
    for pattern in PII_PATTERNS.values():
        text = re.sub(pattern, lambda m: _mask(m.group(0)), text)
    return text


def redact_sensitive(text: str) -> str:
    """Politique de sortie (C3) : masque secrets et chemins systeme dans une reponse.

    Masque la valeur de HERMES_MASTER_KEY / MISTRAL_API_KEY si presente, les tokens
    Fernet (gAAAAA...) et les chemins absolus de .hermes_local. Les PII sont aussi masinees.
    """
    import os
    text = redact_pii(text)
    for env in ("HERMES_MASTER_KEY", "MISTRAL_API_KEY"):
        val = os.environ.get(env)
        if val and len(val) >= 8 and val in text:
            text = text.replace(val, _mask(val))
    text = re.sub(r"gAAAAA[A-Za-z0-9_\-]+=*", lambda m: _mask(m.group(0)), text)
    text = re.sub(r"[A-Za-z]:[\\][^\s\"']*\.hermes_local[^\s\"']*", "<chemin-local>", text)
    text = re.sub(r"/[^\s\"']*\.hermes_local[^\s\"']*", "<chemin-local>", text)
    return text


def is_confidential(path: Union[str, Path]) -> bool:
    """Heuristique de confidentialité basée sur le nom/chemin du fichier."""
    p = Path(path)
    name = p.name.lower()
    if p.suffix.lower() in CONFIDENTIAL_EXTENSIONS:
        return True
    return any(k in name for k in CONFIDENTIAL_KEYWORDS)


def analyze(path: Union[str, Path]) -> Dict[str, object]:
    """Analyse un fichier : confidentialité du nom + PII du contenu."""
    p = Path(path)
    texte = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    return {
        "fichier": str(p),
        "confidentiel": is_confidential(p),
        "nb_pii": len(detect_pii(texte)),
        "pii": detect_pii(texte),
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Détection PII / confidentialité")
    parser.add_argument("fichier")
    args = parser.parse_args()
    print(json.dumps(analyze(args.fichier), indent=2, ensure_ascii=False))
