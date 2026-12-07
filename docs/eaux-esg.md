# Reporting ESG / CSRD eau — ESRS E3 (chantier C41, lot 9d)

Module `eaux_esg` : indicateurs de durabilité **eau** conformes à la **CSRD**
(règlement délégué (UE) 2023/2772, norme **ESRS E3 « Ressources hydriques et
marines »**) : prélèvements par source (E3-5), rejets par destination (E3-5),
consommation nette et intensité eau (E3-4), trajectoire de réduction (E3-3) et
export d'un **état de durabilité**. Extension de `eaux_acv` **en import** (aucune
modification des fichiers existants).

Calculs **100 % déterministes**, stdlib uniquement, 100 % local (règle C19) :
les volumes, productions et chiffres d'affaires sont **déclarés** (compteurs
site, factures, comptabilité) — Python ne les invente jamais. Python 3.12+.

> ⚠️ **Niveaux de confiance 1–2 uniquement** : 1 = bilan de conservation exact
> sur données déclarées ; 2 = indicateurs transverses dépendant de la qualité
> des données déclarées (dénominateur, trajectoire projetée). L'export
> **XBRL/ESEF** (arelle) reste un domaine futur : zéro dépendance lourde par
> défaut. Les données restent locales — rien ne quitte la machine.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_esg.py` | Fonctions déterministes (bilans, intensité, trajectoire, export, extension ACV) |
| `hermes_local/espaces/eaux_esg_skills.py` | `SKILLS_ESG` (3 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_esg.py` | Tests déterministes |
| `docs/eaux-esg.md` | Cette documentation |

Le câblage CLI + registre global (`cli.py`, `skills.py`, `skills_registry.json`)
est fait **par le parent à l'intégration** — ce lot ne touche à aucun fichier
partagé.

## Sources ESRS E3-5 et destinations de rejets

| Clé canonique | Libellé | Côté |
|---|---|---|
| `eau_surface` | Eau de surface (rivières, lacs, retenues) | prélèvement + rejet |
| `eau_souterraine` | Eau souterraine (forages, nappe) | prélèvement + rejet |
| `eau_mer` | Eau de mer / saumâtre | prélèvement + rejet |
| `eau_produite` | Eau produite (procédé, condensats) | prélèvement seul |
| `reseau_tiers` | Eau de réseau public / tiers (municipal, achat) ; rejet vers STEP/réseau tiers | prélèvement + rejet |

Alias français acceptés (accents/espaces insensibles) : « Nappe », « achat
d'eau », « eau de surface », etc.

## API Python

```python
import json
from hermes_local.espaces.eaux_esg import (
    prelevements_bilan, intensite_eau, trajectoire,
    indicateurs_esg, export_etat_durabilite, acv_esg, EauxESGError,
)

# --- Bilan prélèvements par source + rejets (ESRS E3-5, conso nette E3-4) ---
bilan = prelevements_bilan(
    prelevements_json=json.dumps({"eau_surface": 1200.0, "eau_souterraine": 500.0,
                                  "reseau_tiers": 300.0}),
    rejets_json=json.dumps({"eau_surface": 1600.0, "reseau_tiers": 200.0}),
    recyclage_m3=400.0, part_zone_stress_pct=25.0,
)
bilan["prelevements_total_m3"]        # 2000.0 (m3/an)
bilan["consommation_nette_m3"]        # 200.0 = 2000 - 1800 (E3-4)
bilan["part_recyclee_pourcent"]       # 20.0

# --- Intensité eau (ESRS E3-4) : par produit et par CA net ---
intensite_eau(prelevements_m3=2000.0, consommation_m3=200.0,
              production_unites=10000.0, ca_net_eur=5_000_000.0)
# -> intensite_prelevement_m3_par_unite = 0.2 m3/unité
# -> intensite_prelevement_m3_par_kiloeur_ca = 0.4 m3/k€ CA

# --- Trajectoire de réduction (ESRS E3-3) ---
traj = trajectoire(json.dumps({"2022": 2200.0, "2023": 2100.0, "2024": 2000.0}),
                   objectif_reduction_pct=30.0, annee_cible=2030)
traj["prelevements_cible_m3"]          # 1400.0 (linéaire, TCAM fourni)

# --- Indicateurs consolidés + export état de durabilité ---
ind = indicateurs_esg(
    prelevements_json=..., rejets_json=..., recyclage_m3=400.0,
    part_zone_stress_pct=25.0, production_unites=10000.0, ca_net_eur=5e6,
    perimetre="Site de Lyon", annee_fiscale="2024",
    histo_json=json.dumps({"2024": 2000.0}), objectif_reduction_pct=30.0, annee_cible=2030,
)
ind["esrs"]["E3-5"]                    # datapoints prélèvements/rejets
ind["datapoints_esrs"]                 # liste plate {id_esrs, libelle, valeur, unite, source}
export = export_etat_durabilite(json.dumps(ind), format_sortie="markdown")  # json|markdown|html
export["export"]                       # texte prêt à coller dans le rapport de durabilité

# --- Extension de eaux_acv (import différé, ESRS E1 hors E3) ---
acv_esg(fiche_json, prelevements_m3=2000.0)   # empreinte kg CO2e + kg CO2e/m3
```

