"""Tests du domaine électricité industrielle (lot 9, chantier C23) : valeurs de référence déterministes.

Calculs 100 % local (stdlib), aucun appel LLM. Références :
- moteur 10 kW, 400 V tri, cosφ=0.85, η=0.9 -> I_n ≈ 18,87 A (plage 18-19 A) ;
- chute 5 m, 2,5 mm2, 16 A, mono 230 V, cosφ=1 -> ΔU = 2·0,0225·5·16/2,5 = 1,44 V exact ;
- section min 7,5 kW sur 50 m, mono 230 V, cosφ=0,8, chute max 5 % -> 10 mm2 selon la table.
"""

import argparse
import importlib
import json

import pytest

from hermes_local.espaces import electricite as el
from hermes_local.espaces.electricite import ElectriciteError


# ---------------------------------------------------------------- table des sections

def test_table_sections_valeurs_usuelles():
    assert el.TABLE_SECTIONS[1.5] == {"perfore": 22.0, "enterre": 26.0}
    assert el.TABLE_SECTIONS[10.0] == {"perfore": 70.0, "enterre": 80.0}
    assert el.TABLE_SECTIONS[240.0]["perfore"] == 514.0
    # sections triées de 1,5 à 240 mm2
    assert sorted(el.TABLE_SECTIONS)[0] == 1.5
    assert sorted(el.TABLE_SECTIONS)[-1] == 240.0


def test_intensite_admissible_modes():
    assert el.intensite_admissible(2.5, "perfore") == 30.0
    assert el.intensite_admissible(2.5, "enterre") == 36.0
    with pytest.raises(ElectriciteError):
        el.intensite_admissible(2.5, "inconnu")
    with pytest.raises(ElectriciteError):
        el.intensite_admissible(3.0)  # section non standard


# ---------------------------------------------------------------- chute de tension

def test_chute_tension_mono_exact():
    # ΔU = 2·ρ·L·I/S = 2·0,0225·5·16/2,5 = 1,44 V (cosφ=1 -> terme réactif nul)
    res = el.chute_tension(2.5, 5.0, 16.0, triphase=False, cosphi=1.0)
    assert res["delta_u_v"] == pytest.approx(1.44, abs=1e-3)
    assert res["delta_u_pct"] == pytest.approx(100.0 * 1.44 / 230.0, abs=1e-3)
    assert res["tension_reference_v"] == 230.0
    assert res["triphase"] is False


def test_chute_tension_triphase_cosphi():
    # ΔU = √3·I·L·(ρ/S·cosφ + X·sinφ), ρ=0,0225, X=0,00008, cosφ=0,8, sinφ=0,6
    res = el.chute_tension(10.0, 50.0, 20.0, triphase=True, cosphi=0.8)
    attendu = 3 ** 0.5 * 20.0 * 50.0 * (0.0225 / 10.0 * 0.8 + 0.00008 * 0.6)
    assert res["delta_u_v"] == pytest.approx(attendu, abs=1e-3)
    assert res["delta_u_pct"] == pytest.approx(100.0 * attendu / 400.0, abs=1e-3)


def test_chute_tension_aluminium_superieure():
    cu = el.chute_tension(10.0, 50.0, 20.0, cuivre=True, triphase=True)
    al = el.chute_tension(10.0, 50.0, 20.0, cuivre=False, triphase=True)
    assert al["delta_u_v"] > cu["delta_u_v"]
    assert al["materiau"] == "aluminium"


def test_chute_tension_erreurs():
    with pytest.raises(ElectriciteError):
        el.chute_tension(2.5, 5.0, 16.0, cosphi=0.0)
    with pytest.raises(ElectriciteError):
        el.chute_tension(-1.0, 5.0, 16.0)


# ---------------------------------------------------------------- section minimale

def test_section_minimale_7_5kw_50m_chute5pct_mono():
    # 7,5 kW, mono 230 V, 50 m, cosφ=0,8, chute max 5 % -> 10 mm2 attendu
    res = el.section_minimale(7500.0, 230.0, 50.0, cosphi=0.8, chute_max_pct=5.0,
                              triphase=False)
    assert res["section_mm2"] == 10.0
    # I = 7500 / (230·0,8) = 40,76 A ; 6 mm2 (51 A) passerait en ampacité mais pas en chute
    assert res["courant_a"] == pytest.approx(7500.0 / (230.0 * 0.8), abs=1e-2)
    assert res["chute_tension_v"] <= 0.05 * 230.0
    assert res["intensite_admissible_a"] == 70.0
    assert res["section_min_theorique_mm2"] == pytest.approx(6.49, abs=0.05)


