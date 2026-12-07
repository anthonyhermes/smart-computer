"""Tests du domaine électromécanique (C26, lot 9) : calculs déterministes 100 % local.

Valeurs de référence du périmètre :
  - P hyd 100 m3/h / 50 m -> 13.6 kW ; arbre à eta 0.7 -> 19.4 kW -> moteur 22 kW ;
  - NPSH disponible sur calcul connu ; similitude N x2 -> H x4 ;
  - réducteur i=20, eta=0.95, C_in=50 N.m -> C_out = 950 N.m.
"""

import argparse
import json

import pytest

from hermes_local.espaces import electromecanique as em
from hermes_local.espaces.electromecanique import ElectromecaniqueError


# ---------------------------------------------------------------------------
# Pompe
# ---------------------------------------------------------------------------

def test_puissance_hydraulique_reference():
    # rho*g*Q*H / 3600 / 1000 = 1000*9.81*100*50/3.6e6 = 13.625 kW
    assert em.puissance_hydraulique(100.0, 50.0) == pytest.approx(13.625, abs=1e-9)
    assert em.puissance_hydraulique(100.0, 50.0) == pytest.approx(13.6, abs=0.05)


def test_puissance_arbre_reference():
    p_arbre = em.puissance_arbre(100.0, 50.0, 0.7)
    assert p_arbre == pytest.approx(13.625 / 0.7, rel=1e-12)
    assert p_arbre == pytest.approx(19.4, abs=0.07)  # 19.464 (tronqué à 19.4 dans le périmètre)


def test_puissance_moteur_gamme_normalisee():
    res = em.puissance_moteur(100.0, 50.0, 0.7)
    assert res["puissance_hydraulique_kw"] == pytest.approx(13.625, abs=1e-9)
    assert res["puissance_arbre_kw"] == pytest.approx(19.464, abs=1e-3)
    assert res["moteur_kw"] == 22.0  # plus petite valeur de gamme IEC >= puissance mini
    assert res["moteur_kw"] in em.GAMME_MOTEURS_KW
    assert res["marge_disponible_pct"] == pytest.approx((22.0 / res["puissance_arbre_kw"] - 1) * 100)


def test_puissance_moteur_rendement_faible_domine():
    # eta = 0.5 : P_arbre = 27.25 kW > P_hyd*1.15 = 15.67 kW -> moteur 30 kW
    res = em.puissance_moteur(100.0, 50.0, 0.5)
    assert res["puissance_min_kw"] == pytest.approx(27.25)
    assert res["moteur_kw"] == 30.0


def test_puissance_moteur_marge_sur_hydraulique():
    # eta = 1.0 : P_arbre = 13.625 < P_hyd*1.15 = 15.669 -> la marge domine -> 18.5 kW
    res = em.puissance_moteur(100.0, 50.0, 1.0, marge_pct=15.0)
    assert res["puissance_min_kw"] == pytest.approx(13.625 * 1.15)
    assert res["moteur_kw"] == 18.5


def test_puissance_hydraulique_invalide():
    with pytest.raises(ElectromecaniqueError):
        em.puissance_hydraulique(-5.0, 50.0)
    with pytest.raises(ElectromecaniqueError):
        em.puissance_arbre(100.0, 50.0, 1.5)  # rendement > 1


# ---------------------------------------------------------------------------
# NPSH
# ---------------------------------------------------------------------------

def test_npsh_disponible_calcul_connu():
    # 10.33 - 2 - 1 - 0.24 = 7.09 mCE
    dispo = em.npsh_disponible(10.33, 2.0, 1.0, 0.24)
    assert dispo == pytest.approx(7.09, abs=1e-9)


def test_npsh_evaluation_marge_ok():
    ev = em.npsh_evaluation(7.09, 3.5)
    assert ev["marge_m"] == pytest.approx(3.59, abs=1e-9)
    assert ev["marge_ok"] is True


