# Partie 9 – Réutilisation, eau de process et ZLD

## Positionnement

Cette partie traite de la réutilisation des eaux traitées, de la réutilisation des eaux de process industrielles et des stratégies de réduction extrême des rejets liquides jusqu’au **Zero Liquid Discharge**. Elle s’inscrit dans une logique d’ingénierie complète : caractérisation des flux, choix des usages compatibles, définition des barrières de traitement, maîtrise de l’exploitation et intégration économique.

L’objectif n’est pas seulement de produire une eau conforme à un seuil analytique, mais de garantir une qualité adaptée à un usage donné, de manière robuste, stable et exploitable dans le temps. Dans cette logique, la filière doit être pensée comme une succession de barrières physiques, chimiques, biologiques et membranaires, chacune dimensionnée à partir des contaminants réellement limitants.

Le document finalisé ci-dessous reprend le canevas initial, le consolide techniquement et l’oriente vers une publication directe, avec une structure homogène, des tableaux d’aide à la décision et des points de vigilance d’exploitation.

## 9.1 Typologie des réutilisations

### 9.1.1 Logique de classement

La réutilisation des eaux ne se classe pas uniquement par origine de l’effluent, mais surtout par :

- le niveau de sensibilité de l’usage final ;
- la criticité sanitaire ou physico-chimique ;
- la tolérance du procédé utilisateur aux MES, sels, matière organique, germes et micropolluants ;
- la variabilité saisonnière et opérationnelle de la qualité disponible.

En pratique, quatre grandes familles d’usages dominent :

- irrigation et usages agricoles ;
- usages urbains non potables ;
- usages industriels de service ou de process ;
- réutilisation avancée pour recharge de nappe ou production d’eau à très haute qualité.

### 9.1.2 Classification par usage

| Usage | Sensibilité dominante | Paramètres généralement limitants | Niveau de traitement usuel | Commentaire d’ingénierie |
|---|---|---|---|---|
| Irrigation agricole | Sanitaire, colmatage, salinité | MES, turbidité, E. coli, conductivité, sodium, bore | Secondaire + affinage + désinfection | Le risque agronomique est souvent aussi structurant que le risque microbiologique. |
| Espaces verts / urbain | Sanitaire, esthétique | MES, turbidité, odeur, germes | Secondaire ou tertiaire + désinfection | Le stockage et la recontamination réseau deviennent critiques. |
| Refroidissement industriel | Entartrage, corrosion, biofouling | MES, dureté, alcalinité, silice, MO, germes | Tertiaire à avancé | La compatibilité avec le cycle de concentration gouverne souvent le coût réel. |
| Eau de lavage / service | Dépôts, corrosion, qualité visuelle | MES, DCO, dureté, conductivité | Secondaire renforcé à tertiaire | Une qualité intermédiaire suffit souvent si les usages sont bien séparés. |
| Eau de process | Dépend du procédé | Sels, TOC, dureté, silice, métaux, germes | Tertiaire avancé à membranaire | Le besoin se définit au point d’usage et non à la sortie station. |
| Recharge de nappe | Sanitaire, micropolluants, stabilité chimique | TOC, azote, pathogènes, micropolluants, salinité | Tertiaire avancé | La traçabilité analytique et la redondance des barrières sont indispensables. |
| Réutilisation potable indirecte/directe | Sécurité sanitaire maximale | Virus, bactéries, protozoaires, TOC/AOC, micropolluants, sels | Filières multi-barrières très avancées | Domaine très exigeant, tant sur la technique que sur la gouvernance. |

### 9.1.3 Niveaux de qualité et cohérence usage–traitement

Une erreur classique consiste à viser une qualité uniformément élevée pour tous les usages. Cette approche augmente fortement le CAPEX, l’OPEX et la complexité d’exploitation, alors qu’une stratégie de réutilisation performante repose au contraire sur la hiérarchisation des usages et l’affectation de la qualité juste nécessaire.

Le bon raisonnement est le suivant :

1. cartographier tous les usages potentiels du site ;
2. identifier pour chacun les paramètres réellement bloquants ;
3. isoler les usages pouvant accepter une eau intermédiaire ;
4. réserver les traitements avancés aux flux ou usages qui les exigent réellement.

Cette approche « fit for purpose » est particulièrement rentable en industrie, où l’eau de service, l’eau de refroidissement, le lavage et l’eau de process ne requièrent pas le même niveau de finition.

