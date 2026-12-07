"""Tests déterministes du chantier C31 (lot 9x) : efficacité énergétique STEP & ISO 50001.

100 % local, stdlib uniquement, aucun appel LLM. Références :
- surpresseur 100 Nm3/h à 0,5 bar rel, eta=0,70 -> ~1,835 kW (compression isentropique,
  k=1,4, R=287,05 J/(kg.K), T=293,15 K, rho=1,293 kg/Nm3) ;
- bilan estimé 1000 m3/j, HMT 20 m (eta 0,7), AOR 500 kg O2/j (SOTE 25 %), autres 50 kWh/j
  -> ~352,4 kWh/j, soit 0,3524 kWh/m3 et 1,1746 kWh/kg DCO (300 kg/j éliminés) ;
- KPI 352,3 kWh/j sur 1000 m3/j, DCO 450 -> 45 mg/L -> 405 kg/j éliminés -> 0,8699 kWh/kg DCO ;
- DERU 2 art. 11 : station de 30 000 kg DCO/j = 250 000 EH -> concernée (>= 10 000 EH),
  audits tous les 4 ans dès 2028 (>= 100 000 EH), trajectoire 100 % ENR au 31/12/2045.
"""

import hashlib
import json

import pytest

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_dim import pompage, sor_depuis_aor
from hermes_local.espaces import eaux_energie as en
from hermes_local.espaces.eaux_energie import (
    BENCHMARKS_KWH_M3,
    DERU2_ART11,
    ISO_50001_EXIGENCES,
    bilan_energetique,
    iso50001_suivi,
    kpi_energie,
    neutralite_deru2,
    puissance_surpresseur,
)
from hermes_local.espaces.eaux_energie_skills import (
    SKILLS_ENERGIE,
    SKILLS_ENERGIE_PAR_NOM,
    skills_energie_dicts,
)
from hermes_local.core.fiche import unite_reconnue


