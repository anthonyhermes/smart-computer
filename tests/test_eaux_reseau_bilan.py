"""Tests déterministes du chantier C29 — bilan eau réseau & détection de fuites (lot 9x).

100 % local, stdlib uniquement : bilan IWA (VMD/VCA/VNC, rendement), ILP/ILV
(m³/j/km) + classes, sectorisation DMA (Pareto 80 %), hiérarchisation des
secteurs fuyards par conso de nuit minimale (CNM), et structure des 4 skills.

Valeurs de référence calculées à la main (voir commentaires).
"""

import json

import pytest

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_reseau_bilan import (
    CLASSE_ILP_DEFAUT,
    CONSO_NUIT_LEGITIME_PCT_DEFAUT,
    SEUILS_ILP_M3_J_KM,
    SEUILS_ILV_M3_J_KM,
    EauxReseauBilanError,
    bilan_reseau,
    classe_ilp,
    classe_ilv,
    fuites_priorisation,
    ilp_ilv,
    parse_secteurs,
    sectorisation_dma,
    secteur_indicateurs,
)
from hermes_local.espaces.eaux_reseau_bilan_skills import (
    SKILLS_RESEAU_BILAN,
    SKILLS_RESEAU_BILAN_PAR_NOM,
    skills_reseau_bilan_dicts,
)


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_tables_seuils_coherentes():
    assert SEUILS_ILP_M3_J_KM == [(1.5, "bon"), (4.0, "moyen"), (10.0, "mauvais")]
    assert set(SEUILS_ILV_M3_J_KM) == {"urbain", "rural"}
    assert SEUILS_ILV_M3_J_KM["urbain"][0][0] > SEUILS_ILV_M3_J_KM["rural"][0][0]
    assert CONSO_NUIT_LEGITIME_PCT_DEFAUT == 5.0


def test_classes_ilp_ilv_seuils():
    assert classe_ilp(0.0) == "bon"
    assert classe_ilp(1.4999) == "bon"
    assert classe_ilp(1.5) == "moyen"          # borne exclue
    assert classe_ilp(4.0) == "mauvais"
    assert classe_ilp(10.0) == CLASSE_ILP_DEFAUT
    assert classe_ilv(2.9999, "urbain") == "bon"
    assert classe_ilv(3.0, "urbain") == "moyen"
    assert classe_ilv(15.0, "urbain") == "tres_mauvais"
    assert classe_ilv(4.0, "rural") == "mauvais"
    with pytest.raises(EauxReseauBilanError):
        classe_ilv(1.0, "inconnu")
    with pytest.raises(EauxReseauBilanError):
        classe_ilp(-1.0)


# ---------------------------------------------------------------------------
# Bilan réseau (valeurs de référence)
# ---------------------------------------------------------------------------

def test_bilan_reseau_reference():
    # VMD = 3 650 000 m3/an (10 000 m3/j), VCA = 2 920 000 (8 000 m3/j),
    # pertes apparentes = 73 000 (200 m3/j), L = 400 km, 365 j, urbain, cible 80 %.
    r = bilan_reseau(3_650_000, 2_920_000, periode_jours=365.0,
                     pertes_apparentes_m3=73_000, longueur_reseau_km=400.0,
                     type_reseau="urbain", rendement_cible_pct=80.0)
    assert r["volume_non_compté_m3"] == 730_000
    assert r["volume_non_compté_m3_j"] == 2000.0
    assert r["pertes_reelles_m3"] == 657_000
    assert r["pertes_reelles_m3_j"] == 1800.0
    assert r["rendement_pct"] == 80.0
    assert r["ecart_rendement_cible_pct"] == 0.0
    # ILP = 657 000 / (365 × 400) = 4,5 m3/j/km → classe "mauvais" (4 ≤ 4,5 < 10)
    assert r["ilp_m3_j_km"] == 4.5
    assert r["classe_ilp"] == "mauvais"
    # ILV = 730 000 / 146 000 = 5,0 → urbain : 3 ≤ 5 < 7 → "moyen"
    assert r["ilv_m3_j_km"] == 5.0
    assert r["classe_ilv"] == "moyen"
    assert r["unites"]["ilp_ilv"] == "m3/j/km"
    assert r["sources"]
    json.dumps(r, ensure_ascii=False)