## 9.2 Exigences de qualité par usage

### 9.2.1 Paramètres de pilotage

Pour un projet de réutilisation, les paramètres de qualité doivent être séparés en cinq familles de pilotage :

- paramètres particulaires : MES, turbidité, SDI, colloïdes ;
- paramètres organiques : DBO, DCO, TOC, UV254, AOC ;
- paramètres minéraux dissous : conductivité, TDS, dureté, TAC, silice, chlorures, sulfates ;
- paramètres microbiologiques : E. coli, entérocoques, spores, virus, ATP, légionelles selon usage ;
- contaminants spécifiques : bore, ammonium, nitrates, phosphore, solvants, hydrocarbures, métaux, micropolluants organiques.

Chaque famille ne répond pas aux mêmes mécanismes de traitement. Les MES relèvent d’abord de la séparation solide-liquide, la MO biodégradable de l’épuration biologique, les sels dissous des procédés membranaires ou thermiques, et la sécurité sanitaire d’une logique de barrières multiples assortie d’une désinfection fiable.

### 9.2.2 Ordres de grandeur usuels

Les seuils ci-dessous sont des ordres de grandeur d’ingénierie pour la présélection des filières. Ils ne remplacent ni les exigences réglementaires locales, ni les spécifications de l’utilisateur final, ni les essais pilotes.

| Paramètre | Irrigation | Refroidissement | Eau de service | Eau de process sensible | Recharge de nappe / usage avancé |
|---|---|---|---|---|---|
| pH | 6,5–8,5 | 6,5–9,0 | 6,5–9,0 | selon procédé | 6,5–8,5 |
| MES | < 10–30 mg/L | < 5–10 mg/L | < 5–10 mg/L | < 1–5 mg/L | < 1–2 mg/L |
| Turbidité | < 2–5 NTU | < 1–2 NTU | < 1–2 NTU | < 0,2–1 NTU | < 0,1–0,5 NTU |
| DBO5 | < 10–25 mg/L | < 5–10 mg/L | < 5–10 mg/L | < 1–5 mg/L | très faible |
| DCO / TOC | modérée | faible à modérée | faible | faible à très faible | très faible |
| E. coli | selon cadre d’usage | très faible | très faible | très faible | absence recherchée |
| Conductivité | dépend sol/culture | dépend cycles | dépend usage | souvent très basse | maîtrisée |
| Dureté / alcalinité | agronomie | critique | parfois critique | souvent critique | selon objectif |
| Silice | peu critique | critique | parfois critique | critique en chaudières / membranes | selon usage |

### 9.2.3 Lecture pratique des contraintes

Trois remarques d’exploitation sont essentielles :

- une faible turbidité ne garantit pas l’absence de biofouling ;
- une DCO correcte ne garantit pas l’absence de composés spécifiques perturbateurs ;
- une eau conforme à un instant donné peut devenir non conforme après stockage, mélange ou retour réseau.

La qualité doit donc être définie à l’endroit où l’eau est effectivement utilisée, et non uniquement à la sortie du traitement.

### 9.2.4 Indicateurs simples

Les indicateurs suivants sont utiles pour le cadrage initial et le suivi d’exploitation :

- Indice de réutilisation : 

\[
RI = \frac{Q_{réutilisée}}{Q_{totale\ disponible}} \times 100
\]

- Rendement d’abattement sur un paramètre donné :

\[
\eta = \frac{C_{entrée} - C_{sortie}}{C_{entrée}} \times 100
\]

- Taux de conformité analytique sur une période :

\[
IC = \frac{N_{conformes}}{N_{analyses}} \times 100
\]

Ces indicateurs sont utiles, mais ils ne suffisent pas à eux seuls. Une installation peut afficher un bon taux de conformité global tout en étant pénalisée par quelques dérives critiques sur des paramètres majeurs pour l’usage final.

## 9.3 Architectures de filières typiques

### 9.3.1 Principe général de conception

Une filière de réutilisation robuste doit être construite selon quatre étages fonctionnels :

1. sécurisation amont du flux ;
2. abattement des pollutions dominantes ;
3. affinage sur les paramètres limitants ;
4. sécurisation aval, stockage et distribution.

Cela signifie qu’un schéma performant commence rarement par une membrane. Il commence d’abord par la maîtrise de la variabilité, des solides, des huiles, des précipitations parasites et des incompatibilités chimiques susceptibles de compromettre les étapes aval.

