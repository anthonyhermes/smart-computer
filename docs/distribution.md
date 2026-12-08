# Distribution — domaine `distribution` (livré, Phase 4)

Objectif : passer de « dépôt à cloner » à « package installable », 100 % local.

## 1. Wheels multi-OS (cibuildwheel)

Config déjà en place : `[tool.cibuildwheel]` dans `pyproject.toml`
(`build = cp312-* cp313-*`, `skip = *-musllinux_*`).

```bash
./scripts/packaging/build_wheels.sh                 # wheel local (uv build) + vérification
./scripts/packaging/build_wheels.sh --cibuildwheel  # wheels multi-OS pour une release
python3 scripts/packaging/check_packaging.py dist   # vérifie un dossier de wheels
```

`check_packaging.py` contrôle hors ligne : métadonnées (name/version/licence),
présence dans chaque wheel de `skills_registry.json` et du schéma
`fiche_calcul.schema.json` (package-data), et imprime le manifest SHA-256
(base du manifeste signé des releases, chantier C17).

## 2. Installateurs natifs

- Windows : `scripts/windows/build_exe.ps1` → `setup_hermes.exe` (ps2exe, CI
  `build-installer-exe.yml`, testé en CI avec smoke autonome).
- Unix : `scripts/install.sh` + `scripts/setup_hermes.sh` (template
  `scripts/unix/setup_hermes_unix_template.sh`).
- fspack (NSIS/.deb) : spec déclarative livrée (`scripts/packaging/fspack/fspack.json`) +
  `scripts/packaging/build_installers.sh` (dry-run par défaut, `--apply` avec fspack/makensis/dpkg-deb) +
  `check_installers.py` (validation spec + artifacts + SHA256SUMS). Le script `build_wheels.sh` produit les
  wheels, l'empaquetage en installateur natif suivra sur une release.

## 3. Extras d'installation

`pyproject.toml` : `ui` (streamlit), `rag`, `ocr`, `trad`, `voice`, `eaux`
(watertap/pyomo/chempy), `reseaux` (wntr/pyswmm), `cli` (typer+rich — CLI moderne
optionnelle, voir `hermes_local/cli_typer.py`), `dev` (pytest...).
Aucun extra n'est requis pour le socle : pur Python stdlib par défaut.

## 4. Règles

- Toujours vérifier le contenu d'un wheel avant publication (`check_packaging.py`).
- Manifeste SHA-256 + provenance CI sur chaque release (C17) ; `scripts/verify_release.sh`.
- Aucun secret, aucune clé dans les artefacts ; `.hermes_local/` jamais embarqué.
