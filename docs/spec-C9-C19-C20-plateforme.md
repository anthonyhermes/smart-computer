# Spécifications techniques — C9, C19, C20 : package métier, parcours eaux, plateforme

Chantiers du [plan de développement](plan-developpement.md) (Lots 5 et 6).

## C9 — Package métier « eaux » isolé (Lot 5)

Extraire `hermes_local/espaces/eaux*.py` (56+ skills) dans un package/plugin indépendant du cœur générique ; facilite évolutions, tests, audit et ajout d'autres domaines. Critère : le cœur importe plus aucun module eaux ; tests eaux exécutables isolément.

## C19 — Parcours métier automatisés (Lot 5, dépend de C9 + C14)

Parcours complets, ex. « analyse ce fichier Excel de rejets industriels » : vérification des données → paramètres → moyennes/max → flux (si débits) → comparaison réglementaire **datée et sourcée** → anomalies → tendances → livrables (Excel consolidé, graphiques, rapport Word, synthèse). **Calculs déterministes testés, jamais confiés au LLM** ; profils prêts à l'emploi avec jeux de démo. Critère : 0 résultat métier non vérifiable.

## C20 — Multi-utilisateur et connecteurs (Lot 6)

- **P2** : étude d'architecture + prototype de séparation des profils (chiffrement indépendant, contrôles d'accès, versions documentaires, séparation stricte des espaces).
- **P3** : multi-utilisateur léger opérationnel + connecteurs locaux contrôlés (calendrier, fichiers, e-mail **lecture seule**, navigateur) avec permissions granulaires et audit. Les connecteurs démarrent **en lecture seule** pour limiter la surface d'attaque.