### 9.3.2 Filière type pour irrigation ou usage urbain non potable

Schéma type :

```text
Prétraitements
→ Décantation primaire ou flottation selon le flux
→ Traitement biologique
→ Clarification
→ Filtration de finition
→ Désinfection
→ Stockage tampon
→ Distribution contrôlée
```

Cette architecture est adaptée lorsque la priorité porte sur la réduction de la charge organique, des MES et du risque microbiologique, sans exigence forte sur les sels dissous. Elle reste généralement la plus compétitive lorsqu’un usage agricole ou urbain non potable est visé.

### 9.3.3 Filière type pour refroidissement industriel

Schéma type :

```text
Égalisation
→ Séparation huiles / MES si nécessaire
→ Traitement biologique ou physico-chimique selon la charge
→ Filtration fine / UF
→ Réduction de la dureté ou de l’alcalinité si nécessaire
→ Désinfection / contrôle biologique
→ Boucle de refroidissement avec pilotage de purge
```

Le point déterminant n’est pas seulement la qualité en entrée, mais la stabilité du fonctionnement dans le cycle de concentration. Une eau réutilisée acceptable à l’instant initial peut devenir fortement incrustante ou biologiquement instable après plusieurs cycles si le pilotage chimique de la tour n’est pas revu.

### 9.3.4 Filière type pour eau de process à qualité élevée

Schéma type :

```text
Séparation des flux
→ Prétraitement ciblé (neutralisation, déshuilage, déchloration, métaux)
→ Clarification / filtration
→ UF ou MF
→ Osmose inverse une ou deux passes
→ Polissage final (EDI, résines, UV, charbon actif, AOP selon besoin)
→ Réservoir produit et boucle de distribution
```

Cette architecture permet de découpler le traitement des polluants particulaires, organiques et salins. En pratique, les meilleurs résultats sont obtenus lorsque les flux incompatibles sont isolés dès l’origine, plutôt que mélangés dans un traitement central unique.

### 9.3.5 Filière type near-ZLD / ZLD

Schéma type :

```text
Tri des flux
→ Prétraitements et sécurisation chimique
→ Concentration membranaire (NF/RO, éventuellement plusieurs étages)
→ Concentration thermique (MEE, MVR ou évaporation adaptée)
→ Cristallisation ou séchage final
→ Valorisation ou élimination des sels / boues / résidus
→ Recyclage maximal des condensats et perméats
```

Le cœur de la performance économique réside dans la minimisation du débit envoyé vers l’étape thermique. Plus la concentration membranaire et la gestion des flux sont efficaces, plus la charge thermique et donc le coût global du ZLD baissent.

## 9.4 Cas des eaux de process industrielles

### 9.4.1 Pourquoi les eaux de process sont un cas particulier

Les eaux de process ne se résument pas à des eaux usées industrielles « plus sales ». Elles présentent souvent une combinaison de contraintes : forte variabilité, polluants spécifiques, incompatibilités chimiques, besoins de qualité très hétérogènes selon les ateliers, et risque élevé d’impact direct sur la production.

L’analyse doit donc partir des usages internes du site : rinçage, appoint chaudière, eau de lavage, refroidissement, fabrication, dilution, utilités. Une même usine peut justifier plusieurs qualités d’eau recyclée et plusieurs boucles de réutilisation en parallèle.

### 9.4.2 Typologie simplifiée par secteur

| Secteur | Pollutions dominantes | Risques techniques majeurs | Traitements fréquemment mobilisés |
|---|---|---|---|
| Agroalimentaire | MO biodégradable, graisses, MES, azote | fermentation, odeurs, colmatage | dégraissage, flottation, biologique, membranes |
| Chimie | DCO réfractaire, solvants, sels, pH extrêmes | incompatibilités, toxicité biomasse, corrosion | neutralisation, oxydation, physico-chimie, membranes, évaporation |
| Pharmacie / cosmétique | composés organiques spécifiques, désinfectants, variabilité | inhibition biologique, exigence sanitaire | égalisation, charbon actif, membranes, désinfection |
| Métallurgie / traitement de surface | métaux, cyanures, fluorures, huiles, MES | précipitations parasites, corrosion, toxicité | précipitation, coagulation-floculation, filtration, RO selon usage |
| Textile | couleur, tensioactifs, sels, DCO | colmatage, variabilité forte | coagulation, oxydation, membranes |
| Microélectronique | traces ioniques, silice, métaux, particules | ultra-sensibilité produit | RO, EDI, résines, filtration fine poussée |

