# Prétraitement industriel & convention de déversement (chantier C34, lot 9x)

Domaine `eaux_pretraitement` : caractérisation d'un effluent industriel,
admissibilité au réseau collectif (convention de déversement), et
dimensionnement des prétraitements usuels — **bac à graisse**, **déshuilage**,
**tamisage/dégrillage**. Calculs **100 % déterministes**, stdlib uniquement,
100 % local, sans aucun appel LLM dans les calculs métier. Python 3.12+.

> ⚠️ **Seuils indicatifs** : les valeurs limites embarquées (`SEUILS_RACCORDEMENT`)
> sont les seuils *usuels* de raccordement au réseau collectif (RSDT type,
> métaux selon l'arrêté du 2 février 1998 modifié). **La convention de
> déversement signée avec la collectivité prime toujours** : la surcharger via
> le paramètre `lqs_par_parametre` du skill `eaux_convention_rejet`. Les
> dimensionnements (EN 1825, API 421, Kirschmer) sont des pré-dimensionnements
> à valider par le bureau d'études / le constructeur.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_pretraitement.py` | Tables embarquées + 5 fonctions déterministes |
| `hermes_local/espaces/eaux_pretraitement_skills.py` | `SKILLS_PRETRAITEMENT` (5 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_pretraitement.py` | Tests déterministes + golden SHA-256 local |
| `docs/eaux-pretraitement.md` | Ce document |

Le câblage final (CLI + `BUILTIN_SKILLS`/`CONFIANCE_PAR_SKILL` + régénération de
`skills_registry.json`) est fait par le parent à l'intégration — ce lot ne
touche à aucun fichier existant.

## Skills (confiance 2–3, `write=false`)

| Skill | Confiance | Rôle |
|---|---|---|
| `eaux_caracteriser_effluent` | 2 | Charges kg/j, EH, DCO/DBO5, C/N/P, prétraitements recommandés |
| `eaux_convention_rejet` | 2 | Admissibilité au réseau vs seuils (convention signée via `lqs_par_parametre`) |
| `eaux_bac_a_graisse` | 3 | V = Q × temps de séjour + taille nominale EN 1825-2 |
| `eaux_deshuilage` | 3 | Déshuileur API/CPI par vitesse de Stokes + critères API 421 |
| `eaux_tamisage` | 3 | Surface utile, taux de vide, perte de charge de Kirschmer |

Tous les noms de paramètres de skills portent un suffixe d'unité reconnu par
`core.fiche.unite_reconnue` (`debit_m3_j`, `concentrations`, `ph`,
`temperature_c`, `lqs_par_parametre`, `debit_l_s`, `temps_sejour_s`,
`densite_graisse_g_l`, `valeurs`, `debit_m3_h`, `diametre_goutte_m`,
`densite_huile_g_l`, `marge_pct`, `ouverture_m`, `epaisseur_barreau_m`,
`vitesse_max_m_s`, `largeur_m`).

## API Python & formules (unités explicites)

```python
from hermes_local.espaces.eaux_pretraitement import (
    SEUILS_RACCORDEMENT, PretaitementError,
    caracteriser_effluent, convention_rejet,
    bac_a_graisse, deshuilage, tamisage,
)
```

### 1. `caracteriser_effluent(debit_m3_j, concentrations, temperature_c=20, ph=7)`

- charge polluante : `charge_kg_j = debit_m3_j × C_mg_l / 1000` ;
- équivalent-habitant : `EH = charge_DBO5 (g/j) / 60` (directive 91/271/CEE dite DERU) ;
- biodégradabilité : `DCO/DBO5 ≤ 2,5` facilement biodégradable, `2,5–4` moyen, `> 4` difficile (industriel) ;
- équilibre biologique : rapport massique `DBO5:N:P` comparé à `100:5:1` ;
- prétraitements recommandés selon les seuils (MES > 200 mg/L → tamisage ;
  graisses > 100 mg/L → bac à graisse ; HCT > 10 mg/L → déshuilage ; métaux
  hors seuils → précipitation, skill `eaux_precipitation` existant).

Exemple vérifié : `debit_m3_j=1000`, DCO 600, DBO5 300, MES 250, NGL 40, Ptot 10,
graisses 80, HCT 5 mg/L → charges DCO 600 kg/j, DBO5 300 kg/j, **EH = 5000**,
DCO/DBO5 = 2,0 (biodégradable), C/N/P = 100:13,3:3,3 (suffisant).

### 2. `convention_rejet(debit_m3_j, concentrations, ph=7, temperature_c=20, lqs_par_parametre=None)`

Compare chaque paramètre aux `SEUILS_RACCORDEMENT` (pH 5,5–9,5 ; T ≤ 30 °C ;
DCO ≤ 2000, DBO5 ≤ 800, MES ≤ 600, NGL ≤ 150, Ptot ≤ 50, graisses ≤ 100,
HCT ≤ 10 mg/L ; métaux : As 0,1, Cd 0,2, Cr total 0,5, Cr VI 0,1, Cu 0,5,
Hg 0,05, Ni 0,5, Pb 0,5, Zn 2,0 mg/L). `lqs_par_parametre` surcharge la
convention signée (ex. `{"dco_mg_l": 5000}` ou `{"ph": [6.0, 10.0]}`).

Retourne : verdict par paramètre (`ok` / `depassement_haut` / `depassement_bas`
avec `%`), charges et **flux limites** `flux_limite_kg_j = seuil × Q / 1000`,
verdict global `admissible` / `non_admissible`, `facteur_dilution_max =
max(C/seuil)` et `debit_dilution_m3_j = Q × (facteur − 1)`, actions requises.

Exemple vérifié : `Q = 500 m3/j`, DCO 3000, MES 400, graisses 150 mg/L →
**non admissible** (DCO +50 %, graisses +50 %), facteur de dilution 1,5
(soit 250 m3/j d'eau claire), actions : bac à graisse/déshuilage + traitement
amont.

### 3. `bac_a_graisse(debit_l_s, temps_sejour_s=300, densite_graisse_g_l=920, temperature_c=20, fr=1, hauteur_m=1, largeur_m=0,6)`

- volume utile : `V = Q (L/s) × t (s)` — dimensionnement principal (débit × temps de séjour) ;
- taille nominale **NF EN 1825-2** : `NS = Qs × fd × ft × fr` avec `fd = 1` si
  ρ ≤ 0,94 g/cm³ (940 g/L) sinon 2 ; `ft = 1` si T < 50 °C sinon 1,3 ;
  `fr` = facteur détergents (1 sans, 2 avec) ;
- chambre de séparation `≥ max(Q × t, 40 × NS)` L ; compartiment à boues
  `≥ 100 × NS` L (EN 1825-1, indicatif) ;
- géométrie proposée : `surface = V/h`, `longueur = surface/largeur`.

Exemple vérifié : `Q = 5 L/s`, `t = 300 s` → V utile = **1500 L**, NS = 5,
volume boues = 500 L, total 2,0 m³ ; h = 1,0 m, l = 0,6 m → surface 1,5 m²,
longueur 2,5 m (L/h = 2,5).

### 4. `deshuilage(debit_m3_h, diametre_goutte_m=0,00015, densite_huile_g_l=850, temperature_c=20, hauteur_m=1,8, marge_pct=50, largeur_m=2,4, type_deshuilage="api")`

- vitesse de montée de **Stokes** : `v = g (ρ_eau − ρ_huile) d² / (18 μ)` avec
  μ(T) et ρ_eau(T) embarqués ; contrôle `Re = ρ v d / μ < 1` ;
- `v_design = v_stokes / (1 + marge/100)` ; `surface S = Q / v_design` ;
- type `api` : cuve simple, critères **API 421** (vitesse horizontale
  `≤ min(0,0152 m/s ; 15 × v_stokes)`, profondeur 0,9–2,4 m, L/h ≥ 3) ;
  type `cpi` : plaques inclinées 60°, `surface_cuve = S × cos(60°)` (indicatif).

Exemple vérifié : `Q = 100 m3/h`, gouttelettes 150 µm, huile 850 g/L, 20 °C →
v_stokes ≈ **1,80 mm/s**, Re ≈ 0,27 (< 1), marge 50 % → S ≈ **23,1 m²**,
V ≈ 41,6 m³ (h = 1,8 m) ; l = 2,4 m → L ≈ 9,6 m, v_horiz = 6,4 mm/s ≤ 15,2 mm/s ✓.

### 5. `tamisage(debit_m3_h, ouverture_m=0,006, epaisseur_barreau_m=0,005, vitesse_max_m_s=0,9, largeur_m=0,5, inclinaison_deg=90, beta=2,42)`

- taux de vide : `ε = b / (b + e)` (b = ouverture, e = épaisseur barreau) ;
- surface utile : `S = Q / (v_max × ε)` ; hauteur d'eau `h = S / largeur` ;
- nombre de barreaux : `int(largeur / (b + e))` ;
- perte de charge **Kirschmer** : `dh = β (e/b)^(4/3) sin(α) v² / (2 g)`
  (β = 2,42 barreaux rectangulaires).

Ouvertures usuelles : 20–40 mm (dégrillage grossier), 1–6 mm (tamisage fin).

Exemple vérifié : `Q = 100 m3/h`, ouverture 6 mm, barreaux 5 mm, v_max 0,9 m/s,
largeur 0,5 m → ε = 0,545, **S ≈ 0,0566 m²**, h ≈ 0,113 m, 45 barreaux,
**Δh ≈ 78 mm** (0,078 m).

## Tests

```bash
BASE_DIR=/tmp/hb HERMES_BASE_DIR=/tmp/hb CACHE_DIR=/tmp/hc \
  python -m pytest tests/test_eaux_pretraitement.py tests/smoke_test.py -q
```

28 tests : tables embarquées, formules vérifiées ci-dessus (valeurs de
référence), cas d'erreur (`PretaitementError`, sous-classe de `EauxError`),
structure des 5 skills (confiance 2–3, `write=false`, paramètres à suffixe
d'unité reconnu), handlers JSON-sérialisables, et **golden SHA-256** local sur
trois résultats canoniques.

## Limites

- Seuils de raccordement **indicatifs** (RSDT type / arrêté 02/02/1998 modifié
  pour les métaux) : la convention signée prime (`lqs_par_parametre`) ; aucun
  calcul ne vaut conformité réglementaire.
- Bac à graisse : EN 1825 indicatif (fd/ft/fr usuels), vidange ~30 j indicative.
- Déshuilage : Stokes valable si Re < 1 (warning sinon) ; CPI = surface projetée
  à 60°, à valider constructeur ; ne traite pas les émulsions (casser amont).
- Tamisage : Kirschmer pour barreaux rectangulaires (β = 2,42) ; refus non estimés.
- Pas de dépendance lourde : pur stdlib, aucune dépendance optionnelle requise
  (pas de pattern d'import différé nécessaire ici).

## Traçabilité

- Chantier **C34** de `docs/analyse-marche-gaps.md` §3 (P1) : cœur de métier
  Ovive/Eurotec ; complète les briques existantes `eaux_daf`, `eaux_decanteur`,
  `eaux_coagulation`, `eaux_floculation`, `eaux_precipitation`, `eaux_neutralisation`.
- Conventions : ADR-0011 (module déterministe stdlib, confiance 1–3, livraison
  par lot sans toucher au registre) et ADR-0012 (chantier C34 du lot 9x).
- Sources embarquées : directive 91/271/CEE (EH = 60 g DBO5/j), arrêté du
  2 février 1998 modifié (métaux), RSDT type (seuils usuels de raccordement,
  rév. 2024), NF EN 1825-1/-2 (bac à graisse), API 421 (déshuilage), Kirschmer
  (pertes de charge des grilles).
