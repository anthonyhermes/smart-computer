# PARTIE 5 — DOSSIER MEMBRANES (MF, UF, NF, OI) — REV5

Document de référence opérationnelle SAUR/NSI — version finale de publication. Généré le 24/05/2026. Auteur : Anthony Palairet. Contributeurs : Documents FNDAE 14 (2002), EPA Membrane Filtration Guidance Manual (2005), ASTM D4189-07, *L'Analyse de l'eau* (Rodier, Legube, Merlet, 9e éd.). Les définitions fondamentales des procédés membranaires, de la sélectivité, du taux de conversion, du MWCO et des propriétés des matériaux membranaires reprises dans cette version s'appuient en priorité sur le document FNDAE 14.[cite:2]

## 5.1 Définitions et formules fondamentales

### 5.1.1 Taux de conversion

Le taux de conversion représente la fraction du débit d'alimentation convertie en perméat.[cite:2]

\[
Y = \frac{Q_p}{Q_o}
\]

Où :

- \(Q_p\) = débit de perméat (m³/h)
- \(Q_o\) = débit d'alimentation (m³/h)

En exploitation, cette grandeur est également assimilée au taux de récupération lorsque le bilan hydraulique est exprimé sans ambiguïté sur le train membranaire considéré.[cite:2]

### 5.1.2 Taux de rejet ionique

Le taux de rejet ionique exprime la capacité de la membrane à retenir une espèce dissoute entre l'alimentation et le perméat.[cite:2]

\[
R = \left(1 - \frac{C_p}{C_f}\right) \times 100
\]

Où :

- \(C_p\) = concentration dans le perméat
- \(C_f\) = concentration dans l'alimentation

### 5.1.3 Sélectivité

Une écriture équivalente, fréquemment utilisée dans la littérature technique française, consiste à exprimer la sélectivité de la membrane sous la forme suivante.[cite:2]

\[
TR = \frac{C_o - C_p}{C_o} = 1 - \frac{C_p}{C_o}
\]

Où \(C_o\) désigne la concentration de l'eau d'alimentation. Pour éviter toute ambiguïté dans les calculs, la présente version retient \(C_f\) comme notation principale et considère \(C_o\) comme équivalente.[cite:2]

### 5.1.4 Ordres de grandeur techniques

- OI eau de mer : taux de rejet NaCl voisin de 99 %.[cite:2]
- OI eaux saumâtres : taux de rejet NaCl voisin de 96 %.[cite:2]
- UF : le seuil de coupure moléculaire correspond classiquement à une rétention de 90 % d'une macromolécule de référence.[cite:2]

### 5.1.5 Vocabulaire harmonisé

| Terme | Définition | Unité | Source |
|---|---|---|---|
| Taux de conversion (Y) | Fraction du débit d'alimentation convertie en perméat | % ou sans dimension | FNDAE 14 [cite:2] |
| Taux de rejet (R) | Capacité de la membrane à retenir une espèce dissoute entre alimentation et perméat | % | FNDAE 14 [cite:2] |
| Sélectivité (TR) | Écriture équivalente du rejet, exprimée sous forme de rapport | % ou sans dimension | FNDAE 14 [cite:2] |
| MWCO / cut-off | Masse molaire correspondant à une rétention de 90 % | Da | FNDAE 14 [cite:2] |
| Membrane dynamique | Couche de gel formée au cours du fonctionnement et modifiant la perméabilité apparente | — | FNDAE 14 [cite:2] |
| Agrément sanitaire | Vérification réglementaire des matériaux au contact de l'eau destinée à la consommation humaine | — | FNDAE 14 [cite:2][cite:19] |

## 5.2 Cadre réglementaire et sanitaire

### 5.2.1 Matériaux au contact de l'eau potable

