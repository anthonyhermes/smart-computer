"""Logging structuré JSON avec rotation pour Hermes Local.

`setup_logging()` attache un RotatingFileHandler JSON à la racine (idempotent) :
chaque ligne = {"ts", "level", "logger", "msg"}. Fichier : <BASE_DIR>/logs/hermes.log
(5 Mo max, 3 backups). Appelé au démarrage de la CLI (cli.py main).
"""
import json
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps({
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }, ensure_ascii=False)


def setup_logging(log_dir: Optional[Path] = None, level: int = logging.INFO) -> Path:
    """Configure le logging fichier JSON (une seule fois). Retourne le dossier de logs."""
    if log_dir is None:
        base = os.environ.get("BASE_DIR") or str(Path.home() / ".hermes_local")
        log_dir = Path(base) / "logs"
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    if any(getattr(h, "_hermes_json", False) for h in root.handlers):
        return log_dir
    handler = RotatingFileHandler(
        log_dir / "hermes.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(JsonFormatter())
    handler._hermes_json = True
    root.addHandler(handler)
    root.setLevel(level)
    return log_dir
