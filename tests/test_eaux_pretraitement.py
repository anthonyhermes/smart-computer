"""Tests déterministes du prétraitement industriel & convention de déversement (lot 9x, C34).

100 % local, stdlib uniquement : caractérisation d'effluent, admissibilité au
réseau (seuils usuels de raccordement), bac à graisse (EN 1825), déshuilage
(Stokes/API 421), tamisage (Kirschmer) + skills (noms, confiance 2-3, params à
suffixes d'unités reconnus, handlers JSON-sérialisables) + golden SHA-256 local.
"""

import hashlib
import json

import pytest

from hermes_local.core.fiche import unite_reconnue
from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_pretraitement import (
    DBO5_EH_G_J,
    SEUILS_RACCORDEMENT,
    PretaitementError,
    bac_a_graisse,
    caracteriser_effluent,
    convention_rejet,
    deshuilage,
    tamisage,
)
from hermes_local.espaces.eaux_pretraitement_skills import (
    SKILLS_PRETRAITEMENT,
    SKILLS_PRETRAITEMENT_PAR_NOM,
    skills_pretraitement_dicts,
)


CONC_REFERENCE = {"dco_mg_l": 600.0, "dbo5_mg_l": 300.0, "mes_mg_l": 250.0,
                  "n_gl_mg_l": 40.0, "ptot_mg_l": 10.0, "graisses_mg_l": 80.0,
                  "hct_mg_l": 5.0}


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_seuils_raccordement_coherents():
    assert "ph" in SEUILS_RACCORDEMENT and SEUILS_RACCORDEMENT["ph"]["min"] is not None
    for p, s in SEUILS_RACCORDEMENT.items():
        if p.endswith("_mg_l"):
            assert s["max"] is not None and s["max"] > 0, p
            assert s["unite"] == "mg/L"
        assert s["libelle"]


def test_erreur_pretraitement_est_une_eaux_error():
    assert issubclass(PretaitementError, EauxError)


# ---------------------------------------------------------------------------
# Caractérisation d'effluent
# ---------------------------------------------------------------------------

def test_caracteriser_charges_et_eh():
    r = caracteriser_effluent(1000.0, CONC_REFERENCE, temperature_c=20.0, ph=7.2)
    # charge = Q (m3/j) x C (mg/L) / 1000 (kg/j)
    assert r["charges_kg_j"]["dco_mg_l"] == pytest.approx(600.0)
    assert r["charges_kg_j"]["dbo5_mg_l"] == pytest.approx(300.0)
    # EH = 60 g DBO5/j/EH
    assert r["equivalent_habitant_eh"] == pytest.approx(300.0 * 1000.0 / DBO5_EH_G_J)
    assert r["equivalent_habitant_eh"] == pytest.approx(5000.0)
    assert r["ratio_dco_dbo5"] == pytest.approx(2.0)
    assert "biodégradable" in r["biodegradabilite"]
    assert r["ratio_cnp_100"] == {"dbo5": 100.0, "n": pytest.approx(13.33), "p": pytest.approx(3.33)}
    assert r["equilibre_cnp"] == "suffisant (>= 100:5:1)"
    # MES 250 > 200 mg/L -> tamisage recommandé ; graisses 80 < 100 -> pas de bac à graisse
    assert any("tamisage" in p for p in r["pretraitements_recommandes"])
    assert not any("bac à graisse" in p for p in r["pretraitements_recommandes"])
    assert r["warnings"] == []
    assert r["sources"]


def test_caracteriser_effluent_industriel_et_avertissements():
    r = caracteriser_effluent(200.0, {"dco_mg_l": 4000.0, "dbo5_mg_l": 500.0,
                                      "graisses_mg_l": 300.0, "hct_mg_l": 25.0,
                                      "pb_mg_l": 1.0, "mes_mg_l": 800.0},
                              temperature_c=35.0, ph=4.5)
    assert r["ratio_dco_dbo5"] == pytest.approx(8.0)
    assert "difficilement" in r["biodegradabilite"]
    assert any("bac à graisse" in p for p in r["pretraitements_recommandes"])
    assert any("déshuilage" in p for p in r["pretraitements_recommandes"])
    assert any("précipitation" in p for p in r["pretraitements_recommandes"])
    assert any("pH" in w for w in r["warnings"])