La directive européenne 2020/2184 a renforcé les exigences applicables aux matériaux au contact de l'eau destinée à la consommation humaine, dans une logique de protection sanitaire et d'approche fondée sur les risques.[cite:19] Le FNDAE 14 rappelait déjà, pour les installations en France, la nécessité d'un agrément sanitaire des matériaux membranaires utilisés pour l'eau potable.[cite:2]

### 5.2.2 Point de vigilance France

Dans la présente version, la formulation retenue est celle d'un contrôle réglementaire des matériaux au contact de l'eau potable, avec vérification documentaire systématique auprès du fournisseur et conservation des justificatifs de conformité sanitaire.[cite:2][cite:19] Cette rédaction est plus robuste pour publication qu'une mention isolée du seul sigle CSHPF, compte tenu des évolutions institutionnelles intervenues depuis les textes historiques.[cite:19]

### 5.2.3 Tableau réglementaire consolidé

| Domaine | Référence | Paramètre | Exigence ou valeur | Source |
|---|---|---|---|---|
| Eau potable UE | Directive (UE) 2020/2184 | Somme PFAS | 0,1 µg/L | [cite:18] |
| Eau potable UE | Directive (UE) 2020/2184 | PFAS total | 0,5 µg/L | [cite:18] |
| Réutilisation des eaux en agriculture | Règlement (UE) 2020/741 | E. coli, classe B | < 10 UFC/100 mL | [cite:22][cite:26] |
| Eau potable UE | Directive (UE) 2020/2184 | Matériaux au contact de l'eau | Exigences renforcées | [cite:19] |
| LT2ESWTR USA | Référentiel EPA | Cryptosporidium | Jusqu'à 4 log ou plus selon classement et stratégie de traitement | [cite:25][cite:27] |

## 5.3 Matériaux membranaires et compatibilité d'exploitation

### 5.3.1 Tableau comparatif des principaux matériaux organiques

| Matériau | Avantages principaux | Limites principales | Source |
|---|---|---|---|
| Acétate de cellulose | Bonne sélectivité, faible adsorption des protéines | Sensibilité à la température, au pH, au chlore, au compactage et au développement biologique | FNDAE 14 [cite:2] |
| Polyamide | Bonne stabilité mécanique et chimique générale, hautes performances de séparation | Forte sensibilité au chlore | FNDAE 14 [cite:2] |
| Polysulfone | Bonne résistance thermique, bonne tenue au pH, meilleure tolérance au chlore | Sensibilité possible au compactage et à certains encrassements organiques | FNDAE 14 [cite:2] |
| Matériaux fluorés | Très bonne stabilité chimique et thermique | Perméabilité plus faible, usages plus spécifiques | FNDAE 14 [cite:2] |
| Membranes composites | Bon compromis entre perméabilité, sélectivité et tenue chimique | Sensibilité dépendante de la couche active et des conditions de fonctionnement | FNDAE 14 [cite:2] |

### 5.3.2 Compatibilité avec les contraintes du site

Le choix du matériau doit intégrer le chlore résiduel, la température, le pH et la présence éventuelle de solvants ou d'agents oxydants, car les propriétés intrinsèques des polymères conditionnent directement la durée de vie des éléments membranaires.[cite:2] En particulier, les membranes polyamides sont décrites comme très sensibles au chlore, tandis que les polysulfones et certains matériaux fluorés présentent une tolérance plus élevée dans les conditions usuelles d'exploitation.[cite:2]

### 5.3.3 Données de référence utiles au terrain

- Polysulfone : résistance au chlore indiquée à 5 mg/L en fonctionnement, 50 mg/L en stockage et 200 mg/L en traitement de choc dans le tableau de propriétés du FNDAE 14.[cite:2]
- Polyamide : sensibilité forte au chlore libre, impliquant une déchloration fiable et continue en amont.[cite:2]
- Acétate de cellulose : matériau à surveiller en cas de dérive de température ou de pH.[cite:2]

## 5.4 Prétraitement et contrôle du potentiel d'encrassement

### 5.4.1 Test SDI15

