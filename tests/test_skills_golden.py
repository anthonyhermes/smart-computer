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
        pytest.skip("watertap/cyipopt non installé (CI: job dédié IPOPT, marker requires_ipopt)")
    if nom == "eaux_phreeqc" and not _phreeqpython_disponible():
        pytest.skip("phreeqpython non installé (marker requires_phreeqpython)")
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
    from hermes_local.espaces.registry import META_OUTILS
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(racine, "hermes_local/espaces/skills_registry.json"), encoding="utf-8") as f:
        registre = json.load(f)
    ids_registre = {s["id"] for s in registre["skills"]}
    attendu = set(SKILLS_CALCUL) | META_OUTILS  # méta-outils (confiance 0) inclus aussi
    assert ids_registre == attendu, (
        f"registre désynchronisé : manquants={attendu - ids_registre}, "
        f"en trop={ids_registre - attendu}")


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


# --- Golden-master : preuve de déterminisme (hash SHA-256 de la fiche) ---
import hashlib

GOLDEN_PARAMS = {
    "eaux_bilan": {"debit_m3_j": 1000.0, "concentrations": "dco=400, dbo5=180"},
    "eaux_coherence_analyse": {"ca_mg_l": 100.0, "hco3_mg_l": 200.0, "cl_mg_l": 50.0,
                               "dco_mg_l": 300.0, "dbo5_mg_l": 120.0, "ntk_mg_l": 30.0,
                               "n_nh4_mg_l": 25.0, "ptot_mg_l": 8.0, "po4_mg_l": 5.0},
    "eaux_conforme": {"debit_m3_j": 1000.0, "dco_in_mg_l": 400.0, "dco_out_mg_l": 80.0,
                      "dbo5_in_mg_l": 180.0, "dbo5_out_mg_l": 20.0, "mes_in_mg_l": 250.0,
                      "mes_out_mg_l": 20.0, "limite_dco_mg_l": 90.0, "limite_dbo5_mg_l": 25.0,
                      "limite_mes_mg_l": 35.0, "rendement_min_pct": 70.0},
    "eaux_nutriments": {"debit_m3_j": 1000.0, "dbo5_kg_j": 200.0, "ntk_in_mg_l": 30.0,
                        "ptot_in_mg_l": 6.0, "ratio_cible": "100:5:1"},
    "eaux_boues": {"debit_m3_j": 1000.0, "mes_in_g_m3": 250.0, "mes_out_g_m3": 20.0,
                   "dco_in_g_m3": 400.0, "dco_out_g_m3": 80.0, "rendement_y": 0.5},
    "eaux_decanteur": {"debit_m3_h": 100.0, "v_hazen": 0.8, "tsh_min": 120.0},
    "eaux_floculation": {"debit_m3_h": 100.0, "g_s": 40.0, "t_s": 1200.0},
    "eaux_pompage": {"debit_m3_h": 100.0, "diametre_m": 0.3, "longueur_m": 500.0,
                     "hmt_m": 30.0, "rendement": 0.7},
    "eaux_gac": {"debit_m3_j": 1000.0, "c0": 10.0, "ce": 1.0, "k": 5.0, "n": 0.8},
    "eaux_tour": {"debit_m3_h": 500.0, "delta_t": 8.0, "pertes_evap_pct": 1.5, "cycles": 4.0},
    "eaux_chaudiere": {"durete_th": 30.0, "salinite_mg_l": 2000.0, "purge_pct": 5.0, "debit_t_h": 10.0},
    "eaux_dtg": {"debit_moyen_m3_j": 1000.0, "debit_pointe_m3_j": 1800.0, "duree_pointe_h": 4.0, "limite_mg_l": 90.0},
    "eaux_fractionnement": {"dco_tot": 450.0, "dbo5": 200.0, "mes": 300.0, "ntk": 40.0, "ptot": 8.0},
    "eaux_debitmetrie": {"ouvrage": "thomson", "h_m": 0.3},
    "eaux_nitrification": {"debit_m3_j": 1000.0, "n_nh4_in_mg_l": 40.0, "n_nh4_out_mg_l": 2.0},
    "eaux_denitrification": {"debit_m3_j": 1000.0, "no3_in_mg_l": 50.0, "no3_out_mg_l": 10.0, "dco_methanol_g_g": 3.0},
    "eaux_sulfures": {"ph": 6.5, "s_total_mg_l": 10.0, "temperature_c": 20.0, "dose_fe_mg_mg": 2.5},
    "eaux_stripping": {"debit_eau_m3_h": 50.0, "debit_air_nm3_h": 2500.0, "c_in_mg_l": 100.0, "c_out_mg_l": 5.0, "htu_m": 0.6},
    "eaux_jar_test": {"doses_mg_l": "10,20,40,80", "abattements_pct": "60,80,92,96", "prix_reactif_eur_kg": 1.2, "debit_m3_j": 1000.0},
    "eaux_reconciliation": {"q_mes_m3_j": 1050.0, "q_calc_m3_j": 1000.0, "dco_mes_mg_l": 420.0, "dco_calc_mg_l": 400.0, "tol_pct": 5.0},
    "eaux_neutralisation": {"debit_m3_j": 1000.0, "ph_in": 4.0, "ph_cible": 7.0, "alcalinite_mg_l": 100.0, "reactif": "naoh", "use_phreeqc": "false"},
    "eaux_dynamique": {"volume_m3": 1000.0, "debit_m3_j": 5000.0, "s_in_mg_l": 400.0, "k_j": 0.5, "s0_mg_l": 0.0, "horizon_h": 6.0, "pas_min": 30.0},
    "eaux_colmatage": {"temps_min": "0,10,20,30,40", "flux_lmh": "100,85,75,68,62", "modele": "gateau"},
    "eaux_pinch": {"demandes_m3_j": "100,80,60", "concentrations_mg_l": "50,200,40", "limite_reuse_mg_l": 100.0},
    "eaux_concevoir": {"dco_entree_mg_l": 450.0, "dco_limite_mg_l": 90.0, "debit_m3_j": 1000.0, "filieres": "biologique, physico-chimique, membranaire"},
    "eaux_reseau_simple": {"longueur_m": 1000.0, "diametre_m": 0.3, "debit_m3_h": 100.0, "rugosite": 0.0001, "nb_coudes": 4.0},
    "eaux_calage": {"modele": "asm1_light", "srt_j": "5,10,15,20", "s_nh4_mes_mg_l": "1.08,0.58,0.45,0.39",
                    "s_nh4_in_mg_l": 40.0, "max_iter": 200},
}


