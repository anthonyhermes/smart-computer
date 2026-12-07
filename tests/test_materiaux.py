"""Tests déterministes du domaine matériaux & compatibilité produits (lot 9, C22).

100 % local, stdlib uniquement : table de compatibilité, limites, poids,
Barlow simplifié, choix de filière, CLI (handlers + register) et skills.
"""

import argparse
import json
from types import SimpleNamespace

import pytest

from hermes_local.espaces.materiaux import (
    DENSITES,
    LIMITES_MATERIAUX,
    MATERIAUX,
    MateriauxError,
    PRODUITS,
    TABLE_COMPATIBILITE,
    choix_materiau_filiere,
    compatibilite,
    densite,
    epaisseur_tuyau,
    limites,
    masse_lineaire_profile,
    matrice_compatibilite,
    parse_filiere,
    poids,
    poids_tole,
    poids_tuyau,
)
import hermes_local.cli_materiaux as cli_materiaux
from hermes_local.espaces.materiaux_skills import (
    SKILLS_MATERIAUX,
    SKILLS_MATERIAUX_PAR_NOM,
    skills_materiaux_dicts,
)


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_table_compatibilite_complete():
    assert set(TABLE_COMPATIBILITE) == set(MATERIAUX)
    for m in MATERIAUX:
        assert set(TABLE_COMPATIBILITE[m]) == set(PRODUITS)
        for p in PRODUITS:
            assert TABLE_COMPATIBILITE[m][p]["note"] in ("A", "B", "C", "D")
            assert TABLE_COMPATIBILITE[m][p]["commentaire"]


def test_limites_completetes():
    for m in MATERIAUX:
        lim = LIMITES_MATERIAUX[m]
        assert lim["t_max_c"] > 0
        assert lim["p_max_bar_20c"] > 0
        assert lim["rm_mpa"] > 0
        assert DENSITES[m] > 0


# ---------------------------------------------------------------------------
# Compatibilité chimique
# ---------------------------------------------------------------------------

def test_compat_h2so4_inox316l_excellent():
    res = compatibilite("inox_316l", "h2so4")
    assert res["note"] == "A"
    assert res["note_libelle"] == "excellent"


def test_compat_hf_ptfe_ok():
    assert compatibilite("ptfe", "hf")["note"] == "A"
    assert compatibilite("Téflon", "acide fluorhydrique")["note"] == "A"


def test_compat_hcl_pvc_passable():
    assert compatibilite("pvc", "hcl")["note"] == "C"


def test_compat_aliases_normalises():
    assert compatibilite("Inox 316L", "H2SO4")["note"] == "A"
    assert compatibilite("acier", "sulfurique", 98)["materiau"] == "acier_carbone"
    assert compatibilite("inox", "javel")["produit"] == "naocl"


def test_compat_au_dela_t_max_note_d():
    # PVC : T_max = 60 °C
    res = compatibilite("pvc", "eau", temperature_c=80)
    assert res["note"] == "D"
    assert any("T_max" in r for r in res["regles_appliquees"])


def test_compat_degradation_temperature_polymere():
    # PVC / HCl de base C, au-delà de 60 °C -> déclassé d'un cran -> D
    res = compatibilite("pvc", "hcl", temperature_c=70)
    assert res["note"] == "D"
    assert res["regles_appliquees"]


def test_compat_chlorures_inox_chaud():
    # inox 316L / NaCl de base C, au-delà de 40 °C -> D
    assert compatibilite("inox_316l", "nacl", temperature_c=20)["note"] == "C"
    assert compatibilite("inox_316l", "nacl", temperature_c=50)["note"] == "D"


def test_compat_acier_h2so4_passivation():
    assert compatibilite("acier_carbone", "h2so4", 98)["note"] == "B"   # passivation
    assert compatibilite("acier_carbone", "h2so4", 20)["note"] == "D"   # corrosion sévère
    assert compatibilite("acier_carbone", "h2so4", 0.5)["note"] == "C"  # très dilué