def test_caracteriser_erreurs():
    with pytest.raises(PretaitementError):
        caracteriser_effluent(0.0, CONC_REFERENCE)
    with pytest.raises(PretaitementError):
        caracteriser_effluent(100.0, {})
    with pytest.raises(PretaitementError):
        caracteriser_effluent(100.0, {"dco": 600})  # suffixe _mg_l obligatoire
    with pytest.raises(PretaitementError):
        caracteriser_effluent(100.0, {"dco_mg_l": -5})
    with pytest.raises(PretaitementError):
        caracteriser_effluent(100.0, {"dco_mg_l": 600, "dbo5_mg_l": 0})
    with pytest.raises(PretaitementError):
        caracteriser_effluent(100.0, CONC_REFERENCE, ph=15.0)


# ---------------------------------------------------------------------------
# Convention de déversement / admissibilité au réseau
# ---------------------------------------------------------------------------

def test_convention_rejet_admissible():
    r = convention_rejet(500.0, {"dco_mg_l": 1500.0, "mes_mg_l": 400.0}, ph=7.0, temperature_c=25.0)
    assert r["verdict"] == "admissible"
    assert r["liste_depassements"] == []
    assert r["evaluations"]["dco_mg_l"]["statut"] == "ok"
    assert r["evaluations"]["dco_mg_l"]["charge_kg_j"] == pytest.approx(750.0)
    assert r["evaluations"]["dco_mg_l"]["flux_limite_kg_j"] == pytest.approx(1000.0)
    assert r["facteur_dilution_max"] == pytest.approx(1.0)
    assert r["debit_dilution_m3_j"] == 0.0


def test_convention_rejet_non_admissible_et_dilution():
    r = convention_rejet(500.0, {"dco_mg_l": 3000.0, "mes_mg_l": 400.0, "graisses_mg_l": 150.0},
                         ph=7.0, temperature_c=25.0)
    assert r["verdict"] == "non_admissible"
    assert set(r["liste_depassements"]) == {"dco_mg_l", "graisses_mg_l"}
    assert r["evaluations"]["dco_mg_l"]["depassement_pct"] == pytest.approx(50.0)
    assert r["evaluations"]["graisses_mg_l"]["depassement_pct"] == pytest.approx(50.0)
    assert r["evaluations"]["mes_mg_l"]["statut"] == "ok"
    assert r["facteur_dilution_max"] == pytest.approx(1.5)
    assert r["debit_dilution_m3_j"] == pytest.approx(250.0)
    assert any("bac à graisse" in a for a in r["actions_requises"])
    assert any("dilution" in a for a in r["actions_requises"])


def test_convention_rejet_ph_et_temperature():
    r = convention_rejet(500.0, {"dbo5_mg_l": 300.0}, ph=4.0, temperature_c=35.0)
    assert r["verdict"] == "non_admissible"
    assert set(r["liste_depassements"]) == {"ph", "temperature_c"}
    assert any("neutralisation" in a for a in r["actions_requises"])
    assert any("refroidissement" in a for a in r["actions_requises"])


def test_convention_rejet_metaux_et_parametre_sans_seuil():
    r = convention_rejet(500.0, {"pb_mg_l": 0.8, "dco_mg_l": 1500.0, "fluorures_mg_l": 20.0},
                         ph=7.0, temperature_c=20.0)
    assert "pb_mg_l" in r["liste_depassements"]
    assert "fluorures_mg_l" in r["parametres_sans_seuil"]
    assert any("précipitation" in a for a in r["actions_requises"])