def test_section_minimale_triphase_petite_section():
    # 7,5 kW tri 400 V cosφ=0,8 sur 50 m, chute 5 % : chute peu contraignante -> 1,5 mm2
    res = el.section_minimale(7500.0, 400.0, 50.0, cosphi=0.8, chute_max_pct=5.0,
                              triphase=True)
    assert res["section_mm2"] == 1.5
    assert res["courant_a"] == pytest.approx(7500.0 / (3 ** 0.5 * 400.0 * 0.8), abs=1e-2)


def test_section_minimale_mode_enterre():
    # en pose enterrée, l'ampacité est plus élevée : 6 mm2 (60 A) suffit ici
    res = el.section_minimale(7500.0, 230.0, 50.0, cosphi=0.8, chute_max_pct=5.0,
                              triphase=False, mode_pose="enterre")
    assert res["section_mm2"] == 10.0  # la chute de tension (6,49 mm2 théorique) domine
    res2 = el.section_minimale(2000.0, 230.0, 20.0, cosphi=1.0, chute_max_pct=5.0,
                               triphase=False, mode_pose="enterre")
    # I = 8,7 A ; chute sur 20 m à 1,5 mm2 : 2·8,7·20·0,0225/1,5 = 5,22 V > 11,5 ? non -> 1,5 mm2
    assert res2["section_mm2"] == 1.5


def test_section_minimale_erreurs():
    with pytest.raises(ElectriciteError):
        el.section_minimale(7500.0, 230.0, 50.0, chute_max_pct=0.0)
    with pytest.raises(ElectriciteError):
        el.section_minimale(7500.0, 230.0, 50.0, mode_pose="inconnu")
    # chute max absurde avec réactance : aucune section ne convient
    with pytest.raises(ElectriciteError):
        el.section_minimale(100000.0, 230.0, 500.0, cosphi=0.1, chute_max_pct=0.01)


# ---------------------------------------------------------------- disjoncteur

def test_disjoncteur_moteur_10kw():
    res = el.disjoncteur(18.87, "moteur", 10.0)
    assert res["calibre_In_a"] == 20
    assert res["courbe"] == "D"
    assert res["Icu_min_ka"] == pytest.approx(10.0)
    assert res["Icu_standard_conseille_ka"] == 10.0


def test_disjoncteur_chauffage_et_eclairage():
    assert el.disjoncteur(12.0, "chauffage", 6.0)["courbe"] == "C"
    assert el.disjoncteur(12.0, "chauffage", 6.0)["calibre_In_a"] == 16
    assert el.disjoncteur(8.0, "eclairage", 3.0)["courbe"] == "B"
    assert el.disjoncteur(8.0, "eclairage", 3.0)["calibre_In_a"] == 10
    assert el.disjoncteur(8.0, "eclairage", 3.0)["Icu_min_ka"] == pytest.approx(3.0)


def test_disjoncteur_erreurs():
    with pytest.raises(ElectriciteError):
        el.disjoncteur(10.0, "reacteur_inconnu", 6.0)
    with pytest.raises(ElectriciteError):
        el.disjoncteur(-5.0, "moteur", 6.0)
    with pytest.raises(ElectriciteError):
        el.disjoncteur(10.0, "moteur", 0.0)
    with pytest.raises(ElectriciteError):
        el.disjoncteur(1000.0, "moteur", 6.0)  # hors calibres standard


# ---------------------------------------------------------------- moteur