def test_compat_hcl_acier_proscri():
    assert compatibilite("acier_carbone", "hcl")["note"] == "D"
    assert compatibilite("fonte", "hcl")["note"] == "D"


def test_compat_fecl3_titane_proscri():
    assert compatibilite("titane", "fecl3")["note"] == "D"


def test_compat_erreurs():
    with pytest.raises(MateriauxError):
        compatibilite("plastique_inconnu", "h2so4")
    with pytest.raises(MateriauxError):
        compatibilite("pvc", "produit_inconnu")
    with pytest.raises(MateriauxError):
        compatibilite("pvc", "eau", concentration_pct=0)
    with pytest.raises(MateriauxError):
        compatibilite("pvc", "eau", temperature_c=9999)


def test_compat_resultat_json_serialisable():
    json.dumps(compatibilite("pvdf", "cl2", 100, 25))
    json.dumps(matrice_compatibilite())


# ---------------------------------------------------------------------------
# Limites et densités
# ---------------------------------------------------------------------------

def test_limites_pvdf():
    res = limites("pvdf")
    assert res["t_max_c"] == 140.0
    assert res["p_max_bar_20c"] == 16.0
    assert res["rm_mpa"] > 0
    assert res["densite_kg_m3"] == 1780.0


def test_limites_inox_et_densites():
    assert limites("inox_316l")["rm_mpa"] == 515.0
    assert densite("acier_carbone") == 7850.0
    assert densite("ptfe") == 2200.0
    with pytest.raises(MateriauxError):
        limites("bois")


# ---------------------------------------------------------------------------
# Poids
# ---------------------------------------------------------------------------

def test_poids_tuyau_acier_reference():
    # Tube acier 2" SCH40 : De 60.3 mm, ép 3.91 mm -> 5.44 kg/m ; ici ép 3.65 mm, 6 m
    res = poids_tuyau("acier_carbone", 60.3, 3.65, 6.0)
    assert res["masse_kg"] == pytest.approx(30.6, abs=0.05)
    assert res["volume_m3"] == pytest.approx(0.003897, abs=1e-5)
    assert res["diametre_interieur_mm"] == pytest.approx(53.0)


def test_poids_tole_inox():
    # 2 m x 1 m x 2 mm en inox (8000 kg/m3) = 32 kg
    assert poids_tole("inox_316l", 2.0, 1.0, 2.0)["masse_kg"] == pytest.approx(32.0)


def test_masse_lineaire_profiles():
    assert masse_lineaire_profile("IPE200") == pytest.approx(22.4)
    assert masse_lineaire_profile("ipe-200") == pytest.approx(22.4)
    assert masse_lineaire_profile("HEA300") == pytest.approx(88.3)
    assert masse_lineaire_profile("UPN100") == pytest.approx(10.6)
    with pytest.raises(MateriauxError):
        masse_lineaire_profile("IPE9999")


def test_poids_profile_acier_et_inox():
    acier = poids("acier_carbone", "profile", {"profil": "IPE200", "longueur_m": 12.0})
    assert acier["masse_kg"] == pytest.approx(22.4 * 12.0)
    inox = poids("inox_316l", "profile", {"profil": "IPE200", "longueur_m": 12.0})
    assert inox["masse_kg"] == pytest.approx(22.4 * 12.0 * 8000.0 / 7850.0)


def test_poids_forme_et_cotes_invalides():
    with pytest.raises(MateriauxError):
        poids("pvc", "truc", {})
    with pytest.raises(MateriauxError):
        poids("pvc", "tuyau", {"diametre_exterieur_mm": 60.3})  # cotes manquantes
    with pytest.raises(MateriauxError):
        poids_tuyau("pvc", 60.3, 40.0, 1.0)  # épaisseur >= De/2
    with pytest.raises(MateriauxError):
        poids_tole("pvc", -1.0, 1.0, 2.0)