def test_convention_rejet_seuils_signes_lqs():
    # la convention signée prime : DCO autorisé à 5000 mg/L
    r = convention_rejet(500.0, {"dco_mg_l": 3000.0}, ph=7.0, temperature_c=25.0,
                         lqs_par_parametre={"dco_mg_l": 5000.0})
    assert r["verdict"] == "admissible"
    assert r["evaluations"]["dco_mg_l"]["seuil_max"] == pytest.approx(5000.0)
    # plage pour le pH : [6, 10]
    r2 = convention_rejet(500.0, {"dbo5_mg_l": 100.0}, ph=9.8, temperature_c=20.0,
                          lqs_par_parametre={"ph": [6.0, 10.0]})
    assert r2["verdict"] == "admissible"


def test_convention_rejet_erreurs():
    with pytest.raises(PretaitementError):
        convention_rejet(-1.0, {"dco_mg_l": 100.0})
    with pytest.raises(PretaitementError):
        convention_rejet(100.0, {"dco_mg_l": "abc"})
    with pytest.raises(PretaitementError):
        convention_rejet(100.0, {"dco_mg_l": 100.0}, ph=20.0)


# ---------------------------------------------------------------------------
# Bac à graisse
# ---------------------------------------------------------------------------

def test_bac_a_graisse_debit_fois_temps_sejour():
    r = bac_a_graisse(5.0, temps_sejour_s=300.0, densite_graisse_g_l=920.0,
                      temperature_c=20.0, fr=1.0, hauteur_m=1.0, largeur_m=0.6)
    assert r["facteurs_en1825"] == {"fd": 1.0, "ft": 1.0, "fr": 1.0}
    assert r["taille_nominale_ns"] == pytest.approx(5.0)
    assert r["volume_utile_qt_l"] == pytest.approx(5.0 * 300.0)  # V = Q x t
    assert r["volume_chambre_l"] == pytest.approx(1500.0)
    assert r["volume_boues_l"] == pytest.approx(100.0 * 5.0)
    assert r["volume_total_m3"] == pytest.approx(2.0)
    assert r["geometrie"]["surface_m2"] == pytest.approx(1.5)
    assert r["geometrie"]["longueur_m"] == pytest.approx(2.5)
    assert r["warnings"] == []


def test_bac_a_graisse_facteurs_en1825_et_volume_min():
    # graisses denses (960 g/L -> fd=2), eaux chaudes (60 degC -> ft=1,3), détergents (fr=2)
    r = bac_a_graisse(5.0, temps_sejour_s=300.0, densite_graisse_g_l=960.0,
                      temperature_c=60.0, fr=2.0, hauteur_m=1.0, largeur_m=0.6)
    assert r["facteurs_en1825"] == {"fd": 2.0, "ft": 1.3, "fr": 2.0}
    assert r["taille_nominale_ns"] == pytest.approx(5.0 * 2.0 * 1.3 * 2.0)
    assert any("50 degC" in w or "refroidissement" in w for w in r["warnings"])
    # cas où le volume min EN 1825 (40 x NS) dépasse Q x t
    r2 = bac_a_graisse(100.0, temps_sejour_s=20.0, densite_graisse_g_l=920.0,
                       temperature_c=20.0, fr=1.0)
    assert r2["volume_utile_qt_l"] == pytest.approx(2000.0)
    assert r2["volume_min_en1825_l"] == pytest.approx(4000.0)
    assert r2["volume_chambre_l"] == pytest.approx(4000.0)
    assert any("180 s" in w for w in r2["warnings"])


def test_bac_a_graisse_erreurs():
    with pytest.raises(PretaitementError):
        bac_a_graisse(0.0)
    with pytest.raises(PretaitementError):
        bac_a_graisse(5.0, temps_sejour_s=-1.0)
    with pytest.raises(PretaitementError):
        bac_a_graisse(5.0, densite_graisse_g_l=100.0)
    with pytest.raises(PretaitementError):
        bac_a_graisse(5.0, hauteur_m=0.0)


