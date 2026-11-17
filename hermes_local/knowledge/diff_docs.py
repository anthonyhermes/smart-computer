"""
Comparaison de documents (espace pro) de Hermes Local.

Compare deux textes ou deux fichiers :
    - diff ligne à ligne (difflib, stdlib) : ajouts / suppressions
    - résumé des changements par l'IA locale si disponible

Compatibilité : Python 3.12+
"""

import difflib
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from hermes_local.core.ia_local import ia_manager

logger = logging.getLogger(__name__)

_PROMPT_RESUME = """
Voici le diff entre deux versions d'un document (lignes '-' supprimées, '+' ajoutées).
Résume en français les changements importants en 5 points maximum, de manière factuelle.

Diff :
{diff}
"""


def compare_texts(texte_a: str, texte_b: str, use_ia: bool = True) -> Dict[str, Any]:
    """Compare deux textes. Retourne ajouts, suppressions, diff brut et résumé IA."""
    diff = list(difflib.unified_diff(
        (texte_a or "").splitlines(),
        (texte_b or "").splitlines(),
        fromfile="version A", tofile="version B", lineterm=""
    ))
    ajouts = [l[1:] for l in diff if l.startswith("+") and not l.startswith("+++")]
    suppressions = [l[1:] for l in diff if l.startswith("-") and not l.startswith("---")]
    resume = None
    source = None
    if use_ia and (ajouts or suppressions):
        diff_limite = "\n".join(diff[:400])
        resume, source = ia_manager.generate(
            _PROMPT_RESUME.format(diff=diff_limite), temperature=0.2
        )
    return {
        "ajouts": [a for a in ajouts if a.strip()],
        "suppressions": [s for s in suppressions if s.strip()],
        "nb_ajouts": len([a for a in ajouts if a.strip()]),
        "nb_suppressions": len([s for s in suppressions if s.strip()]),
        "diff": "\n".join(diff),
        "resume_ia": resume,
        "source_ia": source
    }


def compare_files(fichier_a, fichier_b, use_ia: bool = True) -> Dict[str, Any]:
    """Compare deux fichiers (texte extrait via knowledge_base)."""
    from hermes_local.knowledge.knowledge_base import extract_text_from_file
    a = extract_text_from_file(Path(fichier_a))
    b = extract_text_from_file(Path(fichier_b))
    res = compare_texts(a, b, use_ia=use_ia)
    res["fichier_a"] = str(fichier_a)
    res["fichier_b"] = str(fichier_b)
    return res
