# PARTIE 5 — DOSSIER MEMBRANES (MF, UF, NF, OI) — REV8

Document de référence opérationnelle SAUR/NSI — version fusionnée publication + exploitation. 24/05/2026. Auteur : Anthony Palairet.

Cette version REV8 fusionne la lisibilité éditoriale de la REV7 avec des briques opérationnelles supplémentaires inspirées des versions de travail antérieures : protocoles, aides à la décision, encadrés sécurité, tableau d'actions terrain et exemples d'application. Les définitions membranes, les propriétés matériaux et plusieurs ordres de grandeur sont issus du FNDAE 14. Le protocole SDI est aligné sur la méthode ASTM D4189-07. Les éléments réglementaires PFAS et réutilisation des eaux sont formulés à partir des références réglementaires consultées.

## 5.1 Définitions et formules fondamentales

### 5.1.1 Taux de conversion

Le taux de conversion représente la fraction du débit d'alimentation convertie en perméat.

\[
Y = \frac{Q_p}{Q_o}
\]

Avec :

- \(Q_p\) = débit de perméat (m³/h)
- \(Q_o\) = débit d'alimentation (m³/h)

### 5.1.2 Taux de rejet ionique

\[
R = \left(1 - \frac{C_p}{C_f}\right) \times 100
\]

Avec :

- \(C_p\) = concentration dans le perméat
- \(C_f\) = concentration dans l'alimentation

### 5.1.3 Sélectivité

\[
TR = \frac{C_o - C_p}{C_o} = 1 - \frac{C_p}{C_o}
\]

Avec \(C_o\) = concentration dans l'eau d'alimentation, équivalente ici à \(C_f\).

### 5.1.4 Flux de perméat

\[
J = \frac{Q_p}{S}
\]

Avec :

- \(J\) = flux de perméat
- \(Q_p\) = débit de perméat
- \(S\) = surface membranaire active

### 5.1.5 Pression transmembranaire

\[
PTM = \frac{P_{entrée} + P_{sortie}}{2} - P_p
\]

Avec :

- \(P_{entrée}\) = pression en entrée du module
- \(P_{sortie}\) = pression en sortie du module
- \(P_p\) = pression côté perméat

### 5.1.6 Ordres de grandeur utiles

- OI eau de mer : taux de rejet NaCl voisin de 99 %.
- OI eaux saumâtres : taux de rejet NaCl voisin de 96 %.
- UF : le seuil de coupure moléculaire, ou MWCO, correspond classiquement à une rétention de 90 % d'une macromolécule de référence.

### 5.1.7 Vocabulaire harmonisé

| Terme | Définition | Unité |
|---|---|---|
| Taux de conversion (Y) | Fraction du débit d'alimentation convertie en perméat | % ou sans dimension |
| Taux de rejet (R) | Capacité de la membrane à retenir une espèce dissoute entre alimentation et perméat | % |
| Sélectivité (TR) | Écriture équivalente du rejet, exprimée sous forme de rapport | % ou sans dimension |
| Flux (J) | Débit de perméat rapporté à la surface active | L/h/m² ou LMH |
| PTM | Différence de pression motrice à travers la membrane | bar |
| MWCO / cut-off | Masse molaire correspondant à une rétention de 90 % | Da |
| Membrane dynamique | Couche de gel formée au cours du fonctionnement et modifiant la perméabilité apparente | — |
| Agrément sanitaire | Exigence de conformité des matériaux au contact de l'eau potable | — |

## 5.2 Cadre réglementaire et sanitaire

### 5.2.1 Matériaux au contact de l'eau potable

Le cadre réglementaire distingue la qualité sanitaire de l'eau distribuée et la conformité des matériaux au contact de l'eau potable. Pour publication, le terme retenu est **agrément sanitaire** ou **conformité sanitaire des matériaux**, avec note historique sur le CSHPF.

