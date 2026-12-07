# HSE des procédés eau (chantier C38, lot 9x)

Domaine `eaux_hse` : **HSE des procédés de traitement des eaux** — ATEX biogaz
(ICPE 2781, zonage, DRPCE), classement ICPE des sites STEP/méthanisation,
stockage de produits dangereux (SEVESO, rétention, incompatibles) et résumés
de fiches de données de sécurité (FDS). 100 % local, déterministe, stdlib
uniquement, aucun appel LLM dans les calculs métier. Python 3.12+.

> ⚠️ **Toutes les sorties sont indicatives (niveau de confiance 2)** : le
> zonage ATEX définitif et le DRPCE sont du ressort de l'employeur assisté
> d'un bureau d'études compétent (méthode simplifiée EN 60079-10-1 ici) ;
> le classement ICPE/SEVESO doit être vérifié contre la nomenclature et la
> directive Seveso III en vigueur au jour de l'étude ; la **FDS officielle du
> fournisseur fait foi** (règlement (UE) 2020/878 / CLP). Ce module produit
> des fiches traçables, **pas des validations réglementaires**.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_hse.py` | Tables embarquées sourcées + fonctions déterministes (`HseError`) |
| `hermes_local/espaces/eaux_hse_skills.py` | `SKILLS_HSE` (4 skills, confiance 2, `write=False`) — enregistrés au registre global à l'intégration par le parent |
| `tests/test_eaux_hse.py` | Tests déterministes |
| `docs/eaux-hse.md` | Cette documentation |

Le câblage CLI (`hermes eaux hse ...`) et l'enregistrement dans
`skills_registry.json` sont faits **par le parent à l'intégration** ; ce lot
ne touche à aucun fichier partagé.

## Skills (confiance 2)

| Skill | Rôle |
|---|---|
| `eaux_atex_zonage` | Zonage ATEX préliminaire (zones 0/1/2, volume hypothétique Vz, catégorie de matériel 1G/2G/3G, mesures DRPCE) pour biogaz, méthane, H2S, propane, hydrogène |
| `eaux_icpe_rubriques` | Rubriques ICPE d'un site STEP/méthanisation : 2752 (STEP), 2781 (méthanisation), 2910 (combustion biogaz), 1530 (liquides inflammables), 4510/4511 (H400/H411) avec régimes A/DC/NC |
| `eaux_stockage_dangereux` | Classement SEVESO (règle de cumul seuils bas/haut, substances nommées méthanol/chlore/oxygène), rétention (max 100 % plus grand réservoir / 50 % volume total), séparations d'incompatibles, prescriptions |
| `eaux_fds_resume` | Résumé FDS 16 sections d'un produit usuel (FeCl3, NaOCl, NaOH, H2SO4, HCl, H3PO4, chaux, méthanol, H2O2, Cl2, ClO2, O2, polymère, Al2(SO4)3, biogaz) : pictogrammes SGH, mentions H, phrases P, stockage, EPI, premiers secours |

## API Python

```python
from hermes_local.espaces.eaux_hse import (
    atex_zonage, icpe_rubriques, stockage_dangereux, fds_resume,
    GAZ_ATEX, RUBRIQUES_ICPE, SEVESO_SEUILS, PRODUITS_FDS, HseError,
)

# Zonage ATEX d'un digesteur (biogaz, dégagement continu -> zone 0)
atex_zonage("biogaz", "digesteur", debit_fuite_nm3_h=0.5,
            volume_local_m3=100.0, debit_ventilation_m3_h=600.0)
# -> zone_0, vz_m3, extension_estimee_m, categorie_materiel, mesures_drpce...

# Classement ICPE d'une STEP de 150 000 EH avec méthanisation 150 t/j
icpe_rubriques(capacite_step_eh=150000.0, methanisation_t_j=150.0,
               combustion_mw=3.0, stockage_h400_t=120.0)

# Stockage : 150 t de javel (E1) -> SEVESO seuil bas ; rétention 50 m3 requise
stockage_dangereux("naocl=150,fecl3=20", capacites_reservoirs_m3="50,30",
                   retention_existante_m3=60.0)

# Résumé FDS du chlorure ferrique
fds_resume("fecl3")
```

Toutes les fonctions renvoient des dicts **JSON-sérialisables** avec unités
explicites (`unites`), avertissement et `sources` (références réglementaires
embarquées).

## Détails des calculs

- **ATEX** : méthode simplifiée de la NF EN 60079-10-1 — volume hypothétique
  `Vz = (dq/dt) / (k · c · LIE)` avec `c = débit ventilation / volume local`,
  `k = 0,25 / 0,5 / 1` selon le degré de dégagement (continu / 1ᵉʳ / 2ᵉ) ;
  extension estimée par sphère de volume Vz. Zones : continu → zone 0,
  premier degré → zone 1, second degré → zone 2. Équipements pré-codés :
  `digesteur`, `postcombustion`, `local_technique_biogaz`, `local_stockage_h2s`.
- **ICPE** : régimes par seuils (A = autorisation, DC = déclaration avec
  contrôle périodique, NC = sous le plancher de la nomenclature).
- **SEVESO** : règle de cumul `Σ qᵢ/Qᵢ` par famille (E1 100/200 t,
  E2 200/500 t, P3a gaz inflammables 50/200 t, O1 comburants 50/200 t) et
  substances nommées (méthanol 500/5 000 t, chlore 10/25 t, oxygène 200/2 000 t)
  ; seuil haut si `Σ qᵢ/Qᵢ_haut ≥ 1`, sinon seuil bas si `Σ qᵢ/Qᵢ_bas ≥ 1`.
- **Rétention** : `max(100 % du plus grand réservoir, 50 % du volume total)`.

## Limites

- Seuils ICPE/SEVESO **indicatifs** embarqués (source + révision dans
  `SOURCES`) : vérifier la nomenclature et Seveso III en vigueur ;
  certaines sous-rubriques fines ne sont pas modélisées.
- Zonage ATEX préliminaire : la ventilation réelle, les taux de dégagement
  mesurés et la géométrie du local priment sur l'estimation simplifiée ;
  le DRPCE complet (analyse de risque formalisée, plan d'actions, réexamen
  périodique) reste à rédiger par l'employeur.
- FDS embarquée = résumé CLP usuel ; la FDS fournisseur (16 sections
  complètes, révision à jour) fait foi.
- Aucune donnée ne quitte la machine (pur stdlib, aucune dépendance lourde,
  aucun import différé nécessaire ici).
