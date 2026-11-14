"""
Voix locale (Hermes Local) : dictée (STT) et synthèse vocale (TTS).

Utilise des binaires locaux si présents sur la machine :
    - STT : `whisper` (whisper.cpp / openai-whisper) en ligne de commande
    - TTS : `espeak-ng`, `espeak` ou `piper`
Aucun appel cloud : tout reste local. Si aucun binaire n'est installé,
les fonctions retournent None (dégradation gracieuse).

Compatibilité : Python 3.12+
"""

import logging
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def _which(*noms: str) -> Optional[str]:
    for n in noms:
        path = shutil.which(n)
        if path:
            return path
    return None


def disponibilite() -> Dict[str, Any]:
    """Quels moteurs vocaux locaux sont disponibles ?"""
    return {
        "stt": _which("whisper", "whisper-cli") is not None,
        "tts": _which("espeak-ng", "espeak", "piper") is not None,
    }


def transcrire(audio_path, modele: str = "base",
               timeout: int = 300) -> Optional[str]:
    """
    Transcrit un fichier audio local en texte via whisper (CLI local).
    Retourne None si whisper n'est pas installé.
    """
    binaire = _which("whisper", "whisper-cli")
    path = Path(audio_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio introuvable : {path}")
    if binaire is None:
        logger.info("STT indisponible : installer whisper localement")
        return None
    with tempfile.TemporaryDirectory(prefix="hermes_stt_") as tmp:
        try:
            subprocess.run(
                [binaire, str(path), "--model", modele, "--output_format", "txt",
                 "--output_dir", tmp],
                capture_output=True, text=True, timeout=timeout, check=True
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            logger.error("Transcription échouée : %s", e)
            return None
        for f in Path(tmp).glob("*.txt"):
            return f.read_text(encoding="utf-8").strip()
    return None


def synthetiser(texte: str, sortie: Optional[str] = None,
                voix: Optional[str] = None, parler: bool = True) -> Optional[Path]:
    """
    Synthétise un texte en WAV local (espeak-ng/espeak) ou via piper.
    Retourne le chemin du fichier audio (None si aucun moteur TTS).
    """
    if not texte.strip():
        return None
    sortie = Path(sortie) if sortie else Path(tempfile.gettempdir()) / "hermes_tts.wav"
    sortie.parent.mkdir(parents=True, exist_ok=True)

    espeak = _which("espeak-ng", "espeak")
    if espeak:
        cmd = [espeak, "-v", voix or "fr", "-w", str(sortie), texte]
        if not parler:
            cmd = [espeak, "-v", voix or "fr", texte]
        try:
            subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=True)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            logger.error("TTS échoué : %s", e)
            return None
        return sortie if sortie.exists() or not parler else None

    piper = _which("piper")
    if piper:
        try:
            subprocess.run([piper, "--output_file", str(sortie)],
                           input=texte, capture_output=True, text=True, timeout=120, check=True)
            return sortie if sortie.exists() else None
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            logger.error("TTS piper échoué : %s", e)
            return None

    logger.info("TTS indisponible : installer espeak-ng ou piper localement")
    return None