> **Note** : historiquement, la littérature technique française mentionne l'agrément CSHPF pour les matériaux membranaires destinés à l'eau potable.

### 5.2.2 PFAS — paramètre retenu pour le document

Pour l'usage opérationnel courant de cette version, le paramètre mis en avant est :

- **Somme des PFAS : 0,1 µg/L**.

Les sources consultées rappellent également l'existence du paramètre réglementaire **PFAS total = 0,5 µg/L** dans le cadre de la directive (UE) 2020/2184, mais cette version privilégie la formulation la plus lisible pour le terrain tout en la mentionnant dans les références.

### 5.2.3 Tableau réglementaire consolidé

| Domaine | Référence | Paramètre | Exigence ou valeur |
|---|---|---|---|
| Eau potable UE | Directive (UE) 2020/2184 | Somme des PFAS | 0,1 µg/L |
| Réutilisation des eaux en agriculture | Règlement (UE) 2020/741 | E. coli, classe B | < 10 UFC/100 mL |
| Eau potable France | Cadre sanitaire matériaux au contact | Matériaux membranaires | Vérification documentaire et conformité sanitaire obligatoires |
| LT2ESWTR USA | Référentiel EPA | Cryptosporidium | Jusqu'à 4 log ou plus selon le niveau de risque et le schéma de traitement |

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

Le choix du matériau doit intégrer le chlore résiduel, la température, le pH, la présence de solvants, la fréquence des nettoyages chimiques et la variabilité réelle de l'eau brute. Une membrane performante sur le papier peut être inadaptée au site si la déchloration n'est pas fiable ou si la chimie de nettoyage n'est pas compatible avec la couche active.

### 5.3.3 Données de référence utiles au terrain

- **Polysulfone** : résistance au chlore indiquée à 5 mg/L en fonctionnement normal, 50 mg/L en stockage et 200 mg/L en traitement de choc.
- **Polyamide** : matériau très sensible au chlore libre ; une exposition chronique faible peut suffire à dégrader le rejet.
- **Acétate de cellulose** : matériau sensible aux dérives de température et de pH.

## 5.4 Prétraitement et contrôle du potentiel d'encrassement

### 5.4.1 Test SDI15 — principe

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

Le SDI est un indicateur comparatif utile pour suivre la qualité du prétraitement, détecter une dérive amont et arbitrer sur le besoin de correction avant membrane.

## 5.5 Protocoles opérationnels

### 5-P1 — Mesure du SDI15

1. Purger complètement l'air du système.
2. Stabiliser la pression à 2,1 bar.
3. Mesurer \(t_i\) sur 500 mL.
4. Filtrer pendant 15 minutes.
5. Mesurer \(t_f\).
6. Calculer le SDI15.
7. Refaire l'essai si la pression dérive ou si des bulles d'air sont observées.

### 5-P2 — Contrôle PTM / flux normalisé

1. Relever les pressions entrée, sortie et perméat.
2. Calculer la PTM.
3. Calculer le flux instantané \(J\).
4. Comparer au flux de référence à température corrigée.
5. Déclencher une analyse si dérive durable de flux ou hausse anormale de PTM.

### 5-P3 — Calcul du rejet ionique

1. Mesurer la conductivité ou la concentration sur alimentation et perméat.
2. Convertir si nécessaire dans la même unité.
3. Calculer \(R\).
4. Comparer à la valeur de référence d'exploitation.
5. Analyser si baisse simultanée du rejet et hausse du flux, symptôme possible de dégradation membrane.

### 5-P4 — Jar-test de prétraitement

1. Prélever l'eau brute représentative.
2. Tester plusieurs doses de coagulant.
3. Comparer décantabilité, turbidité finale et comportement du filtrat.
4. Retenir la dose assurant le meilleur compromis efficacité / consommation chimique.

### 5-P5 — Déclenchement CIP

1. Vérifier dérive de flux, PTM et qualité perméat.
2. Identifier le type d'encrassement probable.
3. Choisir une séquence acide, alcaline ou combinée compatible avec le matériau.
4. Valider le retour de performance après nettoyage.

