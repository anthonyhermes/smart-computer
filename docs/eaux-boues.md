# Boues de STEP : filières & réglementation (chantier C36, lot 9x)

Domaine `eaux_boues_filiere` : calculs **100 % déterministes**, stdlib uniquement,
aucun appel LLM dans les calculs métier. Python 3.12+.

> ⚠️ **Limites** : les coûts de filières (EUR/t MB), les masses volumiques et les
> seuils PFAS de référence internationaux sont **indicatifs** (non calés sur site) —
> à remplacer par les prix de contrat et les analyses du site. Le screening
> réglementaire (`eaux_epandage_conforme`) est une aide à la décision : la conformité
> définitive relève de l'étude préalable d'épandage (art. R.211-33 du code de
> l'environnement) et du préfet. Aucun seuil réglementaire FR dans les boues pour
> les PFAS à date (2026-12) ; des arrêtés préfectoraux peuvent suspendre l'épandage.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_boues_filiere.py` | Tables embarquées sourcées + 4 fonctions déterministes + `BouesFiliereError` |
| `hermes_local/espaces/eaux_boues_filiere_skills.py` | `SKILLS_EAUX_BOUES_FILIERE` (4 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_boues_filiere.py` | Tests déterministes (28 tests avec le smoke) |
| `docs/eaux-boues.md` | Ce document |

Le câblage CLI + registre global (`BUILTIN_SKILLS`, `CONFIANCE_PAR_SKILL`,
`DOMAINES`, `skills_registry.json`) est fait **par le parent à l'intégration** ;
ce lot ne touche à aucun fichier existant.

## Skills (confiance 2–3, `write=false`)

| Skill | Confiance | Rôle |
|---|---|---|
| `eaux_boues_siccite` | 2 | Siccité & tonnage : production (kg MS/j), gâteau (t MB/an, m3/an), eau à retirer — enchaîne `eaux.production_boues` + `eaux.siccite_desydratation` (import) |
| `eaux_filiere_boues` | 3 | Bilan masse + coût des filières (liste CSV) : t MS/an, t MB/an, EUR/an par filière ; méthanisation : biogaz/énergie, **lien ADM1** (`eaux_watertap.digestion_anaerobie`) en import différé si `avec_adm1=true`, sinon repli explicite sur l'estimation simplifiée (0,35 Nm3 CH4/kg DCO dégradée) |
| `eaux_epandage_conforme` | 2 | Screening conformité épandage (arrêté du 8/01/1998 modifié) : teneurs limites, distances, périodes, dose, azote, plan d'épandage, lien PFAS |
| `eaux_boues_pfas` | 2 | Screening PFAS (µg/kg MS) : somme 22 PFAS, somme PFOA+PFOS+PFNA+PFHxS, PFOS ; seuils de référence internationaux ; surveillance obligatoire STEP ≥ 10 000 EH |

## API Python

```python
from hermes_local.espaces.eaux_boues_filiere import (
    siccite_tonnage, filiere_boues, epandage_conforme, pfas_screening,
    masse_volumique_boues, BouesFiliereError,
    TENEURS_LIMITES_BOUUES_MG_KG, TENEURS_LIMITES_SOLS_MG_KG, DISTANCES_ISOLEMENT_M,
    PFAS_LISTE_22, SEUILS_PFAS_REFERENCE_UG_KG, FILIERES_COUTS_EUR_T_MB, SOURCES,
)

# 1. Siccité & tonnage (bilan de conservation exact)
siccite_tonnage(debit_m3_j=1000, mes_in_g_m3=300, mes_out_g_m3=20,
                dco_in_g_m3=450, dco_out_g_m3=50, rendement_y=0.45,
                siccite_init_pct=4.0, siccite_cible_pct=20.0)
# -> boues_ms_kg_j=460, masse_gateau_t_an=839.5, volume_gateau_m3_an=799.52, ...

# 2. Bilan filière masse + coût (filères : epandage_liquide, epandage_solide, compostage,
#    methanisation, sechage, stockage, incineration, co_incineration, pyrolyse)
filiere_boues(boues_ms_t_an=1000, siccite_gateau_pct=20,
              filieres="epandage_solide,compostage", repartition="0.7,0.3")
filiere_boues(boues_ms_t_an=1000, filieres="methanisation", avec_adm1=True)  # lien ADM1

# 3. Conformité épandage (paramètres en chaînes "cle=valeur;...")
epandage_conforme(
    analyses_boues="cd=5;cr=500;cu=400;hg=5;ni=100;pb=300;zn=1200;pcb_somme_7_congeneres=0.2",
    analyses_sol="cd=1;zn=200",
    parcelle="surface_ha=20;dist_pt_eau_m=150;dist_cours_eau_m=40;dist_habitation_m=120;pente_pct=3;ph_sol=6.5",
    periode="sol_gele=0;neige=0;pluie_forte=0;sol_detrempe=0;zone_vulnerable=1",
    dose_t_ms_ha_3ans=20, apport_n_kg_ha_an=100, plan_epandage=True, pfas_conforme=True)
# -> {"conforme": True/False, "non_conformites": [...], "distances_minimales_m": {...}, ...}

# 4. Screening PFAS (µg/kg MS = ng/g MS)
pfas_screening(analyses_pfas_ug_kg="pfos=8;pfoa=6;pfna=1;pfhxs=0.5",
               seuil_ref="danemark", step_eh=50000)
# -> somme_22_pfas, somme_4, conforme vs seuils de référence, recommandation
```

Tous les handlers renvoient des dicts **JSON-sérialisables** avec un bloc
`unites` et un bloc `sources`.

## Référentiel réglementaire embarqué (sources versionnées dans `SOURCES`)

- **Arrêté du 8 janvier 1998 modifié** (décret n° 97-1133) — épandage des boues :
  - annexe I tableau 1b : teneurs limites dans les **boues** (mg/kg MS) — Cd 10,
    Cr 1000, Cu 1000, Hg 10, Ni 200, Pb 800, Zn 3000, Σ(Cr+Cu+Ni+Zn) 4000,
    PCB (7 congénères) 0,8, HAP (fluoranthène 5, benzo(b)fluoranthène 2,5,
    benzo(k)fluoranthène 2,5, benzo(a)pyrène 2, indéno(1,2,3-cd)pyrène 1,5) ;
  - annexe I tableau 2 : teneurs limites dans les **sols** (mg/kg sol sec) — Cd 2,
    Cr 150, Cu 100, Hg 1, Ni 50, Pb 100, Zn 300 ;
  - annexe II : **distances d'isolement** — 100 m des points d'eau/puits/forages/sources,
    35 m des berges des cours d'eau (200 m si pente > 7 %, 100 m en périmètre de
    captage éloigné), 100 m des immeubles habités/ERP/zones de loisirs ;
  - art. 11 : interdiction sur sol gelé, enneigé, détrempé ou par fortes pluies ;
    pH du sol < 6 interdit (sauf 3 conditions cumulées) ; pente > 7 % interdite.
- **Code de bonnes pratiques agricoles / directive 91/676/CEE (nitrates)** :
  dose maximale **30 t MS/ha sur 3 ans** ; plafond **170 kg N total/ha/an** en zone
  vulnérable ; étude préalable + programme prévisionnel d'épandage requis
  (art. R.211-33 et R.211-39 du code de l'environnement).
- **PFAS** : liste de surveillance des **22 substances** (20 PFAS de la directive
  (UE) 2020/2184 + 6:2 FTSA + 6:2 FTAB) ; campagne de surveillance obligatoire pour
  les STEP ≥ 10 000 EH (arrêté du 3 septembre 2025 modifié par l'arrêté du
  20 avril 2026 ; directive (UE) 2024/3019 « DERU 2 ») ; **aucun seuil FR** dans
  les boues à date — seuils de référence internationaux indicatifs embarqués :
  Danemark (somme 22 PFAS ≤ 400 µg/kg MS et PFOA+PFOS+PFNA+PFHxS ≤ 10 µg/kg MS),
  Canada (PFOS ≤ 50 µg/kg MS). En cas de dépassement : suspendre l'épandage,
  notifier le préfet, orienter vers une filière thermique (incinération/pyrolyse).
- **Coûts des filières** (EUR/t MB, indicatifs, ADEME/guides de filières 2024-2026)
  et **masses volumiques** des boues (1,00 t/m3 liquide < 10 % MS ; 1,02 t/m3 à
  10–20 % ; 1,05 t/m3 gâteau ≥ 20 % MS).

## Filières couvertes (`FILIERES_COUTS_EUR_T_MB`)

`epandage_liquide` (5–15 EUR/t MB), `epandage_solide` (25–40), `compostage` (60–100,
norme NF U 44-095 visée), `methanisation` (30–60, hors investissement, recette biogaz
valorisée à part — ne détruit ni ETM ni PFAS, le digestat retombe sous le même régime),
`sechage` (100–200), `stockage` (10–20), `incineration` (80–150), `co_incineration`
(50–90), `pyrolyse` (80–120, ex. PYREG/Suez — détruit les PFAS).

## Lien méthanisation ↔ ADM1 (`eaux_digestion`)

`filiere_boues(..., filieres="methanisation", avec_adm1=True)` tente d'appeler
`hermes_local.espaces.eaux_watertap.digestion_anaerobie` (modèle ADM1 WaterTAP) en
**import différé** (pattern WaterTAP) : si WaterTAP/Pyomo/IPOPT est absent, un
repli explicite est documenté dans `methanisation.lien_adm1` et l'estimation
simplifiée déterministe est retenue (0,35 Nm3 CH4/kg DCO dégradée, PCI CH4
9,94 kWh/Nm3, teneur CH4 du biogaz 62 %, rendement cogénération 38 %).

## Tests

```bash
cd /tmp/sc-c36 && BASE_DIR=/tmp/hb-c36 HERMES_BASE_DIR=/tmp/hb-c36 CACHE_DIR=/tmp/hc-c36 \
  .venv/Scripts/python.exe -m pytest tests/test_eaux_boues_filiere.py tests/smoke_test.py -q
# 28 passed
```

Vérifié : tables réglementaires complètes, valeurs de référence du bilan masse
(460 kg MS/j → 839,5 t MB/an à 20 % MS), coûts par filière, méthanisation (dont
repli ADM1), conformité épandage (cas nominal + 8 non-conformités), screening PFAS
(Danemark/Canada/sans seuil), structure des 4 skills (noms, `write=false`,
confiance 2–3, handlers JSON-sérialisables), import du module sans dépendance lourde.