Le test SDI15 reste une méthode de terrain couramment utilisée pour apprécier le potentiel colmatant d'une eau avant osmose inverse ou nanofiltration.[cite:13] La méthode ASTM D4189-07 repose sur une filtration sur membrane 0,45 µm, à pression contrôlée de 2,1 bar, avec comparaison des temps de passage d'un volume donné au début et après 15 minutes de filtration.[cite:13]

\[
SDI_{15} = \left(1 - \frac{t_i}{t_f}\right) \times \frac{100}{15}
\]

Où :

- \(t_i\) = temps initial de filtration pour un volume donné
- \(t_f\) = temps de filtration pour le même volume après 15 minutes

### 5.4.2 Conditions de mesure

- Filtre de 0,45 µm.[cite:13]
- Pression stabilisée à 2,1 bar.[cite:13]
- Durée d'essai de 15 minutes.[cite:13]
- Dispositif exempt de bulles d'air et de dérive de pression.[cite:13]

### 5.4.3 Interprétation opérationnelle

Le SDI n'est pas un indicateur absolu de colmatage, mais un outil pratique de comparaison des performances de prétraitement et d'aide à la décision sur le risque d'encrassement des membranes aval.[cite:13] Il doit être interprété conjointement avec la turbidité, la qualité de coagulation-floculation, les particules colloïdales et le comportement réel du train membranaire.[cite:13][cite:2]

## 5.5 Exploitation, durée de vie et retour d'expérience

### 5.5.1 Enseignements d'exploitation

La durée de vie des membranes dépend d'abord de l'adéquation entre matériau choisi, qualité d'eau, chimie de prétraitement et robustesse des sécurités d'exploitation.[cite:2] Le document FNDAE 14 montre clairement que la stabilité chimique des polymères et la sensibilité au chlore sont des facteurs déterminants pour la tenue en service.[cite:2]

### 5.5.2 Cas d'école de publication

Dans une installation d'eau saumâtre, une perte rapide de performance d'éléments polyamides doit conduire à vérifier en priorité la qualité de la déchloration, la redondance des pompes de bisulfite, la mesure du chlore libre résiduel et l'adéquation du matériau installé avec les contraintes du site.[cite:2] Cette logique de diagnostic est cohérente avec les sensibilités matériaux rappelées dans le FNDAE 14 et constitue une base robuste pour les fiches terrain et retours d'expérience internes.[cite:2]

### 5.5.3 Leviers de maîtrise

| Levier | Effet attendu | Commentaire technique | Source |
|---|---|---|---|
| Choix du matériau adapté | Réduction du vieillissement prématuré | Premier levier de fiabilité du train membranaire | FNDAE 14 [cite:2] |
| Déchloration fiable | Protection des membranes sensibles au chlore | Critique pour les polyamides | FNDAE 14 [cite:2] |
| Prétraitement performant | Réduction du colmatage et des CIP | SDI, turbidité et colloïdes à surveiller | FNDAE 14 [cite:2][cite:13] |
| Suivi température et pH | Limitation des agressions chimiques | À intégrer au pilotage d'exploitation | FNDAE 14 [cite:2] |
| CIP raisonné | Récupération de perméabilité et maintien du rejet | À adapter au matériau et au type d'encrassement | FNDAE 14 [cite:2] |

## 5.6 Fiches terrain normalisées

### 5-T10 — Vérification réglementaire des matériaux membranaires

**Objectif** : sécuriser la conformité sanitaire d'une installation neuve ou d'un remplacement d'éléments sur une filière d'eau potable.[cite:2][cite:19]

**Contrôles à effectuer** :

1. Vérifier la documentation réglementaire et sanitaire fournie par le fabricant.[cite:19]
2. Contrôler la conformité des matériaux au regard de leur usage en eau destinée à la consommation humaine.[cite:19]
3. Archiver les certificats, fiches techniques et preuves de traçabilité des lots.[cite:2]