def test_npsh_evaluation_cavitation():
    ev = em.npsh_evaluation(3.6, 3.5)  # marge 0.1 m < sécurité 0.5 m
    assert ev["marge_ok"] is False
    ev2 = em.npsh_evaluation(3.0, 3.5, marge_securite_m=0.0)
    assert ev2["marge_ok"] is False  # NPSH dispo < NPSH requis


# ---------------------------------------------------------------------------
# Point de fonctionnement
# ---------------------------------------------------------------------------

def test_point_fonctionnement_intersection_connue():
    # Pompe H = 40 - 0.1 Q ; réseau H = 10 + 0.004 Q^2 -> Q* = 75 m3/h, H* = 32.5 m
    res = em.point_fonctionnement([(0.0, 40.0), (100.0, 30.0)], h0_m=10.0, k_reseau=0.004)
    assert res["debit_m3_h"] == pytest.approx(75.0, abs=1e-6)
    assert res["hmt_m"] == pytest.approx(32.5, abs=1e-6)


def test_point_fonctionnement_courbe_non_triee_et_multi_segments():
    courbe = [(150.0, 20.0), (0.0, 50.0), (50.0, 45.0), (100.0, 35.0)]  # non triée
    res = em.point_fonctionnement(courbe, h0_m=20.0, k_reseau=0.002)
    # réseau : H = 20 + 0.002 Q^2 ; à Q=100 : 40 > 35 ; à Q=50 : 25 < 45 -> croisement entre 50 et 100
    q, h = res["debit_m3_h"], res["hmt_m"]
    assert 50.0 < q < 100.0
    # cohérence : le point est sur les deux courbes
    assert h == pytest.approx(20.0 + 0.002 * q * q, rel=1e-9)


def test_point_fonctionnement_sans_intersection():
    with pytest.raises(ElectromecaniqueError):
        em.point_fonctionnement([(0.0, 10.0), (100.0, 5.0)], h0_m=50.0, k_reseau=0.001)


def test_point_fonctionnement_courbe_trop_courte():
    with pytest.raises(ElectromecaniqueError):
        em.point_fonctionnement([(0.0, 10.0)], h0_m=0.0, k_reseau=0.1)


# ---------------------------------------------------------------------------
# Lois de similitude
# ---------------------------------------------------------------------------

def test_similitude_vitesse_x2():
    res = em.similitude_vitesse(100.0, 50.0, 13.625, 1450.0, 2900.0)
    assert res["q2_m3_h"] == pytest.approx(200.0)
    assert res["h2_m"] == pytest.approx(50.0 * 4)  # H x4 quand N x2
    assert res["p2_kw"] == pytest.approx(13.625 * 8)  # P x8


def test_similitude_vitesse_divisee():
    res = em.similitude_vitesse(100.0, 50.0, 13.625, 2900.0, 1450.0)
    assert res["q2_m3_h"] == pytest.approx(50.0)
    assert res["h2_m"] == pytest.approx(12.5)
    assert res["p2_kw"] == pytest.approx(13.625 / 8)


def test_similitude_diametre():
    res = em.similitude_diametre(100.0, 50.0, 13.625, 200.0, 100.0)
    assert res["q2_m3_h"] == pytest.approx(50.0)       # Q ∝ D
    assert res["h2_m"] == pytest.approx(12.5)           # H ∝ D^2
    assert res["p2_kw"] == pytest.approx(13.625 / 8)    # P ∝ D^3


# ---------------------------------------------------------------------------
# Ventilateur
# ---------------------------------------------------------------------------

def test_puissance_ventilateur():
    # 10000 m3/h, 1500 Pa, eta 0.65 -> 10000*1500/3.6e6/0.65 = 6.4103 kW
    p = em.puissance_ventilateur(10000.0, 1500.0, 0.65)
    assert p == pytest.approx(10000.0 * 1500.0 / 3_600_000.0 / 0.65, rel=1e-12)
    assert p == pytest.approx(6.41, abs=0.01)


def test_rendement_ventilateur_inverse():
    p = em.puissance_ventilateur(10000.0, 1500.0, 0.65)
    assert em.rendement_ventilateur(p, 10000.0, 1500.0) == pytest.approx(0.65, rel=1e-12)