def _sha256(res) -> str:
    return hashlib.sha256(
        json.dumps(res, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Tableaux embarqués
# ---------------------------------------------------------------------------

def test_tableaux_embarques_coherents():
    assert DERU2_ART11["seuil_eh"] == 10000
    assert DERU2_ART11["echeance_neutralite"] == "2045-12-31"
    assert DERU2_ART11["audits_energetiques"][0]["premiere_echeance"] == "2028-12-31"
    assert DERU2_ART11["audits_energetiques"][1]["premiere_echeance"] == "2032-12-31"
    assert all(r["periodicite_annees"] == 4 for r in DERU2_ART11["audits_energetiques"])
    assert "32024L3019" in DERU2_ART11["source"]
    # tranches de benchmarks : couvrent tout EH >= 0, sans chevauchement
    assert BENCHMARKS_KWH_M3[0]["eh_max"] == BENCHMARKS_KWH_M3[1]["eh_min"] == 10000
    assert BENCHMARKS_KWH_M3[1]["eh_max"] == BENCHMARKS_KWH_M3[2]["eh_min"] == 100000
    assert BENCHMARKS_KWH_M3[2]["eh_max"] is None
    for t in BENCHMARKS_KWH_M3:
        assert 0 < t["kwh_m3_min"] < t["kwh_m3_max"]
    assert len(ISO_50001_EXIGENCES) == 8
    assert {c["clause"] for c in ISO_50001_EXIGENCES} >= {"6.2", "6.5", "6.6", "9.1", "9.2", "9.3", "10.1"}


# ---------------------------------------------------------------------------
# Surpresseur (compression isentropique)
# ---------------------------------------------------------------------------

def test_surpresseur_valeur_reference():
    res = puissance_surpresseur(100.0, 0.5)
    # w = (k/(k-1)).R.T.((p2/p1)^((k-1)/k) - 1) ; P = Q.Nm3/s * 1,293 * w / eta / 1000
    k, r_air, t = 1.4, 287.05, 293.15
    p1, p2 = 101325.0, 101325.0 + 0.5e5
    w = (k / (k - 1)) * r_air * t * ((p2 / p1) ** ((k - 1) / k) - 1)
    attendu_kw = (100.0 / 3600.0) * 1.293 * w / 0.70 / 1000.0
    assert res["puissance_kw"] == pytest.approx(attendu_kw, abs=1e-3)
    assert res["puissance_kw"] == pytest.approx(1.835, abs=1e-3)
    assert res["kwh_j"] == pytest.approx(res["puissance_kw"] * 24.0, abs=1e-2)
    assert res["travail_isentropique_j_kg"] == pytest.approx(w, abs=0.1)


def test_surpresseur_pression_croissante():
    p05 = puissance_surpresseur(100.0, 0.5)["puissance_kw"]
    p10 = puissance_surpresseur(100.0, 1.0)["puissance_kw"]
    assert p10 > p05


def test_surpresseur_erreurs():
    with pytest.raises(EauxError):
        puissance_surpresseur(0.0, 0.5)
    with pytest.raises(EauxError):
        puissance_surpresseur(100.0, -1.0)
    with pytest.raises(EauxError):
        puissance_surpresseur(100.0, 0.5, rendement=0.0)


# ---------------------------------------------------------------------------
# Bilan énergétique
# ---------------------------------------------------------------------------

def test_bilan_estime_postes_et_reemploi_briques_amont():
    res = bilan_energetique(1000.0, hmt_m=20.0, aor_kg_j=500.0,
                            kwh_autres_j=50.0, dco_eliminee_kg_j=300.0)
    assert res["mode"] == "estime"
    postes = {p["poste"]: p for p in res["postes"]}
    assert set(postes) == {"pompage", "aeration", "autres"}
    # le poste pompage réutilise bien eaux_dim.pompage (skill eaux_pompage)
    attendu_pompage = pompage(1000.0 / 24.0, 20.0, 0.7)["puissance_absorbee_kw"] * 24.0
    assert postes["pompage"]["kwh_j"] == pytest.approx(attendu_pompage, abs=1e-2)
    # le poste aération réutilise bien sor_depuis_aor (skill eaux_oxygene_opex)
    s = sor_depuis_aor(500.0, sOTE_pct=25.0)
    assert postes["aeration"]["detail"]["debit_air_nm3_h"] == s["debit_air_nm3_h"]
    assert postes["aeration"]["kwh_j"] > postes["pompage"]["kwh_j"]  # aération = poste dominant
    total = sum(p["kwh_j"] for p in res["postes"])
    assert res["kwh_total_j"] == pytest.approx(total, abs=0.05)
    assert res["kwh_total_j"] == pytest.approx(352.37, abs=0.1)
    assert res["kwh_m3"] == pytest.approx(0.3524, abs=1e-3)
    assert res["kwh_kg_dco"] == pytest.approx(1.1746, abs=1e-3)
    assert sum(p["part_pct"] for p in res["parts_pct"]) == pytest.approx(100.0, abs=0.5)
    assert res["warnings"]  # mode estimé -> avertissement


def test_bilan_mesure_et_ecart():
    res = bilan_energetique(1000.0, kwh_total_j=400.0, hmt_m=20.0, aor_kg_j=500.0)
    assert res["mode"] == "mesure"
    assert res["kwh_total_j"] == 400.0
    assert res["kwh_m3"] == 0.4
    assert "ecart_estime_vs_mesure_pct" in res
    # écart important -> warning
    res2 = bilan_energetique(1000.0, kwh_total_j=100.0, hmt_m=20.0, aor_kg_j=500.0)
    assert any("Écart > 20" in w for w in res2["warnings"])


def test_bilan_erreurs():
    with pytest.raises(EauxError):
        bilan_energetique(0.0)
    with pytest.raises(EauxError):
        bilan_energetique(1000.0, rendement=1.5)
    with pytest.raises(EauxError):
        bilan_energetique(1000.0, sOTE_pct=0.0)


# ---------------------------------------------------------------------------
# KPI énergétiques
# ---------------------------------------------------------------------------

def test_kpi_valeurs_reference():
    res = kpi_energie(1000.0, 352.3, kwh_renouvelable_j=50.0,
                      dco_entree_mg_l=450.0, dco_sortie_mg_l=45.0,
                      enb_kwh_m3=0.4, jours=30)
    assert res["kwh_m3"] == pytest.approx(0.3523, abs=1e-4)
    assert res["kwh_periode_kwh"] == pytest.approx(352.3 * 30, abs=0.1)
    # DCO éliminée depuis le bilan entrée-sortie : 1000 m3/j * (450-45) g/m3 / 1000 = 405 kg/j
    assert res["dco_eliminee_kg_j"] == pytest.approx(405.0, abs=1e-3)
    assert res["kwh_kg_dco"] == pytest.approx(352.3 / 405.0, abs=1e-3)
    assert res["part_enr_pct"] == pytest.approx(100.0 * 50.0 / 352.3, abs=1e-2)
    # charge EH = 1000 m3/j * 450 g/m3 / 1000 / 0,120 = 3750 EH -> tranche < 10 000 EH
    assert res["charge_eh"] == pytest.approx(3750.0, abs=1.0)
    assert res["tranche_benchmark"] == "< 10 000 EH"
    assert res["variation_vs_ref_pct"] == pytest.approx(100.0 * (0.3523 - 0.4) / 0.4, abs=1e-2)


def test_kpi_dco_saisie_directe_et_statuts():
    res = kpi_energie(10000.0, 5000.0, dco_eliminee_kg_j=2000.0)
    assert res["kwh_m3"] == 0.5
    assert res["kwh_kg_dco"] == 2.5
    assert res["statut_kwh_kg_dco"] == "dans la plage de référence"
    # kWh/m3 au-dessus de la plage >= 100 000 EH (0,3-0,7) si grosse station
    res2 = kpi_energie(10000.0, 15000.0, dco_entree_mg_l=600.0)  # 50 000 EH, kwh_m3=1,5 > plage 0,5-1,0
    assert res2["tranche_benchmark"] == "10 000 - 100 000 EH"
    assert res2["statut_kwh_m3"].startswith("au-dessus")
    assert any("audit énergétique" in w for w in res2["warnings"])


def test_kpi_erreurs():
    with pytest.raises(EauxError):
        kpi_energie(0.0, 100.0)
    with pytest.raises(EauxError):
        kpi_energie(1000.0, 100.0, dco_entree_mg_l=30.0, dco_sortie_mg_l=50.0)
    with pytest.raises(EauxError):
        kpi_energie(1000.0, 100.0, jours=0)


# ---------------------------------------------------------------------------
# Suivi ISO 50001
# ---------------------------------------------------------------------------

def test_iso50001_enpi_vs_enb_et_objectif():
    res = iso50001_suivi(352.3, 1000.0, 0.4, dco_eliminee_kg_j=405.0, ratio_cible=-10.0)
    assert res["enpi_kwh_m3"] == pytest.approx(0.3523, abs=1e-4)
    assert res["enpi_kwh_kg_dco"] == pytest.approx(0.8699, abs=1e-3)
    assert res["enb_kwh_m3"] == 0.4
    assert res["variation_enb_pct"] == pytest.approx(-11.93, abs=0.01)
    assert res["kwh_m3_cible"] == pytest.approx(0.36, abs=1e-4)
    assert res["objectif_atteint"] is True  # 0,3523 <= 0,36
    assert res["alerte"] is True            # |−11,93 %| > seuil 10 %
    assert res["statut"] == "alerte : variation EnPI > seuil"
    assert len(res["checklist_iso50001"]) == 8
    clauses_couvertes = {c["clause"] for c in res["checklist_iso50001"] if c["statut"].startswith("couvert")}
    assert {"6.2", "6.5", "6.6", "9.1"} <= clauses_couvertes
    assert any(c["clause"] == "9.2" and "documenter" in c["statut"] for c in res["checklist_iso50001"])


def test_iso50001_hors_objectif():
    res = iso50001_suivi(500.0, 1000.0, 0.4, ratio_cible=-10.0, seuil_alerte_pct=50.0)
    # EnPI = 0,5 > cible 0,36 -> hors objectif, sans alerte (seuil 50 %)
    assert res["objectif_atteint"] is False
    assert res["statut"] == "hors objectif ISO 50001"
    assert any("plan d'action" in a for a in res["actions"])


def test_iso50001_erreurs():
    with pytest.raises(EauxError):
        iso50001_suivi(100.0, 1000.0, 0.0)  # EnB requise
    with pytest.raises(EauxError):
        iso50001_suivi(100.0, 0.0, 0.4)


# ---------------------------------------------------------------------------
# Neutralité énergétique DERU 2 (art. 11)
# ---------------------------------------------------------------------------

def test_deru2_grosse_station_concernee_et_trajectoire():
    res = neutralite_deru2(352.3, 50.0, dco_charge_kg_j=30000.0, debut=2025)
    # 30 000 kg DCO/j / 0,120 = 250 000 EH -> concernée (>= 10 000 EH)
    assert res["charge_eh"] == 250000.0
    assert res["concerne_deru2_art11"] is True
    assert res["couverture_enr_pct"] == pytest.approx(100.0 * 50.0 / 352.3, abs=1e-2)
    assert res["ecart_kwh_j"] == pytest.approx(302.3, abs=0.1)
    assert res["objectif"] == {"echeance": "2045-12-31", "couverture_cible_pct": 100.0}
    traj = {p["annee"]: p for p in res["trajectoire"]}
    assert traj[2025]["couverture_enr_cible_pct"] == pytest.approx(14.2, abs=0.1)
    assert traj[2045]["couverture_enr_cible_pct"] == 100.0
    assert traj[2045]["effort_restant_kwh_j"] == 0.0
    # monotone croissant
    valeurs = [p["couverture_enr_cible_pct"] for p in res["trajectoire"]]
    assert valeurs == sorted(valeurs)
    # audits : >= 100 000 EH -> première échéance 2028, tous les 4 ans
    assert res["audits_energetiques"][0]["regle"]["seuil_eh"] == 100000
    assert res["audits_energetiques"][0]["prochaines_echeances"] == [2028, 2032, 2036, 2040, 2044]
    assert any("niveau national" in w for w in res["warnings"])


def test_deru2_petite_station_hors_perimetre():
    res = neutralite_deru2(352.3, 50.0, debit_m3_j=1000.0, dco_entree_mg_l=450.0, debut=2025)
    # charge = 1000 * 450 / 1000 = 450 kg/j -> 3750 EH < 10 000
    assert res["charge_eh"] == 3750.0
    assert res["concerne_deru2_art11"] is False
    assert res["audits_energetiques"] == []


def test_deru2_station_moyenne_audit_2032():
    # 1 500 kg DCO/j -> 12 500 EH : concernée, audit dès 2032 (10 000 - 100 000 EH)
    res = neutralite_deru2(1000.0, 100.0, dco_charge_kg_j=1500.0, debut=2030)
    assert res["concerne_deru2_art11"] is True
    assert res["audits_energetiques"][0]["regle"]["premiere_echeance"] == "2032-12-31"
    assert res["audits_energetiques"][0]["prochaines_echeances"][0] == 2032


def test_deru2_erreurs():
    with pytest.raises(EauxError):
        neutralite_deru2(0.0, 0.0)
    with pytest.raises(EauxError):
        neutralite_deru2(100.0, echeance="31/12/2045")
    with pytest.raises(EauxError):
        neutralite_deru2(100.0, debut=2050)


# ---------------------------------------------------------------------------
# Golden (hash SHA-256 des résultats canoniques) + sérialisation JSON
# ---------------------------------------------------------------------------

GOLDEN = {
    "puissance_surpresseur": ("640a86379d9b933f40eab76b3ba85739bbd596873a24beb0618d761880288edf",
                              lambda: puissance_surpresseur(100.0, 0.5)),
    "bilan_estime": ("fb09f0a6920c9fa2d9b1120e78fa59ef2343b10958f8e6ca15ba1eabd35bf136",
                     lambda: bilan_energetique(1000.0, hmt_m=20.0, aor_kg_j=500.0,
                                               kwh_autres_j=50.0, dco_eliminee_kg_j=300.0)),
    "bilan_mesure": ("583ff978340cb6b532ec555a025c151cb1b3e3feca89107a85ac5e31d3633e0c",
                     lambda: bilan_energetique(1000.0, kwh_total_j=400.0, hmt_m=20.0, aor_kg_j=500.0)),
    "kpi": ("055378dc3779059ed78e5487a0d64d069a8bcd8fdc6d42f60c16ffb03d3e1337",
            lambda: kpi_energie(1000.0, 352.3, kwh_renouvelable_j=50.0, dco_entree_mg_l=450.0,
                                dco_sortie_mg_l=45.0, enb_kwh_m3=0.4, jours=30)),
    "iso": ("2717d43f2b65f1eeda8bd946e5625e57dc53fee42b3db04490a36914a3df4de4",
            lambda: iso50001_suivi(352.3, 1000.0, 0.4, dco_eliminee_kg_j=405.0, ratio_cible=-10.0)),
    "deru2_grosse": ("6615932de4a273f25eb1bafef8c4d84930ff8dffb9873a8fcd150966bb5ce0cf",
                     lambda: neutralite_deru2(352.3, 50.0, dco_charge_kg_j=30000.0, debut=2025)),
    "deru2_petite": ("d21161ee0f157047559f680b3e4732f95dc82f9e86c5a5165fdf37217e94b2d2",
                     lambda: neutralite_deru2(352.3, 50.0, debit_m3_j=1000.0, dco_entree_mg_l=450.0, debut=2025)),
}


def test_golden_hash():
    for nom, (attendu, appel) in GOLDEN.items():
        res = appel()
        json.dumps(res, ensure_ascii=False)  # JSON-sérialisable
        assert _sha256(res) == attendu, f"dérive golden pour {nom}"
        assert "unites" in res and "sources" in res


# ---------------------------------------------------------------------------
# Skills (format, confiance, unités des paramètres, handlers)
# ---------------------------------------------------------------------------

def test_skills_structure():
    noms = [s.nom for s in SKILLS_ENERGIE]
    assert noms == ["eaux_bilan_energetique", "eaux_kpi_energie",
                    "eaux_iso50001_suivi", "eaux_neutralite_deru2"]
    assert set(SKILLS_ENERGIE_PAR_NOM) == set(noms)
    for s in SKILLS_ENERGIE:
        assert s.write is False
        assert s.confiance == 3  # chantier C31 : confiance 3 (non calé sur site)
        assert s.handler is not None
        for pname in s.params:
            assert unite_reconnue(pname), f"paramètre sans unité reconnue : {s.nom}.{pname}"


def test_skills_handlers_json_serialisables():
    for s in SKILLS_ENERGIE:
        res = s.handler()
        json.dumps(res, ensure_ascii=False)
        assert isinstance(res, dict)
        assert "unites" in res and "sources" in res, s.nom


def test_skills_dicts_export():
    dicts = skills_energie_dicts()
    assert len(dicts) == 4
    for d in dicts:
        assert d["nom"].startswith("eaux_")
        assert d["write"] is False and d["confiance"] == 3
        assert d["fonction"].startswith("_skill_eaux_")
        assert d["params"] and d["description"]
