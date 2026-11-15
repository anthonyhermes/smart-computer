# Releases

Historique des releases Windows de `setup_hermes.exe` — **exe autonome : il
suffit à lui seul** (aucun prérequis, aucun autre fichier à télécharger).
Chaque release est compilée automatiquement par GitHub Actions (runner
Windows) depuis `main`.

## v0.5.0-installer

- **Rapprochement entités Hermes à l'ingestion classique** (#32) : si aucune
  règle ne matche, `cli.py ingest` interroge les entités connues
  (contacts / projets, via le moteur `tri.py`) **avant** l'IA locale — ordre
  **règles > entités > IA > défaut**. Match clair → catégorie existante
  (`projets` / `clients`) ; doute → document intact dans le sas
  `tri/attente/validation/` (sidecar `.tri.json`), tranché par
  `cli.py tri valider`.
- Release au format « .exe seul » : `setup_hermes.exe` est l'unique asset,
  la SHA-256 est indiquée dans le corps de la release.

---

Versions précédentes (v0.1.0 → v0.4.8, installateurs) :
<https://github.com/anthonyhermes/smart-computer/releases>