# ---------------------------------------------------------------------------
# Réducteur
# ---------------------------------------------------------------------------

def test_reducteur_reference():
    # i = 20, eta = 0.95, C_in = 50 N.m -> C_out = 950 N.m
    res = em.dimensionner_reducteur(1500.0, 75.0, 50.0, 0.95)
    assert res["rapport_i"] == pytest.approx(20.0)
    assert res["couple_sortie_nm"] == pytest.approx(950.0)
    # P_out = C_out * omega_out = 950 * 2*pi*75/60 / 1000 = 7.461 kW
    assert res["puissance_sortie_kw"] == pytest.approx(950.0 * (2 * 3.141592653589793 * 75.0 / 60.0) / 1000.0,
                                                        rel=1e-9)


def test_rapport_reducteur_et_couple():
    assert em.rapport_reducteur(1500.0, 75.0) == pytest.approx(20.0)
    res = em.couple_sortie_reducteur(50.0, 20.0, 0.95)
    assert res["couple_sortie_nm"] == pytest.approx(950.0)


def test_reducteur_invalide():
    with pytest.raises(ElectromecaniqueError):
        em.dimensionner_reducteur(0.0, 75.0, 50.0, 0.95)
    with pytest.raises(ElectromecaniqueError):
        em.couple_sortie_reducteur(50.0, 20.0, 1.2)  # rendement > 1


# ---------------------------------------------------------------------------
# Moteur
# ---------------------------------------------------------------------------

def test_courant_nominal():
    # I = 15000 / (sqrt(3)*400*0.9*0.85) = 28.30 A
    i_n = em.courant_nominal(15.0, 400.0, 0.9, 0.85)
    assert i_n == pytest.approx(15000.0 / (3 ** 0.5 * 400.0 * 0.9 * 0.85), rel=1e-12)
    assert i_n == pytest.approx(28.30, abs=0.01)


def test_courant_demarrage_direct_5_a_7():
    dem = em.courant_demarrage_direct(28.30)
    assert dem["demarrage_min_a"] == pytest.approx(5 * 28.30)
    assert dem["demarrage_max_a"] == pytest.approx(7 * 28.30)
    assert dem["demarrage_moyen_a"] == pytest.approx(6 * 28.30)


def test_demarrage_modes():
    # limite 250 A : I_d max = 198.1 A <= 250 -> direct
    m1 = em.demarrage_etoile_triangle(15.0, 400.0, 0.9, 0.85, 250.0)
    assert m1["mode_retenu"] == "direct"
    # limite 150 A : direct insuffisant, étoile = 198.1/3 = 66.0 <= 150 -> étoile-triangle
    m2 = em.demarrage_etoile_triangle(15.0, 400.0, 0.9, 0.85, 150.0)
    assert m2["mode_retenu"] == "etoile-triangle"
    assert m2["demarrage_etoile_max_a"] == pytest.approx(m2["demarrage_direct_max_a"] / 3.0)
    # limite 50 A : même en étoile 66.0 > 50 -> démarreur progressif
    m3 = em.demarrage_etoile_triangle(15.0, 400.0, 0.9, 0.85, 50.0)
    assert m3["mode_retenu"] == "demarreur_progressif_requis"


def test_section_cable_triphase():
    # S = sqrt(3)*0.0225*100*28.30/12 = 9.19 mm2 -> section normalisée 10 mm2
    res = em.section_cable_triphase(28.30, 100.0, 3.0, 400.0)
    assert res["section_calculee_mm2"] == pytest.approx(3 ** 0.5 * 0.0225 * 100.0 * 28.30 / 12.0, rel=1e-9)
    assert res["section_retenue_mm2"] == 10.0
    assert res["section_retenue_mm2"] in em.GAMME_SECTIONS_MM2
    assert res["chute_tension_reelle_pct"] <= 3.0 + 1e-9


# ---------------------------------------------------------------------------
# Accouplement
# ---------------------------------------------------------------------------

def test_couple_transmissible():
    assert em.couple_transmissible_accouplement(50.0, 1.5) == pytest.approx(75.0)
    assert em.couple_transmissible_accouplement(50.0) == pytest.approx(75.0)  # défaut 1.5