Tous les résultats sont des dicts **JSON-sérialisables** avec clés `unites` et
`sources` explicites ; les incohérences (rejets > prélèvements, recyclage >
prélèvements) sont signalées dans `warnings`, jamais corrigées silencieusement.

## Skills (enregistrement au registre par le parent)

| Skill | Description | Confiance |
|---|---|---|
| `eaux_prelevements_bilan` | Bilan annuel prélèvements par source + rejets par destination (params `*_m3`, `recyclage_m3`, `part_zone_stress_pct`) | 1 (bilan exact) |
| `eaux_intensite_eau` | Intensité eau : `prelevements_m3`, `consommation_m3`, `quantites` (unités produites), `valeurs` (JSON `{"ca_net_eur": ...}`) | 2 (dépend du dénominateur) |
| `eaux_esg_indicateurs` | Indicateurs ESRS E3 consolidés depuis un JSON `valeurs` + export état de durabilité (`format_sortie` : json\|markdown\|html\|aucun) | 2 (transverse) |

Nommage des paramètres conforme à `core.fiche.unite_reconnue` (suffixes `_m3`,
`_pct`, noms sans unité `quantites`/`valeurs`/`format_sortie`) — validé par
`run_skill` à l'exécution. Tous les skills sont `write=False`.

Exemple de JSON `valeurs` pour `eaux_esg_indicateurs` :

```json
{
  "prelevements": {"eau_surface": 1200.0, "eau_souterraine": 500.0, "reseau_tiers": 300.0},
  "rejets": {"eau_surface": 1600.0, "reseau_tiers": 200.0},
  "recyclage_m3": 400.0,
  "part_zone_stress_pct": 25.0,
  "production_unites": 10000.0,
  "ca_net_eur": 5000000.0,
  "perimetre": "Site de Lyon — STEP + process",
  "annee_fiscale": "2024",
  "trajectoire": {"histo": {"2022": 2200.0, "2023": 2100.0, "2024": 2000.0},
                  "objectif_reduction_pct": 30.0, "annee_cible": 2030}
}
```

## Formats d'export de l'état de durabilité

`export_etat_durabilite(indicateurs_json, format_sortie=...)` produit un dict
avec le rendu texte dans `export` et les datapoints structurés :

- **json** : `{"etat_de_durabilite": {métadonnées CSRD/ESRS E3, datapoints: [...]}}`
- **markdown** : tableau `| Datapoint ESRS | Libellé | Valeur | Unité |`
- **html** : tableau HTML autonome (stdlib, échappement via `html.escape`)

Chaque datapoint porte `id_esrs` (E3-3/E3-4/E3-5), `libelle`, `valeur`, `unite`
et `source`. L'export **XBRL/ESEF** (arelle) reste un domaine futur.

## Limites

- Données **déclarées** : la fiabilité des indicateurs dépend des compteurs,
  factures et données de production/CA fournis — un warning est émis quand un
  élément manque (ex. aucun dénominateur pour l'intensité).
- Consommation nette = prélèvements − rejets (définition ESRS E3-4) ; un bilan
  négatif déclenche un warning plutôt qu'une correction automatique.
- Trajectoire **linéaire** simplifiée (TCAM indicatif), non calée sur site.
- `acv_esg` réutilise les **facteurs internes simplifiés** de `eaux_acv`
  (screening CO2, ESRS E1) — Brightway2 reste un domaine futur pour l'ACV
  complète ; ce n'est pas un indicateur E3 eau.
- Ce module produit des **fiches traçables**, pas une validation réglementaire :
  la double matérialité et la publication CSRD restent du ressort de l'entreprise
  et de son auditeur.
