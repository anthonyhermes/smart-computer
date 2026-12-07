# Quaternaire micropolluants — DERU 2 (chantier C37, lot 9x)

Traitement quaternaire des eaux résiduaires urbaines : **12 substances cibles**,
**rendement moyen ≥ 80 %**, **dimensionnement ozonation et charbon actif (CAP/GAC)**,
**échéancier réglementaire directive (UE) 2024/3019 (art. 8)** et **coûts indicatifs**.

Calculs **100 % déterministes, stdlib uniquement, 100 % local** (aucune dépendance
lourde ; si un modèle externe devait être branché plus tard, le pattern d'import
différé est celui de `eaux_watertap.py`). Python 3.12+. Ce module **complète
`eaux_gac` (charbon actif tertiaire, `eaux.py`) sans le modifier** : la branche GAC
importe et réutilise `eaux.gac_freundlich`.

> ⚠️ **Données indicatives** : les coûts et paramètres de procédé (dose O3, dose CAP,
> EBCT, durée de vie du lit…) sont des ordres de grandeur de littérature/étude JRC,
> à caler par **essais pilotes et suivi analytique des 12 substances**. Le module
> produit des fiches traçables (unités + sources), **pas des validations
> réglementaires** — la transposition française de la DERU 2 (décrets/arrêtés en
> cours, échéance 31/07/2027) peut préciser les modalités.

## Cadre réglementaire embarqué (source + révision)

Directive **(UE) 2024/3019** du 27/11/2024 (JO L 12.12.2024, CELEX 32024L3019) :
entrée en vigueur **01/01/2025**, transposition au plus tard **31/07/2027**.

- **Article 8 §1** — STEP **≥ 150 000 EH** : traitement quaternaire exigé pour
  **20 % des STEP au 31/12/2033**, **60 % au 31/12/2039**, **100 % au 31/12/2045**.
- **Article 8 §2** — liste nationale des **zones à risque micropolluants** établie au
  **31/12/2030** (captages eau potable, baignade, aquaculture, lacs, cours d'eau à
  dilution < 10, Natura 2000, eaux côtières/transitoires/marines…), révisée en 2033
  puis tous les 6 ans.
- **Article 8 §4** — agglomérations **≥ 10 000 EH** rejetant dans une zone listée :
  quaternaire pour **10 % au 31/12/2033**, **30 % au 31/12/2036**, **60 % au
  31/12/2039**, **100 % au 31/12/2045**.
- **Article 8 §5** — zone ajoutée à la liste : conformité dans les **7 ans**.
- **Article 8 §8** — **REUT** : quaternaire requis lorsque l'évaluation des risques
  (règlement (UE) 2020/741) l'exige.
- **Annexe I, partie B, tableau 3** — performance du quaternaire : **moyenne
  arithmétique ≥ 80 %** des taux de réduction de **12 substances indicatrices**
  (méthodes de suivi en charge : annexe I, partie C) :
  - catégorie 1 « très facilement traitables » (8) : amisulpride (71675-85-9),
    carbamazépine (298-46-4), citalopram (59729-33-8), clarithromycine (81103-11-9),
    diclofénac (15307-86-5), hydrochlorothiazide (58-93-5), métoprolol (51384-51-1),
    venlafaxine (93413-69-5) ;
  - catégorie 2 « facilement traitables » (4) : benzotriazole (95-14-7), candésartan
    (139481-59-7), irbésartan (138402-11-6), mélange 4-/5-méthylbenzotriazole
    (29878-31-7 / 136-85-6).

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_quaternaire.py` | Référentiels embarqués (12 substances, paliers art. 8, paramètres procédé) + 4 fonctions déterministes + `QuaternaireError` |
| `hermes_local/espaces/eaux_quaternaire_skills.py` | `SKILLS_QUATERNAIRE` (4 skills, `write=False`, confiance 3) — enregistrés à l'intégration par le parent |
| `tests/test_eaux_quaternaire.py` | Tests déterministes (table réglementaire, rendements, ozonation, CAP/GAC, échéancier, skills) |
| `docs/eaux-quaternaire.md` | Ce document |

Aucun fichier existant modifié (ni `cli.py`, ni `skills.py`, ni `registry.py`,
ni `skills_registry.json`, ni `eaux*.py` existants) : le câblage CLI + registre
global est fait par le parent à l'intégration.

## API Python

```python
from hermes_local.espaces.eaux_quaternaire import (
    SUBSTANCES_CIBLES, RENDEMENT_MIN_PCT, ECHEANCIER_ART8_S1, ECHEANCIER_ART8_S4,
    QuaternaireError,
    liste_substances_cibles, rendement_quaternaire,
    ozonation_dim, cap_quaternaire, deru2_echeancier,
)

liste_substances_cibles()                       # 12 substances + source DERU 2

# Rendement quaternaire (µg/L ou kg/j si débit fourni) — conformité 80 % / 12 substances
rendement_quaternaire(
    debit_m3_j=10000.0,
    concentrations='{"carbamazépine": {"entree_ug_l": 0.4, "sortie_ug_l": 0.04}, ...}',
)
# -> {"rendement_moyen_pct": ..., "conforme": True/False, "detail_par_substance": [...], ...}

