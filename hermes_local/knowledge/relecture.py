"""
Correction / relecture de textes 100 % locale (Hermes Local).

Niveaux :
    - "orthographe" : corrige uniquement les fautes d'orthographe
    - "correct"     : orthographe + grammaire + ponctuation
    - "style"       : en plus, améliore la clarté et le style

Sans modèle local disponible, le texte est retourné inchangé
(source = "indisponible").

Compatibilité : Python 3.12+
"""

import difflib
import logging
from typing import List, Optional, Tuple

from hermes_local.core.ia_local import ia_manager

logger = logging.getLogger(__name__)

NIVEAUX = {
    "orthographe": (
        "Corrige UNIQUEMENT les fautes d'orthographe du texte suivant. "
        "Ne change ni la grammaire, ni la ponctuation, ni le style. "
        "Retourne uniquement le texte corrigé, sans commentaire."
    ),
    "correct": (
        "Corrige ce texte (orthographe, grammaire, ponctuation, accord). "
        "Conserve le sens et le style de l'auteur. "
        "Retourne UNIQUEMENT le texte corrigé, sans commentaire."
    ),
    "style": (
        "Réécris ce texte en corrigeant les fautes et en améliorant la clarté, "
        "la concision et le style. Conserve le sens exact. "
        "Retourne UNIQUEMENT le texte réécrit, sans commentaire."
    ),
}


def relire(texte: str, niveau: str = "correct") -> Tuple[str, str]:
    """
    Corrige un texte en local. Retourne (texte_corrigé, source).
    source = 'ollama' | 'cache' | 'mistral' | 'indisponible'.
    """
    if niveau not in NIVEAUX:
        raise ValueError(f"Niveau inconnu : {niveau} (voir : {sorted(NIVEAUX)})")
    if not texte or not texte.strip():
        return texte, "vide"
    corrige, source = ia_manager.generate(
        f"{NIVEAUX[niveau]}\n\nTexte :\n{texte[:8000]}", temperature=0.2
    )
    if not corrige:
        return texte, "indisponible"
    return corrige.strip(), source


def liste_changements(avant: str, apres: str) -> List[str]:
    """Diff lisible entre le texte original et le texte corrigé."""
    return [l for l in difflib.unified_diff(
        (avant or "").splitlines(), (apres or "").splitlines(),
        fromfile="original", tofile="corrigé", lineterm=""
    )]
