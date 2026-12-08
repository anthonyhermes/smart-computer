# Releases

Historique des installateurs Hermes Local — **autonomes : un seul fichier
suffit par plateforme** (aucun prérequis, aucun autre fichier à télécharger).
Chaque release est compilée automatiquement par GitHub Actions depuis `main`.

| Plateforme | Installateur | Runner de build/test |
| --- | --- | --- |
| Windows 11 | `setup_hermes.exe` | `windows-latest` |
| Ubuntu | `setup_hermes_ubuntu.sh` | `ubuntu-latest` |
| macOS 13+ (Intel et Apple Silicon) | `setup_hermes_macos.sh` | `macos-latest` |

NB : l'image de runner `macos-13` est retirée de GitHub Actions depuis
décembre 2025 ; le script POSIX est validé sur le runner macOS courant et
reste compatible macOS 13 Ventura.

Les installateurs POSIX sont des scripts self-extracting (en-tête `/bin/sh` +
archive tar.gz du dépôt embarquée) : l'archive est extraite dans
`~/.local/share/hermes-local/smart-computer` (surchargeable :
`HERMES_SETUP_DIR`), puis `scripts/setup_hermes.sh` prépare tout
l'environnement IA (uv, Python 3.12, venv + dépendances, agent Hermes,
Ollama + modèles adaptés à la machine, clés API). Connexion Internet requise
au moment de l'installation. Sur macOS sans Homebrew, Ollama s'installe
manuellement (<https://ollama.com/download/mac>).

## v0.6.4-installer

- **Réinstallation vraiment sans perte** (PR #122, trouvé en testant la v0.6.3 sur
  Windows) : `setup_hermes.sh` ne recrée plus un `.venv` déjà fonctionnel
  (il était vidé à chaque réinstallation, puis l'installation des dépendances
  échouait sur `sentencepiece==0.1.99`, sans wheel cp312 win_amd64) :
  - venv existant + importable -> **conservé tel quel**
  - création du venv sous Windows : `--override sentencepiece==0.2.3` (wheel OK)
  - `python3.exe` ajouté dans le venv Windows (alias de `python.exe`, attendu par
    `scripts/verify.sh`)

## v0.6.3-installer

- **Réinstallation sans perte de données** : le lanceur `setup_hermes.exe` écrase
  uniquement les fichiers du dépôt (archive `git archive`, donc sans `.venv`,
  `.hermes_local`, `.ollama`) — les données, le venv et les modèles Ollama
  existants sont **conservés** ; Ollama et les LLM déjà installés ne sont pas
  retouchés (`ollama pull` uniquement sur les modèles manquants).
- **Tests/verify corrigés** (PR #120) : `scripts/verify.sh` teste les bons imports
  (`hermes_local.*`, `pptx`) et détecte correctement les modèles Ollama
  (`"name":"x:latest"`, CRLF Windows) ; 9 tests rendus hermétiques sous Windows
  (permissions POSIX skippées sur NTFS, symlink POSIX_ONLY, Ollama sur port fermé).
  Résultat : pytest 210 passed / 12 skipped / 0 failed.
- **Migration corrigée** (PR #121) : `scripts/migrate_into_smart_computer.sh` gère
  désormais la racine legacy `~/.ia` (`~/.ia/hermes_local`, `~/.ia/ollama`), retire
  le symlink `~/.ollama`, et met à jour les variables utilisateur Windows
  (`HERMES_HOME`, `HERMES_BASE_DIR`, `OLLAMA_MODELS`, `PATH` avec `.local\bin`).

## v0.6.2-installer

- **Sécurité** (PR #113) : garde-fou **anti path-traversal (C183)** —
  `hermes_local/core/safe_path.py` (`assert_within`/`safe_join`) et vérification
  `assert_within(Config.BASE_DIR, …)` sur toutes les destinations de tri construites
  depuis des noms/catégories issus de documents (tri, sas d'attente, secours,
  validation, reclassement, `chemin_cible`). 7 tests dédiés.
- Docs : architecture d'ensemble (imbrication des dépôts, PR #115).

## v0.6.1-installer

- **Nouveautés depuis v0.6.0** (PR #107–#112) :
  - rerank **cross-encoder local** (`kb search --rerank cross`, repli lexical tracé) et
    **gestion du contexte conversationnel** (`contexte` : budget, compaction, archivage) — #107 ;
  - **façade MCP à 8 outils** exposés à Hermes (skills Patron A + KB, mémoire, recherche
    globale, contexte) et **synchro mémoire Hermes ↔ local** (`memoire sync`) — #108 ;
  - **daemon local autonome** (`daemon start|stop|status`, jobs dus du scheduler,
    verrou pidfile, état persisté, reprise après crash) — #109 ;
  - **domaine photos** : scan EXIF/pHash, doublons, plan `<ANNEE>/<Lieu>` (dry-run,
    aucune suppression), `photos verifier` (cohérence rapport ↔ fichiers réels),
    **reconnaissance faciale 100 % locale** (`photos visages`, extra `visages`, MIT) — #110/#112 ;
  - **rescan photos planifié** par le daemon (`photos planifier-rescan`, action
    récurrente `rescan_photos`) — #111.
- **Contention totale dans le dossier local smart-computer** : plus aucun
  fichier n'est créé hors du dossier `<smart-computer>`. Tout y vit désormais :
  - agent Hermes (config, `.env`, skills, sessions) → `<smart-computer>/.hermes`
    (`HERMES_HOME`) ;
  - données (espaces pro/privé, cache, KB, clés) → `<smart-computer>/.hermes_local`
    (`HERMES_BASE_DIR`, et `Config.BASE_DIR` suit la même valeur) ;
  - venv Python 3.12 → `<smart-computer>/.venv` ;
  - modèles Ollama → `<smart-computer>/.ollama/models` (`OLLAMA_MODELS`, exporté
    par `setup_hermes.sh`, `install.sh` et `update.sh` avant tout `ollama serve`/`pull`) ;
  - uv + ses Python → `<smart-computer>/.local` (`UV_INSTALL_DIR`,
    `UV_PYTHON_INSTALL_DIR`).
  Toutes ces variables restent surchargeables ; `scripts/update.sh --apply`
  met à jour uv, les dépendances du venv et les modèles Ollama sans jamais
  écrire hors du dossier smart-computer.
- **Outil de migration sans retéléchargement** :
  `scripts/migrate_into_smart_computer.sh` (check par défaut) puis `--apply`
  déplacent les données existantes (`~/.hermes`, `~/.hermes_local`,
  `~/.ollama` — modèles inclus, `~/.local/bin/uv`, `~/.local/share/uv`) dans
  le dossier `<smart-computer>`, avec fusion si la destination existe déjà.

## v0.6.0-installer

- **Tout le travail fusionné depuis v0.5.0** (PR #34, #35, #40–#47) :
  - **Vérifications chimiques déterministes** ChemPy/RDKit pour le traitement
    des eaux (couche 1) et application des 5 retours d'expertise (confiance,
    fiche_calcul, PHREEQC, CLI, registre/tests) (#34, #35, #40).
  - **Chantier 1** : anti-dérive du registre, suffixes d'espèces chimiques,
    convention `< LQ` (#41) ; **chantier 2** : balayage multi-scénarios et
    rejeu longitudinal par site (SQLite indexé) (#42) ; **chantier 3** : UI
    Streamlit en couche lecture seule (`mode=ro`, zéro logique métier) (#43).
  - **Routage LLM en deux temps** : pré-filtrage déterministe (0 token), jeu
    minimal ≤ 6 tools, `eaux_selectionner_domaine`, filtre `confiance_min`
    (HTTP 400 si invalide), `GET /api/skills?requete=` (#45).
  - **Connecteur Sandre/CSV `eaux_ingerer_labo`** : parsing tolérant,
    conversions d'espèces tracées, chaînage auto, idempotence SHA-256,
    `tracabilite_amont` (fiche parente liste les fiches enfants) (#46).
  - **Démos et bancs d'essai** : démo bout en bout autosurveillance
    STEP-VALLEE-01 (valeurs < LQ, alias canoniques LQ courts/complets) (#44)
    et banc d'essai du routage 2 temps — 3 scénarios déterministes (#47).
- **Option de mise à jour intégrée** : `scripts/update.sh` (check par défaut,
  sans rien modifier) et `scripts/update.sh --apply` (uv, dépendances Python
  du venv, modèles Ollama, puis `scripts/verify.sh`) — non bloquant à chaque
  étape.
- **Organisation claire sur l'ordinateur, aucun fichier hors du dossier local
  smart-computer** : l'installation autonome extrait le dépôt dans un seul
  dossier (`~/.local/share/hermes-local/smart-computer` sur Linux/macOS,
  `%LOCALAPPDATA%\hermes-local\smart-computer` sur Windows 11, surchargeable
  via `HERMES_SETUP_DIR`) ; le venv Python vit dans
  `<smart-computer>/.venv` et `scripts/update.sh` n'écrit jamais ailleurs
  (`HERMES_VENV_DIR` pour surcharge). Voir v0.6.1 pour la contention totale
  (données, agent Hermes et modèles Ollama eux aussi dans `<smart-computer>`).

## v0.5.0-installer

- **Rapprochement entités Hermes à l'ingestion classique** (#32) : si aucune
  règle ne matche, `cli.py ingest` interroge les entités connues
  (contacts / projets, via le moteur `tri.py`) **avant** l'IA locale — ordre
  **règles > entités > IA > défaut**. Match clair → catégorie existante
  (`projets` / `clients`) ; doute → document intact dans le sas
  `tri/attente/validation/` (sidecar `.tri.json`), tranché par
  `cli.py tri valider`.
- **Trois plateformes autonomes** : `setup_hermes.exe` (Windows 11),
  `setup_hermes_ubuntu.sh` (Ubuntu) et `setup_hermes_macos.sh` (macOS 13+) ;
  SHA-256 de chaque asset dans le corps de la release.

---

Versions précédentes (v0.1.0 → v0.4.8, installateurs Windows) :
<https://github.com/anthonyhermes/smart-computer/releases>
