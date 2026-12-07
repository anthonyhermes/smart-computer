# Supervision / télégestion 100 % locale (chantier C30, lot 9x)

Ingestion de **télérelèves** (compteurs, sondes — exports CSV/TSV/JSON), calcul
d'**indicateurs temps réel** (débits, niveaux, qualité), **seuils d'alerte /
alarmes** et **tableau de bord de site**. 100 % déterministe, stdlib uniquement,
aucune connexion SCADA obligatoire : les données entrent par **fichiers
d'export** et ne quittent jamais la machine (principe « local par défaut »,
ADR-0012). Complète `eaux_consignes_automate` (`eaux_exploitation`, importé par
le module, jamais modifié) : les seuils d'alerte sont exportables en **consignes
automate** au même format.

> Niveau de confiance **1** partout (calculs exacts : lecture/normalisation,
> bilans de conservation, statistiques descriptives, comparaison à seuils —
> voir `core.fiche.NIVEAUX_CONFIANCE`). Aucun niveau 4. Python 3.12+.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_supervision.py` | Ingestion + indicateurs + alarmes + tableau de bord (déterministe) |
| `hermes_local/espaces/eaux_supervision_skills.py` | `SKILLS_SUPERVISION` (4 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_supervision.py` | Tests déterministes (fixtures CSV/JSON temporaires) |
| `docs/eaux-supervision.md` | Ce document |

Le câblage CLI + registre global (`cli.py`, `BUILTIN_SKILLS`,
`skills_registry.json`) est fait **par le parent à l'intégration** — ce chantier
ne touche à aucun fichier existant.

## Formats d'entrée (télérelèves)

### CSV / TSV
Délimiteur auto (`;`, tabulation, `,`), encodage utf-8/cp1252, en-têtes
reconnus (français ou anglais, accents-insensibles) :

```csv
horodatage;point;parametre;valeur;unite;qualite
2024-05-01T06:00:00Z;compteur_aep;compteur;1000.0;m3;B
2024-05-01T07:00:00Z;sonde_rejet;pH;7.2;;
01/05/2024 08:30;sonde_rejet;Chlore;0.4;mg/L;B
```

- `horodatage` (alias `timestamp`, `date_heure`, `date` + `heure` séparés) :
  ISO 8601, `AAAA-MM-JJ HH:MM[:SS]`, `JJ/MM/AAAA HH:MM[:SS]`, epoch Unix ;
  normalisé en **ISO 8601 UTC** (`YYYY-MM-DDTHH:MM:SSZ`, fuseau omis = UTC) ;
- `point` : nom de la voie (compteur, sonde, capteur) ;
- `parametre` : grandeur — alias normalisés (`Débit`→`debit_m3_h`, `Niveau`→`niveau_m`,
  `pH`→`ph`, `Conductivité`→`conductivite_us_cm`, `Turbidité`→`turbidite_ntu`,
  `Chlore`→`chlore_mg_l`, `Pression`→`pression_bar`, `Température`→`temperature_c`,
  `Compteur`→`compteur_m3`, `O2`→`o2_mg_l`, `Redox`→`redox_mv`, …) ;
- `valeur` : nombre (virgule ou point accepté) ; ligne rejetée sinon ;
- `unite`, `qualite` : optionnels.