### 5-P6 — Surveillance biologique rapide

1. Réaliser un contrôle microbiologique rapide ou ATP selon l'outillage du site.
2. Comparer à la ligne de base de l'installation.
3. Renforcer biocide ou nettoyage si dérive confirmée.

### 5-P7 — Test d'intégrité UF/MF

1. Isoler le train membranaire.
2. Réaliser le test d'intégrité applicable au constructeur.
3. Comparer au seuil de conformité du module.
4. Isoler ou remplacer les éléments non conformes.

### 5-P8 — Réglage anti-scalant

1. Contrôler récupération, conductivité, température et composition ionique.
2. Ajuster la dose selon le risque d'entartrage calculé.
3. Vérifier l'absence de surdosage perturbant les performances aval.

## 5.6 Aides à la décision

### 5.6.1 Arbre de décision — choix de membrane

```mermaid
flowchart TD
A[Qualifier l'eau à traiter] --> B{Objectif principal}
B -->|MES / bactéries| C[MF ou UF]
B -->|Matière organique dissoute / dureté partielle| D[NF]
B -->|Dessalement / ions monovalents| E[OI]
C --> F[Valider turbidité, algues, lavage]
D --> G[Valider risque organique et scaling]
E --> H[Valider SDI, déchloration, antiscalant]
```

### 5.6.2 Arbre de décision — diagnostic colmatage

```mermaid
flowchart TD
A[Perte de performance] --> B{Flux baisse ?}
B -->|Oui| C{PTM augmente ?}
B -->|Non| D[Vérifier instrumentation]
C -->|Oui| E[Encrassement ou colmatage probable]
C -->|Non| F[Vérifier température et débit]
E --> G{Rejet diminue ?}
G -->|Oui| H[Dégradation membrane possible]
G -->|Non| I[Colmatage dominant]
```

### 5.6.3 Arbre de décision — gestion du concentrat

```mermaid
flowchart TD
A[Concentrat produit] --> B{Rejet autorisé ?}
B -->|Oui| C[Contrôler conformité de rejet]
B -->|Non| D[Étudier réduction de volume ou filière dédiée]
D --> E{Présence de sels / micropolluants critiques ?}
E -->|Oui| F[Étude spécifique de traitement]
E -->|Non| G[Optimiser récupération et coût global]
```

## 5.7 Encadrés sécurité

### 5-S1 — Déchloration avant membranes polyamides

La présence de chlore libre, même faible, est un risque majeur pour les membranes polyamides. Toute dérive de dosage bisulfite, panne pompe ou défaut d'analyseur doit être traitée comme événement critique d'exploitation.

### 5-S2 — CIP oxydant

Ne jamais engager un nettoyage oxydant sans validation explicite de compatibilité matériau. Une erreur de chimie CIP peut provoquer une dégradation irréversible de la couche active.

### 5-S3 — Espace confiné et skid membrane

Avant intervention sur skid, vérifier consignation hydraulique, électrique et chimique, ainsi que ventilation si l'environnement est confiné.

### 5-S4 — Concentrats et micropolluants

Le concentrat ne doit jamais être assimilé à un simple rejet hydraulique sans évaluation de sa charge saline et de ses micropolluants éventuels. Une vigilance renforcée est nécessaire en présence de PFAS, solvants ou polluants industriels.

### 5-S5 — Cartouches et préfiltres

Une dérive de perte de charge sur cartouches ne doit pas être traitée isolément ; elle peut signaler une dégradation du prétraitement amont ou un épisode particulaire inhabituel.

### 5-S6 — Éléments spiralés

Les éléments spiralés sont sensibles aux chocs mécaniques, à la dessiccation et aux erreurs de chimie de conservation. Respecter strictement les consignes de manutention, de stockage et de redémarrage.

## 5.8 Tableau “Que faire si…”

