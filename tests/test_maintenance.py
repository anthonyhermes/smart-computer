"""Tests du domaine maintenance industrielle (C25, GMAO) : calculs déterministes 100 % local, stdlib uniquement."""

import argparse
import json
import math

import pytest

from hermes_local.espaces.maintenance import (MaintenanceError, lubrification_roulement,
                                              mtbf_mttr, plan_preventif,
                                              remplacement_preventif_optimal,
                                              structure_gmao, vibration, weibull)


# ---------------------------------------------------------------------------
# MTBF / MTTR / disponibilité
# ---------------------------------------------------------------------------

def test_mtbf_mttr_disponibilite_connus():
    res = mtbf_mttr(1000.0, 5, 20.0)
    assert res["mtbf"] == pytest.approx(200.0)
    assert res["mttr"] == pytest.approx(4.0)
    assert res["disponibilite_pct"] == pytest.approx(200.0 / 204.0 * 100.0, abs=1e-3)
    assert res["nb_pannes"] == 5


def test_mtbf_sans_reparation_disponibilite_100():
    res = mtbf_mttr(500.0, 2, 0.0)
    assert res["mtbf"] == pytest.approx(250.0)
    assert res["mttr"] == 0.0
    assert res["disponibilite_pct"] == pytest.approx(100.0)


def test_mtbf_zero_pannes_leve_erreur():
    with pytest.raises(MaintenanceError):
        mtbf_mttr(1000.0, 0, 10.0)


def test_mtbf_temps_negatif_leve_erreur():
    with pytest.raises(MaintenanceError):
        mtbf_mttr(-5.0, 2, 10.0)


# ---------------------------------------------------------------------------
# Weibull
# ---------------------------------------------------------------------------

def test_weibull_beta2_eta1000_t1000():
    res = weibull(2.0, 1000.0, 1000.0)
    # F(eta) = 1 - exp(-1) ≈ 0.632 (vie caractéristique)
    assert res["F_t"] == pytest.approx(1.0 - math.exp(-1.0), abs=1e-8)
    assert res["R_t"] == pytest.approx(math.exp(-1.0), abs=1e-8)
    assert res["f_t"] == pytest.approx(0.002 * math.exp(-1.0), abs=1e-9)
    # MTTF = eta x Gamma(1 + 1/beta) = 1000 x Gamma(1.5)
    assert res["mttf_h"] == pytest.approx(1000.0 * math.gamma(1.5), abs=1e-4)


def test_weibull_t_zero():
    res = weibull(2.0, 1000.0, 0.0)
    assert res["F_t"] == 0.0
    assert res["R_t"] == 1.0
    assert res["f_t"] == 0.0


def test_weibull_beta1_exponentielle():
    # beta = 1 : F(t) = 1 - exp(-t/eta), MTTF = eta
    res = weibull(1.0, 500.0, 500.0)
    assert res["F_t"] == pytest.approx(1.0 - math.exp(-1.0), abs=1e-8)
    assert res["mttf_h"] == pytest.approx(500.0, abs=1e-4)


def test_weibull_parametres_invalides():
    with pytest.raises(MaintenanceError):
        weibull(0.0, 1000.0, 10.0)
    with pytest.raises(MaintenanceError):
        weibull(2.0, 0.0, 10.0)
    with pytest.raises(MaintenanceError):
        weibull(2.0, 1000.0, -1.0)


# ---------------------------------------------------------------------------
# Remplacement préventif optimal
# ---------------------------------------------------------------------------

def test_preventif_optimal_cas_usure():
    # beta > 1 (usure) + préventif bon marché : optimum intérieur < horizon
    res = remplacement_preventif_optimal(10000.0, 1000.0, 2.5, 2000.0, 5000.0)
    assert 0 < res["age_optimal_h"] < 5000.0
    assert res["age_optimal_h"] == pytest.approx(709.15, abs=0.01)  # recherche déterministe
    assert res["cout_moyen"] > 0
    # meilleur que le laisser-faire (coût panne / MTTF)
    mttf = 2000.0 * math.gamma(1.0 + 1.0 / 2.5)
    assert res["cout_moyen"] < 10000.0 / mttf


def test_preventif_optimal_beta1_horizon():
    # beta = 1 (taux de panne constant, loi sans mémoire) : le préventif n'apporte rien
    res = remplacement_preventif_optimal(10000.0, 1000.0, 1.0, 2000.0, 5000.0)
    assert res["age_optimal_h"] == pytest.approx(5000.0, abs=1e-6)


def test_preventif_optimal_cout_preventif_plus_cher_horizon():
    # préventif plus cher qu'une panne : optimum = horizon (jamais préventif)
    res = remplacement_preventif_optimal(1000.0, 5000.0, 2.5, 2000.0, 5000.0)
    assert res["age_optimal_h"] == pytest.approx(5000.0, abs=1e-6)


