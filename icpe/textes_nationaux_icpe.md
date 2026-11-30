# Textes réglementaires nationaux ICPE

Ces textes ne sont **pas départementaux** : ils s'appliquent partout en France.
Ils forment un ensemble **fini** → à télécharger manuellement **une fois par trimestre**
(puis déposer dans `~/.hermes_local/tri/input/` pour ingestion KB).

## 1. Nomenclature des rubriques (code de l'environnement)

- Code de l'environnement, livre V, titre Ier — installations classées :
  **https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006074220/LEGISCTA000006176945**
  (notamment art. R. 511-9 et suivants : nomenclature des rubriques 1000–4000,
  régimes A/E/D, seuils Seveso art. R. 511-10 et suivants).
- Version consolidée à jour : export PDF/HTML via Légifrance (« Télécharger le code »).

## 2. Arrêtés ministériels types / multirubriques (prescriptions générales)

- **AIDA / INERIS** — base des arrêtés ICPE consolidés :
  **https://aida.ineris.fr/** (recherche par rubrique, ex. rubrique 2910 combustion,
  1630 soude caustique, 2565 revêtements métalliques, 4734 produits pétroliers...).
- Chaque arrêté type est publié au JORF puis consolidé sur Légifrance :
  **https://www.legifrance.gouv.fr** (JORF → arrêtés du ministère de la Transition écologique).

## 3. Guides et référentiels utiles

- Guide ICPE du ministère (MTECT) : rubriques, régimes, procédures.
- Fiches INERIS par famille de risques (Seveso, stockages, etc.) : https://www.ineris.fr/

## Procédure d'ingestion trimestrielle

1. Télécharger les PDF à jour (nomenclature + arrêtés types modifiés depuis le dernier trimestre).
2. `xcopy C:\icpe\nationaux\* C:\Users\antho\.hermes_local\tri\input\ /E`
3. `.venv\Scripts\python.exe cli.py ingest --dossier tri/input --use-ia False`
4. Vérifier : `cli.py kb search "rubrique 2910" --espace pro`.