def test_moteur_10kw_400v_triphase():
    # P_abs = 10000/0,9 = 11111,11 W ; I_n = P_abs/(√3·400·0,85) ≈ 18,87 A (plage 18-19 A)
    res = el.moteur(10.0)
    assert 18.0 < res["I_n_a"] < 19.0
    assert res["I_n_a"] == pytest.approx(10000.0 / 0.9 / (3 ** 0.5 * 400.0 * 0.85), abs=1e-2)
    assert res["P_absorbee_w"] == pytest.approx(11111.11, abs=0.01)
    assert res["I_demarrage_direct_a"] == pytest.approx(6.0 * res["I_n_a"], abs=0.01)
    assert res["I_demarrage_plage_a"][0] == pytest.approx(5.0 * res["I_n_a"], abs=0.01)
    assert res["I_demarrage_plage_a"][1] == pytest.approx(7.0 * res["I_n_a"], abs=0.01)
    assert res["etoile_triangle_possible"] is True


def test_moteur_monophase():
    # 2,2 kW, 230 V, η=1, cosφ=1 -> I_n = 2200/230 ≈ 9,57 A ; pas d'étoile-triangle en mono
    res = el.moteur(2.2, tension_v=230.0, rendement=1.0, cosphi=1.0, triphase=False)
    assert res["I_n_a"] == pytest.approx(2200.0 / 230.0, abs=1e-2)
    assert res["etoile_triangle_possible"] is False


def test_moteur_erreurs():
    with pytest.raises(ElectriciteError):
        el.moteur(10.0, rendement=1.5)
    with pytest.raises(ElectriciteError):
        el.moteur(-1.0)


# ---------------------------------------------------------------- court-circuit

def test_court_circuit_5ka():
    res = el.court_circuit(230.0, 0.046)
    assert res["icc_a"] == pytest.approx(5000.0, abs=0.5)
    assert res["icc_ka"] == pytest.approx(5.0, abs=1e-3)


def test_court_circuit_erreurs():
    with pytest.raises(ElectriciteError):
        el.court_circuit(230.0, 0.0)


# ---------------------------------------------------------------- régimes de neutre

def test_regime_neutre_tt():
    res = el.regime_neutre("tt")  # insensible à la casse
    assert res["regime"] == "TT"
    assert "30 mA" in res["protection_differentiel"]


def test_regime_neutre_tn_s_et_it():
    tn = el.regime_neutre("TN-S")
    assert "séparé" in tn["description"]
    it = el.regime_neutre("IT")
    assert "isolement" in it["protection_differentiel"].lower()
    with pytest.raises(ElectriciteError):
        el.regime_neutre("XX")


# ---------------------------------------------------------------- indices IP / IK

def test_indice_protection_locaux():
    assert el.indice_protection("sec")["ip_min"] == "IP20"
    assert el.indice_protection("humide")["ip_min"] == "IP44"
    assert el.indice_protection("exterieur")["ip_min"] == "IP65"
    assert el.indice_protection("poussiereux")["ik_min"] == "IK08"
    with pytest.raises(ElectriciteError):
        el.indice_protection("spatial")


# ---------------------------------------------------------------- batterie

def test_batterie_100w_8h_12v():
    # C = P·t / (U·η·DoD) = 100·8 / (12·0,9·0,8) = 800/8,64 ≈ 92,59 Ah
    res = el.batterie(8.0, 100.0, rendement=0.9, dod=0.8, tension_v=12.0)
    assert res["capacite_ah"] == pytest.approx(800.0 / 8.64, abs=0.01)
    assert res["energie_utile_wh"] == pytest.approx(800.0)


def test_batterie_erreurs():
    with pytest.raises(ElectriciteError):
        el.batterie(8.0, 100.0, dod=1.5)
    with pytest.raises(ElectriciteError):
        el.batterie(0.0, 100.0)


# ---------------------------------------------------------------- sérialisation JSON

def test_resultats_json_serialisables():
    resultats = [
        el.chute_tension(2.5, 5.0, 16.0, triphase=False),
        el.section_minimale(7500.0, 230.0, 50.0, cosphi=0.8, chute_max_pct=5.0),
        el.disjoncteur(18.87, "moteur", 10.0),
        el.moteur(10.0),
        el.court_circuit(230.0, 0.046),
        el.regime_neutre("TT"),
        el.indice_protection("humide"),
        el.batterie(8.0, 100.0),
    ]
    for res in resultats:
        json.dumps(res, ensure_ascii=False)


# ---------------------------------------------------------------- skills

