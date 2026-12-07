# Bilan eau de réseau & détection de fuites (chantier C29, lot 9x)

Module `eaux_reseau_bilan` : calculs **100 % déterministes, 100 % locaux, stdlib uniquement**
(bilan eau IWA, ILP/ILV, sectorisation DMA, hiérarchisation des secteurs fuyards par
consommation nocturne minimale). Aucun appel LLM dans les calculs métier. Python 3.12+.

> ⚠️ **Seuils et estimations indicatifs** : les classes ILP/ILV suivent les seuils usuels de la
> circulaire n° 12/DE du 28/04/2008 (à confronter à l'arrêté local / au contrat de délégation) ;
> l'estimation des fuites par CNM est une corrélation empirique **non calée sur site** (niveau 3).
> Ce module produit des fiches traçables, pas des validations réglementaires.

## Périmètre (gap C29, `docs/analyse-marche-gaps.md` §3)

Cœur du « smart water » (AQUADVANCED, Hubgrade) : sectorisation DMA, rendement réseau,
ILP/ILV (indice de pertes), pertes en m³/j/km, hiérarchisation des secteurs fuyards
(conso de nuit mini). La modélisation hydraulique avancée (WNTR/EPANET, PySWMM) relève du
chantier C28, en import différé — **pas ici**.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_reseau_bilan.py` | Tables embarquées (seuils, sources) + fonctions déterministes |
| `hermes_local/espaces/eaux_reseau_bilan_skills.py` | `SKILLS_RESEAU_BILAN` (4 skills, enregistrés à l'intégration) |
| `tests/test_eaux_reseau_bilan.py` | Tests déterministes (valeurs de référence) |
| `docs/eaux-fuites.md` | Ce document |

Le câblage CLI + registre global (`skills_registry.json`) est fait **par le parent à
l'intégration** : ce lot ne touche à aucun fichier existant.

## Définitions & formules

Bilan eau IWA sur une période (souvent l'année) :

- **VMD** = volume mis en distribution (production + achats − ventes en gros), m³
- **VCA** = volume consommé autorisé (facturé + volumes de service), m³
- **VNC** = VMD − VCA (volume non compté), m³
- **pertes réelles** = VNC − pertes apparentes (détournements, erreurs de comptage), m³
- **rendement réseau** = 100 × VCA / VMD (%)
- **ILP** = pertes réelles / (période [j] × longueur réseau hors branchements [km]) → m³/j/km
- **ILV** = VNC / (période × longueur) → m³/j/km

Classes embarquées (indicatives) :

| Indicateur | bon | moyen | mauvais | très mauvais |
|---|---|---|---|---|
| ILP (m³/j/km) | < 1,5 | 1,5 – < 4 | 4 – < 10 | ≥ 10 |
| ILV rural (m³/j/km) | < 1,5 | 1,5 – < 4 | 4 – < 10 | ≥ 10 |
| ILV urbain (m³/j/km) | < 3 | 3 – < 7 | 7 – < 15 | ≥ 15 |

**Sectorisation DMA** : indicateurs par secteur (rendement, ILP, ILV, part des pertes),
contrôle de cohérence (somme des entrées des secteurs vs volume total, warning si écart > 2 %),
et règle de Pareto (secteurs concentrant 80 % des pertes).

**Hiérarchisation des fuites (méthode CNM / minimum night flow)** pour chaque secteur
avec débit de nuit mini (m³/h) :

- conso légitime de nuit = `conso_nuit_legitime_m3_h` explicite, ou par défaut
  `conso_nuit_legitime_pct` (5 %) × volume_entree_m3_j / 24 ;
- fuites = max(0, CNM − conso légitime) × 24 h → m³/j ; pertes m³/j/km = fuites / longueur_km ;
- part de nuit = 100 × fuites_h / CNM ; **score de priorité** = fuites_m3_j × (1 + part_nuit/100) ;
- action : `recherche_active` (ILP ≥ 4 ou part ≥ 20 %), `surveillance` (ILP ≥ 1,5), sinon `pas_action`.

## Skills (confiance 1–3, `write=false`)

| Skill | Description | Confiance |
|---|---|---|
| `eaux_bilan_reseau` | Bilan IWA : VNC, pertes réelles, rendement %, ILP/ILV + classes, écart à l'objectif | 1 (conservation exacte) |
| `eaux_ilp_ilv` | ILP et ILV (m³/j/km) + classes selon seuils embarqués (urbain/rural) | 1 (formule normée + table) |
| `eaux_sectorisation_dma` | Indicateurs par secteur DMA (JSON), cohérence vs global, Pareto 80 % | 2 (décision préliminaire) |
| `eaux_fuites_priorisation` | Classement des secteurs fuyards par CNM : fuites m³/j et m³/j/km, score, action | 3 (non calé sur site) |

Toutes les sorties sont des dicts JSON-sérialisables avec **unités** (suffixes `_m3_j`,
`_m3_j_km`, `_m3_h`, `_km`, `_pct` + champ `unites`) et **sources**.

## API Python

```python
from hermes_local.espaces.eaux_reseau_bilan import (
    bilan_reseau, ilp_ilv, sectorisation_dma, fuites_priorisation,
)

# Bilan annuel d'un réseau de 400 km (urbain)
r = bilan_reseau(volume_mis_en_distribution_m3=3_650_000,
                 volume_consomme_autorise_m3=2_920_000,
                 periode_jours=365, pertes_apparentes_m3=73_000,
                 longueur_reseau_km=400, type_reseau="urbain", rendement_cible_pct=80)
# → rendement 80,0 %, ILP 4,5 m3/j/km (mauvais), ILV 5,0 m3/j/km (moyen)

# ILP/ILV seuls
ilp_ilv(pertes_m3=657_000, volume_non_compté_m3=730_000, longueur_km=400, type_reseau="rural")

# Sectorisation DMA (liste de dicts ou JSON)
secteurs = [
    {"nom": "A", "volume_entree_m3_j": 5000, "volume_consomme_autorise_m3_j": 4200,
     "pertes_apparentes_m3_j": 50, "longueur_km": 100, "debit_nuit_mini_m3_h": 120},
    {"nom": "B", "volume_entree_m3_j": 3000, "volume_consomme_autorise_m3_j": 2400,
     "pertes_apparentes_m3_j": 30, "longueur_km": 150, "debit_nuit_mini_m3_h": 40},
]
sectorisation_dma(secteurs, volume_total_m3_j=8000)
fuites_priorisation(secteurs, conso_nuit_legitime_pct=5.0)
```

Erreurs : `EauxReseauBilanError` (sous-classe de `EauxError`) sur paramètres invalides
(VCA > VMD, pertes apparentes > VNC, longueur ≤ 0, type_reseau inconnu, JSON de secteurs
invalide, aucun CNM fourni…).

## Tests

```bash
python -m pytest tests/test_eaux_reseau_bilan.py tests/smoke_test.py -q
```

Valeurs de référence calculées à la main (ex. VMD 3 650 000 m³/an, VCA 2 920 000, pertes
apparentes 73 000, L = 400 km → rendement 80 %, ILP 4,5, ILV 5,0 ; secteur A : CNM 120 m³/h,
conso légitime 5 % → fuites 2 630 m³/j, 26,3 m³/j/km, score ≈ 5031,70, rang 1).

## Limites

- Seuils ILP/ILV **indicatifs** (circulaire 12/DE) : la classification définitive dépend de
  l'arrêté local et du contrat de délégation ; longueur **hors branchements** requise.
- Estimation des fuites par CNM **non calée sur site** (niveau 3, warning systématique) :
  à valider par campagnes de mesure de nuit, corrélation acoustique, gaz traceur.
- Pas de modélisation hydraulique (pressions, débits en charge) : voir C28 (WNTR/EPANET,
  import différé) ; pas de gestion des données de télérelève : voir C30.
- Les pertes apparentes (erreurs de comptage, branchements clandestins) doivent être estimées
  par ailleurs (bilan compteurs, campagnes de jaugeage).