| Indicateur | Zone normale | Alerte | Critique | Action prioritaire |
|---|---|---|---|---|
| SDI15 | Stable et conforme consigne | Hausse modérée | Hausse forte | Vérifier prétraitement et qualité eau brute |
| PTM | Stable | Hausse progressive | Hausse rapide | Diagnostiquer colmatage / CIP |
| Flux normalisé | Stable | Baisse modérée | Baisse rapide | Vérifier température, colmatage, pompage |
| Rejet ionique | Conforme | Baisse modérée | Baisse nette | Contrôler membrane, chlore, intégrité |
| Chlore libre amont OI | Non détectable ou conforme consigne | Traces | Détection durable | Sécuriser déchloration immédiatement |
| Turbidité amont | Stable | Dérive | Pic | Renforcer traitement amont |
| Delta P cartouches | Stable | Hausse | Très forte hausse | Remplacer cartouches et chercher cause racine |
| pH CIP | Conforme recette | Écart léger | Écart fort | Corriger solution et stopper si incompatibilité |
| Température | Dans plage design | Haute | Hors plage | Réduire charge ou refroidir |
| Conductivité perméat | Conforme | Hausse | Hausse forte | Vérifier rejet, intégrité et dérive process |
| ATP / indicateur bio | Baseline | Dérive | Forte dérive | Nettoyage / biocide ciblé |
| Débit concentrat | Conforme design | Écart | Écart fort | Vérifier récupération et vannes |
| Consommation antiscalant | Conforme | Surconsommation | Sous/surdosage manifeste | Recalage dosage et bilan scaling |

## 5.9 Exemples SAUR / cas d'application

### 5.9.1 Exemple SAUR 5.1 — OI eau saumâtre

Cas de référence : sensibilité au chlore des membranes polyamides, nécessité de redondance de déchloration et contrôle permanent du chlore résiduel.

### 5.9.2 Exemple SAUR 5.2 — Filière MF puis UF en période d'algues

Cas de montée de charge particulaire et biologique nécessitant adaptation des lavages, suivi turbidité renforcé et sécurisation du prétraitement.

### 5.9.3 Exemple SAUR 5.3 — REUSE industriel

Cas d'arbitrage entre niveau de qualité visé, coût énergétique, qualité microbiologique et contrainte de continuité de service.

### 5.9.4 Exemple SAUR 5.4 — Colmatage silice

Cas de dérive de récupération conduisant à un risque d'entartrage et à une hausse de PTM, nécessitant recalage antiscalant et récupération.

### 5.9.5 Exemple SAUR 5.5 — PFAS et barrière membranaire

Cas où la membrane s'inscrit dans une stratégie multi-barrières et ne peut pas être considérée isolément sans gestion des concentrats et vérification analytique aval.

### 5.9.6 Exemple SAUR 5.6 — UF tertiaire REUSE

Cas de validation de la barrière microbiologique avec surveillance d'intégrité, nettoyage adapté et cohérence avec les objectifs de qualité de l'eau de récupération.

### 5.9.7 Exemple SAUR 5.7 — Impact du matériau membranaire sur la durée de vie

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

## 5.10 Fiches terrain normalisées

### 5-T10 — Vérification réglementaire des matériaux membranaires

**Objectif** : sécuriser la conformité sanitaire d'une installation neuve ou d'un remplacement d'éléments sur une filière d'eau potable.

**Contrôles à effectuer** :

1. Vérifier la documentation réglementaire et sanitaire fournie par le fabricant.
2. Contrôler la conformité des matériaux au regard de leur usage en eau destinée à la consommation humaine.
3. Archiver certificats, fiches techniques et traçabilité des lots.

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

## 5.11 Glossaire intégré

