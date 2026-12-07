"""Tests des moteurs externes (domaines futurs activés, imports différés).

Sans les paquets (SALib, brightway2, bsm2-python/Bio2Py, pyEQL, DWSIM), chaque
skill doit lever une erreur explicite avec la commande d'installation.
"""
import pytest

from hermes_local.espaces.eaux_moteurs import EauxMoteursError
from hermes_local.espaces.skills import BUILTIN_SKILLS, CONFIANCE_PAR_SKILL, SkillsError, run_skill

MOTEURS = ["eaux_sobol", "eaux_acv_brightway", "eaux_bsm_oracle", "eaux_pyeql", "eaux_dwsim"]


def _dispo(nom):
    try:
        __import__(nom)
        return True
    except ImportError:
        return False


def test_moteurs_enregistres_et_coherents():
    for nom in MOTEURS:
        assert nom in BUILTIN_SKILLS
        assert CONFIANCE_PAR_SKILL[nom] == BUILTIN_SKILLS[nom].confiance
        assert BUILTIN_SKILLS[nom].write is False


def test_moteurs_dans_registre_et_futurs_reduits():
    from hermes_local.espaces.registry import DOMAINES, DOMAINES_FUTURS, exporter_registre
    assert set(DOMAINES["moteurs_externes"]) == set(MOTEURS)
    for cle in ("procede_industriel", "incertitude_globale", "acv_complete",
                "validation_croisee_ext", "moteur_thermo_moderne"):
        assert cle not in DOMAINES_FUTURS
    reg = exporter_registre()
    ids = {s["id"] for s in reg["skills"]}
    assert set(MOTEURS) <= ids
    assert all(s["domaine"] == "moteurs_externes"
               for s in reg["skills"] if s["id"] in MOTEURS)


@pytest.mark.parametrize("nom,params", [
    ("eaux_sobol", {"skill_id": "eaux_bilan", "param": "debit_m3_j",
                    "borne_min": 100.0, "borne_max": 2000.0, "n_base": 64, "seed": 42}),
    ("eaux_acv_brightway", {"fiche_json": "{}", "base_donnees": "ecoinvent", "activite": ""}),
    ("eaux_bsm_oracle", {"modele": "BSM1", "debit_m3_j": 10000.0, "duree_j": 14.0}),
    ("eaux_pyeql", {"ph": 7.5, "tac_mg_caco3_l": 200.0, "temperature_c": 25.0, "espece": "CaCO3"}),
    ("eaux_dwsim", {"chemin_fichier": "modele.dwsim", "scenario": ""}),
])
def test_moteur_sans_paquet_erreur_claire(nom, params):
    paquet = {"eaux_sobol": "SALib", "eaux_acv_brightway": "bw2data",
              "eaux_bsm_oracle": None, "eaux_pyeql": "pyeql", "eaux_dwsim": "dwsim"}[nom]
    dispo = _dispo(paquet) if paquet else (_dispo("bsm2") or _dispo("bio2py"))
    if dispo:
        pytest.skip(f"{paquet or 'bsm2/bio2py'} installé : test de repli non applicable")
    with pytest.raises(SkillsError) as exc:
        run_skill(nom, params)
    assert "non installé" in str(exc.value) or "ni bsm2-python" in str(exc.value)


def test_pyeql_validation_entrees():
    with pytest.raises(EauxMoteursError):
        from hermes_local.espaces.eaux_moteurs import pyeql_equilibres
        pyeql_equilibres(15.0, 200.0)


def test_bsm_modele_invalide():
    with pytest.raises(EauxMoteursError):
        from hermes_local.espaces.eaux_moteurs import bsm_oracle
        bsm_oracle("BSM9", 10000.0, 14.0)
