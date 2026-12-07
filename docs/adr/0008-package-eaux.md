# ADR-0008 — Package métier « eaux » isolé (chantier C9, lot 7c1)

Statut : proposé. Date : Lot 7c1.

## Contexte
L'atelier traitement des eaux vit dans `hermes_local/espaces/eaux_*.py` (9
modules : calculs de base, couche physique `eaux_dim`, métier réglementaire,
parcours C19, ingestion labo SANDRE, exploitation STEP, phase 3, rapports,
modèles WaterTAP 0D) et est exposé par la CLI `hermes` (`eaux ...`,
`parcours-eaux`) ainsi que par le registre de skills (`espaces/skills.py`,
`espaces/registry.py`). Le cœur `hermes-local` embarque donc un domaine métier
complet, ce qui brouille la frontière « assistant général / atelier spécialisé"
et complique une distribution ciblée de ce seul atelier.

## Décision
- **Nouveau package séparé `eaux/` à la racine du dépôt**, nommé
  `hermes-eaux` (version 0.1.0), dépendant de `hermes-local>=0.6`, avec un
  script console `hermes-eaux = "eaux.cli:main"` (`eaux/pyproject.toml`).
- **Aucun code déplacé** : `eaux/__init__.py` ré-exporte l'API publique des
  9 modules `hermes_local.espaces.eaux*` (avec `__all__`), exactement comme la
  migration par ré-export du lot 3 (ADR-0005 : `ia_local.py` réassemble et
  ré-exporte). Le cœur reste inchangé ; `eaux` n'est qu'une façade.
- **`eaux/cli.py` + `eaux/__main__.py`** : CLI autonome (`hermes-eaux ...` ou
  `python -m eaux ...`) exposant les commandes eaux existantes de
  `hermes_local/cli.py` (depassement, bilan, dose, comparer, boues,
  coagulation, gac, tour, chaudiere, dim, osmose, nanofiltration, digestion,
  aeration, clarification, aeration-asm2d, echange-ions, parcours-eaux, labo
  parser/ingerer, rapport). Les handlers délèguent aux fonctions
  `hermes_local.espaces.eaux*` — aucune logique métier dupliquée.
- Le `pyproject.toml` racine n'est **pas** modifié : `hermes-local` reste le
  package principal, `hermes-eaux` s'installe par-dessus (`pip install ./eaux`).

## Conséquences
- Aucun import existant ne casse : `from hermes_local.espaces.eaux import
  depassement` reste valide, et `import eaux; eaux.depassement` est le **même
  objet** (ré-export, pas de copie).
- Les calculs restent 100 % déterministes et 100 % local ; les modèles WaterTAP
  restent une dépendance optionnelle (`./eaux[watertap]`), importée de façon
  paresseuse comme dans le cœur.
- `python -m eaux --help` fonctionne depuis la racine du dépôt sans
  installation (tests : `tests/test_eaux_package.py`).
- La CLI `hermes` continue de fonctionner telle quelle ; `hermes-eaux` est un
  point d'entrée additionnel pour le seul atelier eaux.

## Prochaines étapes
- Si le package est publié sur un index interne : remplacer la dépendance
  `hermes-local>=0.6` par la version publiée correspondante.
- Lot ultérieur éventuel : déplacer physiquement le code dans `eaux/` et
  laisser des ré-exports dans `hermes_local/espaces/` (migration inverse),
  uniquement si un besoin de découplage fort émerge — pas prévu pour l'instant.
- Les autres ateliers métiers (chimie, etc.) pourraient suivre le même schéma
  (package dédié + ré-exports) si le besoin se confirme.