### 9.4.3 Règles d’ingénierie à forte valeur ajoutée

Pour les eaux de process, les leviers les plus puissants sont souvent en amont du traitement principal :

- séparer les flux concentrés des flux faiblement pollués ;
- éviter les mélanges acide/base créant des précipités difficiles ;
- isoler les flux contenant solvants, huiles, métaux ou biocides ;
- récupérer localement les eaux de rinçage encore valorisables ;
- raisonner l’eau en cascade avant de viser le recyclage total.

Une stratégie en cascade consiste à réutiliser une eau issue d’un usage noble vers un usage moins sensible. Par exemple, un rejet de rinçage final peut devenir une eau de premier rinçage, puis une eau de lavage technique, avant traitement final.

### 9.4.4 Exemple de chaîne industrielle structurée

Exemple de logique de boucle sur un site de traitement de surface :

```text
Rinçages faiblement minéralisés
→ Cuve tampon dédiée
→ Filtration cartouche
→ RO
→ Perméat réinjecté en rinçage final
→ Concentrat renvoyé vers traitement physico-chimique métaux

Bains concentrés ou purges spécifiques
→ Stockage séparé
→ Traitement ciblé ou évaporation
```

Cette séparation évite d’envoyer inutilement des volumes importants vers des traitements coûteux et améliore fortement le taux de récupération global.

## 9.5 Stratégies vers near-ZLD et ZLD

### 9.5.1 Définitions utiles

On distingue en pratique :

- la réutilisation partielle : une fraction seulement des eaux traitées est réinjectée ;
- le recyclage avancé : une grande partie de l’eau est réutilisée après traitement poussé ;
- le near-ZLD : les rejets liquides sont réduits à un faible débit résiduel ;
- le ZLD : aucun rejet liquide externe en régime nominal, hors dérives, maintenance ou situations exceptionnelles.

Le passage de la réutilisation classique au ZLD change radicalement la logique de conception. À ce niveau, la question n’est plus seulement la qualité de l’eau récupérée, mais aussi la gestion de tous les concentrats, des sels, des boues et des équilibres chimiques.

### 9.5.2 Technologies clés

| Technologie | Rôle principal | Atout majeur | Limite principale |
|---|---|---|---|
| Nanofiltration / osmose inverse | Concentrer et récupérer l’eau à faible coût énergétique relatif | Excellente étape de désencombrement hydraulique avant thermique | Sensibilité au colmatage et à l’entartrage |
| Électrodialyse / EDR | Concentration ou désalinisation sélective | Intéressante sur certains profils ioniques | Domaine d’application spécifique |
| Évaporation multi-effets | Concentration forte | Bonne robustesse | CAPEX élevé |
| Compression mécanique de vapeur (MVR) | Évaporation avec meilleur rendement énergétique | OPEX énergétique optimisé | Maintenance plus spécialisée |
| Cristallisation | Passage au solide | Permet l’objectif ZLD | Coût et complexité élevés |
| Séchage final | Stabilisation ultime | Réduction drastique du liquide résiduel | Très énergivore |

### 9.5.3 Logique matière–énergie

La faisabilité d’un ZLD dépend de trois équilibres simultanés :

- bilan hydrique : combien d’eau peut être réellement récupérée ;
- bilan saline/minéral : quelles espèces vont précipiter, s’accumuler ou corroder ;
- bilan énergétique : combien d’énergie est nécessaire pour finir la concentration.

Un ZLD mal préparé échoue rarement par manque de membrane, mais très souvent par sous-estimation des réactions de précipitation, des incompatibilités de sels, de la corrosion, du moussage ou de la dérive de coûts thermiques.

### 9.5.4 Choix simplifié selon salinité

| Niveau de salinité / complexité | Orientation souvent pertinente | Commentaire |
|---|---|---|
| Faible à modérée, flux peu incrustant | Recyclage poussé + membranes | Souvent suffisant pour éviter un ZLD complet. |
| Modérée à élevée, flux compatible RO | RO multi-étagée + étape thermique terminale | Schéma classique de near-ZLD / ZLD industriel. |
| Très élevée ou flux incompatible membrane | Thermique prépondérant | Nécessite une étude énergétique serrée. |
| Flux riches en sels valorisables | ZLD avec cristallisation ciblée | La valorisation matière peut améliorer l’équation économique. |

### 9.5.5 Conditions de réussite