# ---------------------------------------------------------------------------
# Déshuilage
# ---------------------------------------------------------------------------

def test_deshuilage_stokes_api():
    r = deshuilage(100.0, diametre_goutte_m=0.00015, densite_huile_g_l=850.0,
                   temperature_c=20.0, hauteur_m=1.8, marge_pct=50.0, largeur_m=2.4)
    # v_stokes = g (rho_eau - rho_huile) d^2 / (18 mu) ~ 1,8 mm/s pour 150 µm
    assert r["vitesse_stokes_m_s"] == pytest.approx(1.802e-3, rel=1e-2)
    assert r["reynolds_goutte"] < 1.0  # Stokes valide
    assert r["vitesse_design_m_s"] == pytest.approx(r["vitesse_stokes_m_s"] / 1.5, abs=1e-8)
    q_m3_s = 100.0 / 3600.0
    assert r["surface_requise_m2"] == pytest.approx(q_m3_s / r["vitesse_design_m_s"], rel=1e-3)
    assert r["surface_requise_m2"] == pytest.approx(23.118, rel=1e-2)
    assert r["volume_m3"] == pytest.approx(r["surface_requise_m2"] * 1.8, rel=1e-3)
    assert r["ok_vitesse_horizontale"] is True
    assert r["vitesse_horizontale_m_s"] <= r["vitesse_horizontale_max_m_s"] <= 0.0152
    assert r["geometrie"]["rapport_longueur_hauteur"] >= 3.0


def test_deshuilage_cpi_surface_projetee():
    api = deshuilage(100.0, type_deshuilage="api")
    cpi = deshuilage(100.0, type_deshuilage="cpi")
    assert cpi["geometrie"]["surface_cuve_m2"] == pytest.approx(
        api["surface_requise_m2"] * 0.5, rel=1e-3)  # cos(60 deg)
    assert any("CPI" in w for w in cpi["warnings"])


def test_deshuilage_erreurs():
    with pytest.raises(PretaitementError):
        deshuilage(0.0)
    with pytest.raises(PretaitementError):
        deshuilage(100.0, diametre_goutte_m=1.0)
    with pytest.raises(PretaitementError):
        deshuilage(100.0, densite_huile_g_l=1000.0)  # huile doit être < eau
    with pytest.raises(PretaitementError):
        deshuilage(100.0, type_deshuilage="inconnu")
    with pytest.raises(PretaitementError):
        deshuilage(100.0, marge_pct=-5.0)


# ---------------------------------------------------------------------------
# Tamisage
# ---------------------------------------------------------------------------

def test_tamisage_surface_et_kirschmer():
    r = tamisage(100.0, ouverture_m=0.006, epaisseur_barreau_m=0.005,
                 vitesse_max_m_s=0.9, largeur_m=0.5)
    taux_vide = 0.006 / 0.011
    assert r["taux_vide"] == pytest.approx(taux_vide, rel=1e-3)  # arrondi à 4 décimales
    q_m3_s = 100.0 / 3600.0
    assert r["surface_utile_m2"] == pytest.approx(q_m3_s / (0.9 * taux_vide), rel=1e-2)
    assert r["surface_utile_m2"] == pytest.approx(0.0566, rel=1e-2)
    assert r["hauteur_eau_m"] == pytest.approx(r["surface_utile_m2"] / 0.5, rel=1e-2)
    assert r["nombre_barreaux"] == int(0.5 / 0.011)
    # Kirschmer : dh = beta (e/b)^(4/3) sin(90) v^2 / (2g)
    dh = 2.42 * (0.005 / 0.006) ** (4.0 / 3.0) * 0.9 ** 2 / (2.0 * 9.81)
    assert r["perte_charge_m"] == pytest.approx(dh, rel=1e-3)
    assert r["perte_charge_mm"] == pytest.approx(dh * 1000.0, rel=1e-3)
    assert r["ouverture_mm"] == pytest.approx(6.0)


