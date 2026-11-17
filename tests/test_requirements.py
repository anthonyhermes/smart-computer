import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQ = ROOT / "requirements.txt"


def _deps():
    deps = []
    for line in REQ.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            deps.append(line)
    return deps


def test_requirements_non_vide():
    assert _deps(), "requirements.txt ne doit pas être vide"


def test_planchers_uniquement_pas_de_pin_bloquant():
    for dep in _deps():
        assert "==" not in dep, f"pin bloquant interdit (utiliser >=) : {dep}"
        m = re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*\s*>=\s*[0-9]", dep)
        assert m, f"chaque dépendance doit être un plancher >= : {dep}"


def test_modeles_requis_coherents_avec_ia_config():
    from hermes_local.core.config import Config
    from hermes_local.core.ia_local import IAConfig
    for role, model in IAConfig.MODELES.items():
        assert model in Config.OLLAMA_MODELS_REQUIRED, (
            f"le modèle {role}={model} doit être dans Config.OLLAMA_MODELS_REQUIRED"
        )