Doublons (`horodatage` + `point` + `parametre`) : dernier arrivé conservé.
Empreinte **SHA-256** des mesures normalisées (idempotence de l'ingestion).

### JSON
Liste de mesures, ou `{"mesures": [...]}`, ou `{point: [mesures...]}` :

```json
{"mesures": [
  {"horodatage": "2024-05-01T06:00:00+02:00", "point": "compteur_aep",
   "parametre": "compteur", "valeur": 2000.0, "unite": "m3"}
]}
```

## API Python

```python
import json
from hermes_local.espaces.eaux_supervision import (
    SupervisionError,
    ingerer_telemesure, indicateurs_supervision, alarmes,
    consignes_depuis_seuils, tableau_bord_site, normaliser_horodatage,
)

# 1. Ingestion d'un export de télérelève (compteurs + sondes)
ing = ingerer_telemesure("telemesures_2024-05-01.csv", id_site="STEP_demo")
# -> {"nb_mesures": ..., "empreinte_sha256": ..., "plage_horaire": {...},
#     "mesures": [{horodatage, point, parametre, valeur, unite, qualite}, ...], ...}

# 2. Indicateurs temps réel (fenêtre rétroactive depuis l'horodatage max du jeu)
ind = indicateurs_supervision(json.dumps(ing), parametres="", fenetre_h=24.0)
# par (point, parametre) : dernier, min, max, moyenne, ecart_type, tendance_par_h
# compteurs m3 : + volume_m3, debit_m3_h, debit_m3_j, nb_resets_compteur

# 3. Alarmes contre des seuils
seuils = json.dumps([{"point": "sonde_rejet", "parametre": "ph",
                      "seuil_haut": 8.5, "seuil_bas": 6.5, "hysteresis": 0.2,
                      "gravite_haut": "critique", "gravite_bas": "alerte"}])
alm = alarmes(json.dumps(ind), seuils_json=seuils, acquitter="",
              delai_alerte_absence_h=24.0)
# états : seuil_haut / seuil_bas / proche_haut / proche_bas (hystérésis, info)
#         / absence_donnees (silence d'une voie) / ok ; acquittement par 'point|parametre'

# 4. Consignes automate (chaînage avec eaux_consignes_automate, importé non modifié)
cons = consignes_depuis_seuils(seuils)
# -> {"consignes": [{cle: "point|parametre|seuil_haut", valeur, type, ...}],
#     "format_export": ["csv", "json"]}

# 5. Tableau de bord de site (composition 2 + 3 + 4)
tb = tableau_bord_site(id_site="STEP_demo", telemesures_json=json.dumps(ing),
                       seuils_json=seuils, fenetre_h=24.0)
# -> {"etat_global": "ok"|"info"|"alerte"|"critique", "resume": {...},
#     "points": [...], "series": [...], "alarmes_actives": [...], "consignes": [...]}
```

Tous les retours sont des **dicts JSON-sérialisables**, avec unités explicites
dans les clés (`debit_m3_h`, `volume_m3`, `conductivite_us_cm`, …), champ
`sources` (fichiers d'origine) et `confiance: 1`.

## Skills (enregistrement à l'intégration par le parent)

| Skill | Confiance | Rôle |
|---|---|---|
| `eaux_ingerer_telemesure` | 1 | Ingestion CSV/TSV/JSON de télérelèves (compteurs, sondes) |
| `eaux_indicateurs_supervision` | 1 | Indicateurs temps réel : débits, niveaux, qualité |
| `eaux_alarmes` | 1 | Seuils d'alerte/alarmes, hystérésis, acquittement, absence de données |
| `eaux_tableau_bord_site` | 1 | Tableau de bord de site (état global, alarmes, consignes automate) |

Tous `write=False` (lecture seule), stdlib uniquement.

```python
from hermes_local.espaces.eaux_supervision_skills import (
    SKILLS_SUPERVISION, SKILLS_SUPERVISION_PAR_NOM, skills_supervision_dicts,
)
```

## Seuils d'alerte (format `seuils_json`)

Liste de dicts (ou dict `"point|parametre" -> {...}`, ou `{"seuils": [...]}`) :

```json
[{"point": "sonde_rejet", "parametre": "ph",
  "seuil_haut": 8.5, "seuil_bas": 6.5, "hysteresis": 0.2,
  "gravite_haut": "critique", "gravite_bas": "alerte",
  "commentaire": "pH rejet hors plage"}]
```

- `hysteresis` : dans `[seuil - hysteresis, seuil]` → état `proche_*` (gravité `info`) ;
- gravité : `info` / `alerte` / `critique` ;
- `delai_alerte_absence_h` : silence d'une voie télérelevée → alarme `absence_donnees`
  (référence temporelle = horodatage max du jeu, ou paramètre `maintenant`).

## Limites

- **Ingestion par fichiers**, pas de connecteur SCADA temps réel (pas de Modbus/OPC UA :
  aucun appel réseau, aucune donnée qui quitte la machine) ; la télégestion "live"
  reste du ressort de l'automate, à qui l'on exporte les consignes ;
- horodatages sans fuseau supposés **UTC** ; référence temporelle déterministe
  (horodatage max du jeu) plutôt que l'horloge système, sauf paramètre `maintenant` ;
- les seuils sont fournis par l'utilisateur (ou extraits d'une fiche via
  `eaux_consignes_automate`) : ils ne sont pas « calés » automatiquement ;
- les indicateurs sont des statistiques descriptives de la fenêtre d'analyse
  (pas de prédiction) — niveau de confiance 1.