| Terme | Définition harmonisée | Unité |
|---|---|---|
| Agrément sanitaire | Exigence de conformité des matériaux au contact de l'eau potable | — |
| Cut-off / MWCO | Masse molaire correspondant à une rétention de 90 % | Da |
| LT2ESWTR | Référentiel américain de maîtrise du risque microbiologique, incluant Cryptosporidium | — |
| Membrane dynamique | Couche de gel ou de colmatage modifiant les performances apparentes | — |
| Sélectivité (TR) | Rapport de rétention d'une espèce dissoute | % ou sans dimension |
| Somme des PFAS | Paramètre réglementaire retenu dans le présent document, fixé à 0,1 µg/L | µg/L |
| Taux de conversion (Y) | Fraction du débit d'alimentation convertie en perméat | % ou sans dimension |

## 5.12 Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale |
| REV2 | 21/05/2026 | Anthony Palairet | Intégration protocoles, fiches, exemples |
| REV3 | 21/05/2026 | Anthony Palairet | Renforcement protocoles, arbres de décision |
| REV4 | 21/05/2026 | Anthony Palairet | Icônes, protocoles, encadrés sécurité |
| REV5 | 24/05/2026 | Anthony Palairet | Enrichissement technique avec sources externes |
| REV6 | 24/05/2026 | Anthony Palairet | Version publication, harmonisation réglementaire, restauration des détails techniques |
| REV7 | 24/05/2026 | Anthony Palairet | Correction PFAS, suppression des sections incomplètes, finalisation publication |
| REV8 | 24/05/2026 | Anthony Palairet | Fusion publication + exploitation, réintégration des protocoles, arbres, sécurité, KPI et cas d'application |

## 5.13 Checklist de validation publication + exploitation

- [x] Notations harmonisées \(Q_o, Q_p, C_f, C_p\).
- [x] Distinguer clairement taux de rejet, sélectivité, flux et taux de conversion.
- [x] Tableau matériaux consolidé avec données chlore utiles terrain.
- [x] PFAS : paramètre principal simplifié pour lecture terrain, avec mention documentaire complémentaire en références.
- [x] Formulation réglementaire matériaux rendue publiable.
- [x] Protocole SDI détaillé et utilisable en exploitation.
- [x] Protocoles opérationnels réintégrés.
- [x] Arbres de décision ajoutés.
- [x] Encadrés sécurité ajoutés.
- [x] Tableau d'aide à l'action terrain ajouté.
- [x] Exemples d'application réintégrés.

## Références

1. **FNDAE 14 (2002)** — *Les procédés membranaires pour le traitement de l'eau*. Définitions du taux de conversion, de la sélectivité, du MWCO, membrane dynamique, propriétés des matériaux, compatibilité chlore et tableau polysulfone indiquant 5 mg/L en fonctionnement normal, 50 mg/L en stockage et 200 mg/L en traitement de choc.
2. **ASTM D4189-07** — Méthode de mesure de l'indice SDI sur membrane 0,45 µm à 2,1 bar, durée 15 minutes.
3. **Directive (UE) 2020/2184** — Cadre européen relatif à la qualité des eaux destinées à la consommation humaine ; les sources consultées rappellent 0,1 µg/L pour la somme des PFAS et 0,5 µg/L pour PFAS total.
4. **Règlement (UE) 2020/741** — Exigences minimales pour la réutilisation de l'eau ; les sources consultées rappellent notamment un objectif de < 10 UFC/100 mL pour E. coli en classe B.
5. **LT2ESWTR / documentation EPA associée** — Référentiel américain sur la maîtrise du risque Cryptosporidium et des barrières de traitement membranaire.
6. **Littérature technique française historique** — Références à l'agrément sanitaire des matériaux au contact de l'eau potable, historiquement reliées au CSHPF dans les documents techniques.

## Note éditoriale

Cette REV8 constitue une version fusionnée à double usage : publication interne structurée et support d'exploitation avancé. Les protocoles et aides à la décision réintroduits dans cette version doivent, pour un usage contractuel ou réglementaire externe, être relus et validés vis-à-vis des procédures internes constructeur et site.
