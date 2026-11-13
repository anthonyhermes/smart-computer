"""
Vision locale (Hermes Local) via le modèle Ollama configuré
(Config.DEFAULT_MODELS["vision"], ex: glm-ocr).

L'image est lue en local, encodée en base64 et envoyée à l'API Ollama
locale : aucune image ne quitte la machine (sauf fallback API désactivé ici).

Compatibilité : Python 3.12+
"""

import base64
import logging
from pathlib import Path
from typing import Optional, Tuple

import requests

from hermes_local.core.config import Config
from hermes_local.core.ia_local import IAConfig

logger = logging.getLogger(__name__)

MAX_IMAGE_BYTES = 10_000_000  # 10 Mo


def is_available() -> bool:
    """Ollama est-il joignable en local ?"""
    try:
        r = requests.get(f"{IAConfig.OLLAMA_HOST}/api/tags", timeout=5)
        return r.status_code == 200
    except requests.RequestException:
        return False


def describe_image(image_path, prompt: str = "Décris cette image en détail.",
                   model: Optional[str] = None) -> Tuple[Optional[str], str]:
    """
    Décrit/analyse une image avec le modèle de vision local.
    Retourne (texte, source) ; source = 'ollama' ou 'unavailable'.
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image introuvable : {path}")
    if path.stat().st_size > MAX_IMAGE_BYTES:
        raise ValueError(f"Image trop volumineuse (> {MAX_IMAGE_BYTES // 1_000_000} Mo) : {path}")
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    payload = {
        "model": model or Config.DEFAULT_MODELS.get("vision", "glm-ocr"),
        "prompt": prompt,
        "images": [b64],
        "stream": False,
    }
    try:
        r = requests.post(
            f"{IAConfig.OLLAMA_HOST}/api/generate",
            json=payload,
            timeout=IAConfig.OLLAMA_TIMEOUT
        )
        r.raise_for_status()
        data = r.json()
        return data.get("response") or None, "ollama"
    except requests.RequestException as e:
        logger.error("Vision locale indisponible : %s", e)
        return None, "unavailable"


def ocr_image(image_path, prompt: str = (
        "Transcris tout le texte visible dans cette image, "
        "en conservant la mise en forme. Ne commente pas.")) -> Tuple[Optional[str], str]:
    """OCR via le modèle de vision local (images de documents scannés)."""
    return describe_image(image_path, prompt=prompt)
