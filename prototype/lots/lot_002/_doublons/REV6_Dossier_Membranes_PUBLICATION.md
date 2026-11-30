# PARTIE 5 — DOSSIER MEMBRANES (MF, UF, NF, OI) — REV6

Document de référence opérationnelle SAUR/NSI — version finale de publication. 24/05/2026. Auteur : Anthony Palairet.

Cette version REV6 consolide la structure de la version précédente, réintègre les détails techniques utiles à l'exploitation, corrige les points réglementaires sensibles et remplace le système de citations techniques non lisible par une section de références explicite en fin de document. Les définitions membranes, les propriétés matériaux et plusieurs ordres de grandeur techniques proviennent du document FNDAE 14. Les éléments PFAS et réutilisation des eaux sont alignés sur les références réglementaires UE rappelées dans les sources consultées.

## 5.1 Définitions et formules fondamentales

### 5.1.1 Taux de conversion

Le taux de conversion représente la fraction du débit d'alimentation convertie en perméat.

\[
Y = \frac{Q_p}{Q_o}
\]

Avec :

- \(Q_p\) = débit de perméat (m³/h)
- \(Q_o\) = débit d'alimentation (m³/h)

**Note d'exploitation** : dans la pratique, le taux de conversion est souvent assimilé au taux de récupération lorsqu'il n'y a pas d'ambiguïté sur le périmètre du train membranaire considéré.

### 5.1.2 Taux de rejet ionique

Le taux de rejet ionique exprime la capacité de la membrane à retenir une espèce dissoute entre l'alimentation et le perméat.

\[
R = \left(1 - \frac{C_p}{C_f}\right) \times 100
\]

Avec :

- \(C_p\) = concentration dans le perméat
- \(C_f\) = concentration dans l'alimentation

### 5.1.3 Sélectivité

Une écriture équivalente consiste à exprimer la sélectivité de la membrane sous la forme suivante :

\[
TR = \frac{C_o - C_p}{C_o} = 1 - \frac{C_p}{C_o}
\]

Avec \(C_o\) = concentration dans l'eau d'alimentation, équivalente ici à \(C_f\).

### 5.1.4 Ordres de grandeur utiles

- OI eau de mer : taux de rejet NaCl voisin de 99 %.
- OI eaux saumâtres : taux de rejet NaCl voisin de 96 %.
- UF : le seuil de coupure moléculaire, ou MWCO, correspond classiquement à une rétention de 90 % d'une macromolécule de référence.

### 5.1.5 Vocabulaire harmonisé

| Terme | Définition | Unité |
|---|---|---|
| Taux de conversion (Y) | Fraction du débit d'alimentation convertie en perméat | % ou sans dimension |
| Taux de rejet (R) | Capacité de la membrane à retenir une espèce dissoute entre alimentation et perméat | % |
| Sélectivité (TR) | Écriture équivalente du rejet, exprimée sous forme de rapport | % ou sans dimension |
| MWCO / cut-off | Masse molaire correspondant à une rétention de 90 % | Da |
| Membrane dynamique | Couche de gel formée au cours du fonctionnement et modifiant la perméabilité apparente | — |
| Agrément sanitaire | Exigence de conformité des matériaux au contact de l'eau potable | — |

## 5.2 Cadre réglementaire et sanitaire

### 5.2.1 Matériaux au contact de l'eau potable

Le cadre réglementaire applicable distingue deux sujets qui ne doivent pas être confondus :

- la qualité sanitaire de l'eau distribuée, encadrée notamment par la directive (UE) 2020/2184 ;
- la conformité des matériaux au contact de l'eau potable, relevant du cadre sanitaire français et des exigences documentaires applicables aux équipements installés.

**Formulation recommandée pour publication** : utiliser le terme **agrément sanitaire** ou **conformité sanitaire des matériaux**, avec une note historique précisant que cette exigence a longtemps été associée, dans la littérature technique, au CSHPF.

> **Note** : historiquement, la littérature technique française mentionne l'agrément CSHPF (Conseil Supérieur d'Hygiène Publique de France) pour les matériaux membranaires destinés à l'eau potable.

### 5.2.2 PFAS — terminologie réglementaire à retenir

Pour éviter les confusions, la présente version retient strictement la terminologie suivante :

- **Somme des PFAS** : 0,1 µg/L.
- **PFAS total** : 0,5 µg/L.

Ces deux paramètres correspondent à des approches réglementaires distinctes dans le cadre de la directive (UE) 2020/2184 et ne doivent pas être fusionnés.

### 5.2.3 Tableau réglementaire consolidé