def test_desalignement_max():
    radial = em.desalignement_max(50.0, "radial")
    assert radial["desalignement_max"] == 0.08 and radial["unite"] == "mm"
    ang = em.desalignement_max(50.0, "angulaire")
    assert ang["desalignement_max"] == 0.8 and ang["unite"] == "mrad"
    gros = em.desalignement_max(200.0, "radial")
    assert gros["desalignement_max"] == 0.20
    with pytest.raises(ElectromecaniqueError):
        em.desalignement_max(50.0, "axial")


# ---------------------------------------------------------------------------
# Résultats JSON-sérialisables
# ---------------------------------------------------------------------------

def test_resultats_json_serialisables():
    json.dumps(em.puissance_moteur(100.0, 50.0, 0.7))
    json.dumps(em.npsh_evaluation(7.09, 3.5))
    json.dumps(em.point_fonctionnement([(0.0, 40.0), (100.0, 30.0)], 10.0, 0.004))
    json.dumps(em.dimensionner_reducteur(1500.0, 75.0, 50.0, 0.95))
    json.dumps(em.demarrage_etoile_triangle(15.0, 400.0, 0.9, 0.85, 150.0))
    json.dumps(em.section_cable_triphase(28.3, 100.0))


# ---------------------------------------------------------------------------
# CLI (module importable sans être câblé dans cli.py)
# ---------------------------------------------------------------------------

def _parser():
    import hermes_local.cli_electromecanique as cli_em
    parser = argparse.ArgumentParser(prog="hermes")
    sub = parser.add_subparsers(dest="cmd", required=True)
    cli_em.register(sub)
    return parser, cli_em


def _run(parser, cli_em, argv, capsys):
    args = parser.parse_args(argv)
    rc = args.func(args)
    out = capsys.readouterr()
    return rc, out


def test_cli_register_et_pompe_json(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em,
                   ["electromec", "pompe", "--debit", "100", "--hmt", "50",
                    "--rendement", "0.7", "--json"], capsys)
    assert rc == 0
    res = json.loads(out.out)
    assert res["puissance_hydraulique_kw"] == pytest.approx(13.625, abs=1e-9)
    assert res["puissance_arbre_kw"] == pytest.approx(19.464, abs=1e-3)
    assert res["moteur"]["moteur_kw"] == 22.0


def test_cli_pompe_texte(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em, ["electromec", "pompe", "--debit", "100", "--hmt", "50"], capsys)
    assert rc == 0
    assert "13.6250 kW" in out.out


def test_cli_npsh(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em,
                   ["electromec", "npsh", "--patm", "10.33", "--aspiration", "2",
                    "--pertes", "1", "--pvapeur", "0.24", "--npsh-requis", "3.5", "--json"], capsys)
    assert rc == 0
    res = json.loads(out.out)
    assert res["npsh_disponible_m"] == pytest.approx(7.09, abs=1e-9)
    assert res["evaluation"]["marge_ok"] is True


def test_cli_point_fonctionnement(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em,
                   ["electromec", "point-fonctionnement", "--courbe-pompe", "0:40,100:30",
                    "--h0", "10", "--k", "0.004", "--json"], capsys)
    assert rc == 0
    res = json.loads(out.out)
    assert res["debit_m3_h"] == pytest.approx(75.0, abs=1e-6)
    assert res["hmt_m"] == pytest.approx(32.5, abs=1e-6)


def test_cli_similitude_vitesse(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em,
                   ["electromec", "similitude", "--q1", "100", "--h1", "50", "--p1", "13.625",
                    "--n1", "1450", "--n2", "2900", "--json"], capsys)
    assert rc == 0
    res = json.loads(out.out)
    assert res["mode"] == "vitesse"
    assert res["h2_m"] == pytest.approx(200.0)  # H x4


def test_cli_similitude_mode_ambigu(capsys):
    parser, cli_em = _parser()
    rc, _ = _run(parser, cli_em,
                 ["electromec", "similitude", "--q1", "100", "--h1", "50", "--p1", "10"], capsys)
    assert rc == 1  # ni n2 ni d2 -> erreur d'usage


