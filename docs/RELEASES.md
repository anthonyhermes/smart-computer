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