def test_bilan_reseau_rural_et_rendement():
    r = bilan_reseau(1_000_000, 850_000, periode_jours=365.0,
                     pertes_apparentes_m3=0.0, longueur_reseau_km=200.0,
                     type_reseau="rural", rendement_cible_pct=75.0)
    assert r["rendement_pct"] == 85.0
    assert r["ecart_rendement_cible_pct"] == 10.0
    # ILP = 150 000 / (365×200) = 2,054795 ; ILV idem (pas de pertes apparentes)
    assert r["ilp_m3_j_km"] == pytest.approx(2.054795, abs=1e-6)
    assert r["ilv_m3_j_km"] == pytest.approx(2.054795, abs=1e-6)
    assert r["classe_ilp"] == "moyen"       # 1,5 ≤ 2,05 < 4
    assert r["classe_ilv"] == "moyen"       # rural : 1,5 ≤ 2,05 < 4
    json.dumps(r, ensure_ascii=False)


def test_bilan_reseau_erreurs():
    with pytest.raises(EauxReseauBilanError):
        bilan_reseau(0, 0, longueur_reseau_km=10)          # VMD <= 0
    with pytest.raises(EauxReseauBilanError):
        bilan_reseau(1000, 1200, longueur_reseau_km=10)    # VCA > VMD
    with pytest.raises(EauxReseauBilanError):
        bilan_reseau(1000, 900, pertes_apparentes_m3=200, longueur_reseau_km=10)  # pa > VNC
    with pytest.raises(EauxReseauBilanError):
        bilan_reseau(1000, 900, longueur_reseau_km=0)      # ILP/ILV impossibles
    with pytest.raises(EauxReseauBilanError):
        bilan_reseau(1000, 900, periode_jours=0, longueur_reseau_km=10)
    with pytest.raises(EauxReseauBilanError):
        bilan_reseau(1000, 900, longueur_reseau_km=10, type_reseau="inconnu")
    # EauxReseauBilanError est une EauxError (pattern eaux_watertap)
    assert issubclass(EauxReseauBilanError, EauxError)


# ---------------------------------------------------------------------------
# ILP / ILV
# ---------------------------------------------------------------------------

def test_ilp_ilv_reference():
    # pertes = 657 000 m3/an, VNC = 730 000, L = 400 km, 365 j
    r = ilp_ilv(657_000, 730_000, 400.0, periode_jours=365.0, type_reseau="rural")
    assert r["ilp_m3_j_km"] == 4.5
    assert r["classe_ilp"] == "mauvais"
    assert r["ilv_m3_j_km"] == 5.0
    assert r["classe_ilv"] == "mauvais"     # rural : 4 ≤ 5 < 10
    assert r["seuils_ilp_m3_j_km"][0] == {"<": 1.5, "classe": "bon"}
    json.dumps(r, ensure_ascii=False)


def test_ilp_ilv_bon_niveau():
    r = ilp_ilv(100_000, 150_000, 200.0, periode_jours=365.0, type_reseau="urbain")
    assert r["ilp_m3_j_km"] == pytest.approx(1.369863, abs=1e-6)
    assert r["classe_ilp"] == "bon"
    assert r["ilv_m3_j_km"] == pytest.approx(2.054795, abs=1e-6)
    assert r["classe_ilv"] == "bon"         # urbain : < 3
    with pytest.raises(EauxReseauBilanError):
        ilp_ilv(200_000, 150_000, 200.0)    # pertes > VNC
    with pytest.raises(EauxReseauBilanError):
        ilp_ilv(1000, 2000, 0.0)            # longueur <= 0


# ---------------------------------------------------------------------------
# Sectorisation DMA
# ---------------------------------------------------------------------------

SECTEURS_DMA = [
    {"nom": "A", "volume_entree_m3_j": 5000.0, "volume_consomme_autorise_m3_j": 4200.0,
     "pertes_apparentes_m3_j": 50.0, "longueur_km": 100.0, "branchements": 1200},
    {"nom": "B", "volume_entree_m3_j": 3000.0, "volume_consomme_autorise_m3_j": 2400.0,
     "pertes_apparentes_m3_j": 30.0, "longueur_km": 150.0, "branchements": 800},
    {"nom": "C", "volume_entree_m3_j": 2000.0, "volume_consomme_autorise_m3_j": 1700.0,
     "pertes_apparentes_m3_j": 20.0, "longueur_km": 150.0, "branchements": 500},
]


