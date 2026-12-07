# Efficacité énergétique des STEP & ISO 50001 — chantier C31 (lot 9x)

Calculs **100 % locaux et déterministes** (stdlib uniquement, aucun appel LLM, aucune dépendance
lourde) pour le bilan électrique d'une station d'épuration (STEP), ses KPI énergétiques
(kWh/m³, kWh/kg DCO éliminée), le suivi ISO 50001:2018 et la trajectoire de neutralité
énergétique imposée par la **DERU 2, art. 11** (directive (UE) 2024/3019).

> **Avertissement** : résultats de **niveau de confiance 3** (voir
> `hermes_local/core/fiche.py` `NIVEAUX_CONFIANCE`) — dimensionnement préliminaire / aide au
> pilotage, **non calé sur site**. Les plages de référence embarquées sont indicatives. Ce module
> produit des fiches traçables, pas des validations réglementaires.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_energie.py` | Bibliothèque de calculs (stdlib uniquement) |
| `hermes_local/espaces/eaux_energie_skills.py` | `SKILLS_ENERGIE` : 4 définitions de skills (confiance 3) pour le registre global |
| `tests/test_eaux_energie.py` | Tests à valeurs de référence + golden SHA-256 |
| `docs/eaux-energie.md` | Ce document |

Le câblage CLI + registre global (`cli.py`, `BUILTIN_SKILLS`, `skills_registry.json`) est fait
**par le parent à l'intégration** — ce lot ne touche à aucun fichier existant.

## Skills (confiance 3, `write=False`)

| Skill | Rôle |
|---|---|
| `eaux_bilan_energetique` | Bilan élec STEP (kWh/j) par poste : pompage (HMT), aération (AOR→SOR→air→surpresseur), autres ; kWh/m³, kWh/kg DCO |
| `eaux_kpi_energie` | KPI : kWh/m³, kWh/kg DCO éliminée, part ENR %, position vs benchmarks selon la taille (EH), évolution vs EnB |
| `eaux_iso50001_suivi` | Suivi ISO 50001:2018 : EnPI vs EnB, objectif chiffré (`ratio_cible`), alertes, checklist des clauses |
| `eaux_neutralite_deru2` | Trajectoire DERU 2 art. 11 : périmètre (≥ 10 000 EH), couverture ENR %, paliers jusqu'au 31/12/2045, audits tous les 4 ans |

## Formules (avec unités)

- **Pompage** (réutilise `eaux_dim.pompage`, brique du skill `eaux_pompage`) :
  P_hyd = ρ·g·Q·HMT (W), P_abs = P_hyd/η ; Q en m³/s, HMT en m, ρ = 1000 kg/m³, g = 9,81 m/s².
- **Aération** (réutilise `eaux_dim.sor_depuis_aor`, brique du skill `eaux_oxygene_opex`) :
  SOR = AOR·Cs20 / (α·(β·Cs20 − C)·θ^(T−20)) ; débit d'air = SOR / (0,28·SOTE) en Nm³/j.
- **Surpresseur** (compression isentropique de l'air) :
  w = (k/(k−1))·R·T·((p2/p1)^((k−1)/k) − 1) en J/kg, avec k = 1,4, R = 287,05 J/(kg·K),
  T = 293,15 K, p2 = p_atm + pression_bar·10⁵ ; P (kW) = Q(Nm³/s)·1,293·w/η/1000, η = 0,70.
- **KPI** : kWh/m³ = kWh/j ÷ m³/j ; DCO éliminée (kg/j) = Q(m³/j)·(DCO_in − DCO_out)(mg/L)/1000
  (mg/L = g/m³) ; kWh/kg DCO = kWh/j ÷ kg DCO/j ; part ENR (%) = 100·kWh ENR/kWh total ;
  charge (EH) = Q·DCO_in/1000/0,120 (120 g DCO/EH/j).
- **ISO 50001:2018** : EnPI = kWh/m³ ; EnB = `enb_kwh_m3` ; variation (%) = 100·(EnPI−EnB)/EnB ;
  cible = EnB·(1 + `ratio_cible`/100) ; alerte si |variation| > `seuil_alerte_pct`.
- **DERU 2 art. 11** : couverture ENR (%) = 100·kWh ENR/kWh ; trajectoire linéaire de la
  couverture actuelle à 100 % au 31/12/2045 (hypothèse conso constante) ; audits énergétiques
  tous les 4 ans, première échéance 31/12/2028 si ≥ 100 000 EH, 31/12/2032 si 10 000–100 000 EH.

## Référentiels embarqués (versionnés, source + révision)

- `BENCHMARKS_KWH_M3` : plages indicatives kWh/m³ selon la taille — < 10 000 EH : 0,8–1,5 ;
  10 000–100 000 EH : 0,5–1,0 ; ≥ 100 000 EH : 0,3–0,7. Plage kWh/kg DCO éliminée : 1,0–3,0.
  Source : littérature STEP (agences de l'eau FR, IWA/STOWA ~2010-2020), révision 2025-01.
- `DERU2_ART11` : directive (UE) 2024/3019, JOUE L 2024/3019 du 12/12/2024 (CELEX 32024L3019),
  art. 11 — entrée en vigueur 01/01/2025, transposition avant le 31/07/2027, seuil 10 000 EH,
  échéance 31/12/2045, audits 4 ans (2028 / 2032). L'obligation s'évalue **au niveau national**.
- `ISO_50001_EXIGENCES` : clauses ISO 50001:2018 (4.4.3, 6.2, 6.5, 6.6, 9.1, 9.2, 9.3, 10.1).

## Exemples chiffrés (vérifiés par les tests)

- Surpresseur 100 Nm³/h à 0,5 bar rel, η = 0,70 → **1,835 kW**, soit 44,04 kWh/j.
- Bilan estimé, 1000 m³/j, HMT 20 m (η 0,7), AOR 500 kg O₂/j (SOTE 25 %), autres 50 kWh/j →
  **352,4 kWh/j** (pompage ~77,9 ; aération ~224,5 ; autres 50), soit **0,3524 kWh/m³** et
  **1,1746 kWh/kg DCO** (300 kg/j éliminés). L'aération est le poste dominant (~64 %).
- KPI, 352,3 kWh/j sur 1000 m³/j, DCO 450 → 45 mg/L → 405 kg/j éliminés → **0,8699 kWh/kg DCO** ;
  station de 3 750 EH (tranche < 10 000 EH) ; EnB 0,4 kWh/m³ → variation −11,93 %.
- DERU 2, station de 30 000 kg DCO/j = **250 000 EH** (concernée) : couverture ENR 50/352,3 =
  **14,19 %**, écart 302,3 kWh/j, paliers 2025→2045 (14,2 % → 100 %), audits 2028, 2032, 2036,
  2040, 2044.

## Limites

- Niveau 3 : bilan estimé à partir du procédé (HMT, AOR, SOTE) — préférer le mode mesuré
  (`kwh_total_j`) quand le compteur général est disponible ; un écart > 20 % entre estimation
  et mesure déclenche un warning.
- Benchmarks indicatifs (littérature), non calés sur site ; la tranche EH dépend de la DCO entrée.
- DERU 2 art. 11 : l'obligation de neutralité s'évalue au **niveau de l'État membre** ; le
  résultat par station est une aide à la trajectoire (production ENR propre, l'achat d'ENR ne
  compte pas), pas une conformité réglementaire. Trajectoire linéaire à consommation constante.
- ISO 50001 : seules les clauses calculatoires (EnB, EnPI, objectifs, mesurage) sont évaluées ;
  revue énergétique, audit interne, revue de direction et NC restent des processus documentaires.
- Aucune dépendance lourde ; si un modèle lourd était ajouté, il suivrait le pattern d'import
  différé avec fallback explicite de `eaux_watertap.py`.
