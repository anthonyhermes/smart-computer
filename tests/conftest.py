import hashlib
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

_TMP = Path(tempfile.mkdtemp(prefix="hermes_test_"))
os.environ["CACHE_DIR"] = str(_TMP / "cache")
os.environ["BASE_DIR"] = str(_TMP / "base")
os.environ["HERMES_SATURATION_HISTOIRE"] = str(_TMP / "base" / "ressources_saturation.json")
os.environ["HERMES_CATALOGUE_MODELES"] = str(_TMP / "base" / "catalogue_modeles.json")
os.environ["HERMES_BENCH_MODELES"] = str(_TMP / "base" / "bench_modeles.json")
os.environ.pop("HERMES_MASTER_KEY", None)
os.environ.pop("MISTRAL_API_KEY", None)


def fake_embed(text: str):
    """Embedding déterministe pour les tests (pas besoin d'Ollama)."""
    vec = [0.0] * 32
    for word in text.lower().split():
        h = int(hashlib.sha256(word.encode("utf-8")).hexdigest(), 16)
        vec[h % 32] += 1.0
    return vec