def test_skills_electricite_coherents():
    from hermes_local.espaces.electricite_skills import SKILLS_ELECTRICITE
    ids = [s["id"] for s in SKILLS_ELECTRICITE]
    assert len(ids) == len(set(ids)), "ids de skills en double"
    for s in SKILLS_ELECTRICITE:
        assert s["id"].startswith("electricite_")
        assert s["confiance"] == 3, "dimensionnement préliminaire = confiance 3"
        assert s["write"] is False
        assert isinstance(s["params"], dict) and s["params"]
        module_path, fn = s["fonction"].rsplit(".", 1)
        module = importlib.import_module(module_path)
        assert callable(getattr(module, fn)), f"fonction introuvable : {s['fonction']}"


# ---------------------------------------------------------------- CLI (sans câblage dans cli.py)

def _parser_avec_electricite():
    import hermes_local.cli_electricite as cli_el
    parser = argparse.ArgumentParser(prog="hermes")
    sub = parser.add_subparsers(dest="commande", required=True)
    cli_el.register(sub)
    return parser


def _run_cli(capsys, argv):
    parser = _parser_avec_electricite()
    args = parser.parse_args(argv)
    rc = args.func(args)
    out = capsys.readouterr()
    return rc, out


def test_cli_import_sans_cablage():
    import hermes_local.cli_electricite  # noqa: F401 — doit s'importer sans erreur


def test_cli_moteur_json(capsys):
    rc, out = _run_cli(capsys, ["electricite", "moteur", "--puissance-kw", "10", "--json"])
    assert rc == 0
    res = json.loads(out.out)
    assert 18.0 < res["I_n_a"] < 19.0
    assert res["etoile_triangle_possible"] is True


def test_cli_section_json(capsys):
    rc, out = _run_cli(capsys, ["electricite", "section", "--puissance", "7500",
                                "--longueur", "50", "--cosphi", "0.8", "--chute-max", "5",
                                "--json"])
    assert rc == 0
    res = json.loads(out.out)
    assert res["section_mm2"] == 10.0
    assert res["courant_a"] == pytest.approx(40.76, abs=0.01)


def test_cli_chute_json(capsys):
    rc, out = _run_cli(capsys, ["electricite", "chute", "--section", "2.5", "--longueur", "5",
                                "--intensite", "16", "--mono", "--json"])
    assert rc == 0
    res = json.loads(out.out)
    assert res["delta_u_v"] == pytest.approx(1.44, abs=1e-3)


def test_cli_disjoncteur_json(capsys):
    rc, out = _run_cli(capsys, ["electricite", "disjoncteur", "--intensite", "18.87",
                                "--type", "moteur", "--icc-ka", "10", "--json"])
    assert rc == 0
    res = json.loads(out.out)
    assert res["calibre_In_a"] == 20
    assert res["courbe"] == "D"


def test_cli_neutre_ip_batterie_icc_json(capsys):
    rc, out = _run_cli(capsys, ["electricite", "neutre", "--regime", "TT", "--json"])
    assert rc == 0 and json.loads(out.out)["regime"] == "TT"
    rc, out = _run_cli(capsys, ["electricite", "ip", "--local", "humide", "--json"])
    assert rc == 0 and json.loads(out.out)["ip_min"] == "IP44"
    rc, out = _run_cli(capsys, ["electricite", "batterie", "--autonomie-h", "8",
                                "--puissance-w", "100", "--json"])
    assert rc == 0 and json.loads(out.out)["capacite_ah"] == pytest.approx(92.59, abs=0.01)
    rc, out = _run_cli(capsys, ["electricite", "icc", "--tension", "230", "--impedance", "0.046",
                                "--json"])
    assert rc == 0 and json.loads(out.out)["icc_ka"] == pytest.approx(5.0, abs=1e-3)


def test_cli_mode_texte_et_erreur(capsys):
    # mode texte (sans --json) : rc 0, sortie lisible
    rc, out = _run_cli(capsys, ["electricite", "moteur", "--puissance-kw", "10"])
    assert rc == 0
    assert "Courant nominal" in out.out
    # erreur de saisie -> rc 1 + message sur stderr
    rc, out = _run_cli(capsys, ["electricite", "chute", "--section", "2.5", "--longueur", "5",
                                "--intensite", "16", "--cosphi", "0"])
    assert rc == 1
    assert "Erreur" in out.err
