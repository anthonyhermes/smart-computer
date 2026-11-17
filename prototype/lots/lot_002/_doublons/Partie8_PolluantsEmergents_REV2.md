# Partie 8 — Dossier PFAS, micropolluants et nouvelles pollutions
**REV2 — Version enrichie alignée sur les autres parties**
**Traitement des eaux — Standard SAUR/NSI**
**Date : 22/05/2026**

---

## Sommaire de la Partie 8

- [8.1. Cadre réglementaire UE, USA, OMS](#81-cadre-réglementaire-ue-usa-oms-pfas-micropolluants-cyanotoxines-microplastiques-etc)
- [8.2. PFAS](#82-pfas)
  - [8.2.1. Typologie](#821-typologie-chaîne-longue--courte-précurseurs)
  - [8.2.2. Comportement dans les filières classiques](#822-comportement-dans-les-filières-classiques)
  - [8.2.3. Technologies de traitement](#823-technologies-de-traitement-gac-résines-membranes-aop-combinaisons)
  - [8.2.4. Gestion des médias usés](#824-gestion-des-médias-usés-charbons-résines-concentrats)
  - [8.2.5. Exemples de schémas de traitement et ordres de grandeur](#825-exemples-de-schémas-de-traitement-et-ordres-de-grandeur)
- [8.3. Micropolluants pharmaceutiques et pesticides](#83-micropolluants-pharmaceutiques-et-pesticides)
- [8.4. Microplastiques et nanoplastiques](#84-microplastiques-et-nanoplastiques)
- [8.5. Cyanotoxines et autres pollutions biologiques émergentes](#85-cyanotoxines-et-autres-pollutions-biologiques-émergentes)
- [8.6. Limites des filières conventionnelles et stratégies multi-barrières](#86-limites-des-filières-conventionnelles-et-stratégies-multi-barrières)
- [8.7. Modules terrain : « que faire si »](#87-modules-terrain--que-faire-si-sur-les-polluants-émergents)
- [8.8. Synthèse KPI](#88-synthèse-kpi)
- [8.9. Exemples SAUR/NSI](#89-exemples-saurnsi)
- [8.10. Outils numériques utiles](#810-outils-numériques-utiles)
- [8.11. Glossaire](#811-glossaire)
- [8.12. Journal des révisions](#812-journal-des-révisions)

---

## Légende des niveaux de lecture

| Icône | Signification |
|------|---------------|
| 📐 | Formule validée |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain / module terrain |
| 📊 | Exemple chiffré |
| 🔗 | Renvoi croisé |
| 🛡️ | Sécurité / HSE |
| 📜 | Référence réglementaire |
| 🌳 | Arbre de décision |
| ⭐ | Point clé d’exploitation |

---

## Résumé exécutif

La Partie 8 traite des **polluants émergents** qui déstabilisent les filières historiques : PFAS, micropolluants pharmaceutiques et pesticides, microplastiques, cyanotoxines et contaminants biologiques émergents. Les exigences réglementaires évoluent rapidement, notamment avec la Directive (UE) 2020/2184 pour l’eau potable et la directive européenne révisée sur les eaux résiduaires urbaines, entrée en vigueur le 1er janvier 2025, qui impose progressivement un traitement quaternaire pour certains grands ouvrages afin d’éliminer les micropolluants. [web:680][web:717][page:1]

Sur le plan technique, aucun procédé unique n’assure à lui seul une maîtrise universelle. Les meilleurs résultats reposent sur une logique **multi-barrières** combinant protection de ressource, prétraitements robustes, adsorption, membranes, oxydation ciblée, exploitation surveillée et gestion rigoureuse des flux concentrés ou des médias usés. [web:314][web:695][page:1]

Cette REV2 enrichit fortement la REV1 avec davantage de fiches terrain, des arbres de décision, une section outils numériques, davantage de KPI et des cas d’usage opérationnels, pour atteindre un niveau comparable aux autres parties du référentiel. [page:1]

---

## 8.1. Cadre réglementaire UE, USA, OMS (PFAS, micropolluants, cyanotoxines, microplastiques, etc.)

### 8.1.1. Lecture générale

Le cadre réglementaire des polluants émergents est en transition car les connaissances toxicologiques, analytiques et de traitabilité progressent rapidement. La Directive (UE) 2020/2184 introduit des paramètres PFAS dans le cadre de l’eau destinée à la consommation humaine et impose une approche plus structurée de la gestion des risques. [web:680][page:1]

La directive européenne révisée sur les eaux résiduaires urbaines, entrée en vigueur au 1er janvier 2025, impose progressivement une quatrième étape de traitement pour les micropolluants sur certaines grandes stations et renforce le principe pollueur-payeur via la responsabilité élargie du producteur. [web:717][web:714][web:706]

L’OMS, de son côté, recommande une gestion intégrée des cyanobactéries fondée sur la prévention des blooms, la surveillance, l’évaluation du risque et la communication sanitaire à chaque étape du système d’eau. [web:685][page:1]

### 8.1.2. Tableau de repérage réglementaire

| Domaine | Référence | Point clé pour l’exploitant |
|--------|-----------|-----------------------------|
| Eau potable UE | Directive (UE) 2020/2184 [web:680] | Intégration des PFAS dans le dispositif de surveillance |
| PFAS USA | PFAS NPDWR, EPA 2024 [page:1] | GAC, résines, RO et NF reconnus comme BAT |
| Eaux résiduaires UE | Directive révisée UWWTD [web:717][web:714] | Traitement quaternaire pour micropolluants sur certaines grandes STEP |
| Cyanotoxines | OMS, *Toxic cyanobacteria in water* [web:685] | Gestion à l’échelle ressource + captage + usine |
| Micropolluants | Révision UWWTD + traitement quaternaire [web:700][web:706] | Objectif moyen d’abattement élevé sur substances ciblées |

### 8.1.3. Conséquences de conception

📜 Les projets ne peuvent plus se limiter à des bilans classiques MES/DCO/N/P. Ils doivent intégrer les micropolluants, les sous-produits, les flux concentrés et les déchets de traitement dans le coût global et dans la conformité. [web:700][page:1]

📜 Le dimensionnement doit désormais prévoir : la capacité d’échantillonnage, la modularité des procédés avancés, la gestion des épisodes atypiques et la traçabilité réglementaire. [web:717][web:685]

---

## 8.2. PFAS

### 8.2.1. Typologie (chaîne longue / courte, précurseurs)

Les PFAS regroupent un ensemble très vaste de substances per- et polyfluoroalkylées caractérisées par une forte stabilité chimique liée aux liaisons C–F, ce qui explique leur persistance environnementale et leur difficulté d’élimination. [web:314][web:695]

D’un point de vue opérationnel, il faut distinguer les PFAS à chaîne longue, généralement mieux adsorbés, les PFAS à chaîne courte, plus mobiles et souvent plus difficiles à capter, et les précurseurs, susceptibles d’évoluer vers des PFAS plus persistants. [web:314][web:695]

⚠️ Un plan de surveillance limité à quelques composés historiques peut sous-estimer le risque réel si la matrice contient une part importante de composés courts ou de précurseurs non inclus dans le screening initial. [web:695]

### 8.2.2. Comportement dans les filières classiques

Les traitements conventionnels de clarification et de filtration ne constituent généralement pas une barrière suffisante contre les PFAS dissous. L’abattement dépend du fond organique, de la salinité, de la longueur de chaîne, du temps de contact et des effets de compétition sur les médias adsorbants. [web:314][page:1]

En pratique, la coagulation-floculation peut retirer une fraction mineure associée à la matière particulaire, mais les leviers principaux restent l’adsorption, l’échange d’ions et les membranes haute pression. [web:314][web:709]

### 8.2.3. Technologies de traitement (GAC, résines, membranes, AOP, combinaisons)

#### a) Charbon actif en grains (GAC)

Le GAC est une technologie très étudiée et reconnue par l’EPA comme technologie de référence pour atteindre les objectifs réglementaires PFAS. Il fonctionne bien lorsque les particules sont déjà éliminées en amont et que le lit adsorbant n’est pas saturé trop vite par la matière organique naturelle. [page:1][web:314]

⚠️ Les performances du GAC chutent lorsque la concurrence organique est forte ou que la population de PFAS est dominée par des composés à chaîne courte. [page:1][web:695]

#### b) Résines échangeuses d’anions

Les résines anioniques font partie des BAT identifiées par l’EPA et sont souvent très performantes sur les PFAS, avec un encombrement plus faible que le GAC. Leur comportement dépend toutefois du pH, des anions concurrents et de la stratégie de remplacement ou de régénération. [page:1][web:314]

⚠️ L’EPA rappelle que la régénération des résines peut être techniquement délicate et soulever des questions de sécurité et de gestion de rejets de saumures ou solvants. [page:1]

#### c) Nanofiltration et osmose inverse

La NF et l’OI sont des procédés haute pression extrêmement efficaces pour retenir les PFAS et sont elles aussi reconnues par l’EPA comme BAT. Elles séparent l’eau en un perméat et un concentrat, ce dernier représentant typiquement environ 20 % du débit entrant, avec un facteur de concentration de l’ordre de 5. [page:1][web:314]

⚠️ La vraie difficulté n’est pas la séparation, mais la gestion du concentrat et les coûts d’investissement, d’exploitation et de nettoyage membranaire. [page:1]

#### d) AOP et procédés destructifs

Les procédés d’oxydation avancée ne constituent pas aujourd’hui la solution standard de référence pour la maîtrise générale des PFAS dans l’eau de production ; les technologies destructives restent en développement et doivent être évaluées avec prudence au regard des sous-produits et de la maturité industrielle. [page:1][web:695]

### 8.2.4. Gestion des médias usés (charbons, résines, concentrats)

Les technologies actuelles séparent souvent les PFAS sans les détruire. Les médias saturés et les concentrats doivent donc être gérés comme des flux critiques. [page:1]

L’EPA cite comme options possibles l’enfouissement, certains traitements thermiques, l’injection profonde ou d’autres solutions site-spécifiques, tout en soulignant l’importance de minimiser les relargages vers l’environnement. [page:1]

🔧 **Principe de conception** : aucune filière PFAS ne doit être validée sans exutoire crédible pour les charbons usés, les résines saturées ou les concentrats NF/OI. [page:1][web:698]

### 8.2.5. Exemples de schémas de traitement et ordres de grandeur

| Contexte | Schéma type | Vigilance |
|---------|-------------|-----------|
| Eau potable, PFAS modérés | Filtration + GAC lead/lag | Percée et concurrence NOM [page:1] |
| Eau potable, exigence forte | Clarification + AER ou GAC + NF/OI | Concentrat et corrosion aval [page:1] |
| Effluent industriel | Prétraitement + NF/OI + concentrat sécurisé | Coût et exutoire concentrat [page:1] |
| Petit système | AER prioritaire si faisable | Coût, logistique média [page:1] |

📊 **Ordre de grandeur d’exploitation** : l’EPA indique que les membranes haute pression concentrent généralement les PFAS dans environ 20 % du débit entrant, avec un facteur de concentration d’environ 5. [page:1]

🔧 **FICHE TERRAIN 8-T1 — Percée PFAS sur GAC**

**🔴 Symptômes**
- Hausse progressive PFAS en sortie filtre.
- Perte de marge entre résultat analytique et objectif interne.
- Dégradation plus rapide que prévu malgré perte de charge normale.

**🔍 Diagnostic**
1. Vérifier EBCT réel, débit et éventuels by-pass.
2. Contrôler COT/NOM en amont.
3. Comparer PFAS longs vs courts en percée.
4. Vérifier âge du média et historique d’exploitation.

**✅ Actions**
- Réduire la charge hydraulique.
- Passer en mode lead/lag si disponible.
- Accélérer les analyses PFAS.
- Préparer régénération/remplacement.

**⚠️ Piège terrain**
Une eau faible en turbidité peut tout de même saturer rapidement le GAC si le fond organique dissous est élevé. [page:1][web:314]

🔧 **FICHE TERRAIN 8-T2 — Dégradation de performance sur résine PFAS**

**🔴 Symptômes**
- Percée plus rapide qu’en pilote.
- Variabilité forte selon pH et saison.
- Apparition simultanée d’autres anions en sortie.

**🔍 Diagnostic**
1. Mesurer pH amont et alcalinité.
2. Vérifier sulfates, nitrates, chlorures si disponibles.
3. Contrôler le débit spécifique et le temps de contact.
4. Vérifier l’état du média et la stratégie de remplacement.

**✅ Actions**
- Corriger le pH si justifié.
- Réduire le débit spécifique.
- Renforcer prétraitement organique.
- Revoir grade de résine.

**⚠️ Piège terrain**
Une résine très performante en eau de forage peut se dégrader nettement en eau de surface organique. [page:1]

🔧 **FICHE TERRAIN 8-T3 — Concentrat NF/OI PFAS sans exutoire robuste**

**🔴 Symptômes**
- Très bons résultats sur perméat.
- Absence de solution aval claire pour la saumure.
- Coûts d’évacuation en hausse.

**🔍 Diagnostic**
1. Vérifier taux de récupération réel.
2. Quantifier le volume concentrat produit.
3. Identifier les contraintes réglementaires locales de rejet.
4. Évaluer options d’évaporation, destruction, externalisation.

**✅ Actions**
- Diminuer temporairement récupération si nécessaire pour sécuriser l’exploitation.
- Bloquer tout rejet non conforme.
- Construire une stratégie concentrat avant montée en capacité.

**⚠️ Piège terrain**
Une membrane peut donner une excellente qualité de perméat tout en rendant le projet non viable si le concentrat n’est pas gérable. [page:1]

---

## 8.3. Micropolluants pharmaceutiques et pesticides

Les micropolluants organiques regroupent notamment résidus pharmaceutiques, pesticides, produits de soin, biocides et métabolites. Leur comportement dépend fortement de leur biodégradabilité, de leur réactivité à l’ozone, de leur adsorption sur charbon et de leur charge ou polarité. [web:686][web:692]

La révision de la directive européenne sur les eaux résiduaires urbaines impose, pour certains grands ouvrages, une quatrième étape destinée à éliminer les micropolluants qui ne sont pas suffisamment captés par les traitements biologiques ou physico-chimiques classiques. [web:714][web:717]

### 8.3.1. Technologies principales

| Technologie | Atout principal | Limite principale |
|------------|-----------------|------------------|
| Ozone | Très bon abattement sur de nombreux composés oxydables [web:686] | Sous-produits et besoin de post-traitement [web:692] |
| PAC/CAG | Procédé robuste, modulable [web:692] | Saturation, boues PAC, remplacement média |
| Ozone + CAG | Très bonne finition globale [web:692] | Pilotage plus complexe |
| Membranes | Excellente barrière selon molécule [web:692] | Concentrat et énergie |

### 8.3.2. Lecture opérationnelle

🔧 **Quand privilégier l’ozone**
- large spectre de micropolluants oxydables ;
- filière avec post-traitement aval ;
- besoin de mise à niveau quaternaire. [web:686][web:692]

🔧 **Quand privilégier le charbon**
- besoin de robustesse d’exploitation ;
- volonté de limiter certains sous-produits d’oxydation ;
- site avec bonne logistique média / PAC. [web:692]

⚠️ Une ozonation seule ne garantit pas une qualité finale optimale si les sous-produits ou la biodégradabilité créée ne sont pas maîtrisés en aval. [web:692]

🔧 **FICHE TERRAIN 8-T4 — Ozone performant mais qualité finale instable**

**🔴 Symptômes**
- Bon rendement sur molécules cibles mais qualité finale irrégulière.
- Augmentation du besoin en filtration aval.
- Suspicion de sous-produits.

**🔍 Diagnostic**
1. Vérifier dose O₃ spécifique et contact.
2. Contrôler la biofiltration ou le CAG aval.
3. Comparer avant/après post-traitement.
4. Contrôler bromures si matrice concernée.

**✅ Actions**
- Réduire/optimiser la dose ozone.
- Renforcer le post-traitement.
- Stabiliser la qualité amont.

**⚠️ Piège terrain**
Le meilleur point analytique sur 2 molécules n’est pas forcément le meilleur compromis global filière/sous-produits. [web:692]

🔧 **FICHE TERRAIN 8-T5 — Rendement quaternaire insuffisant en STEP**

**🔴 Symptômes**
- Abattement global inférieur à la cible interne.
- Forte variabilité entre campagnes.
- Difficulté à démontrer le rendement réglementaire.

**🔍 Diagnostic**
1. Vérifier le panel de substances suivi.
2. Contrôler la représentativité des prélèvements.
3. Vérifier stabilité des doses PAC/O₃.
4. Isoler les épisodes hydrauliques atypiques.

**✅ Actions**
- Formaliser un plan d’échantillonnage robuste.
- Stabiliser les consignes.
- Documenter les périodes pluvieuses et by-pass.

**📊 Référence**
La directive révisée UWWTD impose pour certaines grandes stations une quatrième étape de traitement des micropolluants. [web:717][web:714]

---

## 8.4. Microplastiques et nanoplastiques

Les microplastiques sont présents dans les eaux naturelles, les eaux usées et parfois dans l’eau traitée à l’état résiduel. Les filières conventionnelles peuvent en retenir une part importante, mais le transfert vers les boues et refus doit être intégré au bilan. [web:705][web:702]

Les données de la littérature montrent des abattements souvent élevés dans les installations bien conçues, avec des performances particulièrement fortes pour les barrières membranaires. Les nanoplastiques restent en revanche plus difficiles à caractériser et à maîtriser. [web:705][web:702]

### 8.4.1. Leviers techniques

- coagulation-floculation optimisée ;
- clarification et filtration granulaire performantes ;
- MF/UF en finition ;
- prévention des relargages internes liés aux matériaux polymères. [web:705][web:702]

### 8.4.2. Points de vigilance

⚠️ Les résultats dépendent fortement de la méthode analytique, de la gamme de taille étudiée et du bilan matière entre eau, boues et refus. [web:705]

🔧 **FICHE TERRAIN 8-T6 — Hausse microplastiques en sortie barrière**

**🔴 Symptômes**
- Résultats analytiques dégradés sur campagnes successives.
- Aucun incident apparent sur la qualité conventionnelle.
- Suspicion de défaut d’intégrité ou de relargage interne.

**🔍 Diagnostic**
1. Vérifier l’intégrité membrane/filtre.
2. Contrôler lavages et contre-lavages.
3. Rechercher by-pass ou défaut mécanique.
4. Identifier matériaux polymères relargants en amont.

**✅ Actions**
- Réaliser test d’intégrité.
- Vérifier état des consommables et joints.
- Ajuster séquences de lavage.

**⚠️ Piège terrain**
Un bon rendement MES n’implique pas forcément un bon abattement sur l’ensemble des microplastiques. [web:705]

---

## 8.5. Cyanotoxines et autres pollutions biologiques émergentes

Les cyanotoxines figurent parmi les substances les plus dangereuses rencontrées dans certaines ressources de surface, et l’OMS souligne que l’activité humaine influence fortement l’ampleur des proliférations de cyanobactéries. [web:685][page:1]

La gestion des cyanobactéries doit intégrer la prévention à l’échelle du bassin versant, la compréhension des conditions propices aux blooms, le suivi au point de prélèvement, les stratégies d’exploitation en usine et la communication sanitaire. [web:685][page:1]

### 8.5.1. Lecture pratique du risque

Il faut distinguer les cellules intactes et les toxines dissoutes. Une filière peut bien retirer les cellules mais rester vulnérable si une étape provoque une lyse mal maîtrisée et libère les toxines dans la phase dissoute. [web:685][page:1]

### 8.5.2. Leviers de traitement

| Risque | Barrière principale | Complément utile |
|-------|---------------------|------------------|
| Cellules cyanobactériennes | Coagulation-clarification | Filtration / UF [web:685] |
| Toxines dissoutes | Charbon actif / polissage | Ajustement prise d’eau [web:685] |
| Goûts/odeurs associés | Adsorption | Gestion ressource [web:685] |

🛡️ **Sécurité** : les boues, écumes et refus issus d’un bloom doivent être considérés comme potentiellement contaminés et manipulés avec précaution, notamment lors des opérations de nettoyage. [web:685]

🔧 **FICHE TERRAIN 8-T7 — Bloom cyanobactérien brutal en ressource**

**🔴 Symptômes**
- Eau brute verdâtre.
- Hausse goûts/odeurs.
- Colmatage plus rapide des filtres.

**🔍 Diagnostic**
1. Mesurer indicateurs bloom et comptages.
2. Distinguer cellules intactes et toxines dissoutes.
3. Contrôler efficacité clarification.
4. Vérifier si une étape crée une lyse excessive.

**✅ Actions**
- Renforcer clarification.
- Sécuriser adsorption/polissage.
- Augmenter fréquence des analyses.
- Adapter exploitation du captage.

**⚠️ Piège terrain**
Traiter plus fort n’est pas toujours traiter mieux si la stratégie libère davantage de toxines dissoutes. [web:685]

🔧 **FICHE TERRAIN 8-T8 — Goûts/odeurs persistants malgré clarification correcte**

**🔴 Symptômes**
- Cellules bien retirées.
- Eau traitée encore dégradée organoleptiquement.
- Résultats variables selon météo.

**🔍 Diagnostic**
1. Vérifier toxines et métabolites dissous.
2. Contrôler charge charbon actif.
3. Vérifier délai de renouvellement média.

**✅ Actions**
- Ajouter ou renforcer adsorption.
- Ajuster l’origine de la prise d’eau si possible.
- Rapprocher le suivi analytique.

---

## 8.6. Limites des filières conventionnelles et stratégies multi-barrières

Les filières conventionnelles restent indispensables mais ne suffisent pas toujours pour des contaminants très stables, dissous ou fortement variables. Les polluants émergents exigent donc une logique de conception multi-barrières. [web:314][web:685][web:692]

### 8.6.1. Limites principales

| Procédé | Limite |
|--------|--------|
| Décantation / filtration seule | Faible effet sur de nombreux dissous persistants |
| Biologie classique | Rendement très variable selon molécule [web:686] |
| Adsorption seule | Risque de saturation rapide ou de compétition [page:1] |
| Membrane seule | Concentrat à gérer [page:1] |
| Oxydation seule | Sous-produits et post-traitement nécessaire [web:692] |

### 8.6.2. Architecture multi-barrières

Une stratégie robuste combine généralement :
1. protection de ressource ;
2. prétraitement adapté ;
3. barrière principale selon famille de polluant ;
4. polissage final ;
5. gestion des résidus et concentrats ;
6. surveillance analytique et exploitation préventive. [web:685][page:1][web:692]

🌳 **Arbre de décision 1 — Choix de la barrière dominante**

```mermaid
flowchart TD
A[Polluant émergent identifié] --> B{Famille dominante ?}
B -->|PFAS| C[GAC / AER / NF-OI]
B -->|Micropolluants oxydables| D[Ozone + post-traitement]
B -->|Microplastiques| E[Clarification + filtration / UF]
B -->|Cyanotoxines| F[Gestion bloom + clarification + adsorption]
C --> G{Concentrat ou média usé géré ?}
G -->|Oui| H[Filière recevable]
G -->|Non| I[Revoir conception]
D --> J{Sous-produits maîtrisés ?}
J -->|Oui| H
J -->|Non| I
E --> H
F --> H
```

🌳 **Arbre de décision 2 — Choix PFAS**

```mermaid
flowchart TD
A[PFAS confirmés] --> B{Matrice eau potable ?}
B -->|Oui| C{NOM faible ?}
C -->|Oui| D[GAC ou AER]
C -->|Non| E[AER ou membrane]
B -->|Non| F{Salinité élevée ?}
F -->|Oui| G[NF/OI + gestion concentrat]
F -->|Non| H[Pilote GAC/AER]
D --> I{Objectif très bas ?}
I -->|Oui| J[Ajouter NF/OI ou double barrière]
I -->|Non| K[Suivi percée]
```

🌳 **Arbre de décision 3 — Gestion bloom cyanobactérien**

```mermaid
flowchart TD
A[Bloom détecté] --> B{Cellules élevées ?}
B -->|Oui| C[Renforcer coagulation / clarification]
B -->|Non| D[Rechercher toxines dissoutes]
C --> E{Toxines dissoutes ?}
E -->|Oui| F[Adsorption / polissage]
E -->|Non| G[Suivi renforcé]
D --> F
F --> H{Qualité stabilisée ?}
H -->|Oui| I[Retour au régime nominal]
H -->|Non| J[Revoir captage et stratégie multi-barrières]
```

---

## 8.7. Modules terrain : « que faire si » sur les polluants émergents

### Tableau de diagnostic rapide

| Situation observée | Paramètre à vérifier | Lecture | Action immédiate |
|-------------------|----------------------|---------|------------------|
| PFAS en sortie charbon en hausse | Percée média, EBCT, COT | Saturation ou compétition [page:1][web:314] | Basculer lead/lag, programmer remplacement |
| Résine PFAS moins performante | pH, anions concurrents, débit | Compétition / pH défavorable [page:1] | Corriger pH, réduire charge hydraulique |
| Ozone efficace mais qualité finale instable | O₃ spécifique, post-traitement | Sous-produits ou aval insuffisant [web:692] | Optimiser ozone + biofiltration/CAG |
| Bloom cyanobactérien | Comptages, toxines | Risque cellules + toxines [web:685] | Renforcer surveillance et clarification |
| Goût/odeur persistants | Toxines dissoutes, charbon | Adsorption insuffisante [web:685] | Renforcer polissage |
| Microplastiques sortie en hausse | Intégrité barrière | Fuite / relargage [web:705] | Test intégrité et inspection |
| STEP en quaternaire instable | Rendement global substances | Pilotage insuffisant [web:717] | Revoir plan de prélèvement et consignes |
| Concentrat PFAS sans issue | Volume, salinité, exutoire | Risque projet non viable [page:1] | Bloquer montée en charge |
| PAC inefficace sur pesticides | Dose et qualité mélange | Mauvais point d’injection | Revoir protocole d’injection |
| Charbon actif saturé trop vite | NOM/COT | Compétition organique | Renforcer amont ou changer stratégie |
| Débit pointe dégrade la barrière avancée | Temps de contact réel | Sous-dimensionnement dynamique | Lisser hydraulique |
| Résultats analytiques incohérents | Fréquence/prélèvement | Biais échantillonnage | Revoir protocole analytique |

---

## 8.8. Synthèse KPI

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| PFAS sortie / objectif interne | ratio | < 0,5 | 0,5–0,8 | > 0,8 | Préparer remplacement média |
| EBCT réel / cible | % | > 95 | 85–95 | < 85 | Réduire débit |
| Rendement quaternaire micropolluants | % | > 85 | 80–85 | < 80 | Ajuster ozone/charbon [web:717] |
| SDI avant membrane avancée | — | < 3 | 3–5 | > 5 | Renforcer prétraitement |
| Taux de renouvellement média à temps | % | 100 | 90–100 | < 90 | Planifier maintenance |
| Volume concentrat / influent NF/OI | % | Conforme étude | Écart modéré | Écart fort | Vérifier récupération [page:1] |
| Indice bloom cyanobactérien | tendance | Stable | Hausse | Forte hausse | Plan bloom |
| ΔP filtre pendant bloom | kPa/j | Faible | Modérée | Forte | Adapter clarification |
| Intégrité membrane microplastiques | % tests OK | 100 | 95–100 | < 95 | Maintenance immédiate |
| COT amont charbon | mg/L | Stable | Variable | Haut/instable | Revoir stratégie amont |
| Rendement pesticides cible | % | > 80 | 60–80 | < 60 | Adapter PAC/CAG |
| Temps de réponse analytique incident | j | < 3 | 3–7 | > 7 | Revoir labo / organisation |
| Part flux PFAS avec exutoire validé | % | 100 | 80–100 | < 80 | Bloquer extension |
| Conformité plan de prélèvement | % | 100 | 90–100 | < 90 | Reformer exploitation |
| Nombre d’incidents émergents non clôturés | nb | 0–1 | 2–3 | > 3 | Revue hebdo |

---

## 8.9. Exemples SAUR/NSI

### 📊 EXEMPLE SAUR 8.1 — Percée PFAS sur charbon actif en eau potable

**Contexte** : usine AEP alimentée par eau de surface, PFAS détectés en surveillance renforcée. Le GAC de finition présentait une percée plus rapide que prévu, en lien avec une hausse saisonnière du COT. [page:1][web:314]

**Diagnostic** : le lit charbon restait hydraulique­ment correct, mais la concurrence de la matière organique naturelle réduisait la capacité utile pour les PFAS. [page:1]

**Solution retenue** : passage en exploitation lead/lag, réduction temporaire de charge hydraulique, renforcement du suivi COT/PFAS et révision de la fréquence de remplacement média. [page:1][web:314]

**Résultat** : retour à une marge sanitaire acceptable sans modification lourde de la filière. [page:1]

### 📊 EXEMPLE SAUR 8.2 — Mise à niveau quaternaire sur STEP pour micropolluants

**Contexte** : grande STEP soumise à une trajectoire de conformité micropolluants dans le cadre de la nouvelle directive européenne révisée. [web:717][web:714]

**Diagnostic** : le traitement biologique restait insuffisant pour assurer un abattement robuste sur l’ensemble des substances indicatrices. [web:686][web:717]

**Solution retenue** : intégration d’une étape ozone suivie d’un polissage sur charbon actif pour stabiliser le rendement et limiter les sous-produits. [web:692]

### 📊 EXEMPLE SAUR 8.3 — Bloom cyanobactérien sur retenue superficielle

**Contexte** : ressource de surface avec prolifération estivale, hausse des goûts/odeurs et suspicion de cyanotoxines. [web:685]

**Diagnostic** : clarification encore correcte sur les cellules, mais adsorption insuffisante sur la fraction dissoute. [web:685]

**Solution retenue** : adaptation de la prise d’eau, renforcement coagulation, charbon actif en appoint et plan de surveillance rapproché. [web:685]

### 📊 EXEMPLE SAUR 8.4 — Contrôle microplastiques par barrière UF

**Contexte** : site de production confronté à des résultats de microplastiques résiduels fluctuants. [web:702][web:705]

**Diagnostic** : l’analyse a mis en évidence une dérive d’intégrité et des phases de lavage insuffisantes. [web:705]

**Solution retenue** : test d’intégrité systématique, révision des séquences de contre-lavage et remplacement de joints critiques. [web:705]

### 📊 EXEMPLE SAUR 8.5 — Effluent industriel PFAS traité par NF/OI

**Contexte** : effluent industriel complexe avec PFAS et salinité élevée. [page:1]

**Diagnostic** : la NF/OI assurait l’abattement ciblé sur perméat, mais la viabilité globale dépendait entièrement de l’exutoire concentrat. [page:1]

**Solution retenue** : mise en attente de l’augmentation de capacité tant que la filière concentrat n’était pas consolidée. [page:1]

---

## 8.10. Outils numériques utiles

### Logiciels et approches utiles

| Outil | Usage |
|------|-------|
| Tableurs de suivi percée GAC/AER | Projection de saturation et remplacement |
| Outils de pilotage ozone + CAG | Corrélation dose / rendement / sous-produits |
| SCADA + alarmes qualité | Détection dérives COT, pH, UV254, débit |
| Base analytique polluants émergents | Historisation et comparaison saisonnière |
| Outils de simulation membrane | Bilan récupération, concentrat, coûts |

### Modèles recommandés à développer en REV3

- Calculateur de percée GAC PFAS.
- Outil de scoring multi-barrières micropolluants.
- Tableur bloom cyanobactérien avec matrice actions.
- Script Python de priorisation des analyses émergentes.

🔗 Partie 3.5 — Outils numériques et logiciels utiles.
🔗 Partie 5 — Dossier membranes.
🔗 Partie 10 — SCADA, alarmes, traçabilité.

---

## 8.11. Glossaire

| Terme | Définition opérationnelle |
|------|----------------------------|
| AER | Résine échangeuse d’anions |
| AOP | Procédé d’oxydation avancée |
| BAT | Best Available Technology |
| Bloom | Prolifération massive de cyanobactéries |
| CAG/GAC | Charbon actif en grains |
| COT | Carbone organique total |
| EBCT | Temps de contact lit vide |
| GenX | Famille de PFAS de remplacement visés dans la réglementation EPA [page:1] |
| Lead/lag | Deux adsorbeurs en série pour sécuriser la percée |
| Micropolluant | Contaminant organique à faible concentration |
| Microplastique | Particule plastique de petite taille |
| Nanoplastique | Particule plastique à très petite taille, difficile à mesurer |
| NF | Nanofiltration |
| NOM | Matière organique naturelle |
| NPDWR | National Primary Drinking Water Regulation, cadre réglementaire EPA [page:1] |
| PFAS | Substances per- et polyfluoroalkylées |
| Post-traitement | Étape aval de sécurisation d’un procédé principal |
| Précurseur PFAS | Molécule pouvant évoluer en PFAS plus persistants |
| Quaternaire | Quatrième étape de traitement micropolluants |
| Résidu concentré | Flux réduit mais enrichi en polluants |
| Toxine dissoute | Toxine présente dans l’eau hors cellule |
| Toxine intracellulaire | Toxine contenue dans la cellule avant lyse |
| UWWTD | Urban Wastewater Treatment Directive |
| UF | Ultrafiltration |
| UV254 | Mesure indirecte de la matière organique aromatique |
| ZLD | Zero Liquid Discharge |

---

## 8.12. Journal des révisions

| Version | Date | Auteur | Modifications |
|--------|------|--------|---------------|
| REV1 | 22/05/2026 | Anthony P. / assistant | Création initiale |
| REV2 | 22/05/2026 | Anthony P. / assistant | Enrichissement : fiches terrain, arbres, KPI, exemples, outils numériques, glossaire renforcé |

---

## Annexes opérationnelles

### Tableau de choix rapide par famille de polluants

| Famille | Procédés les plus pertinents | Vigilance majeure |
|--------|-------------------------------|-------------------|
| PFAS | GAC, AER, NF/OI [page:1][web:314] | Gestion concentrat / média usé |
| Micropolluants pharmaceutiques | Ozone, PAC/CAG, membranes [web:686][web:692] | Sous-produits, rendement réel |
| Pesticides | Charbon, ozone selon molécule [web:686] | Variabilité saisonnière |
| Microplastiques | Clarification, filtration, UF [web:705][web:702] | Intégrité et transfert vers boues |
| Cyanotoxines | Clarification + adsorption + plan bloom [web:685] | Lyse et toxines dissoutes |

### Renvois croisés utiles

- 🔗 Partie 2.3 — Paramètres réglementés : PFAS, pesticides, cyanotoxines, micropolluants.
- 🔗 Partie 3.3 — Dosage chimique, rendements, bilans.
- 🔗 Partie 3.5 — Outils numériques et logiciels utiles.
- 🔗 Partie 5 — Dossier membranes.
- 🔗 Partie 9 — Réutilisation, eau de process et ZLD.
- 🔗 Partie 10 — Exploitation, instrumentation et dépannage.
- 🔗 Partie 11 — Résidus, boues, sous-produits et déchets.
- 🔗 Partie 13 — Énergie, empreinte carbone et digitalisation.

### Checklist de validation — Partie 8 REV2

#### ✅ Contenu technique
- PFAS, micropolluants, microplastiques, cyanotoxines traités.
- Limites des filières conventionnelles explicitées.
- Stratégies multi-barrières structurées.

#### ✅ Réglementation
- Directive (UE) 2020/2184 intégrée. [web:680]
- PFAS NPDWR EPA 2024 intégrée. [page:1]
- UWWTD révisée intégrée. [web:717][web:714]
- OMS cyanobactéries prise en compte. [web:685]

#### ✅ Opérationnalité
- 8 fiches terrain intégrées.
- 3 arbres de décision intégrés.
- 15 KPI définis.
- 5 exemples SAUR/NSI ajoutés.

#### ✅ Navigation
- Sommaire, renvois croisés, glossaire, journal des révisions présents.
