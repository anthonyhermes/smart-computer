# ADR-0012 — Extension marché : nouveau package « industrie » et activation des domaines réseaux (lot 9)

Statut : proposé. Date : lot 9 (analyse marché, branche `vibe/lot9-analyse-marche`, base main = decb7d1).

## Contexte

L'analyse marché `docs/analyse-marche-gaps.md` (SAUR, Veolia, Suez, Ovive, Ovivo,
Sogedo, Eurotec Développement + marché utilities/eau industrielle) montre que Hermes
Local couvre très bien le **calcul procédé** (57 skills `eaux_*`, ADR-0008) mais
pas la **couche exploitation/réglementation/réseau** : autosurveillance SANDRE/DERU 2,
réseaux EPANET/WNTR et PySWMM (déjà listés dans `DOMAINES_FUTURS` mais non activés),
détection de fuites, supervision/télégestion, énergie/ISO 50001, réactifs & stocks,
TAR/légionellose, prétraitement & conventions de rejet, boues, quaternaire
micropolluants, HSE/ATEX, GMAO/contrats, ESG/CSRD.

Le lot 9 prévoit en parallèle l'ajout de domaines industriels voisins (matériaux,
électricité, automatisme, maintenance, électromécanique). Se pose la question de
**où loger ces extensions** : dans le package `eaux/` existant, dans le cœur, ou
dans un nouveau package.

## Décision

- **Nouveau package façade `industrie/` à la racine du dépôt**, nommé
  `hermes-industrie` (version 0.1.0), dépendant de `hermes-local>=0.6`, sur le
  **même pattern qu'ADR-0008** : aucun code déplacé, `industrie/__init__.py`
  ré-exporte l'API publique des modules `hermes_local.espaces.ind_*`,
  `industrie/cli.py` + `__main__.py` exposent une CLI `hermes-industrie ...`.
- **Modules cœur `hermes_local/espaces/ind_*.py`** pour les chantiers C27–C43 de
  l'analyse marché (ex. `ind_reglementaire.py` pour C27, `ind_reseau.py` pour
  C28/C29, `ind_supervision.py` pour C30, `ind_energie.py` pour C31,
  `ind_reactifs.py` pour C32, `ind_tar.py` pour C33, `ind_pretraitement.py` pour
  C34, `ind_boues.py` pour C36, `ind_quaternaire.py` pour C37, `ind_hse.py` pour
  C38, `ind_contrats.py` pour C40, `ind_esg.py` pour C41). Le lot 9 industriel
  (matériaux/électricité/automatisme/maintenance/électromécanique) y trouve sa place
  selon la même convention (`ind_materiaux.py`, `ind_elec.py`, …).
- **Activation de `reseau_avance` (WNTR/EPANET) et `assainissement` (PySWMM)** de
  `DOMAINES_FUTURS` dans le chantier C28, en **import différé** (pattern WaterTAP :
  dépendance optionnelle `./industrie[reseaux]`), confiance plafonnée à 4 avec
  warning « non calé sur site ».
- **Règles de non-régression inchangées** (héritées de la roadmap eaux) : registre
  `skills_registry.json` vérifié en CI, validation `fiche_calcul` à l'exécution,
  golden hash SHA-256 par skill dans `tests/golden_fiches.json`, niveaux de
  confiance 1–4 explicites, pur Python stdlib par défaut pour les niveaux 1–3
  (zéro dépendance lourde), 100 % local.
- **Hors périmètre** : relation client/facturation B2C des usagers (C44, données
  personnelles, P3) ; UI web (déjà en `DOMAINES_FUTURS`, couche lecture seule).

## Alternatives considérées

1. **Tout mettre dans `eaux/` (hermes-eaux)** : rejeté — les thèmes C27–C43
   débordent du traitement des eaux (réseaux, supervision, énergie, HSE, contrats,
   ESG) et le lot 9 industriel n'est pas de l'eau ; alourdir `hermes-eaux` brouillerait
   la promesse « atelier eaux » et compliquerait une distribution ciblée.
2. **Tout mettre dans le cœur `hermes_local`** : rejeté — contredit ADR-0008
   (le cœur embarque déjà un domaine métier complet ; un second domaine y aggraverait
   le problème) et le principe « assistant général / atelier spécialisé ».
3. **Nouveau package sans façade cœur** (skills directement dans `industrie/`) :
   rejeté pour l'instant — le pattern ADR-0008 (façade + ré-exports dans le cœur)
   est éprouvé et testé (`tests/test_eaux_package.py`) ; migration inverse possible
   plus tard si besoin de découplage fort, comme noté dans ADR-0008.

## Conséquences

- Aucun import existant ne casse : `eaux` et le cœur restent inchangés ;
  `hermes-industrie` s'installe par-dessus (`pip install ./industrie`), CLI `hermes`
  inchangée.
- Les skills C27–C43 suivent le même contrat que les skills `eaux_*` (registre,
  `fiche_calcul`, golden-master), donc les tests de cohérence CI s'appliquent
  tels quels.
- L'analyse marché devient actionnable lot par lot (9a : C27+C28 en P0 ;
  9b : C29–C34, C36 en P1 ; 9c : C35, C37, C39 ; 9d : C38, C40–C43 en P2/P3).
- La télégestion/supervision (C30) reste un **calcul local** : ingestion de fichiers
  d'export, indicateurs, alarmes — aucune connexion SCADA obligatoire, aucune donnée
  qui quitte la machine (principe « local par défaut » du plan de développement).

## Prochaines étapes

- Implémenter C27 (autosurveillance SANDRE/DERU 2) et C28 (WNTR/PySWMM) en lot 9a.
- Si `hermes-industrie` est publié sur un index interne : remplacer
  `hermes-local>=0.6` par la version publiée correspondante.
- Réévaluer le découplage physique cœur/façade si le volume des modules `ind_*`
  dépasse celui des modules `eaux_*` (migration inverse, comme envisagé dans ADR-0008).