def test_cli_reducteur_reference(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em,
                   ["electromec", "reducteur", "--n-in", "1500", "--n-out", "75",
                    "--couple-in", "50", "--rendement", "0.95", "--json"], capsys)
    assert rc == 0
    res = json.loads(out.out)
    assert res["rapport_i"] == pytest.approx(20.0)
    assert res["couple_sortie_nm"] == pytest.approx(950.0)


def test_cli_moteur(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em,
                   ["electromec", "moteur", "--puissance", "15", "--tension", "400",
                    "--rendement", "0.9", "--cos-phi", "0.85",
                    "--limite-demarrage", "150", "--longueur", "100", "--json"], capsys)
    assert rc == 0
    res = json.loads(out.out)
    assert res["courant_nominal_a"] == pytest.approx(28.30, abs=0.01)
    assert res["demarrage"]["mode_retenu"] == "etoile-triangle"
    assert res["cable"]["section_retenue_mm2"] == 10.0


def test_cli_ventilateur_et_accouplement(capsys):
    parser, cli_em = _parser()
    rc, out = _run(parser, cli_em,
                   ["electromec", "ventilateur", "--debit", "10000", "--pression", "1500",
                    "--rendement", "0.65", "--json"], capsys)
    assert rc == 0
    assert json.loads(out.out)["puissance_arbre_kw"] == pytest.approx(6.41, abs=0.01)
    rc, out = _run(parser, cli_em,
                   ["electromec", "accouplement", "--couple-moteur", "50",
                    "--diametre-arbre", "50", "--json"], capsys)
    assert rc == 0
    res = json.loads(out.out)
    assert res["couple_transmissible_nm"] == pytest.approx(75.0)
    assert res["desalignement"]["desalignement_max"] == 0.08


# ---------------------------------------------------------------------------
# Skills (SKILLS_ELECTROMECANIQUE)
# ---------------------------------------------------------------------------

def test_skills_liste_et_contrat():
    from hermes_local.espaces.electromecanique_skills import SKILLS_ELECTROMECANIQUE
    assert len(SKILLS_ELECTROMECANIQUE) >= 8
    ids = set()
    for s in SKILLS_ELECTROMECANIQUE:
        for champ in ("id", "description", "params", "write", "confiance", "handler"):
            assert champ in s, f"champ {champ} absent de {s.get('id')}"
        assert isinstance(s["params"], dict)
        assert isinstance(s["write"], bool) and s["write"] is False
        assert isinstance(s["confiance"], int) and 1 <= s["confiance"] <= 3
        assert callable(s["handler"])
        ids.add(s["id"])
    assert len(ids) == len(SKILLS_ELECTROMECANIQUE)  # ids uniques


def test_skills_handlers_appelables():
    from hermes_local.espaces.electromecanique_skills import SKILLS_ELECTROMECANIQUE
    by_id = {s["id"]: s for s in SKILLS_ELECTROMECANIQUE}
    res = by_id["electromec_pompe_puissance"]["handler"](100.0, 50.0, 1000.0, 0.7, 15.0)
    assert res["moteur"]["moteur_kw"] == 22.0
    res = by_id["electromec_npsh"]["handler"](10.33, 2.0, 1.0, 0.24, 3.5)
    assert res["marge_ok"] is True
    res = by_id["electromec_point_fonctionnement"]["handler"]("0:40,100:30", 10.0, 0.004)
    assert res["debit_m3_h"] == pytest.approx(75.0, abs=1e-6)
    res = by_id["electromec_reducteur"]["handler"](1500.0, 75.0, 50.0, 0.95)
    assert res["couple_sortie_nm"] == pytest.approx(950.0)
    res = by_id["electromec_moteur"]["handler"](15.0, 400.0, 0.9, 0.85, 150.0)
    assert res["demarrage"]["mode_retenu"] == "etoile-triangle"
    for s in SKILLS_ELECTROMECANIQUE:
        json.dumps({k: v for k, v in s.items() if k != "handler"})
