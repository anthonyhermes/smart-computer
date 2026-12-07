# Maintenance avancée des membranes (chantier C42, lot 9x)

Extension du domaine « eaux » pour la **maintenance avancée des membranes**
(RO/NF/UF/MF) : normalisation des performances à 25 °C, diagnostic du type de
colmatage (lois de Hermia), protocole de nettoyage en place (CIP), prévention
de l'entartrage (antiscalant) et indicateur prédictif de lavage.

Calculs **100 % déterministes, 100 % local** (stdlib uniquement, aucun appel
LLM dans les calculs métier), Python 3.12+. Niveau de confiance **3**
(corrélations empiriques usuelles, non calées sur site).

> ⚠️ **Valeurs indicatives** (TCF FilmTec, ASTM D4195, guides CIP constructeurs).
> Valider systématiquement avec la **fiche constructeur de la membrane** avant
> toute intervention.

Le module **réutilise par import** les skills existants sans les modifier :
`eaux_phase3.colmatage` (skill `eaux_colmatage`, lois de Hermia) et
`eaux_dim.permeabilite` / `eaux_dim.lsi_rsi` (skills `eaux_membrane_uf` /
`eaux_equilibres`). Le câblage CLI + registre global est fait par le parent à
l'intégration.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_membranes.py` | Moteur de calculs déterministes (réutilise `eaux_colmatage`/`eaux_membrane_uf` par import) |
| `hermes_local/espaces/eaux_membranes_skills.py` | `SKILLS_MEMBRANES` (3 skills, confiance 3, enregistrés à l'intégration) |
| `tests/test_eaux_membranes.py` | Tests déterministes |
| `docs/eaux-membranes.md` | Cette documentation |

## Fonctions du moteur

| Fonction | Rôle | Unités en entrée |
|---|---|---|
| `tcf_temperature(temperature_c, k=2640)` | TCF = exp(k·(1/T_K − 1/298,15)), réf 25 °C | °C |
| `normalisation(debit_permeat_m3_h, temperature_c, flux_lmh, ptm_bar, dp_bar, c_feed_mg_l, c_permeat_mg_l, debit_ref_m3_h, pi_osm_bar)` | débit/flux normalisés à 25 °C (×TCF), NDP = ΔP/TCF·(Q_ref/Q), passage de sels (1−Cp/Cf)·100 normalisé, Lp normalisée | m3/h, °C, LMH, bar, mg/L |
| `diagnostic_colmatage(temps_min, flux_lmh, dp_bar="")` | meilleur modèle de Hermia (R² max) parmi complet/standard/intermédiaire/gâteau via `eaux_colmatage`, mécanisme, réversibilité, type de CIP suggéré, tendance de ΔP | séries CSV (min, LMH, bar) |
| `antiscalant(ph, temperature_c, calcium_mg_l, tac_mg_l_caco3, tds_mg_l, sulfate_mg_l, barium_mg_l, strontium_mg_l, silice_mg_l)` | rapports de saturation (LSI CaCO3, Ksp CaSO4/BaSO4/SrSO4, SiO2/120 mg/L) + recommandation antiscalant (type, dose mg/L, acidification) | mg/L, °C |
| `protocole_cip(type_colmatage, type_membrane, volume_circuit_m3, debit_circulation_m3_h, ...qualité eau...)` | séquence CIP ordonnée (rinçages, lavage alcalin NaOH/EDTA/SDS ± biocide, lavage acide citrique), quantités de produits, durées, limites membrane, critère d'acceptation, prévention entartrage | str, m3, m3/h, mg/L |
| `indicateur_predictif(temps_j, valeurs, parametre, reference, seuil_pct)` | régression linéaire de la tendance (flux LMH ou NDP bar) : pente/j, jours avant seuil de lavage (10-15 %, ASTM D4195), niveau ok/surveillance/alerte/cip_requise | séries CSV (j, LMH ou bar) |

## Skills exposés (enregistrement à l'intégration)

| Skill | Description | Confiance |
|---|---|---|
| `eaux_membrane_normalisation` | Normalisation à 25 °C : débit/flux (TCF), NDP, passage de sels normalisé, Lp normalisée, seuils de lavage 10-15 % | 3 |
| `eaux_cip_protocole` | Protocole CIP adapté au colmatage et à la membrane + antiscalant recommandé | 3 |
| `eaux_fouling_diagnostic` | Type de colmatage dominant (Hermia, R² max) + tendance de ΔP + CIP suggéré | 3 |

Tous `write=False` ; les handlers renvoient des dicts JSON-sérialisables avec
unités et sources.

## Formules et sources

- **TCF** (FilmTec/DuPont) : `TCF = exp(K·(1/T_K − 1/298,15))`, K ≈ 2640 (BW) ;
  TCF(25 °C) = 1, TCF(15 °C) ≈ 1,36. Débit/flux normalisés : `Q_n = Q·TCF`.
- **NDP** (ASTM D4195) : `NDP = ΔP/TCF · (Q_ref/Q)` (correction viscosité via TCF,
  puis débit). **Lp normalisée** : `Lp_n = J_n/(NDP − π_osm)` (via `eaux_dim.permeabilite`).
- **Passage de sels** : `SP = (1 − C_perméat/C_alim)·100 %`, normalisé au débit de
  référence. Seuils de lavage usuels : −10/15 % de débit/flux normalisé, +15 % de
  NDP, +10 % de passage de sels.
- **Hermia** : fit linéaire de `t/J^n` vs `t` (n = 2 gâteau, 1,5 standard, 1
  intermédiaire) et `ln J` vs `t` (complet), R² par modèle — réutilise
  `eaux_phase3.colmatage` (skill `eaux_colmatage`).
- **Antiscalant** : SR(CaSO4) = [Ca²⁺][SO4²⁻]/2,4·10⁻⁵, SR(BaSO4)/Ksp = 1,08·10⁻¹⁰,
  SR(SrSO4)/3,2·10⁻⁷ (mol²/L² à 25 °C), SiO2 vs 120 mg/L, CaCO3 via LSI
  (`eaux_dim.lsi_rsi`, SR ≈ 10^LSI, seuil LSI > 0,5). Dose empirique 2-8 mg/L,
  phosphonate si sulfates/silice, polyacrylate sinon.
- **CIP** : rinçage → alcalin (NaOH 0,1 % + EDTA 0,1 % + SDS 0,1 %, pH 11-12,
  T ≤ limite membrane ; biofilm : + DBNPA et trempage 240 min) → rinçage → acide
  (citrique 2 %, pH 2-3, carbonates/métaux ; inefficace sur sulfates/silice) →
  rinçage final → contrôle (≥ 95 % de flux normalisé récupéré, NDP < 1,15× réf).
  Limites indicatives : RO/NF pH 2-12, T ≤ 45 °C, P < 4 bar ; UF/MF pH 2-13,
  T ≤ 40 °C, P < 3 bar.

## Exemples (API Python)

```python
from hermes_local.espaces.eaux_membranes import (
    normalisation, diagnostic_colmatage, protocole_cip, indicateur_predictif,
)

normalisation(debit_permeat_m3_h=100, temperature_c=15, flux_lmh=25,
              ptm_bar=12, dp_bar=1.5, c_feed_mg_l=1000, c_permeat_mg_l=10,
              debit_ref_m3_h=100, pi_osm_bar=1.0)
# -> {"tcf": 1.3597, "debit_normalise_25c_m3_h": 135.97, "ndp_bar": 1.1, ...}

diagnostic_colmatage("0,30,60,90,120", "30,28.5,27.1,25.8,24.6", dp_bar="1.0,1.1,1.3,1.6,2.0")
# -> {"modele_dominant": "complet", "r2": ~1.0, "type_colmatage_cip": "mixte", ...}

protocole_cip("entartrage_carbonate", "ro", volume_circuit_m3=10, debit_circulation_m3_h=50,
              ph_alim=8.3, calcium_mg_l=400, tac_mg_l_caco3=300, tds_mg_l=3000, sulfate_mg_l=1500)
# -> étapes CIP + prevention_entartrage.recommandation (antiscalant phosphonate, dose mg/L)

indicateur_predictif("0,10,20,30", "100,97,94,91", parametre="flux", reference=100.0)
# -> {"pente_par_jour": -0.3, "jours_avant_cip": 3.3, "niveau": "alerte"}
```

## Limites

- Corrélations usuelles (TCF K=2640, Ksp, solubilité SiO2, doses d'antiscalant,
  recettes CIP) **non calées sur site** : niveau 3, à valider avec la fiche
  constructeur et les mesures de l'installation (NDP de référence, flux de
  référence au démarrage).
- L'indicateur prédictif est une régression linéaire (tendance locale) ; il ne
  remplace pas une analyse de la cause racine (diagnostic Hermia + ΔP).
- Aucun modèle lourd (WNTR, WaterTAP) n'est requis : stdlib uniquement.