def test_preventif_optimal_parametres_invalides():
    with pytest.raises(MaintenanceError):
        remplacement_preventif_optimal(0.0, 1000.0, 2.0, 1000.0, 5000.0)
    with pytest.raises(MaintenanceError):
        remplacement_preventif_optimal(1000.0, 100.0, 2.0, 1000.0, 0.0)


# ---------------------------------------------------------------------------
# Vibrations (ISO 10816-1)
# ---------------------------------------------------------------------------

def test_vibration_classe_II_4_5_zone_c():
    res = vibration("II", 4.5)
    assert res["zone"] == "C"
    assert res["classe"] == "II"
    assert "arrêt" not in res["conduite_a_tenir"].lower()
    assert res["seuils_mm_s"]["B/C"] == pytest.approx(2.8)


def test_vibration_zones_limites():
    assert vibration("I", 0.5)["zone"] == "A"
    assert vibration("I", 1.0)["zone"] == "B"
    assert vibration("II", 2.8)["zone"] == "C"    # seuil B/C atteint
    assert vibration("II", 7.1)["zone"] == "D"    # seuil C/D atteint
    assert vibration("III", 5.0)["zone"] == "C"
    assert vibration("IV", 20.0)["zone"] == "D"
    assert vibration("2", 4.5)["zone"] == "C"     # chiffre accepté


def test_vibration_classe_invalide():
    with pytest.raises(MaintenanceError):
        vibration("V", 1.0)
    with pytest.raises(MaintenanceError):
        vibration("II", -1.0)


# ---------------------------------------------------------------------------
# Lubrification de roulement
# ---------------------------------------------------------------------------

def test_lubrification_roulement_6208():
    # 6208 : D = 80 mm, B = 18 mm -> Q = 80 x 18 x 0.005 = 7.2 g
    res = lubrification_roulement(80.0, 18.0, 3000.0)
    assert res["quantite_g"] == pytest.approx(7.2)
    assert res["graisse"] == "lgmt2"
    assert res["intervalle_h"] == 4000  # 3000 tr/min


def test_lubrification_intervalle_selon_vitesse():
    assert lubrification_roulement(80.0, 18.0, 300.0)["intervalle_h"] == 16000
    assert lubrification_roulement(80.0, 18.0, 6000.0)["intervalle_h"] == 2000
    res = lubrification_roulement(50.0, 15.0, 1500.0, graisse="lghp2")
    assert res["quantite_g"] == pytest.approx(50.0 * 15.0 * 0.005)
    assert res["graisse"] == "lghp2"


def test_lubrification_parametres_invalides():
    with pytest.raises(MaintenanceError):
        lubrification_roulement(0.0, 18.0, 1000.0)
    with pytest.raises(MaintenanceError):
        lubrification_roulement(80.0, 18.0, -5.0)


# ---------------------------------------------------------------------------
# Plan préventif
# ---------------------------------------------------------------------------

def test_plan_preventif_echeances_triees():
    res = plan_preventif("P-01", [
        {"nom": "roulement", "duree_vie_h": 8000, "intervalle_h": 2000, "action": "remplacer"},
        {"nom": "joint", "duree_vie_h": 5000, "intervalle_h": 2500, "action": "contrôler"},
    ])
    assert res["equipement"] == "P-01"
    assert res["nb_echeances"] == 6
    assert [e["echeance_h"] for e in res["echeances"]] == [2000.0, 2500.0, 4000.0, 5000.0, 6000.0, 8000.0]
    assert res["prochaine_echeance"]["composant"] == "roulement"
    assert res["prochaine_echeance"]["echeance_h"] == pytest.approx(2000.0)


def test_plan_preventif_sans_echeance():
    res = plan_preventif("V-02", [{"nom": "capteur", "duree_vie_h": 0, "intervalle_h": 1000, "action": "test"}])
    assert res["echeances"] == []
    assert res["prochaine_echeance"] is None


def test_plan_preventif_intervalle_invalide():
    with pytest.raises(MaintenanceError):
        plan_preventif("P-01", [{"nom": "x", "duree_vie_h": 100, "intervalle_h": 0, "action": "a"}])
    with pytest.raises(MaintenanceError):
        plan_preventif("", [])


# ---------------------------------------------------------------------------
# Structure GMAO (ordre de travail)
# ---------------------------------------------------------------------------

def test_structure_gmao_champs_ot():
    res = structure_gmao("MOT-42")
    assert res["equipement_id"] == "MOT-42"
    assert res["type_objet"] == "ordre_de_travail"
    noms = {c["nom"]: c for c in res["champs"]}
    for attendu in ("equipement", "type", "symptomes", "causes", "remèdes", "pieces", "temps_h", "cout_eur"):
        assert attendu in noms, f"champ OT manquant : {attendu}"
    assert noms["type"]["valeurs"] == ["préventif", "correctif"]


