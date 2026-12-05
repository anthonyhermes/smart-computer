# Roadmap — Atelier « Traitement des eaux »

Intégration des propositions d'amélioration dans une logique unique :
**un noyau déterministe local, des moteurs spécialisés, une `fiche_calcul` unique et auditable**.
Aucune IA « boîte noire » comme source de vérité ; aucun outil commercial.

## État actuel (v2 du registre)

- **37 skills**, 8 domaines : `chimie`, `bilans`, `thermo`, `dimensionnement`,
  `procede_watertap`, `orchestration`, `metrologie`, `restitution`
- `fiche_calcul` validée à l'exécution (JSON Schema Draft 2020-12 + fallback)
- Golden-master : hash SHA-256 par skill (`tests/golden_fiches.json`)
- Source de vérité : `hermes_local/espaces/skills_registry.json`

## Principes directeurs

1. **Zéro dépendance lourde par défaut** : un skill niveau 1–3 doit tourner en pur Python.
2. **Confiance explicite** : 1 exact · 2 thermo · 3 abaques · 4 non calé sur site (jamais « plus fiable »).
3. **Toute sortie passe par `fiche_calcul`** (id, horodatage, version_code, versions deps, warnings, vérifications).
4. **Un domaine = un moteur** : ne pas dupliquer ce que PHREEQC/WaterTAP font déjà.

## Phases

### Phase 1 — Socle fiabilisé (en cours / PR #40)
- ✅ Validation exécutoire du schéma `fiche_calcul`
- ✅ Skills métrologie niveau 1 : `eaux_coherence_analyse`, `eaux_conforme`, `eaux_nutriments`
- ✅ Restitution : `eaux_note_calcul` (Markdown depuis une fiche)
- ✅ Golden-master déterministe
- ⬜ CLI : `--json`/`--fiche` sur toutes les commandes, `--strict` (échec si confiance < seuil)
- ⬜ `eaux_debitmetrie` (Venturi/Parshall/Thomson/Manning-Strickler)

### Phase 2 — Exploitation & calage (propositions #2/#3 prioritaires)
- `eaux_neutralisation` (courbe de titrage via PHREEQC, niveau 2)
- `eaux_precipitation` (métaux, via PHREEQC, niveau 2)
- `eaux_speciation` (formes chimiques selon pH, via PHREEQC)
- `eaux_jar_test`, `eaux_stripping`, `eaux_sulfures`
- `eaux_nitrification` / `eaux_denitrification` (besoins O₂, alcalinité, carbone)
- `eaux_reconciliation` (fermeture de bilan, moindres carrés, NumPy/SciPy)
- `eaux_calage` (optimisation bornée ASM1/ASM2d/ADM1, RMSE dans la fiche)
- `eaux_sensibilite` (±10–20 %, classement des variables dominantes)
- `eaux_consignes_automate` (export seuils CSV/JSON depuis `eaux_dtg`/`eaux_filiere`)

### Phase 3 — Domaines d'extension (proposition #1, via `domaines_futurs` du registre)
| Domaine | Moteur | Skills cibles |
|---|---|---|
| `incertitude` | SALib + pint | enveloppe d'incertitude dans chaque fiche, vérification dimensionnelle `{valeur, unite}` |
| `dynamique` | QSDsan (BDF, pur Python) + Hermia | `eaux_dynamique`, `eaux_colmatage` ; fallback si IPOPT absent (fiche « modèle simplifié ») |
| `conception` | watertrain (inspiration) | énumération de filières + ranking TAC dans `eaux_filiere` ; futur `eaux concevoir` |
| `procede` | DWSIM | bilans matière/énergie industriels, évaporation multi-effets, ZLD |
| `reseau` | WNTR/EPANET/EPyT | `eaux_reseau` : pression, qualité, âge de l'eau, résilience |
| `assainissement` | PySWMM | collecte, ruissellement, débordements |
| `acv` | Brightway2 | `eaux_acv` depuis les sorties agrégées de `eaux_filiere` |
| `donnees` | DVC + SQLite/DuckDB | jeux de calibration versionnés, fiches rejouables depuis un commit |

### Phase 4 — Industrialisation (proposition #5)
- Validation croisée : Bio2Py / asm2dbsm2 / bsm2-python comme oracles vs WaterTAP
- pyEQL comme alternative moderne à phreeqpython pour `eaux_phreeqc`
- CLI Typer + Rich (sous-commandes propres, autocomplétion), config.toml (CLI > env > fichier > défauts)
- UI Streamlit/Dash + rapports Jinja2/WeasyPrint (`eaux report --fiche x.json --format pdf`)
- Packaging : cibuildwheel (wheels multi-OS) puis fspack (installateurs natifs NSIS/.deb)
- CI : matrice OS × Python × présence IPOPT, marqueurs `@pytest.mark.requires_ipopt`

## Règles de non-régression

- Tout nouveau skill entre dans `skills_registry.json` (test de cohérence auto).
- Toute fiche passe la validation du schéma à l'exécution.
- Tout skill déterministe a un hash golden dans `tests/golden_fiches.json`.
- Niveau 4 = avertissement systématique « non calé sur site » dans `warnings`.