def test_parse_secteurs_json_et_liste():
    a = parse_secteurs(SECTEURS_DMA)
    b = parse_secteurs(json.dumps(SECTEURS_DMA))
    assert [s["nom"] for s in a] == ["A", "B", "C"]
    assert b[0]["volume_entree_m3_j"] == 5000.0
    with pytest.raises(EauxReseauBilanError):
        parse_secteurs("{json invalide")
    with pytest.raises(EauxReseauBilanError):
        parse_secteurs([])
    with pytest.raises(EauxReseauBilanError):
        parse_secteurs([{"nom": "X", "volume_entree_m3_j": -5}])
    with pytest.raises(EauxReseauBilanError):
        parse_secteurs([{"nom": "X", "volume_entree_m3_j": 100, "volume_consomme_autorise_m3_j": 200}])


def test_sectorisation_dma_reference():
    r = sectorisation_dma(SECTEURS_DMA, volume_total_m3_j=10_000.0, type_reseau="urbain")
    assert r["nb_secteurs"] == 3
    by_nom = {s["nom"]: s for s in r["secteurs"]}
    # A : VNC = 800, pertes = 750, rendement = 84 %, ILP = 7,5 (mauvais), ILV = 8 (urbain : mauvais)
    a = by_nom["A"]
    assert a["volume_non_compté_m3_j"] == 800.0
    assert a["pertes_reelles_m3_j"] == 750.0
    assert a["rendement_pct"] == 84.0
    assert a["ilp_m3_j_km"] == 7.5
    assert a["classe_ilp"] == "mauvais"
    assert a["ilv_m3_j_km"] == 8.0
    assert a["classe_ilv"] == "mauvais"
    # B : ILP = 570/150 = 3,8 (moyen), ILV = 4,0 (urbain : moyen), rendement 80 %
    b = by_nom["B"]
    assert b["pertes_reelles_m3_j"] == 570.0
    assert b["rendement_pct"] == 80.0
    assert b["ilp_m3_j_km"] == pytest.approx(3.8, abs=1e-9)
    assert b["classe_ilp"] == "moyen"
    assert b["classe_ilv"] == "moyen"
    # C : ILP = 280/150 ≈ 1,8667 (moyen), ILV = 2,0 (urbain : bon), rendement 85 %
    c = by_nom["C"]
    assert c["pertes_reelles_m3_j"] == 280.0
    assert c["rendement_pct"] == 85.0
    assert c["ilp_m3_j_km"] == pytest.approx(1.866667, abs=1e-6)
    assert c["classe_ilv"] == "bon"
    # Total pertes = 1 600 m3/j ; parts A 46,875 % / B 35,625 % / C 17,5 % ; Pareto 80 % = [A, B]
    assert r["total_pertes_reelles_m3_j"] == 1600.0
    assert a["part_pertes_pct"] == 46.875
    assert b["part_pertes_pct"] == 35.625
    assert c["part_pertes_pct"] == 17.5
    assert r["secteurs_pareto_80_pct"] == ["A", "B"]
    assert r["rendement_global_pct"] == 83.0
    assert r["coherence"]["ecart_pct"] == 0.0
    assert r["warnings"] == []
    json.dumps(r, ensure_ascii=False)


def test_sectorisation_dma_warning_incoherence():
    r = sectorisation_dma(SECTEURS_DMA, volume_total_m3_j=9_000.0)
    # somme entrées = 10 000 vs total 9 000 → écart +11,11 % > 2 % → warning
    assert r["coherence"]["ecart_pct"] == pytest.approx(11.1111, abs=1e-3)
    assert len(r["warnings"]) == 1
    assert "incohérente" in r["warnings"][0]
    json.dumps(r, ensure_ascii=False)


def test_secteur_indicateurs_sans_vca_ni_longueur():
    s = parse_secteurs([{"nom": "Z", "volume_entree_m3_j": 1000.0}])[0]
    r = secteur_indicateurs(s)
    assert "rendement_pct" not in r
    assert "ilp_m3_j_km" not in r
    assert r["pertes_reelles_m3_j"] == 1000.0