# ---------------------------------------------------------------------------
# Sectionnement (Barlow simplifié)
# ---------------------------------------------------------------------------

def test_barlow_valeur_reference_pn10_dn100_inox():
    # P = 1 MPa, De = 114.3 mm, Rm = 515 MPa, CS = 3 -> e = 114.3 / (2*(171.667+1)) = 0.331 mm
    res = epaisseur_tuyau(10, "100", "inox_316l")
    assert res["epaisseur_min_mm"] == pytest.approx(0.331, abs=1e-3)
    assert res["diametre_exterieur_mm"] == 114.3
    assert res["schedule_recommande"] == "SCH10S"   # 3.05 mm >= 0.331 mm
    assert res["pn_recommande"] == "PN10"
    assert res["marge_mm"] == pytest.approx(3.05 - 0.331, abs=1e-3)


def test_barlow_haute_pression_schedule_superieur():
    # P = 10 MPa -> e = 1143 / (2*(171.667+10)) = 3.146 mm > SCH10S (3.05) -> SCH40 (6.02)
    res = epaisseur_tuyau(100, "DN100", "inox_316l")
    assert res["epaisseur_min_mm"] == pytest.approx(3.146, abs=1e-3)
    assert res["schedule_recommande"] == "SCH40"
    assert res["pn_recommande"] == "PN100"


def test_barlow_acier_rm_different():
    # acier Rm = 410 MPa, CS = 3 -> sigma = 136.667 ; P = 1 MPa, De = 60.3 (DN50)
    res = epaisseur_tuyau(10, 50, "acier_carbone")
    e = 1.0 * 60.3 / (2.0 * (410.0 / 3.0 + 1.0))
    assert res["epaisseur_min_mm"] == pytest.approx(e, abs=1e-9)
    assert res["epaisseur_min_mm"] == pytest.approx(0.2194, abs=1e-3)


def test_epaisseur_avertissement_pression_superieure_pmax():
    res = epaisseur_tuyau(100, "100", "pvc")  # P_max PVC = 16 bar
    assert any("P_max" in a for a in res["avertissements"])


def test_epaisseur_fluide_agressif():
    res = epaisseur_tuyau(10, "100", "pvc", fluide="cl2")  # PVC / Cl2 = D
    assert any("note D" in a for a in res["avertissements"])


def test_epaisseur_erreurs():
    with pytest.raises(MateriauxError):
        epaisseur_tuyau(10, "DN9999", "pvc")
    with pytest.raises(MateriauxError):
        epaisseur_tuyau(-5, "100", "pvc")
    with pytest.raises(MateriauxError):
        epaisseur_tuyau(10, "100", "pvc", coef_securite=1.0)


# ---------------------------------------------------------------------------
# Choix de matériau pour une filière
# ---------------------------------------------------------------------------

def test_choix_filiere_chlore_rejette_acier():
    res = choix_materiau_filiere([("cl2", 100.0, 20.0)], 6.0)
    assert res["materiau_recommande"] == "pvdf"
    assert res["note_minimale"] == "A"
    rejetes = {r["materiau"] for r in res["materiaux_rejetes"]}
    assert "acier_carbone" in rejetes   # note D pour Cl2
    assert "fonte" in rejetes
    assert "pvc" in rejetes
    # classement déterministe : trié par note min décroissante
    scores = [c["score_min"] for c in res["classement"]]
    assert scores == sorted(scores, reverse=True)


def test_choix_filiere_multi_produits():
    res = choix_materiau_filiere(parse_filiere("h2so4=98=40,naoh=50=30"), 10.0)
    assert res["materiau_recommande"] == "inox_316l"
    assert res["note_minimale"] == "A"
    assert len(res["produits"]) == 2


def test_choix_filiere_pression_trop_haute():
    # 100 bar > P_max de tous les matériaux référencés -> aucun candidat
    res = choix_materiau_filiere([("eau", 100.0, 20.0)], 100.0)
    assert res["materiau_recommande"] is None
    assert len(res["materiaux_rejetes"]) == len(MATERIAUX)