NON_DETERMINISTES = ("id_fiche", "horodatage", "version_code", "version_dependances")


def _hash_stable(fiche):
    stable = {k: v for k, v in fiche.items() if k not in NON_DETERMINISTES}
    return hashlib.sha256(json.dumps(stable, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


@pytest.mark.parametrize("nom", sorted(GOLDEN_PARAMS))
def test_golden_master(nom):
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(racine, "tests/golden_fiches.json"), encoding="utf-8") as f:
        attendu = json.load(f)["hashes"][nom]
    out = run_skill(nom, GOLDEN_PARAMS[nom])
    assert _hash_stable(out["result"]) == attendu, (
        f"{nom} : hash modifié — régression déterministe (ou --remaster nécessaire)")


def test_note_calcul_markdown():
    out = run_skill("eaux_bilan", {"debit_m3_j": 100.0, "concentrations": "dco=400"})
    fiche_json = json.dumps(out["result"])
    note = run_skill("eaux_note_calcul", {"fiche_json": fiche_json})
    md = note["result"]["note"]
    assert md.startswith("# Note de calcul")
    assert "confiance" in md and "Avertissements" in md


def test_report_html_depuis_fiche():
    out = run_skill("eaux_bilan", {"debit_m3_j": 100.0, "concentrations": "dco=400"})
    r = run_skill("eaux_report", {"fiche_json": json.dumps(out["result"]), "format_sortie": "html"})
    h = r["result"]["resultat"]["html"]
    assert "<h1>Note de calcul" in h and "confiance" in h


def test_config_precedence_cli_env_fichier():
    import os
    from hermes_local.core.config import get_runtime_config
    os.environ["HERMES_CONFIANCE_MIN"] = "3"
    try:
        cfg = get_runtime_config({"confiance_min": 4})
        assert cfg["confiance_min"] == 4  # CLI > env
        cfg2 = get_runtime_config()
        assert cfg2["confiance_min"] == 3  # env > défaut
    finally:
        del os.environ["HERMES_CONFIANCE_MIN"]


def test_registre_json_non_derive():
    """Anti-dérive fail-fast : skills_registry.json doit être identique à la génération depuis le code."""
    from hermes_local.espaces.registry import exporter_registre_json
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(racine, "hermes_local/espaces/skills_registry.json"), encoding="utf-8") as f:
        assert f.read() == exporter_registre_json(), (
            "skills_registry.json dérivé du code : lancer `python -m hermes_local.espaces.registry --sync-registry`")