def test_structure_gmao_id_vide():
    with pytest.raises(MaintenanceError):
        structure_gmao("  ")


# ---------------------------------------------------------------------------
# Skills du domaine
# ---------------------------------------------------------------------------

def test_skills_maintenance_niveaux_1_a_3():
    from hermes_local.espaces.maintenance_skills import SKILLS_MAINTENANCE
    ids = [s["id"] for s in SKILLS_MAINTENANCE]
    assert len(ids) == len(set(ids))  # ids uniques
    niveaux = {s["confiance"] for s in SKILLS_MAINTENANCE}
    assert niveaux == {1, 2, 3}
    for s in SKILLS_MAINTENANCE:
        assert s["fonction"] is not None and callable(s["fonction"])
        assert s["write"] is False
        assert isinstance(s["params"], dict) and s["params"]
    assert "maintenance_preventif_optimal" in ids
    assert next(s for s in SKILLS_MAINTENANCE if s["id"] == "maintenance_preventif_optimal")["confiance"] == 3
    assert next(s for s in SKILLS_MAINTENANCE if s["id"] == "maintenance_vibration")["confiance"] == 2


# ---------------------------------------------------------------------------
# CLI (module importable standalone, register(sub) sans câblage dans cli.py)
# ---------------------------------------------------------------------------

def _parser():
    from hermes_local import cli_maintenance
    parser = argparse.ArgumentParser(prog="hermes")
    sub = parser.add_subparsers(dest="commande", required=True)
    cli_maintenance.register(sub)
    return parser


def test_cli_module_importable_standalone():
    import hermes_local.cli_maintenance as m
    assert callable(m.register)
    assert callable(m.cmd_maintenance_mtbf)


def test_cli_mtbf_json(capsys):
    args = _parser().parse_args(["maintenance", "mtbf", "--fonctionnement", "1000",
                                 "--pannes", "5", "--reparation", "20", "--json"])
    rc = args.func(args)
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["mtbf"] == pytest.approx(200.0)
    assert out["mttr"] == pytest.approx(4.0)
    assert out["disponibilite_pct"] == pytest.approx(98.0392, abs=1e-3)


def test_cli_vibration_texte(capsys):
    args = _parser().parse_args(["maintenance", "vibration", "--classe", "II", "--vitesse", "4.5"])
    rc = args.func(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert "Zone vibratoire : C" in out


def test_cli_lubrification_6208(capsys):
    args = _parser().parse_args(["maintenance", "lubrification", "--diametre", "80",
                                 "--largeur", "18", "--vitesse", "3000", "--json"])
    rc = args.func(args)
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["quantite_g"] == pytest.approx(7.2)


def test_cli_weibull(capsys):
    args = _parser().parse_args(["maintenance", "weibull", "--beta", "2", "--eta", "1000",
                                 "--t", "1000", "--json"])
    rc = args.func(args)
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["F_t"] == pytest.approx(1.0 - math.exp(-1.0), abs=1e-8)


def test_cli_preventif(capsys):
    args = _parser().parse_args(["maintenance", "preventif", "--cout-panne", "10000",
                                 "--cout-preventif", "1000", "--beta", "2.5", "--eta", "2000",
                                 "--horizon", "5000", "--json"])
    rc = args.func(args)
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["age_optimal_h"] == pytest.approx(709.15, abs=0.01)
    assert out["cout_moyen_unite"] == "EUR/h"


def test_cli_plan(capsys):
    composants = json.dumps([
        {"nom": "roulement", "duree_vie_h": 8000, "intervalle_h": 2000, "action": "remplacer"},
        {"nom": "joint", "duree_vie_h": 5000, "intervalle_h": 2500, "action": "contrôler"},
    ])
    args = _parser().parse_args(["maintenance", "plan", "--equipement", "P-01",
                                 "--composants", composants, "--json"])
    rc = args.func(args)
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["nb_echeances"] == 6
    assert out["prochaine_echeance"]["echeance_h"] == pytest.approx(2000.0)


def test_cli_gmao(capsys):
    args = _parser().parse_args(["maintenance", "gmao", "--equipement-id", "MOT-42", "--json"])
    rc = args.func(args)
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["equipement_id"] == "MOT-42"
    assert any(c["nom"] == "type" for c in out["champs"])


def test_cli_erreur_retourne_1(capsys):
    args = _parser().parse_args(["maintenance", "mtbf", "--fonctionnement", "1000",
                                 "--pannes", "0", "--reparation", "20"])
    rc = args.func(args)
    assert rc == 1
    assert "Erreur" in capsys.readouterr().err
