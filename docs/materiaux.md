# Matériaux & compatibilité produits (chantier C22, lot 9)

Domaine `materiaux` : données embarquées (stdlib uniquement) et calculs **100 % déterministes**,
sans aucun appel LLM dans les calculs métier. Python 3.12+.

> ⚠️ **Toutes les données sont indicatives** (abaques usuels). Valider systématiquement
> avec les **fiches fournisseurs** et les normes applicables (EN 10216, ASME B31.3/B36.19,
> EN 10034…) avant toute décision de chantier.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/materiaux.py` | Tables embarquées + fonctions déterministes |
| `hermes_local/cli_materiaux.py` | Commandes CLI `materiaux ...` (handlers + `register(sub)`) |
| `hermes_local/espaces/materiaux_skills.py` | `SKILLS_MATERIAUX` (5 skills, enregistrés à l'intégration) |
| `tests/test_materiaux.py` | Tests déterministes |

## CLI

```bash
# Compatibilité matériau x produit (note A=excellent … D=à proscrire)
python -m hermes_local.cli materiaux compat --materiau inox_316l --produit h2so4 --conc 98 --temperature 40 --json
python -m hermes_local.cli materiaux compat --materiau PVC --produit "acide chlorhydrique"

# Limites d'un matériau (T_max, P_max à 20 °C, Rm, densité)
python -m hermes_local.cli materiaux limites pvdf

# Poids
python -m hermes_local.cli materiaux poids tuyau   --materiau acier_carbone --de 60.3 --ep 3.65 --longueur 6 --json
python -m hermes_local.cli materiaux poids tole    --materiau inox_316l --longueur 2 --largeur 1 --ep 2
python -m hermes_local.cli materiaux poids profile --materiau acier_carbone --profil IPE200 --longueur 12

# Sectionnement tuyauterie (Barlow simplifié) + schedule/PN recommandés
python -m hermes_local.cli materiaux epaisseur --pn 10 --dn 100 --materiau inox_316l --json
python -m hermes_local.cli materiaux epaisseur --pn 100 --dn DN100 --materiau acier_carbone --fluide hcl

# Choix de matériau pour une filière multi-produits
python -m hermes_local.cli materiaux choix-filiere --produits "cl2=100=20,h2so4=98=40" --pression 6 --json
```

Toutes les commandes acceptent `--json`. Alias acceptés : `acier` → `acier_carbone`,
`Téflon` → `ptfe`, `javel` → `naocl`, `chlore` → `cl2`, `soude` → `naoh`, etc.

## API Python

```python
from hermes_local.espaces.materiaux import (
    compatibilite, limites, densite,
    poids_tuyau, poids_tole, masse_lineaire_profile, poids,
    epaisseur_tuyau, choix_materiau_filiere, parse_filiere,
    TABLE_COMPATIBILITE, LIMITES_MATERIAUX, DENSITES,
    MATERIAUX, PRODUITS, MateriauxError,
)

compatibilite("inox_316l", "h2so4", concentration_pct=100, temperature_c=20)
# -> {"note": "A", "note_libelle": "excellent", "commentaire": ..., "regles_appliquees": [...], ...}

limites("pvdf")                 # {"t_max_c": 140.0, "p_max_bar_20c": 16.0, "rm_mpa": 50.0, ...}
poids_tuyau("acier_carbone", diametre_exterieur_mm=60.3, epaisseur_mm=3.65, longueur_m=6.0)  # ~30.6 kg
poids_tole("inox_316l", longueur_m=2, largeur_m=1, epaisseur_mm=2)                          # 32 kg
poids("acier_carbone", "profile", {"profil": "IPE200", "longueur_m": 12})                   # 268.8 kg
epaisseur_tuyau(pn_bar=10, dn="100", materiau="inox_316l", fluide="eau", coef_securite=3.0)
choix_materiau_filiere([("cl2", 100, 20)], pression_bar=6.0)   # -> pvdf (note A)
```

## Tables embarquées

- **Matériaux (15)** : `inox_316l`, `inox_304`, `pvc`, `cpvc`, `pp`, `pvdf`, `ptfe`, `pe`,
  `epdm`, `fkm`, `nbr`, `acier_carbone`, `fonte`, `hastelloy_c`, `titane`.
- **Produits (14)** : `h2so4`, `hcl`, `hno3`, `hf`, `h3po4`, `naoh`, `naocl`, `cl2`,
  `fecl3`, `h2o2`, `acide_acetique`, `nacl`, `solvants`, `eau`.
- `TABLE_COMPATIBILITE` : note A–D par couple, ajustée ensuite par des **règles déterministes**
  (T > T_max → D ; déclassement au-delà d'un seuil de température par matériau ; piqûres
  chlorures + inox > 40 °C ; passivation acier/fonte par H₂SO₄ ≥ ~65 % ; déclassement
  concentration PVC/CPVC + H₂SO₄…).
- `LIMITES_MATERIAUX` : `t_max_c`, `p_max_bar_20c`, `rm_mpa` par matériau.
- `DENSITES` (kg/m³), `PROFILES_MASSE_LINEAIRE_KG_M` (IPE/HEA/UPN, acier, table simplifiée),
  `DN_DE_MM` et `SCHEDULES_EPAISSEURS_MM` (SCH10S/SCH40/SCH80, ASME B36.19).

## Formules

- Poids tuyau : `V = π/4 · (De² − Di²) · L`, `masse = V · ρ`.
- **Barlow simplifié** : `e_min (mm) = P(MPa) · De(mm) / (2 · (Rm/CS + P(MPa)))`,
  avec `P = pn_bar × 0.1 MPa`, `CS` = coefficient de sécurité (> 1, défaut 3).
  Le schedule recommandé est le plus petit schedule usuel d'épaisseur ≥ `e_min` ;
  le PN recommandé est le palier standard (PN10…PN100) couvrant `pn_bar`.
- **Choix filière** : rejet si T ou P hors limites du matériau, ou note D pour un produit ;
  classement par note minimale (pire produit) décroissante, puis somme des notes, puis
  ordre de la liste `MATERIAUX` (déterministe).

## Skills (enregistrement à l'intégration)

| Skill | Confiance | Description |
|---|---|---|
| `materiaux_compatibilite_chimique` | 1 (table) | Note A–D matériau × produit |
| `materiaux_limites_materiau` | 1 (table) | T_max / P_max / Rm / densité |
| `materiaux_poids_materiaux` | 1 (géométrie exacte) | Poids tuyau / tôle / profilé |
| `materiaux_epaisseur_tuyauterie` | 3 (dimensionnement préliminaire) | Barlow + schedule + PN |
| `materiaux_choix_materiau_filiere` | 2 (décision préliminaire sur tables) | Matériau optimal multi-produits |

Niveaux `core.fiche.NIVEAUX_CONFIANCE` : 1 = calcul exact/table, 2 = hypothèses standard,
3 = dimensionnement préliminaire non calé sur site, 4 = modèle non calé.

## Limites & risques

- Données **indicatives** : valider avec les fiches fournisseurs (ex. Cole-Parmer, chartes
  de résistance chimique des plasticiens) et les normes ; les règles de concentration/température
  sont des simplifications (ex. passivation H₂SO₄/acier).
- `P_max à 20 °C` est une valeur indicative par matériau (les PN réels dépendent du schedule,
  des joints et de la température — utiliser les tables de déclassement en température).
- Profilés : masses linéiques acier (table simplifiée) ; pour un autre matériau, la masse
  est ramenée par le rapport des masses volumiques.
- Le choix de filière ne gère pas les coûts, la disponibilité ni la tenue mécanique
  au-delà de la pression/PN indicative.