# ---------------------------------------------------------------------------
# Hiérarchisation des secteurs fuyards (CNM)
# ---------------------------------------------------------------------------

SECTEURS_NUIT = [
    {"nom": "A", "volume_entree_m3_j": 5000.0, "longueur_km": 100.0, "debit_nuit_mini_m3_h": 120.0},
    {"nom": "B", "volume_entree_m3_j": 3000.0, "longueur_km": 150.0, "debit_nuit_mini_m3_h": 40.0},
    {"nom": "D", "volume_entree_m3_j": 2400.0, "longueur_km": 100.0, "debit_nuit_mini_m3_h": 100.0,
     "conso_nuit_legitime_m3_h": 90.0},
    {"nom": "C", "volume_entree_m3_j": 2000.0, "longueur_km": 150.0, "debit_nuit_mini_m3_h": 10.0},
]


def test_fuites_priorisation_reference():
    # conso légitime de nuit = 5 % × (volume_entree / 24) sauf D explicite (90 m3/h)
    r = fuites_priorisation(SECTEURS_NUIT, conso_nuit_legitime_pct=5.0, seuil_part_nuit_pct=20.0)
    by_nom = {l["nom"]: l for l in r["classement"]}
    # A : q_leg = 10,416667 ; fuites = (120 − 10,416667) × 24 = 2 630 m3/j ;
    #     part nuit = 91,3194 % ; ILP = 26,3 (très mauvais) ; score = 2630 × 1,913194 ≈ 5031,7014
    a = by_nom["A"]
    assert a["conso_nuit_legitime_m3_h"] == pytest.approx(10.416667, abs=1e-6)
    assert a["fuites_m3_h"] == pytest.approx(109.583333, abs=1e-6)
    assert a["fuites_m3_j"] == pytest.approx(2630.0, abs=1e-3)
    assert a["part_nuit_fuites_pct"] == pytest.approx(91.3194, abs=1e-3)
    assert a["pertes_m3_j_km"] == pytest.approx(26.3, abs=1e-9)
    assert a["classe_ilp"] == "tres_mauvais"
    assert a["score_priorite"] == pytest.approx(5031.7014, abs=1e-2)
    assert a["secteur_fuyard"] is True
    assert a["action"] == "recherche_active"
    # B : fuites = (40 − 6,25) × 24 = 810 m3/j ; part = 84,375 % ; ILP = 5,4 ; score = 1493,4375
    b = by_nom["B"]
    assert b["fuites_m3_j"] == pytest.approx(810.0, abs=1e-3)
    assert b["part_nuit_fuites_pct"] == pytest.approx(84.375, abs=1e-3)
    assert b["pertes_m3_j_km"] == pytest.approx(5.4, abs=1e-9)
    assert b["score_priorite"] == pytest.approx(1493.4375, abs=1e-2)
    assert b["action"] == "recherche_active"
    # D : conso légitime explicite 90 → fuites = 10 m3/h → 240 m3/j ; part = 10 % ; ILP = 2,4 (moyen)
    #     score = 264,0 ; pas fuyard ; action "surveillance"
    d = by_nom["D"]
    assert d["conso_nuit_legitime_mode"] == "explicite"
    assert d["fuites_m3_j"] == pytest.approx(240.0, abs=1e-3)
    assert d["part_nuit_fuites_pct"] == pytest.approx(10.0, abs=1e-6)
    assert d["pertes_m3_j_km"] == pytest.approx(2.4, abs=1e-9)
    assert d["classe_ilp"] == "moyen"
    assert d["score_priorite"] == pytest.approx(264.0, abs=1e-3)
    assert d["secteur_fuyard"] is False
    assert d["action"] == "surveillance"
    # C : fuites = (10 − 4,166667) × 24 = 140 m3/j ; part = 58,3333 % ≥ 20 → fuyard ; ILP = 0,9333 (bon)
    c = by_nom["C"]
    assert c["fuites_m3_j"] == pytest.approx(140.0, abs=1e-3)
    assert c["part_nuit_fuites_pct"] == pytest.approx(58.3333, abs=1e-3)
    assert c["pertes_m3_j_km"] == pytest.approx(0.933333, abs=1e-6)
    assert c["secteur_fuyard"] is True
    assert c["action"] == "recherche_active"
    # Classement par score décroissant : A > B > D > C
    assert [l["nom"] for l in r["classement"]] == ["A", "B", "D", "C"]
    assert [l["rang"] for l in r["classement"]] == [1, 2, 3, 4]
    assert r["secteurs_fuyards"] == ["A", "B", "C"]
    assert r["total_fuites_estimees_m3_j"] == pytest.approx(3820.0, abs=1e-2)
    assert r["warnings"] and "NON calée" in r["warnings"][0]
    json.dumps(r, ensure_ascii=False)