def test_choix_filiere_temperature_rejette_plastiques():
    # 150 °C : seuls ptfe (260), fkm (200), hastelloy (650), inox (550)... passent T_max
    res = choix_materiau_filiere([("hno3", 68.0, 150.0)], 6.0)
    assert res["materiau_recommande"] is not None
    for r in res["materiaux_rejetes"]:
        if r["materiau"] in ("pvc", "pe", "pp"):
            assert any("T_max" in raison for raison in r["raisons"])


def test_parse_filiere_formats():
    assert parse_filiere("cl2=100=20,h2so4=98=40") == [("cl2", 100.0, 20.0), ("h2so4", 98.0, 40.0)]
    assert parse_filiere("cl2") == [("cl2", 100.0, 20.0)]
    assert parse_filiere("naoh=50") == [("naoh", 50.0, 20.0)]
    with pytest.raises(MateriauxError):
        parse_filiere("")
    with pytest.raises(MateriauxError):
        parse_filiere("inconnu=10")


def test_choix_filiere_erreurs():
    with pytest.raises(MateriauxError):
        choix_materiau_filiere([], 6.0)
    with pytest.raises(MateriauxError):
        choix_materiau_filiere([("eau", 100, 20)], 0.0)


# ---------------------------------------------------------------------------
# Skills (définitions enregistrées à l'intégration)
# ---------------------------------------------------------------------------

def test_skills_materiaux_structure():
    assert len(SKILLS_MATERIAUX) == 5
    ids = {s.nom for s in SKILLS_MATERIAUX}
    assert ids == {
        "materiaux_compatibilite_chimique",
        "materiaux_limites_materiau",
        "materiaux_poids_materiaux",
        "materiaux_epaisseur_tuyauterie",
        "materiaux_choix_materiau_filiere",
    }
    assert set(SKILLS_MATERIAUX_PAR_NOM) == ids
    for s in SKILLS_MATERIAUX:
        assert s.write is False
        assert 1 <= s.confiance <= 3          # 1 = tables, 3 = dimensionnement préliminaire
        assert callable(s.handler)
        assert s.params                      # schéma de paramètres non vide
    dicts = skills_materiaux_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_materiaux_niveaux_confiance():
    assert SKILLS_MATERIAUX_PAR_NOM["materiaux_compatibilite_chimique"].confiance == 1
    assert SKILLS_MATERIAUX_PAR_NOM["materiaux_limites_materiau"].confiance == 1
    assert SKILLS_MATERIAUX_PAR_NOM["materiaux_poids_materiaux"].confiance == 1
    assert SKILLS_MATERIAUX_PAR_NOM["materiaux_epaisseur_tuyauterie"].confiance == 3
    assert SKILLS_MATERIAUX_PAR_NOM["materiaux_choix_materiau_filiere"].confiance == 2


def test_skills_materiaux_handlers_appelables():
    r = SKILLS_MATERIAUX_PAR_NOM["materiaux_compatibilite_chimique"].handler(
        materiau="inox_316l", produit="h2so4", concentration_pct=100.0, temperature_c=20.0)
    assert r["note"] == "A"
    r = SKILLS_MATERIAUX_PAR_NOM["materiaux_poids_materiaux"].handler(
        materiau="acier_carbone", forme="tuyau",
        diametre_exterieur_mm=60.3, epaisseur_mm=3.65, longueur_m=6.0)
    assert r["masse_kg"] == pytest.approx(30.6, abs=0.05)
    r = SKILLS_MATERIAUX_PAR_NOM["materiaux_choix_materiau_filiere"].handler(
        produits="cl2=100=20", pression_bar=6.0)
    assert r["materiau_recommande"] == "pvdf"


# ---------------------------------------------------------------------------
# CLI (handlers + register, sans câblage dans cli.py)
# ---------------------------------------------------------------------------

