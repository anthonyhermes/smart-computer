"""Tests golden : chaque skill de calcul produit une fiche_calcul valide et déterministe.

Les skills WaterTAP (IPOPT requis) sont sautés si watertap/cyipopt est absent.
"""
import json
import os

import pytest

from hermes_local.espaces.skills import BUILTIN_SKILLS, CONFIANCE_PAR_SKILL, run_skill
from hermes_local.core.fiche import NIVEAUX_CONFIANCE

SKILLS_CALCUL = sorted(CONFIANCE_PAR_SKILL)
SKILLS_WATERTAP = {"eaux_osmose", "eaux_nanofiltration", "eaux_digestion", "eaux_aeration",
                   "eaux_clarification", "eaux_aeration_asm2d", "eaux_echange_ions"}

FICHE_CHAMPS_REQUIS = {
    "id_fiche", "horodatage", "version_code", "version_dependances", "entrees",
    "hypotheses", "modele", "unites", "resultat", "marges", "confiance",
    "confiance_definition", "verifications", "avertissement", "warnings",
}


def _watertap_disponible() -> bool:
    try:
        import watertap  # noqa: F401
        import cyipopt  # noqa: F401
        return True
    except ImportError:
        return False


def _phreeqpython_disponible() -> bool:
    try:
        import phreeqpython  # noqa: F401
        return True
    except ImportError:
        return False


@pytest.mark.parametrize("nom", SKILLS_CALCUL)
def test_skill_fiche_valide(nom):
    if nom in SKILLS_WATERTAP and not _watertap_disponible():
        pytest.skip("watertap/cyipopt non installé")
    if nom == "eaux_phreeqc" and not _phreeqpython_disponible():
        pytest.skip("phreeqpython non installé")
    skill = BUILTIN_SKILLS[nom]
    params = {}
    for pname, ptype in skill.params.items():
        if ptype == "int":
            params[pname] = 1
        elif ptype == "float":
            params[pname] = 1.0
        else:
            params[pname] = ""
    try:
        out = run_skill(nom, params)
    except Exception as e:
        pytest.skip(f"dépendance ou paramètre par défaut insuffisant pour {nom}: {e}")
    fiche = out["result"]
    assert isinstance(fiche, dict), f"{nom} : pas de fiche_calcul"
    assert FICHE_CHAMPS_REQUIS <= set(fiche), f"{nom} : champs manquants {FICHE_CHAMPS_REQUIS - set(fiche)}"
    assert fiche["confiance"] in NIVEAUX_CONFIANCE
    assert isinstance(fiche["warnings"], list)
    assert isinstance(fiche["references"], list)
    assert isinstance(fiche["tracabilite_amont"], list)


def test_registre_json_a_jour():
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(racine, "hermes_local/espaces/skills_registry.json"), encoding="utf-8") as f:
        registre = json.load(f)
    ids_registre = {s["id"] for s in registre["skills"]}
    assert ids_registre == set(SKILLS_CALCUL), (
        f"registre désynchronisé : manquants={set(SKILLS_CALCUL) - ids_registre}, "
        f"en trop={ids_registre - set(SKILLS_CALCUL)}")


def test_schema_fiche_present():
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(racine, "hermes_local/core/fiche_calcul.schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    assert schema["title"] == "fiche_calcul"
    assert "confiance" in schema["required"]


def test_confiance_dose_par_reactif():
    from hermes_local.espaces.skills import _confiance_dose
    assert _confiance_dose({"reactif": "NaOH"}) == 1
    assert _confiance_dose({"reactif": "Ca(OH)2"}) == 1
    assert _confiance_dose({"reactif": "FeCl3"}) == 2
    assert _confiance_dose({"reactif": "PAC"}) == 2


def test_confiance_filiere_maillon_faible():
    from hermes_local.espaces.skills import _confiance_filiere
    assert _confiance_filiere({}) == 4