| Domaine | Référence | Paramètre | Exigence ou valeur |
|---|---|---|---|
| Eau potable UE | Directive (UE) 2020/2184 | Somme des PFAS | 0,1 µg/L |
| Eau potable UE | Directive (UE) 2020/2184 | PFAS total | 0,5 µg/L |
| Réutilisation des eaux en agriculture | Règlement (UE) 2020/741 | E. coli, classe B | < 10 UFC/100 mL |
| Eau potable France | Cadre sanitaire matériaux au contact | Matériaux membranaires | Vérification documentaire et conformité sanitaire obligatoires |
| LT2ESWTR USA | Référentiel EPA | Cryptosporidium | Jusqu'à 4 log ou plus selon le niveau de risque et le schéma de traitement |

### 5.2.4 Point de vigilance éditorial

La mention d'une future valeur 2028 plus restrictive pour les PFAS ne doit être intégrée qu'après vérification juridique complète sur le texte exact, son champ d'application et son opposabilité. En l'absence de consolidation réglementaire complète dans la présente édition, cette valeur n'est pas reprise dans le corps principal du document.

## 5.3 Matériaux membranaires et compatibilité d'exploitation

### 5.3.1 Tableau comparatif des principaux matériaux

| Matériau | Avantages principaux | Limites principales | Données utiles terrain |
|---|---|---|---|
| Acétate de cellulose | Bonne sélectivité, faible adsorption des protéines | Sensibilité à la température, au pH, au chlore, au compactage et au développement biologique | À surveiller en cas de dérive pH et T° |
| Polyamide | Bonne stabilité mécanique et chimique générale, hautes performances de séparation | Forte sensibilité au chlore | Déchloration fiable impérative |
| Polysulfone | Bonne résistance thermique, bonne tenue au pH, meilleure tolérance au chlore | Sensibilité possible au compactage et à certains encrassements organiques | 5 mg/L en fonctionnement, 50 mg/L en stockage, 200 mg/L en choc |
| Matériaux fluorés | Très bonne stabilité chimique et thermique | Perméabilité plus faible, usages plus spécifiques | Intéressants en conditions agressives |
| Membranes composites | Bon compromis entre perméabilité, sélectivité et tenue chimique | Sensibilité dépendante de la couche active et des conditions de fonctionnement | Vérifier systématiquement la couche active |

### 5.3.2 Compatibilité avec les contraintes du site

Le choix du matériau doit intégrer :

- le chlore résiduel ;
- la température ;
- le pH ;
- la présence éventuelle de solvants ;
- les contraintes de nettoyage chimique ;
- le niveau réel de variabilité de l'eau brute.

Une membrane performante sur le papier peut être inadaptée au site si la déchloration n'est pas fiable, si la température dérive ou si les nettoyages imposent un environnement chimique non compatible.

### 5.3.3 Données de référence utiles au terrain

- **Polysulfone** : résistance au chlore indiquée à 5 mg/L en fonctionnement normal, 50 mg/L en stockage et 200 mg/L en traitement de choc.
- **Polyamide** : matériau très sensible au chlore libre ; une exposition chronique faible peut suffire à dégrader le rejet.
- **Acétate de cellulose** : matériau sensible aux dérives de température et de pH.

## 5.4 Prétraitement et contrôle du potentiel d'encrassement

### 5.4.1 Test SDI15 — principe

Le test SDI15 est utilisé pour apprécier le potentiel colmatant d'une eau avant nanofiltration ou osmose inverse.

\[
SDI_{15} = \left(1 - \frac{t_i}{t_f}\right) \times \frac{100}{15}
\]

Avec :

- \(t_i\) = temps initial de filtration pour un volume donné ;
- \(t_f\) = temps de filtration pour le même volume après 15 minutes.

### 5.4.2 Matériel requis

- Filtre en acétate de cellulose de 0,45 µm, diamètre 47 mm.
- Système de filtration adapté aux filtres 47 mm.
- Vanne de réglage et manomètre.
- Éprouvette graduée 500 mL.
- Chronomètre.

### 5.4.3 Conditions de mesure

- Pression stabilisée à 2,1 bar.
- Purge complète de l'air avant essai.
- Mesure initiale puis mesure à 15 minutes.
- Répétabilité à vérifier par double essai si nécessaire.

### 5.4.4 Sources d'erreur fréquentes

- Bulles d'air dans le circuit.
- Pression instable.
- Température variable modifiant la viscosité.
- Mauvais montage du filtre.

### 5.4.5 Lecture terrain

Le SDI n'est pas un indicateur absolu du colmatage futur, mais un indicateur comparatif utile pour :