Un projet ZLD solide repose sur :

- une caractérisation analytique complète, y compris ions majeurs, silice, organiques, métaux et comportement à la concentration ;
- des essais pilotes ou essais de concentration ;
- un bilan matière détaillé jusqu’aux sous-produits solides ;
- une stratégie d’exploitation réaliste, incluant nettoyage, maintenance et gestion des arrêts ;
- une analyse économique intégrant énergie, réactifs, maintenance, résidus et gains liés à l’eau évitée.

## 9.6 Critères de choix technico-économiques

### 9.6.1 Principaux critères de décision

Le choix d’une filière ne doit pas être fondé sur une technologie « tendance », mais sur l’équilibre entre :

- qualité requise au point d’usage ;
- qualité réelle et variabilité du flux à traiter ;
- possibilité de séparation des flux ;
- emprise disponible ;
- coût de l’eau fraîche et du rejet évité ;
- coût de l’énergie ;
- facilité d’exploitation et niveau de compétence disponible sur site ;
- criticité de continuité de service.

### 9.6.2 Lecture CAPEX–OPEX

Quelques principes simples s’appliquent presque toujours :

- les filières biologiques et de clarification sont souvent économiques pour traiter la charge organique globale ;
- les membranes deviennent très rentables dès qu’une haute qualité est requise sur un débit raisonnablement maîtrisé ;
- les procédés thermiques deviennent le poste dominant dès que le débit de concentrat est mal réduit en amont ;
- une bonne séparation des flux réduit souvent plus les coûts qu’une membrane supplémentaire.

### 9.6.3 Aide rapide à la décision

| Situation | Filière souvent pertinente | Risque principal |
|---|---|---|
| Objectif irrigation / urbain non potable | Biologique + filtration + désinfection | Recontamination, stockage, salinité agronomique |
| Refroidissement industriel | Tertiaire renforcé + maîtrise tartre/corrosion | Biofouling, concentration en cycles |
| Eau de process à qualité élevée | Prétraitement ciblé + UF + RO + polissage | Colmatage, incompatibilité chimique, variabilité |
| Réduction poussée des rejets | Tri des flux + membranes + thermique terminal | Explosion des coûts thermiques |
| ZLD complet | Architecture intégrée matière-énergie-résidus | Résidus solides, maintenance, coût global |

## 9.7 Exploitation, instrumentation et maintenance

### 9.7.1 Ce qui fait réellement la performance

Les performances publiées ou calculées au stade projet ne sont tenues durablement que si l’exploitation est préparée avec le même niveau d’exigence que le procédé. En réutilisation comme en ZLD, la qualité analytique, le taux de récupération et le coût réel dépendent fortement du pilotage quotidien.

### 9.7.2 Variables à suivre en continu ou quasi continu

Au minimum, les points suivants doivent être instrumentés selon la criticité du projet :

- débit, niveau et pression ;
- pH, conductivité, température ;
- turbidité ou MES, selon configuration ;
- redox ou chlore résiduel si désinfection chimique ;
- SDI ou indicateurs de colmatage en amont des membranes ;
- pression transmembranaire, perméabilité et taux de récupération ;
- conductivité perméat/concentrat sur étapes membranaires ;
- consommation énergétique spécifique sur étapes thermiques.

### 9.7.3 Vigilances d’exploitation

Les dérives les plus fréquentes sont :

- colmatage progressif par défaut de clarification amont ;
- entartrage lié à un pilotage insuffisant des équilibres calcocarboniques, sulfatiques ou silice ;
- corrosion par dérive de pH, chlorures, potentiel redox ou incompatibilité matériaux ;
- perte de performance sanitaire liée au stockage, au réseau ou à une désinfection mal sécurisée ;
- dérive économique liée aux arrêts, nettoyages fréquents et consommations énergétiques sous-estimées.

### 9.7.4 Logique maintenance

Une maintenance efficace repose sur :

- un plan de nettoyage conditionnel et non seulement calendaire ;
- une bibliothèque de dérives typiques avec causes probables et actions immédiates ;
- une gestion rigoureuse des consommables critiques ;
- une politique d’échantillonnage analytique corrélée aux événements d’exploitation ;
- un retour d’expérience formalisé après chaque dérive significative.

## 9.8 Exemples de chaînes complètes

### 9.8.1 Réutilisation pour irrigation

Cas type : station urbaine ou industrielle à dominante organique, avec objectif d’irrigation ou d’arrosage technique.