def test_tamisage_erreurs():
    with pytest.raises(PretaitementError):
        tamisage(-1.0)
    with pytest.raises(PretaitementError):
        tamisage(100.0, ouverture_m=0.5)
    with pytest.raises(PretaitementError):
        tamisage(100.0, vitesse_max_m_s=10.0)
    with pytest.raises(PretaitementError):
        tamisage(100.0, largeur_m=0.0)


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

def test_skills_pretraitement_structure():
    assert [s.nom for s in SKILLS_PRETRAITEMENT] == [
        "eaux_caracteriser_effluent", "eaux_convention_rejet", "eaux_bac_a_graisse",
        "eaux_deshuilage", "eaux_tamisage",
    ]
    for s in SKILLS_PRETRAITEMENT:
        assert s.write is False
        assert 2 <= s.confiance <= 3
        assert callable(s.handler)
        for pname in s.params:
            assert unite_reconnue(pname), f"{s.nom}.{pname} sans suffixe d'unité reconnu"
    dicts = skills_pretraitement_dicts()
    assert len(dicts) == 5
    assert {d["nom"] for d in dicts} == set(SKILLS_PRETRAITEMENT_PAR_NOM)
    assert all(d["fonction"] for d in dicts)


def test_skills_handlers_json_serialisables():
    r = SKILLS_PRETRAITEMENT_PAR_NOM["eaux_caracteriser_effluent"].handler(
        debit_m3_j=1000.0, concentrations=CONC_REFERENCE, temperature_c=20.0, ph=7.2)
    assert r["equivalent_habitant_eh"] == pytest.approx(5000.0)
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_PRETRAITEMENT_PAR_NOM["eaux_convention_rejet"].handler(
        debit_m3_j=500.0, concentrations={"dco_mg_l": 3000.0}, ph=7.0, temperature_c=25.0,
        lqs_par_parametre={"dco_mg_l": 2000.0})
    assert r["verdict"] == "non_admissible"
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_PRETRAITEMENT_PAR_NOM["eaux_bac_a_graisse"].handler(
        debit_l_s=5.0, temps_sejour_s=300.0, densite_graisse_g_l=920.0,
        temperature_c=20.0, valeurs={"fr": 1.0})
    assert r["volume_chambre_l"] == pytest.approx(1500.0)
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_PRETRAITEMENT_PAR_NOM["eaux_deshuilage"].handler(
        debit_m3_h=100.0, diametre_goutte_m=0.00015, densite_huile_g_l=850.0,
        temperature_c=20.0, marge_pct=50.0)
    assert r["ok_vitesse_horizontale"] is True
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_PRETRAITEMENT_PAR_NOM["eaux_tamisage"].handler(
        debit_m3_h=100.0, ouverture_m=0.006, epaisseur_barreau_m=0.005,
        vitesse_max_m_s=0.9, largeur_m=0.5)
    assert r["nombre_barreaux"] == 45
    json.dumps(r, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Golden local (SHA-256, comme tests/golden_fiches.json mais auto-contenu)
# ---------------------------------------------------------------------------

def _golden(obj) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def test_golden_caracteriser_effluent():
    r = caracteriser_effluent(1000.0, CONC_REFERENCE, temperature_c=20.0, ph=7.2)
    assert _golden(r) == "d2ff1f93963d53fd62838326b05dd77c49b873a12202e152b404ef5b0eb4e86a"


def test_golden_bac_a_graisse():
    r = bac_a_graisse(5.0, temps_sejour_s=300.0)
    assert _golden(r) == "71746846ff1b252afdeb47a17ff5c1da7c0847ba7a0f4cfcbb66943a3ad231e4"


def test_golden_tamisage():
    r = tamisage(100.0, ouverture_m=0.006, epaisseur_barreau_m=0.005,
                 vitesse_max_m_s=0.9, largeur_m=0.5)
    assert _golden(r) == "55a8c451443bb0af09b0a8493a4da10641a402ed06ee2e28e10cea5cd65ce831"