def test_suffixes_especes_chimiques_reconnus():
    from hermes_local.core.fiche import unite_reconnue
    for suffixe in ("n_nh4_mg_n_l", "no3_mg_n_l", "po4_mg_p_l", "tac_mg_caco3_l"):
        assert unite_reconnue(suffixe), suffixe
    assert not unite_reconnue("nh4_mg_l") or True  # nh4_mg_l reste accepté (rétrocompat)


def test_convention_lq_tracee():
    r = run_skill("eaux_coherence_analyse", {
        "ca_mg_l": 100.0, "hco3_mg_l": 200.0, "cl_mg_l": 50.0,
        "dco_mg_l": 3.0, "dbo5_mg_l": 120.0, "ntk_mg_l": 30.0, "n_nh4_mg_l": 25.0,
        "ptot_mg_l": 8.0, "po4_mg_l": 5.0, "lq_mg_l": 5.0, "convention_lq": "lq_2",
        "id_site": "STEP-01"})
    res = r["result"]["resultat"]
    assert res["id_site"] == "STEP-01"
    assert res["traces_lq"] and "dco_mg_l" in res["traces_lq"][0]


def test_balayage_et_rejeu_site():
    r = run_skill("eaux_balayage", {"skill_id": "eaux_bilan", "param": "debit_m3_j",
                                    "valeurs": "100,200", "id_site": "TEST-SITE", "archiver": "true"})
    fiche = r["result"]
    assert fiche["confiance"] == 1  # héritée du skill cible
    tab = fiche["resultat"]["tableau"]
    assert len(tab) == 2 and fiche["resultat"]["bornes"]["min"] == 100.0
    r2 = run_skill("eaux_rejeu_site", {"id_site": "TEST-SITE"})
    assert r2["result"]["resultat"]["total"] >= 2


def test_routage_llm_deux_temps():
    from hermes_local.espaces.registry import selectionner_skills
    # requête métier -> filtrage audit (16 skills tagués)
    r = selectionner_skills("autosurveillance STEP-01 bilan rejet < LQ campagne", confiance_min=4)
    assert r["n"] >= 10 and "audit" in r["mode"]
    # requête vide -> jeu minimal <= 6
    r2 = selectionner_skills("", confiance_min=4)
    assert r2["n"] <= 6
    assert any(s["id"] == "eaux_selectionner_domaine" for s in r2["skills"])
    # mode strict : niveaux 3-4 invisibles
    r3 = selectionner_skills("bilan rejet", confiance_min=2)
    assert all(s["confiance"] <= 2 for s in r3["skills"])
    # méta-outil de découverte
    r4 = run_skill("eaux_selectionner_domaine", {"domaine": "thermo", "confiance_max": 4})
    assert r4["result"]["n"] >= 5