Chaîne pertinente :

```text
Prétraitements
→ Biologique
→ Clarification
→ Filtration de finition
→ Désinfection UV ou chlore selon contexte
→ Bassin de stockage
→ Distribution vers irrigation
```

Points déterminants :

- sécuriser la turbidité avant désinfection ;
- maîtriser la salinité et le sodium si l’usage agricole est durable ;
- anticiper la qualité pendant le stockage et non seulement à la sortie filière.

### 9.8.2 Réutilisation industrielle avec eau de service et eau de process

Chaîne pertinente sur site industriel mixte :

```text
Cartographie des usages
→ Séparation des flux peu et très chargés
→ Traitement global de la charge organique
→ Double ligne de finition :
   - ligne eau de service (filtration + désinfection)
   - ligne eau de process (UF + RO + polissage)
```

Cette architecture est souvent plus économique qu’une seule ligne surqualifiée pour tous les usages.

### 9.8.3 near-ZLD industriel

Chaîne pertinente :

```text
Tri des flux
→ Prétraitement physico-chimique ou biologique selon le cas
→ UF / RO
→ Recyclage des perméats
→ Concentration des rejets résiduels par évaporation
→ Gestion séparée des résidus
```

Le near-ZLD constitue fréquemment le meilleur compromis économique lorsque la contrainte réglementaire ou hydrique est forte, sans que l’objectif de rejet liquide nul absolu soit indispensable.

### 9.8.4 ZLD complet

Chaîne pertinente :

```text
Prétraitements poussés
→ Concentration membranaire maximale compatible
→ MEE ou MVR
→ Cristallisation
→ Gestion / valorisation des solides
→ Recyclage de tous les condensats et perméats
```

Le passage au ZLD complet se justifie surtout lorsqu’il existe une contrainte réglementaire forte, une pénurie d’eau aiguë, un coût de rejet prohibitif ou une stratégie industrielle de fermeture maximale du cycle de l’eau.

## 9.9 Points de vigilance transversaux

Les projets de réutilisation et de ZLD échouent plus souvent sur des détails d’intégration que sur le principe de traitement lui-même. Les points suivants doivent être explicitement verrouillés dès les études :

- séparation des flux à la source ;
- cohérence entre qualité produite et qualité réellement requise ;
- stabilité chimique pendant stockage et distribution ;
- compatibilité matériaux et corrosion ;
- gestion des concentrats, boues et sels ;
- stratégie de secours en cas de dérive ;
- maintien des compétences d’exploitation.

Un projet techniquement élégant mais mal exploitable devient rapidement coûteux, instable ou sous-utilisé.

## 9.10 Intégration avec les autres parties du référentiel

### 9.10.1 Lien avec les bilans hydrauliques et matière

Cette partie doit rester cohérente avec les chapitres traitant :

- des bilans de débit et des variations de charge ;
- des bilans matière sur DCO, MES, azote, phosphore, sels et métaux ;
- du dimensionnement des ouvrages amont ;
- de la gestion des sous-produits et résidus.

La réutilisation n’est pas une surcouche indépendante : elle modifie les recirculations, les concentrations, les équilibres ioniques et parfois les performances du traitement principal.

### 9.10.2 Lien avec l’exploitation

La partie exploitation doit intégrer des tableaux de bord spécifiques :

- taux de réutilisation ;
- coût spécifique de l’eau réutilisée ;
- disponibilité des lignes critiques ;
- fréquence des nettoyages ;
- dérives qualité au point d’usage ;
- volume de concentrats ou résidus générés.

## 9.11 Conclusion opérationnelle

La réutilisation des eaux n’est efficace que lorsqu’elle est conçue à partir de l’usage final, et non à partir d’un objectif générique de traitement maximal. Pour les eaux de process, la séparation des flux, l’analyse des incompatibilités chimiques et la définition de plusieurs qualités d’eau internes constituent souvent les leviers les plus rentables.

Les stratégies near-ZLD et ZLD représentent un changement d’échelle : elles déplacent le problème du simple traitement vers une gestion intégrée de la matière, de l’énergie, des concentrats et des résidus solides. Leur réussite dépend autant de la chimie de concentration, de la maintenance et de l’exploitation que de la performance nominale des équipements.

En pratique, la meilleure filière est rarement la plus sophistiquée. C’est celle qui atteint la qualité requise, au coût global maîtrisé, avec une robustesse suffisante face aux dérives réelles du terrain.
