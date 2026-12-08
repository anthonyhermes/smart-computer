# Roadmap — Atelier « Traitement des eaux »

Intégration des propositions d'amélioration dans une logique unique :
**un noyau déterministe local, des moteurs spécialisés, une `fiche_calcul` unique et auditable**.
Aucune IA « boîte noire » comme source de vérité ; aucun outil commercial.

## État actuel (v2 du registre)

- **60 skills**, 17 domaines : `chimie`, `bilans`, `thermo`, `dimensionnement`,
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

### Phase 1 — Socle fiabilisé ✅ livrée
- ✅ Validation exécutoire du schéma `fiche_calcul`
- ✅ Skills métrologie niveau 1 : `eaux_coherence_analyse`, `eaux_conforme`, `eaux_nutriments`
- ✅ Restitution : `eaux_note_calcul` (Markdown depuis une fiche)
- ✅ Golden-master déterministe
- ⬜ CLI : `--json`/`--fiche` sur toutes les commandes, `--strict` (échec si confiance < seuil)
- ⬜ `eaux_debitmetrie` (Venturi/Parshall/Thomson/Manning-Strickler)

### Phase 2 — Exploitation & calage (propositions #2/#3) ✅ livrée
- ✅ `eaux_debitmetrie` (déversoir rect/Thomson/Parshall, Manning-Strickler)
- ✅ `eaux_nitrification` / `eaux_denitrification` (O₂ 4,57 g/g N, alcalinité 7,14 g/g N, méthanol)
- ✅ `eaux_neutralisation` (fallback stœchio pur niveau 2, titrage PHREEQC si `use_phreeqc=true`)
- ✅ `eaux_precipitation` (SI hydroxyde via PHREEQC, ou Ksp fourni en fallback)
- ✅ `eaux_speciation` (via PHREEQC)
- ✅ `eaux_sulfures` (pKa/Henry, dose Fe), `eaux_stripping` (NTU/HTU), `eaux_jar_test` (optimum €/m³)
- ✅ `eaux_sensibilite` (±delta_pct sur n'importe quel skill), `eaux_reconciliation` (facteurs correctifs)
- ✅ `eaux_consignes_automate` (seuils extraits d'une fiche vers supervision)
- ✅ `eaux_calage` : Nelder-Mead borné pur Python, déterministe (modèle asm1_light Monod, RMSE/R²/résidus dans la fiche ; ASM2d/ADM1 complets via WaterTAP/QSDsan en domaine futur)

### Phase 3 — Domaines d'extension ✅ livrée (pur Python, stdlib uniquement)
- ✅ `dynamique` : `eaux_dynamique` (CSTR 1er ordre, Euler), `eaux_colmatage` (4 lois de Hermia + R²)
- ✅ `incertitude` : `eaux_incertitude` (enveloppe ±delta sur 1 variable ; SALib en domaine futur)
- ✅ `reuse` : `eaux_pinch` (cascade de réutilisation, taux de reuse)
- ✅ `acv` : `eaux_acv` (screening kg CO2e depuis une fiche filière ; Brightway2 en futur)
- ✅ `donnees` : `eaux_archiver` / `eaux_rejouer` (base SQLite locale `.hermes/fiches_calcul.db`)
- ✅ `conception` : `eaux_concevoir` (énumération + ranking de filières, niveau 4)
- ✅ `reseau` (simplifié) : `eaux_reseau_simple` (Darcy + singulières ; WNTR en futur)

### Phase 4 — Industrialisation ✅ livrée
- ✅ `eaux_report` : rapport HTML autonome depuis une fiche (PDF si weasyprint)
- ✅ CLI : `--strict` / `--confiance-min` / `--fiche` sur toutes les sous-commandes chimie/eaux
- ✅ Config runtime : précédence CLI > env (`HERMES_*`) > `config.toml` > défauts (`core/config.py`)
- ✅ CI : matrice OS (ubuntu/windows) × Python (3.12/3.13), `fail-fast: false`, marqueurs pytest
  `requires_ipopt` / `requires_phreeqpython` / `requires_chempy` (`pytest.ini`)
- ✅ `eaux_crosscheck` : validation croisée WaterTAP vs qsdsan/asm2dbsm2 (import différé)
- ✅ `pyproject.toml` + config cibuildwheel (wheels cp312/cp313 multi-OS)
- ✅ Moteurs externes activés en imports différés (domaine `moteurs_externes`) : SALib (eaux_sobol), Brightway2 (eaux_acv_brightway), oracle BSM1/BSM2 (eaux_bsm_oracle), pyEQL (eaux_pyeql), DWSIM (eaux_dwsim)
- ✅ `distribution` (fspack) : spec `scripts/packaging/fspack/fspack.json` + build_installers.sh (dry-run/--apply) + check_installers.py — **DOMAINES_FUTURS vide**

## Chantier 2 — Balayage & Rejeu SQLite ✅ livré (PR #42)
- `eaux_balayage` : grille 1D d'un skill (tableau plat + bornes min/médiane/max + `id_fiche_enfants`), confiance héritée du skill cible
- `eaux_rejeu_site` : rejeu longitudinal par `id_site` (+ filtre `skill_nom`)
- SQLite `.hermes/fiches_calcul.db` indexée : `id_site`, `skill_nom`, `horodatage` (WAL, migration auto)
- Contrat de données figé pour l'UI : Streamlit lira le `tableau`/`bornes` sans logique métier

## Chantier 3 — UI Streamlit lecture seule ✅ squelette livré (PR #43)
- `hermes_local/ui/app.py` : aucune import de calcul, SQLite en `mode=ro` (URI), registre JSON
- 3 vues : Audit Site (filtres id_site/point_mesure/confiance, traces_lq, warnings) · Balayages (tableau + bornes + line_chart) · Suivi longitudinal
- extra `[ui]` (streamlit) + job CI `ui-smoke` (AppTest sans serveur)
- Streamlit reste une couche de lecture/pilotage : l'orchestration des scénarios reste côté batch (`eaux_balayage`)

## Connecteur Sandre/CSV ✅ livré (PR #46)
- `eaux_ingerer_labo` (confiance 1, cas_usage audit/exploitation) : parsing tolérant (utf-8-sig/cp1252, ;/\t/,, décimales ,), double détection < LQ (préfixe cellule + Code remarque Sandre 10)
- Mapping codes Sandre -> suffixes canoniques + conversions d'espèces tracées (NH4+/N 1,2878, NO3-/N 4,4268, NO2-/N 3,2844, PO4^3-/P 3,0662, m3/h->m3/j x24) dans `traces_conversion`
- Chaînage auto : coherence_analyse par (id_site, point_mesure, date) + reconciliation si couple amont/rejet ; idempotence SHA-256 par campagne
- Fixture `tests/fixtures/sandre_step_vallee_01.csv` + test d'intégration bout en bout

## Banc d'essai LLM (partie déterministe) ✅ livré (PR #47)
- Scénario 1 (audit) : pré-filtrage audit actif, `eaux_ingerer_labo` exposé, écart +7,03 % et traces < LQ restitués, `tracabilite_amont` = 4 fiches enfants
- Scénario 2 (pivot tour 2) : `eaux_selectionner_domaine(cas_usage=exploitation)` expose `eaux_nitrification` ; 3,8 mg N/L passé tel quel (pas de re-division par 1,2878)
- Scénario 3 (strict `confiance_min=2`) : skills niveau 4 (`eaux_aeration_asm2d`, `eaux_filiere`) exclus du payload tools
- Note : la génération de texte (choix du modèle local) reste hors sandbox ; seul le routage déterministe est testé ici

## Règles de non-régression

- Tout nouveau skill entre dans `skills_registry.json` (test de cohérence auto).
- Toute fiche passe la validation du schéma à l'exécution.
- Tout skill déterministe a un hash golden dans `tests/golden_fiches.json`.
- Niveau 4 = avertissement systématique « non calé sur site » dans `warnings`.