- suivre la qualité du prétraitement ;
- détecter une dérive de filtration amont ;
- arbitrer sur le besoin de correction avant membrane.

## 5.5 Exploitation, durée de vie et retour d'expérience

### 5.5.1 Principes de maîtrise

La durée de vie des membranes dépend principalement de l'adéquation entre :

- matériau choisi ;
- qualité d'eau ;
- niveau de prétraitement ;
- maîtrise du chlore résiduel ;
- qualité des séquences de CIP ;
- stabilité des conditions hydrauliques.

### 5.5.2 Exemple SAUR 5.7 — Impact du matériau membranaire sur la durée de vie

**Contexte** :

- Station de dessalement d'eau saumâtre, TDS = 3 500 mg/L.
- Membranes initiales : polyamide.
- Déchloration jugée insuffisamment robuste.
- Baisse rapide du rejet en sels observée en exploitation.

**Diagnostic** :

- Chlore résiduel mesuré entre 0,05 et 0,1 mg/L.
- Incompatibilité entre la sensibilité du polyamide au chlore et les conditions réelles du site.

**Actions mises en œuvre** :

1. Renforcement de la déchloration par bisulfite avec redondance.
2. Sécurisation de l'instrumentation et de l'alarme.
3. Adaptation du choix matériau à la réalité du site.

**Résultats observés** :

| Paramètre | Avant | Après | Gain |
|---|---|---|---|
| Durée de vie membranes | 6 mois | > 5 ans | +4,5 ans |
| Fréquence CIP | 1/mois | 1/6 mois | Réduction significative |
| Coût opérationnel | 0,12 €/m³ | 0,08 €/m³ | -33 % |

**Leçon terrain** : le matériau ne doit jamais être choisi uniquement sur la performance théorique ; il doit être sélectionné en cohérence avec les contraintes réelles d'exploitation et la fiabilité des barrières de protection chimique.

### 5.5.3 Leviers de maîtrise

| Levier | Effet attendu | Commentaire technique |
|---|---|---|
| Choix du matériau adapté | Réduction du vieillissement prématuré | Premier levier de fiabilité |
| Déchloration fiable | Protection des membranes sensibles au chlore | Critique pour polyamides |
| Prétraitement performant | Réduction du colmatage et des CIP | SDI, turbidité, colloïdes à surveiller |
| Suivi température et pH | Limitation des agressions chimiques | À intégrer dans le pilotage |
| CIP raisonné | Récupération de perméabilité | Adapter la chimie au matériau |

## 5.6 Fiches terrain normalisées

### 5-T10 — Vérification réglementaire des matériaux membranaires

**Objectif** : sécuriser la conformité sanitaire d'une installation neuve ou d'un remplacement d'éléments sur une filière d'eau potable.

**Contrôles à effectuer** :

1. Vérifier la documentation réglementaire et sanitaire fournie par le fabricant.
2. Contrôler la conformité des matériaux au regard de leur usage en eau destinée à la consommation humaine.
3. Archiver certificats, fiches techniques et traçabilité des lots.

**Pièges terrain** :

- Ne pas confondre conformité commerciale et conformité sanitaire au contact de l'eau potable.
- Ne pas installer un matériau sans preuve documentaire exploitable lors d'un contrôle.

### 5-T11 — Mesure du SDI15

**Matériel requis** : filtre 0,45 µm, support de filtration, régulation de pression, manomètre, chronomètre et verrerie adaptée.

**Étapes clés** :

1. Purger complètement l'air du système.
2. Stabiliser la pression à 2,1 bar.
3. Mesurer \(t_i\).
4. Filtrer pendant 15 minutes.
5. Mesurer \(t_f\).
6. Calculer le SDI15.
7. Refaire l'essai si la pression dérive ou si des bulles d'air sont observées.

## 5.7 Protocoles opérationnels à intégrer

La présente REV6 réserve explicitement l'emplacement des protocoles opérationnels issus de la REV4, à reprendre dans la prochaine consolidation documentaire complète :

- 5-P1 : mesure du SDI ;
- 5-P2 : contrôle PTM / flux normalisé ;
- 5-P3 : calcul du rejet ionique ;
- 5-P4 : jar-test prétraitement ;
- 5-P5 : CIP ;
- 5-P6 : ATP / contrôle biologique ;
- 5-P7 : test d'intégrité UF ;
- 5-P8 : réglage anti-scalant.

> **Statut éditorial** : section maintenue volontairement comme point d'intégration pour la REV7 si les protocoles sources REV4 doivent être repris intégralement et validés.