**Pièges terrain** :

- Ne pas confondre conformité commerciale et conformité sanitaire spécifique au contact de l'eau potable.[cite:19]
- Ne pas installer un matériau sans preuve documentaire exploitable lors d'un contrôle.[cite:2]

### 5-T11 — Mesure du SDI15

**Matériel requis** : filtre 0,45 µm, support de filtration, régulation de pression, manomètre, chronomètre et verrerie adaptée.[cite:13]

**Étapes clés** :

1. Purger complètement l'air du système.[cite:13]
2. Stabiliser la pression à 2,1 bar.[cite:13]
3. Mesurer \(t_i\), puis \(t_f\) après 15 minutes.[cite:13]
4. Calculer le SDI15 avec la formule normalisée.[cite:13]
5. Répéter l'essai si la pression varie ou si des bulles d'air sont observées.[cite:13]

## 5.7 Glossaire intégré

| Terme | Définition harmonisée | Unité | Source |
|---|---|---|---|
| Agrément sanitaire | Exigence de conformité des matériaux au contact de l'eau potable | — | [cite:19][cite:2] |
| Cut-off / MWCO | Masse molaire correspondant à une rétention de 90 % | Da | [cite:2] |
| LT2ESWTR | Référentiel américain de maîtrise du risque microbiologique, incluant Cryptosporidium | — | [cite:23][cite:25] |
| Membrane dynamique | Couche de gel ou de colmatage modifiant les performances apparentes | — | [cite:2] |
| Sélectivité (TR) | Rapport de rétention d'une espèce dissoute | % ou sans dimension | [cite:2] |
| Somme PFAS | Paramètre réglementaire de la directive 2020/2184, fixé à 0,1 µg/L | µg/L | [cite:18] |
| Taux de conversion (Y) | Fraction du débit d'alimentation convertie en perméat | % ou sans dimension | [cite:2] |

## 5.8 Journal des révisions

| Version | Date | Auteur | Modifications | Sources ajoutées |
|---|---|---|---|---|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale | — |
| REV2 | 21/05/2026 | Anthony Palairet | Intégration protocoles, fiches, exemples | — |
| REV3 | 21/05/2026 | Anthony Palairet | Renforcement protocoles, arbres de décision | — |
| REV4 | 21/05/2026 | Anthony Palairet | Légende 12 icônes, §5.11 protocoles, encadrés sécurité | — |
| REV5 | 24/05/2026 | Anthony Palairet | Enrichissement technique, harmonisation des notations, consolidation réglementaire et normalisation publication | FNDAE 14, ASTM D4189-07, Directive 2020/2184, Règlement 2020/741, références LT2ESWTR |

## 5.9 Checklist de validation publication

- [x] Notations harmonisées \(Q_o, Q_p, C_f, C_p\).[cite:2]
- [x] Définitions clés alignées sur la littérature technique membranes.[cite:2]
- [x] Tableau matériaux consolidé.[cite:2]
- [x] Cadre réglementaire UE clarifié sur PFAS et réutilisation des eaux.[cite:18][cite:22]
- [x] Test SDI15 normalisé pour usage terrain.[cite:13]
- [x] Terminologie réglementaire sécurisée pour publication.[cite:19]
- [x] Glossaire et fiches terrain harmonisés.[cite:2][cite:13]

## 5.10 Note éditoriale

Cette version est structurée pour publication interne technique et pour reprise ultérieure dans une base documentaire d'exploitation.[cite:2] Les points explicitement consolidés dans cette version finale sont ceux vérifiés sur le FNDAE 14, sur la synthèse consultée de la méthode ASTM D4189-07, sur la directive européenne 2020/2184 relative à l'eau potable, sur le règlement européen 2020/741 relatif à la réutilisation des eaux et sur la documentation LT2ESWTR identifiée via les résultats web consultés.[cite:2][cite:13][cite:18][cite:19][cite:22][cite:25]