def test_fuites_priorisation_json_str_et_erreurs():
    r = fuites_priorisation(json.dumps(SECTEURS_NUIT))
    assert r["nb_secteurs_analyses"] == 4
    with pytest.raises(EauxReseauBilanError):
        fuites_priorisation([{"nom": "X", "volume_entree_m3_j": 100.0}])  # pas de CNM
    with pytest.raises(EauxReseauBilanError):
        fuites_priorisation(SECTEURS_NUIT, conso_nuit_legitime_pct=150.0)
    with pytest.raises(EauxReseauBilanError):
        fuites_priorisation(SECTEURS_NUIT, type_reseau="inconnu")


# ---------------------------------------------------------------------------
# Skills (définitions enregistrées à l'intégration)
# ---------------------------------------------------------------------------

def test_skills_reseau_bilan_structure():
    assert len(SKILLS_RESEAU_BILAN) == 4
    ids = {s.nom for s in SKILLS_RESEAU_BILAN}
    assert ids == {
        "eaux_bilan_reseau",
        "eaux_ilp_ilv",
        "eaux_sectorisation_dma",
        "eaux_fuites_priorisation",
    }
    assert set(SKILLS_RESEAU_BILAN_PAR_NOM) == ids
    for s in SKILLS_RESEAU_BILAN:
        assert s.write is False
        assert 1 <= s.confiance <= 3
        assert callable(s.handler)
        assert s.params
        assert s.nom.startswith("eaux_")
    dicts = skills_reseau_bilan_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_reseau_bilan_niveaux_confiance():
    assert SKILLS_RESEAU_BILAN_PAR_NOM["eaux_bilan_reseau"].confiance == 1
    assert SKILLS_RESEAU_BILAN_PAR_NOM["eaux_ilp_ilv"].confiance == 1
    assert SKILLS_RESEAU_BILAN_PAR_NOM["eaux_sectorisation_dma"].confiance == 2
    assert SKILLS_RESEAU_BILAN_PAR_NOM["eaux_fuites_priorisation"].confiance == 3


def test_skills_reseau_bilan_handlers_appelables():
    r = SKILLS_RESEAU_BILAN_PAR_NOM["eaux_bilan_reseau"].handler(
        volume_mis_en_distribution_m3=3_650_000, volume_consomme_autorise_m3=2_920_000,
        periode_jours=365.0, pertes_apparentes_m3=73_000, longueur_reseau_km=400.0,
        type_reseau="urbain")
    assert r["rendement_pct"] == 80.0
    assert r["ilp_m3_j_km"] == 4.5
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_RESEAU_BILAN_PAR_NOM["eaux_ilp_ilv"].handler(
        pertes_m3=657_000, volume_non_compté_m3=730_000, longueur_km=400.0,
        periode_jours=365.0, type_reseau="rural")
    assert r["classe_ilp"] == "mauvais"
    assert r["classe_ilv"] == "mauvais"
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_RESEAU_BILAN_PAR_NOM["eaux_sectorisation_dma"].handler(
        secteurs=json.dumps(SECTEURS_DMA), volume_total_m3_j=10_000.0, type_reseau="urbain")
    assert r["nb_secteurs"] == 3
    assert r["secteurs_pareto_80_pct"] == ["A", "B"]
    json.dumps(r, ensure_ascii=False)

    r = SKILLS_RESEAU_BILAN_PAR_NOM["eaux_fuites_priorisation"].handler(
        secteurs=json.dumps(SECTEURS_NUIT), conso_nuit_legitime_pct=5.0)
    assert [l["nom"] for l in r["classement"]] == ["A", "B", "D", "C"]
    assert r["classement"][0]["action"] == "recherche_active"
    assert "sources" in r and "unites" in r
    json.dumps(r, ensure_ascii=False)
