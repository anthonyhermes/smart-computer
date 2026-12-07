# ADR-0011 — Domaines industriels : un module par domaine, déterministe, stdlib, niveaux 1–3 (lots 9+)

Statut : proposé. Date : lot 9 (branche `vibe/lot9-plan-industriel`).
Plan détaillé : [docs/plan-industriel.md](../plan-industriel.md) (chantiers C22–C26).

## Contexte

L'atelier « traitement des eaux » est livré dans le cœur (`hermes_local/espaces/eaux_*.py`, CLI `hermes eaux ...`, registre `espaces/skills.py` + `espaces/registry.py`, package façade `eaux/` selon ADR-0008). Pour un outil **complet en milieu industriel**, le plan-industriel propose cinq nouveaux domaines (C22 matériaux, C23 électricité, C24 automatisme, C25 maintenance, C26 électromécanique). Question d'architecture : **où et comment** héberger ces domaines dans l'architecture quatre couches (ADR-0001) sans fragiliser le cœur ni le registre de skills signé (ADR-0009/0010) ?

Contraintes :

- les calculs métier restent 100 % déterministes et 100 % locaux, jamais confiés au LLM (règle C19) ;
- zéro dépendance lourde par défaut (principe de la roadmap atelier eaux) ;
- le registre embarqué `skills_registry.json` doit rester byte-identique à `registry.exporter_registre_json()` (test anti-dérive) — toute extension passe par le code (`BUILTIN_SKILLS` + `CONFIANCE_PAR_SKILL` + `DOMAINES`) et la régénération par le parent ;
- l'interface CLI existante ne casse pas (`tests/test_cli_compat.py`) ;
- chaque module de domaine doit pouvoir être livré et testé **avant** son câblage dans `cli.py`.

## Décision

- **Un module par domaine industriel**, sur le modèle existant `cli_chimie_eaux.py` / `eaux*.py` :
  - `hermes_local/espaces/<dom>.py` : fonctions de calcul déterministes, classe d'erreur dédiée (`<Dom>Error`), tableaux de données embarqués en Python versionnés (source + révision), unités explicites dans les signatures et docstrings, docstrings en français, Python 3.12+ ;
  - `hermes_local/cli_<dom>.py` : handlers `cmd_<dom>_*` + `register(sub)` (add_parser/add_argument/set_defaults) avec les options `--json`, `--fiche`, `--strict`, `--confiance-min` comme `cli_chimie_eaux.py` ; le module s'importe sans erreur **sans être câblé** dans `cli.py` (test : `python -c "import hermes_local.cli_<dom>"`) ;
  - `hermes_local/espaces/<dom>_skills.py` : liste `SKILLS_<DOM> = [...]` de définitions de skills (id, description, paramètres, fonction cible) au format inspiré de `BUILTIN_SKILLS` (`espaces/skills.py`) ; l'enregistrement dans le registre global (`BUILTIN_SKILLS`, `CONFIANCE_PAR_SKILL`, `DOMAINES`, régénération de `skills_registry.json`) est fait **par le parent à l'intégration**, jamais par le lot du domaine ;
  - `tests/test_<dom>.py` (tests déterministes + golden hash SHA-256 comme `tests/golden_fiches.json`) et `docs/<dom>.md`.
  - Domaines : `materiaux`, `electricite`, `automatisme`, `maintenance`, `electromecanique` (préfixes de skills `<dom>_*`).
- **Calculs 100 % déterministes, stdlib uniquement** : aucun import de numpy/scipy/pint ou autre dépendance lourde ; les constantes physiques et tableaux normatifs (compatibilité matériaux, ISO 10816, courbes disjoncteurs, sections normalisées, CRC Modbus...) sont embarqués en Python, sourcés et versionnés ; les unités sont explicites dans les noms de paramètres (`debit_m3_h`, `pression_bar`, `temperature_c`).
- **Niveaux de confiance 1–3 uniquement** (`registry.py` `NIVEAUX_CONFIANCE_TEXTE`) : jamais de niveau 4 (modèle non calé sur site) dans ces domaines ; les heuristiques calées sur des mesures site (Ziegler-Nichols depuis Ku/Pu) restent niveau 3, et toute prédiction non calée (simulation PID, lois de similitude hors plage) porte un avertissement explicite dans `warnings` de la `fiche_calcul`.
- **Composition avec le domaine eaux par les fiches** : les liens croisés (C22↔C19 choix des matériaux d'une filière, C26→C23 chaîne pompage complète, C24↔`eaux_consignes_automate`, C25↔exploitation) sont résolus par chaînage de `fiche_calcul` (`tracabilite_amont`), pas par couplage fort des modules.
- **Livraison par lots** (plan-industriel §4) : lot 9 = ce plan + cet ADR (doc uniquement) ; lots 10–14 = un domaine par lot, chacun sur sa branche, ne touchant que ses propres fichiers, PR à CI verte ; le câblage `cli.py` + registre est fait par le parent à l'intégration de chaque lot.

## Alternatives écartées

1. **Tout regrouper dans le package `eaux/` (hermes-eaux, ADR-0008)** — écarté : électricité, automatisme et maintenance desservent toute l'usine, pas seulement le traitement des eaux ; les skills signés (ADR-0009/0010) doivent rester dans le registre du cœur.
2. **Un package externe par domaine** (`hermes-materiaux`, `hermes-electricite`...) — écarté pour l'instant ; si un besoin de distribution ciblée émerge, une façade de ré-export pourra être ajoutée plus tard, exactement comme ADR-0008 l'a fait pour `eaux/`.
3. **Dépendances scientifiques tierces** (numpy/scipy/pint) — écartées : stdlib uniquement (zéro dépendance lourde par défaut) ; les unités sont portées par les noms de paramètres et les docstrings plutôt que par une bibliothèque d'unités.
4. **Calculs confiés au LLM** — écarté (règle C19) : 100 % déterministe, testé, golden.
5. **Exposer des skills niveau 4** (modèles/heuristiques non calés) — écarté dans un premier temps : niveaux 1–3 uniquement, donc visibles même en mode `--strict --confiance-min 3` ; un éventuel niveau 4 ultérieur resterait un choix explicite du parent.

## Conséquences

- Le registre global s'enrichit à chaque lot : `test_registre_json_non_derive` et `tests/test_skills_golden.py` sont à jour via la régénération par le parent ; aucun lot de domaine ne modifie `skills.py`, `registry.py`, `skills_registry.json`, `cli.py` ou `pyproject.toml`.
- `cli.py` est câblé par le parent (`import cli_<dom>` + `cli_<dom>.register(sub)`), comme `cli_chimie_eaux.register(sub)` au lot 8a ; avant câblage, chaque module reste importable seul.
- Chaque domaine a ses propres tests et sa doc ; la boucle de tests reste < 30 s et `test_cli_compat.py` fige l'interface existante.
- Les tableaux embarqués deviennent une **dette de données versionnée** : source + révision obligatoires, avertissement de péremption dans `warnings`, golden hash pour détecter toute dérive.
- Aucun impact sur la sécurité : pas d'appel réseau, pas d'écriture hors `fiche_calcul` (skills `write=false`), sandbox et règles C1–C6 inchangées.
- Limites connues : les abaques normatifs (NFC 15-100, ISO 10816, courbes constructeurs) restent indicatifs — la norme applicable et le dimensionnement réglementaire définitif restent du ressort du bureau d'études ; les skills produisent des fiches traçables, pas des validations réglementaires.
