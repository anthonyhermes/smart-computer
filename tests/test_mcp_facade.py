"""Tests de la façade MCP Patron A (hermes_local/interfaces/mcp_server.py).

Le paquet `mcp` est optionnel (import différé) : ces tests couvrent le cœur
déterministe (lister_skills_candidats / executer_skill_calcul) sans serveur.
"""
import json

import pytest

from hermes_local.interfaces.mcp_server import (
    MCPFacadeError,
    TOP_CANDIDATS,
    executer_skill_calcul,
    lister_skills_candidats,
)


def test_lister_par_intention_borne_a_5():
    r = lister_skills_candidats(intention="autosurveillance STEP bilan rejet < LQ campagne")
    assert r["n_retournes"] <= TOP_CANDIDATS
    assert r["n_total"] >= r["n_retournes"]
    assert all({"id", "domaine", "confiance", "description", "params"} <= set(s) for s in r["skills"])


def test_lister_par_domaine_exploitation():
    r = lister_skills_candidats(domaine="exploitation")
    ids = [s["id"] for s in r["skills"]]
    assert "eaux_nitrification" in ids
    assert all(s["domaine"] == "exploitation" for s in r["skills"])


def test_lister_confiance_max_filtre():
    r = lister_skills_candidats(intention="bilan rejet", confiance_max=2)
    assert all(s["confiance"] <= 2 for s in r["skills"])


def test_executer_skill_calcul_archive_et_audit():
    res = executer_skill_calcul(
        "eaux_bilan",
        parametres_json=json.dumps({"debit_m3_j": 100.0, "concentrations": "dco=400"}),
    )
    assert res["ok"] is True
    assert res["archivee_en_base"] is True
    fiche = res["fiche_calcul"]
    assert res["audit_id"] == fiche["id_fiche"]
    assert fiche["confiance"] == 1
    # la fiche est bien rejouable depuis la base SQLite
    from hermes_local.espaces.skills import run_skill
    rejoue = run_skill("eaux_rejouer", {"id_fiche": res["audit_id"]})
    assert rejoue["result"]["id_fiche"] == res["audit_id"]


def test_executer_refuse_skill_ecriture():
    with pytest.raises(MCPFacadeError):
        executer_skill_calcul("eaux_archiver", parametres_json='{"fiche_json": "{}"}')


def test_executer_params_invalides():
    with pytest.raises(MCPFacadeError):
        executer_skill_calcul("eaux_bilan", parametres_json="pas du json")
    with pytest.raises(MCPFacadeError):
        executer_skill_calcul("eaux_bilan", parametres_json='[1,2]')


def test_executer_sans_archivage():
    res = executer_skill_calcul("eaux_nitrification",
                                parametres_json=json.dumps({"debit_m3_j": 1000.0,
                                                            "n_nh4_in_mg_l": 40.0,
                                                            "n_nh4_out_mg_l": 2.0}),
                                archiver=False)
    assert res["ok"] is True
    assert res["archivee_en_base"] is False
    assert res["audit_id"]  # id_fiche de la fiche retournée (non archivée)


def test_creer_serveur_deux_meta_outils():
    from hermes_local.interfaces import mcp_server
    try:
        import mcp  # noqa: F401
    except ImportError:
        with pytest.raises(MCPFacadeError):
            mcp_server.creer_serveur()
    else:
        try:
            serveur = mcp_server.creer_serveur()
        except MCPFacadeError:
            pytest.skip("mcp installé mais API FastMCP/MCPServer indisponible")
        assert serveur is not None
