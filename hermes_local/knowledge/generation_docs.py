"""
Génération de documents (espace pro) de Hermes Local.

    - templates de textes (mail pro, compte-rendu, proposition, relance)
      avec substitution {variable}
    - export PDF via reportlab (import lazy) à partir d'un texte/Markdown simple

Compatibilité : Python 3.12+
"""

import logging
import re
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

TEMPLATES: Dict[str, str] = {
    "mail_pro": (
        "Bonjour {destinataire},\n\n"
        "{corps}\n\n"
        "Cordialement,\n{signature}"
    ),
    "relance": (
        "Bonjour {destinataire},\n\n"
        "Sauf erreur de ma part, je n'ai pas reçu de retour concernant {objet}.\n"
        "Pourriez-vous me faire un point d'avancement ?\n\n"
        "Merci d'avance,\n{signature}"
    ),
    "compte_rendu": (
        "# Compte-rendu — {sujet} ({date})\n\n"
        "## Participants\n{participants}\n\n"
        "## Points abordés\n{points}\n\n"
        "## Décisions\n{decisions}\n\n"
        "## Actions à suivre\n{actions}"
    ),
    "proposition": (
        "# Proposition — {sujet}\n\n"
        "## Contexte\n{contexte}\n\n"
        "## Solution proposée\n{solution}\n\n"
        "## Budget estimé\n{budget}\n\n"
        "## Délai\n{delai}"
    ),
}


class _SafeDict(dict):
    def __missing__(self, key):
        return ""


def list_templates() -> List[str]:
    return sorted(TEMPLATES)


def render_template(nom: str, **variables: Any) -> str:
    """Rend un template avec des variables (variable inconnue -> chaîne vide)."""
    if nom not in TEMPLATES:
        raise ValueError(f"Template inconnu : {nom} (voir : {', '.join(list_templates())})")
    return TEMPLATES[nom].format_map(_SafeDict({k: str(v) for k, v in variables.items()}))


def markdown_to_pdf(texte: str, sortie) -> Path:
    """Convertit un texte/Markdown simple en PDF (reportlab, import lazy)."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
        from xml.sax.saxutils import escape
    except ImportError as e:
        raise RuntimeError("reportlab requis pour l'export PDF : uv pip install reportlab") from e

    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(sortie), pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    story = []
    for ligne in (texte or "").splitlines():
        if not ligne.strip():
            story.append(Spacer(1, 0.3 * cm))
            continue
        if ligne.startswith("# "):
            story.append(Paragraph(escape(ligne[2:].strip()), styles["Heading1"]))
        elif ligne.startswith("## "):
            story.append(Paragraph(escape(ligne[3:].strip()), styles["Heading2"]))
        elif ligne.startswith("- "):
            story.append(Paragraph("• " + escape(ligne[2:].strip()), styles["BodyText"]))
        else:
            story.append(Paragraph(escape(ligne.strip()), styles["BodyText"]))
    doc.build(story)
    return sortie


def generer_document(template: str, sortie, **variables: Any) -> Path:
    """Rend un template et l'écrit dans un fichier texte."""
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(render_template(template, **variables), encoding="utf-8")
    return sortie


def _vars_from_option(option: str) -> Dict[str, str]:
    """Parse 'cle=valeur,cle2=valeur2' pour la CLI."""
    out: Dict[str, str] = {}
    for part in (option or "").split(","):
        if "=" in part:
            cle, valeur = part.split("=", 1)
            out[cle.strip()] = valeur.strip()
    return out
