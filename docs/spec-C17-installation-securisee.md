# Spécification technique — C17 : installation reproductible et signée

Chantier C17 du [plan de développement](plan-developpement.md) (Lot 2).

## 1. Mesures

1. **Lockfile versionné** (`uv.lock` ou `requirements-lock.txt`) ; CI installe en mode figé ; écart dev/test/prod nul.
2. **Audit dépendances** : `pip-audit` + scan de secrets (gitleaks) en CI ; **échec CI sur vulnérabilité critique** ; rapport hebdomadaire.
3. **Artefacts signés** : chaque release publie un manifeste signé (SHA-256 de chaque artefact, versions Python/Ollama/modèles, checksum du lockfile, provenance CI — les workflows `build-installer-*` existants sont le point d'ancrage).
4. **Profils d'installation** : cœur minimal + profils optionnels (`--with-ocr`, `--with-voice`, `--with-rag`, `--with-eaux`, `--with-office`) dans `scripts/setup_hermes.sh`.
5. **Documentation** : installation, migration, désinstallation, restauration, suppression complète des données, compatibilités (Python/OS/Ollama), dépendances optionnelles, limitations connues.

## 2. Critères d'acceptation

CI échoue sur CVE critique ou secret détecté ; manifeste signé vérifiable hors CI ; chaque profil installable isolément.