## 5.8 Aides à la décision à intégrer

Sections réservées pour intégration documentaire :

- arbres de décision (choix membrane, diagnostic colmatage, gestion concentrat) ;
- encadrés sécurité ;
- tableau « Que faire si… » avec KPI et seuils ;
- exemples SAUR complémentaires 5.1 à 5.6.

> **Statut éditorial** : non repris dans cette REV6 faute de base source complète dans le présent échange, mais explicitement identifiés comme manquants pour la prochaine version.

## 5.9 Glossaire intégré

| Terme | Définition harmonisée | Unité |
|---|---|---|
| Agrément sanitaire | Exigence de conformité des matériaux au contact de l'eau potable | — |
| Cut-off / MWCO | Masse molaire correspondant à une rétention de 90 % | Da |
| LT2ESWTR | Référentiel américain de maîtrise du risque microbiologique, incluant Cryptosporidium | — |
| Membrane dynamique | Couche de gel ou de colmatage modifiant les performances apparentes | — |
| Sélectivité (TR) | Rapport de rétention d'une espèce dissoute | % ou sans dimension |
| Somme des PFAS | Paramètre réglementaire fixé à 0,1 µg/L dans le cadre UE consulté | µg/L |
| PFAS total | Paramètre réglementaire distinct fixé à 0,5 µg/L dans le cadre UE consulté | µg/L |
| Taux de conversion (Y) | Fraction du débit d'alimentation convertie en perméat | % ou sans dimension |

## 5.10 Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale |
| REV2 | 21/05/2026 | Anthony Palairet | Intégration protocoles, fiches, exemples |
| REV3 | 21/05/2026 | Anthony Palairet | Renforcement protocoles, arbres de décision |
| REV4 | 21/05/2026 | Anthony Palairet | Icônes, protocoles, encadrés sécurité |
| REV5 | 24/05/2026 | Anthony Palairet | Enrichissement technique avec sources externes |
| REV6 | 24/05/2026 | Anthony Palairet | Version publication, harmonisation réglementaire, restauration des détails techniques, références explicites |

## 5.11 Checklist de validation publication

- [x] Notations harmonisées \(Q_o, Q_p, C_f, C_p\).
- [x] Distinguer clairement taux de rejet, sélectivité et taux de conversion.
- [x] Tableau matériaux consolidé avec données chlore utiles terrain.
- [x] PFAS : distinction maintenue entre Somme des PFAS et PFAS total.
- [x] Formulation réglementaire matériaux rendue publiable.
- [x] Protocole SDI détaillé et utilisable en exploitation.
- [x] Exemple SAUR 5.7 réintégré avec tableau de résultats.
- [ ] Protocoles REV4 complets réintégrés.
- [ ] Arbres de décision, encadrés sécurité et tableau KPI réintégrés.

## Références

1. **FNDAE 14 (2002)** — *Les procédés membranaires pour le traitement de l'eau*. Définitions du taux de conversion, de la sélectivité, du MWCO, membrane dynamique, propriétés des matériaux, compatibilité chlore et tableau polysulfone indiquant 5 mg/L en fonctionnement normal, 50 mg/L en stockage et 200 mg/L en traitement de choc.
2. **ASTM D4189-07** — Méthode de mesure de l'indice SDI sur membrane 0,45 µm à 2,1 bar, durée 15 minutes.
3. **Directive (UE) 2020/2184** — Cadre européen relatif à la qualité des eaux destinées à la consommation humaine ; paramètres distincts « Somme des PFAS » à 0,1 µg/L et « PFAS total » à 0,5 µg/L.
4. **Règlement (UE) 2020/741** — Exigences minimales pour la réutilisation de l'eau, avec notamment la classe B à < 10 UFC/100 mL pour E. coli dans les tableaux de synthèse consultés.
5. **LT2ESWTR / documentation EPA associée** — Référentiel américain sur la maîtrise du risque Cryptosporidium, avec objectifs d'abattement dépendant du niveau de risque et du schéma de traitement.
6. **Littérature technique française historique** — Références à l'agrément sanitaire des matériaux au contact de l'eau potable, historiquement reliées au CSHPF dans les documents techniques.

## Note éditoriale

Cette REV6 est une version propre et publiable en Markdown. Elle corrige les incohérences identifiées dans l'audit, mais ne prétend pas reconstituer intégralement la REV4. Les sections réservées 5.7 et 5.8 ont été maintenues comme zones d'intégration documentaire pour une consolidation ultérieure plus complète si les protocoles, arbres et encadrés sécurité de la REV4 doivent être repris mot à mot après validation experte.