def test_cli_module_importable_sans_cablage():
    assert callable(cli_materiaux.register)
    for nom in ("cmd_materiaux_compat", "cmd_materiaux_limites", "cmd_materiaux_poids",
                "cmd_materiaux_epaisseur", "cmd_materiaux_choix_filiere"):
        assert callable(getattr(cli_materiaux, nom))


def test_cli_register_parse_toutes_les_commandes():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    cli_materiaux.register(sub)
    args = parser.parse_args(["materiaux", "compat", "--materiau", "pvc", "--produit", "hcl"])
    assert args.func is cli_materiaux.cmd_materiaux_compat
    assert args.conc == 100.0 and args.temperature == 20.0
    args = parser.parse_args(["materiaux", "limites", "pvdf", "--json"])
    assert args.func is cli_materiaux.cmd_materiaux_limites and args.materiau == "pvdf"
    for forme, extra in (("tuyau", ["--de", "60.3", "--ep", "3.65", "--longueur", "6"]),
                         ("tole", ["--longueur", "2", "--largeur", "1", "--ep", "2"]),
                         ("profile", ["--profil", "IPE200", "--longueur", "12"])):
        args = parser.parse_args(["materiaux", "poids", forme, "--materiau", "acier"] + extra)
        assert args.func is cli_materiaux.cmd_materiaux_poids and args.forme == forme
    args = parser.parse_args(["materiaux", "epaisseur", "--pn", "10", "--dn", "100",
                              "--materiau", "inox_316l", "--coef-securite", "2.5"])
    assert args.func is cli_materiaux.cmd_materiaux_epaisseur and args.coef_securite == 2.5
    args = parser.parse_args(["materiaux", "choix-filiere", "--produits", "cl2=100=20",
                              "--pression", "6", "--json"])
    assert args.func is cli_materiaux.cmd_materiaux_choix_filiere


def test_cli_compat_json(capsys):
    args = SimpleNamespace(materiau="inox_316l", produit="h2so4", conc=100.0,
                           temperature=20.0, json=True)
    assert cli_materiaux.cmd_materiaux_compat(args) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["note"] == "A"


def test_cli_compat_texte_et_erreur(capsys):
    args = SimpleNamespace(materiau="pvc", produit="hcl", conc=37.0, temperature=25.0, json=False)
    assert cli_materiaux.cmd_materiaux_compat(args) == 0
    out = capsys.readouterr().out
    assert "Note : C" in out and "37.0 %" in out
    args = SimpleNamespace(materiau="inconnu", produit="hcl", conc=100.0, temperature=20.0, json=False)
    assert cli_materiaux.cmd_materiaux_compat(args) == 1
    assert "Erreur" in capsys.readouterr().err


def test_cli_limites(capsys):
    args = SimpleNamespace(materiau="pvdf", json=False)
    assert cli_materiaux.cmd_materiaux_limites(args) == 0
    assert "140.0 °C" in capsys.readouterr().out


def test_cli_poids_tuyau(capsys):
    args = SimpleNamespace(forme="tuyau", materiau="acier_carbone", de=60.3, ep=3.65,
                           longueur=6.0, json=True)
    assert cli_materiaux.cmd_materiaux_poids(args) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["masse_kg"] == pytest.approx(30.6, abs=0.05)


def test_cli_epaisseur(capsys):
    args = SimpleNamespace(pn=100.0, dn="100", materiau="inox_316l", fluide="eau",
                           coef_securite=3.0, json=True)
    assert cli_materiaux.cmd_materiaux_epaisseur(args) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["epaisseur_min_mm"] == pytest.approx(3.146, abs=1e-3)
    assert res["schedule_recommande"] == "SCH40"


def test_cli_choix_filiere(capsys):
    args = SimpleNamespace(produits="cl2=100=20", pression=6.0, json=True)
    assert cli_materiaux.cmd_materiaux_choix_filiere(args) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["materiau_recommande"] == "pvdf"
    assert "acier_carbone" in {r["materiau"] for r in res["materiaux_rejetes"]}
