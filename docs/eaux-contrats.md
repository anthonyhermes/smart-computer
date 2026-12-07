# GMAO & contrats d'exploitation (chantier C40, lot 9x)

Domaine `eaux_contrats` : inventaire équipements, ordres de travail (OT),
SLA/indicateurs de performance avec pénalités, et RPQS (ILP, taux de
renouvellement du réseau). Calculs **100 % déterministes**, stdlib uniquement,
aucun appel LLM dans les calculs métier. Python 3.12+.

> ⚠️ **Données majoritairement déclaratives** (saisies GMAO, clauses du contrat
> signé, bilan annuel du délégataire) : niveaux de confiance **1–2**. Toujours
> valider contre les documents signés (contrat de délégation, RPQS transmis à
> l'autorité organisatrice).

Le module **réutilise le domaine maintenance (lot 9, C25) par import** :
`maintenance.structure_gmao` (schéma de validation des OT), `maintenance.mtbf_mttr`
(fiabilité depuis l'historique des OT correctifs) et `maintenance.plan_preventif`
(échéancier préventif). Aucune modification de ces modules.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_contrats.py` | Fonctions déterministes + wrappers JSON (`*_json`) |
| `hermes_local/espaces/eaux_contrats_skills.py` | `SKILLS_CONTRATS` (4 skills, enregistrés à l'intégration) |
| `tests/test_eaux_contrats.py` | Tests déterministes |
| `docs/eaux-contrats.md` | Cette documentation |

Le câblage CLI (`cli.py`) et l'enregistrement dans le registre global
(`skills_registry.json`) sont faits **par le parent à l'intégration**.

## API Python

```python
from hermes_local.espaces.eaux_contrats import (
    inventaire_equipements, ot_suivi, sla_indicateurs, rpqs,
    inventaire_equipements_json, ot_suivi_json, sla_indicateurs_json, rpqs_json,
    ContratsError,
)

# 1. Inventaire GMAO + stats (par type/criticité, alertes de renouvellement)
inventaire_equipements([
    {"id": "POMPE-01", "type": "pompe", "criticite": "A",
     "date_mise_en_service": "2010-06-15", "duree_vie_prevue_ans": 10},
], date_reference="2024-12-31")

# 2. Suivi des OT (champs validés selon maintenance.structure_gmao)
ot_suivi(ots, date_reference="2024-12-31", periode_h=8760.0,
         delai_intervention_max_h=4.0, delai_resolution_max_h=24.0,
         plan={"equipement": "POMPE-01", "duree_h": 8760,
               "composants": [{"nom": "roulement", "action": "graissage",
                               "intervalle_h": 2000}]})

# 3. SLA : conformité + pénalités (EUR)
sla_indicateurs(contrat={"objet": "...", "prestataire": "...",
                         "disponibilite_garantie_pct": 99.5,
                         "delai_intervention_max_h": 4.0, "delai_resolution_max_h": 24.0,
                         "penalite_disponibilite_eur_par_pct": 1000.0, ...},
                mesures={"disponibilite_mesuree_pct": 99.0,
                         "interventions": [{"delai_intervention_h": 2.0,
                                            "delai_resolution_h": 10.0}, ...]})

# 4. RPQS annuel : ILP (m³/j/km), ILV, rendement, taux de renouvellement
rpqs({"volume_mis_en_distribution_m3": 1_000_000.0,
      "volume_consomme_autorise_m3": 800_000.0,
      "volume_exporte_m3": 50_000.0, "volume_service_m3": 20_000.0,
      "longueur_reseau_km": 100.0, "lineaire_renouvele_m": 1500.0,
      "nb_fuites_reparees": 120}, annee=2024)
```

Chaque fonction renvoie un **dict JSON-sérialisable** avec les clés `unites`
(Unité de chaque champ) et `sources` (textes réglementaires / origine des
données). Les wrappers `*_json` acceptent les listes/objets en chaînes JSON.

## Formules

- **Inventaire** : âge (an) = (date_reference − date_mise_en_service) / 365.25 ;
  alerte de renouvellement si `en_service` et âge ≥ `duree_vie_prevue_ans`.
- **OT** : taux de clôture = clôturés / total (%) ; fiabilité des correctifs :
  `MTBF = periode_h / nb_correctifs`, `MTTR = Σ temps_h / nb_correctifs`,
  `disponibilité = MTBF / (MTBF + MTTR)` (via `maintenance.mtbf_mttr`) ;
  un OT est en retard si `delai_intervention_h > delai_intervention_max_h`
  (idem résolution) ; expiré si ouvert depuis plus de `age_max_ot_ouvert_j`.
- **SLA** : conformité par indicateur (disponibilité ≥ garantie, délais moyens
  ≤ seuils, zéro retard) ; pénalité de disponibilité =
  `max(0, garantie − mesurée) × penalite_eur_par_pct` ; pénalités de retard =
  `nb_retards × pénalité unitaire` ; **total plafonné** à `plafond_penalites_eur`
  si renseigné.
- **RPQS** (jours = 366 si année bissextile, sinon 365) :
  - pertes (m³/an) = VMD − VCA − V_exporté − V_service (doit être ≥ 0) ;
  - **ILP** (m³/j/km) = pertes / (longueur_km × jours) ;
  - ILV (%) = pertes / VMD × 100 ; rendement (%) = 100 − ILV ;
  - taux de renouvellement (%/an) = linéaire renouvelé (m) / 1000 / longueur_km × 100 ;
  - durée de renouvellement (an) = 100 / taux.

## Tables embarquées

- `TYPES_EQUIPEMENT` : pompe, agitateur, sonde, vanne, tuyauterie, réservoir,
  coffret électrique, automate, autre.
- `CRITICITES` : A = critique (arrêt production/sécurité), B = important, C = secondaire.
- `STATUTS_OT` / `TYPES_OT` : ouvert/en_cours/cloturé ; préventif/correctif
  (alias acceptés : « curatif », « cloture », « en cours »…).
- `CLASSES_ILP` (indicatives, m³/j/km) : < 1.5 excellent, < 3 bon, < 7 moyen,
  sinon mauvais — le classement réglementaire (arrêté du 29/06/2007, P106.3)
  s'appuie sur la densité de branchements.
- `CLASSES_RENOUVELLEMENT` (%/an, indicatif) : < 0.5 faible, < 1 moyen,
  ≥ 1 satisfaisant (objectif usuel ~1 %/an, soit ~100 ans).

## Skills (enregistrement à l'intégration)

| Skill | Confiance | Description |
|---|---|---|
| `eaux_equipement_inventaire` | 1 | Inventaire GMAO (JSON) + stats + alertes de renouvellement |
| `eaux_ot_suivi` | 1 | Suivi des OT (JSON) : stats, MTBF/MTTR, retards, échéancier préventif |
| `eaux_sla_indicateurs` | 2 | SLA : conformité par indicateur + pénalités (EUR, plafond) |
| `eaux_rpqs` | 1 | RPQS annuel : ILP (m³/j/km), ILV, rendement, taux de renouvellement |

Paramètres liste/objet passés en chaînes JSON (`equipements_json`, `ots_json`,
`contrat_json`, `mesures_json`, `donnees_json`, `plan_json`). `write=False`.

## Limites & risques

- Données **déclaratives** : la GMAO réelle (SAP PM, Maximo, Carl Source…)
  n'est pas connectée — l'import se fait par export JSON ; la qualité du
  résultat dépend de la saisie.
- SLA : le modèle de pénalités (par point de disponibilité, par retard,
  plafond) est une **formalisation usuelle** des contrats de délégation ;
  chaque contrat signé prime (clauses spécifiques, franchises, bonus/malus).
- RPQS : ILP/ILV/rendement sont des bilans exacts, mais les classes sont
  **indicatives** (le classement réglementaire dépend de la densité de
  branchements) ; le taux de renouvellement se calcule hors branchements.
- Pas de gestion des pièces détachées, des stocks ni de la planification
  automatique des ressources : le module produit des fiches traçables pour
  l'exploitant, pas un workflow GMAO complet.