ozonation_dim(debit_m3_j=10000.0, dose_o3_g_m3=8.0, conso_kwh_m3=0.10,
              temps_contact_min=15.0, prod_unitaire_kg_h=10.0,
              capex_eur_m3_j=50.0, opex_eur_m3=0.08)
# -> production O3 kg/j, kWh/j, volume contacteur m3, générateurs N+1, CAPEX/OPEX

cap_quaternaire(debit_m3_j=10000.0, traitement="pac", dose_cap_mg_l=20.0,
                prix_reactif_eur_kg=2.0)                      # CAP poudre
cap_quaternaire(debit_m3_j=10000.0, traitement="gac", c0=0.4, ce=0.05,
                k=5.0, n=2.5, ebct_min=15.0)                  # filtres GAC (via eaux_gac)

deru2_echeancier(quantites='{"charge_eh": 200000}')                    # ou debit_m3_j + dco_entree_mg_l
deru2_echeancier(debit_m3_j=25000.0, dco_entree_mg_l=810.0)             # 150 000 EH
deru2_echeancier(quantites='{"charge_eh": 50000}', cas_usage="zone_risque")
```

Charge EH : fournie explicitement (`quantites={"charge_eh": N}`) ou calculée
`debit_m3_j × dco_entree_mg_l / 135 g DCO/j/EH` (1 EH = 60 g DBO5/j, directive 91/271 ;
ratio DCO/DBO5 ≈ 2,25 → 135 g DCO/j/EH).

## Skills (enregistrement à l'intégration par le parent)

| Skill | Rôle | Confiance |
|---|---|---|
| `eaux_quaternaire_rendement` | moyenne des taux de réduction des 12 substances cibles, conformité ≥ 80 % | 3 |
| `eaux_ozonation_dim` | pré-dimensionnement ozonation (O3 kg/j, kWh, contacteur, générateurs N+1, CAPEX/OPEX) | 3 |
| `eaux_cap_quaternaire` | CAP poudre (dose, conso, coût) ou filtres GAC (via `eaux_gac`, EBCT, filtres, renouvellement) | 3 |
| `eaux_deru2_echeancier` | échéancier art. 8 DERU 2 (paliers 2033/2036/2039/2045, prochaine échéance, REUT §8) | 3 |

Niveau 3 = dimensionnement préliminaire déterministe / abaques réglementaires
embarqués, **non calé sur site** (voir `core.fiche.NIVEAUX_CONFIANCE`). Les noms de
paramètres respectent la règle des suffixes d'unités (`core.fiche.unite_reconnue`),
testée dans `tests/test_eaux_quaternaire.py`. Handlers `write=False`, résultats
JSON-sérialisables avec `unites` et `sources`.

## Paramètres de procédé indicatifs (hypothèses, à caler)

| Paramètre | Défaut | Plage usuelle | Unité |
|---|---|---|---|
| dose O3 | 8 | 5–15 | g O3/m³ |
| conso élec ozonation | 0,10 | ~0,05–0,30 (≈10–20 kWh/kg O3 à l'air) | kWh/m³ |
| temps de contact | 15 | 10–20 | min |
| production unitaire générateur | 10 | — | kg O3/h (redondance N+1 ajoutée) |
| CAPEX ozonation | 50 | 20–120 | €/(m³/j) de capacité |
| OPEX ozonation | 0,08 | 0,03–0,20 | €/m³ traité |
| dose CAP (poudre) | 20 | 10–30 | mg/L |
| prix charbon actif | 2,0 | 1,5–3,0 | €/kg |
| EBCT filtres GAC | 15 | 10–20 | min |
| durée de vie lit GAC | 365 | — | j (avant réactivation) |

Sources : littérature procédé + étude JRC/Commission sur les coûts de la DERU 2
(révision consultée 2026-12) — voir `SOURCE_PROCEDE` dans le module.

## Tests

```bash
cd /tmp/sc-c37 && git checkout -b vibe/lot9x-c37-quaternaire origin/main
BASE_DIR=/tmp/hb-c37 HERMES_BASE_DIR=/tmp/hb-c37 CACHE_DIR=/tmp/hc-c37 \
  python -m pytest tests/test_eaux_quaternaire.py tests/smoke_test.py -q
```

## Limites

- Coûts et paramètres de procédé **indicatifs** (niveau 3, non calés sur site) :
  la dose O3/CAP visant 80 % sur les 12 substances se cale par essais pilotes.
- La conformité DERU 2 est évaluée ici sur les données fournies ; le suivi
  réglementaire (annexe I partie C, tableau 4 — échantillons non conformes) reste
  du ressort de l'autosurveillance de l'exploitant.
- Transposition française en cours (échéance 31/07/2027) : la liste nationale des
  zones à risque (art. 8 §2) et les modalités de l'EPR (art. 9, financement
  quaternaire par les producteurs de pharmaceutiques/cosmétiques) ne sont pas
  modélisées ici.
- Pas de dépendance lourde (stdlib uniquement) ; aucun appel réseau.
