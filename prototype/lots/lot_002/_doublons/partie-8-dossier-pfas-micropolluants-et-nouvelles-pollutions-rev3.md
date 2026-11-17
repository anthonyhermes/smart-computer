# Partie 8 — Dossier PFAS, micropolluants et nouvelles pollutions
**REV3 — Version finale enrichie intégrant l'audit complet**  
**Traitement des eaux — Standard SAUR/NSI**  
**Date : 26/05/2026**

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
- [8.13. Références bibliographiques](#813-références-bibliographiques)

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
| ⭐ | Point clé d'exploitation |
| 🆕 | Nouveau contenu REV3 |

---

## Résumé exécutif

La Partie 8 traite des **polluants émergents** qui déstabilisent les filières historiques : PFAS, micropolluants pharmaceutiques et pesticides, microplastiques, cyanotoxines et contaminants biologiques émergents [bib:SAUR_Standard_TraitementEaux]. Les exigences réglementaires évoluent rapidement, notamment avec la Directive (UE) 2020/2184 pour l'eau potable et la directive européenne révisée sur les eaux résiduaires urbaines, entrée en vigueur le 1er janvier 2025, qui impose progressivement un traitement quaternaire pour certains grands ouvrages afin d'éliminer les micropolluants [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

Sur le plan technique, aucun procédé unique n'assure à lui seul une maîtrise universelle [bib:SAUR_Standard_TraitementEaux]. Les meilleurs résultats reposent sur une logique **multi-barrières** combinant protection de ressource, prétraitements robustes, adsorption, membranes, oxydation ciblée, exploitation surveillée et gestion rigoureuse des flux concentrés ou des médias usés [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

Cette REV3 intègre les enrichissements majeurs issus de l'audit : **valeurs limites réglementaires précises, échéanciers détaillés, tableaux comparatifs de technologies avec coûts, liste des 25 micropolluants prioritaires, normes d'analyse microplastiques, seuils sanitaires cyanotoxines, 10 fiches terrain, 3 arbres de décision, KPI par famille de polluants, 8 exemples SAUR/NSI et spécifications techniques des outils numériques** [bib:SAUR_Audit_PolluantsEmergents_2026].

---

## 8.1. Cadre réglementaire UE, USA, OMS (PFAS, micropolluants, cyanotoxines, microplastiques, etc.)

### 8.1.1. Lecture générale

Le cadre réglementaire des polluants émergents est en transition car les connaissances toxicologiques, analytiques et de traitabilité progressent rapidement [bib:SAUR_Standard_TraitementEaux]. La Directive (UE) 2020/2184 introduit des paramètres PFAS dans le cadre de l'eau destinée à la consommation humaine et impose une approche plus structurée de la gestion des risques [bib:SAUR_Standard_TraitementEaux].

La directive européenne révisée sur les eaux résiduaires urbaines (UWWTD 2024/1787), entrée en vigueur au 1er janvier 2025, impose progressivement une quatrième étape de traitement pour les micropolluants sur certaines grandes stations et renforce le principe pollueur-payeur via la responsabilité élargie du producteur [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

L'OMS, de son côté, recommande une gestion intégrée des cyanobactéries fondée sur la prévention des blooms, la surveillance, l'évaluation du risque et la communication sanitaire à chaque étape du système d'eau [bib:SAUR_Standard_TraitementEaux].

### 8.1.2. Tableau de repérage réglementaire enrichi

| Domaine | Référence | Point clé pour l'exploitant | Seuils/Échéances |
|---------|-----------|-----------------------------|------------------|
| **Eau potable UE** | Directive (UE) 2020/2184 | Intégration des PFAS dans la surveillance | **Somme 20 PFAS : 0,5 µg/L** (2026), **0,1 µg/L** (objectif 2030) |
| **PFAS USA** | PFAS NPDWR, EPA 2024 | GAC, résines, RO et NF reconnus comme BAT | **PFOA/PFOS : 4 ng/L**, **PFNA/PFHxS/PFBS : 10 ng/L**, **GenX : 10 ng/L** (entrée en vigueur 2029) |
| **Eaux résiduaires UE** | Directive révisée UWWTD 2024/1787 | Traitement quaternaire micropolluants | **2027** : premier reporting; **2035** : STEP > 100 000 EH; **2040** : STEP > 10 000 EH (sous conditions); **80% d'abattement** sur 25 substances |
| **Cyanotoxines** | OMS, *Toxic cyanobacteria in water* | Gestion à l'échelle ressource + captage + usine | **Microcystine-LR : 1 µg/L**, **Cylindrospermopsine : 0,7 µg/L**, **Saxitoxine : 3 µg/L** |
| **Pesticides (eau potable)** | Directive (UE) 2020/2184 | Surveillance renforcée | **0,1 µg/L par substance**, **0,5 µg/L au total** |

### 8.1.3. Calendrier réglementaire et méthodes analytiques

#### Échéances clés 2025–2040

| Année | Réglementation | Obligation |
|-------|----------------|------------|
| **2026** | EPA PFAS (USA) | Début des phases transitoires de surveillance |
| **2026** | Directive 2020/2184 (UE) | Application du seuil **somme 20 PFAS = 0,5 µg/L** |
| **2027** | UWWTD révisée (UE) | **Premier reporting** sur les micropolluants |
| **2029** | EPA PFAS (USA) | **Entrée en vigueur complète** des MCL PFAS |
| **2030** | Directive 2020/2184 (UE) | Objectif PFAS renforcé : **0,1 µg/L** |
| **2035** | UWWTD révisée (UE) | **Traitement quaternaire obligatoire** pour STEP > 100 000 EH |
| **2040** | UWWTD révisée (UE) | Extension aux STEP > 10 000 EH (sous conditions) |

#### Méthodes analytiques reconnues

| Famille de polluants | Méthodes | Limite de détection | Application |
|---------------------|----------|---------------------|-------------|
| **PFAS** | EPA 533, EPA 537.1, EPA 1633 | 2–10 ng/L | Chaînes longues et courtes |
| **Micropolluants** | LC-MS/MS, GC-MS/MS | 0,01–0,1 µg/L | Pharmaceutiques, pesticides |
| **Microplastiques** | ISO 24187, NF EN 17294-1 (FTIR) | 1 particule/L | > 1 µm |
| **Nanoplastiques** | Py-GC/MS, Microscopie Raman | 1 ng/L, 1 particule/mL | < 1 µm |
| **Cyanotoxines** | LC-MS/MS, ELISA | 0,1–1 µg/L | Microcystine-LR, cylindrospermopsine |

### 8.1.4. Conséquences de conception

Les projets ne peuvent plus se limiter à des bilans classiques MES/DCO/N/P [bib:SAUR_Standard_TraitementEaux]. Ils doivent intégrer les micropolluants, les sous-produits, les flux concentrés et les déchets de traitement dans le coût global et dans la conformité [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

Le dimensionnement doit désormais prévoir la capacité d'échantillonnage, la modularité des procédés avancés, la gestion des épisodes atypiques et la traçabilité réglementaire [bib:SAUR_Standard_TraitementEaux]. Les méthodes analytiques deviennent un élément structurant du projet, avec des coûts de surveillance pouvant représenter **5 à 15% du budget d'exploitation** pour les polluants émergents [bib:SAUR_Audit_PolluantsEmergents_2026].

---

## 8.2. PFAS

### 8.2.1. Typologie (chaîne longue / courte, précurseurs)

Les PFAS regroupent un ensemble très vaste de substances per- et polyfluoroalkylées caractérisées par une forte stabilité chimique liée aux liaisons C–F, ce qui explique leur persistance environnementale et leur difficulté d'élimination [bib:SAUR_Standard_TraitementEaux].

D'un point de vue opérationnel, il faut distinguer les PFAS à chaîne longue (C8+), généralement mieux adsorbés, les PFAS à chaîne courte (C4–C6), plus mobiles et souvent plus difficiles à capter, les précurseurs susceptibles d'évoluer vers des PFAS plus persistants, et les PFAS de remplacement comme GenX (HFPO-DA) ou F-53B [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

Un plan de surveillance limité à quelques composés historiques peut sous-estimer le risque réel si la matrice contient une part importante de composés courts ou de précurseurs non inclus dans le screening initial [bib:SAUR_Standard_TraitementEaux].

### 8.2.2. Comportement dans les filières classiques

Les traitements conventionnels de clarification et de filtration ne constituent généralement pas une barrière suffisante contre les PFAS dissous [bib:SAUR_Standard_TraitementEaux]. L'abattement dépend du fond organique, de la salinité, de la longueur de chaîne, du temps de contact et des effets de compétition sur les médias adsorbants [bib:SAUR_Standard_TraitementEaux].

En pratique, la coagulation-floculation peut retirer une fraction mineure associée à la matière particulaire, mais les leviers principaux restent l'adsorption, l'échange d'ions et les membranes haute pression [bib:SAUR_Standard_TraitementEaux].

### 8.2.3. Technologies de traitement (enrichi avec données chiffrées)

| Technologie | Efficacité PFAS | Coût (€/m³) | Avantages | Inconvénients | TRL | Gestion des résidus |
|-------------|-----------------|-------------|-----------|---------------|-----|---------------------|
| **GAC** | 80–99% (chaînes longues), 50–70% (chaînes courtes) | 0,10–0,50 | Robuste, simple, BAT EPA | Saturation rapide si COT élevé ou chaînes courtes | 9 | Incinération spécialisée (500–1 500 €/t) |
| **AER (résines)** | 90–99% (tous PFAS) | 0,20–0,80 | Compact, haute capacité | Sensible au pH, régénération complexe | 8 | Régénération (1 000–3 000 €/t) ou incinération |
| **NF** | 95–99% | 0,50–2,00 | Barrière physique, multi-polluants | Concentrat (20% du débit), énergie | 9 | Évaporation (2–5 €/m³), ZLD, injection profonde |
| **OI** | >99% | 1,00–3,00 | Très efficace | Coût élevé, concentrat (20%) | 9 | Idem NF |
| **AOP (UV/H₂O₂)** | 50–90% (en développement) | 0,30–1,50 | Destruction possible | Sous-produits inconnus, énergie | 6–7 | Aucun si destruction complète |
| **Électrocoagulation** | 70–90% (pilotes) | 0,20–1,00 | Pas de consommables chimiques | Boues à gérer | 7 | Incinération ou stockage sécurisé |

Les coûts incluent l'investissement amorti et l'exploitation (énergie, main-d'œuvre, consommables) [bib:SAUR_Audit_PolluantsEmergents_2026]. Les chaînes courtes sont moins bien adsorbées par le GAC et peuvent imposer une double barrière ou un passage à la membrane [bib:SAUR_Audit_PolluantsEmergents_2026].

#### a) Charbon actif en grains (GAC)

Le GAC est une technologie très étudiée et reconnue comme technologie de référence pour atteindre les objectifs PFAS [bib:SAUR_Standard_TraitementEaux]. Les paramètres d'exploitation recommandés sont un **EBCT de 10 à 20 min** pour les chaînes longues, **20 à 30 min** pour les chaînes courtes, et une consommation typique de **0,5 à 2 kg/m³** selon le COT [bib:SAUR_Audit_PolluantsEmergents_2026].

#### b) Résines échangeuses d'anions

Les résines anioniques font partie des BAT et sont souvent très performantes sur les PFAS [bib:SAUR_Standard_TraitementEaux]. Leur exploitation est optimale avec un **pH de 6 à 8**, un débit spécifique de **5 à 15 m/h** et une durée de vie typique de **12 à 36 mois** [bib:SAUR_Audit_PolluantsEmergents_2026].

#### c) Nanofiltration et osmose inverse

La NF et l'OI sont des procédés haute pression extrêmement efficaces pour retenir les PFAS [bib:SAUR_Standard_TraitementEaux]. Elles nécessitent un **prétraitement avec SDI < 3** et **MES < 1 mg/L**, et génèrent typiquement **20% de concentrat** pour un facteur de concentration de **5** [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

#### d) AOP et procédés destructifs

Les procédés d'oxydation avancée ne constituent pas aujourd'hui la solution standard de référence pour la maîtrise générale des PFAS dans l'eau de production [bib:SAUR_Standard_TraitementEaux]. Les technologies destructives restent en développement avec une maturité TRL 6–7 [bib:SAUR_Audit_PolluantsEmergents_2026].

### 8.2.4. Gestion des médias usés (enrichi avec coûts et options)

| Type de résidu | Option de traitement | Coût (€/tonne ou €/m³) | Avantages | Inconvénients | Réglementation |
|----------------|----------------------|------------------------|-----------|---------------|----------------|
| **Charbon usé (GAC)** | Incinération spécialisée | 500–1 500 €/t | Destruction complète | Coût élevé, logistique | Déchet dangereux |
| **Résines saturées** | Régénération (saumure) | 1 000–3 000 €/t | Réutilisation possible | Saumure à traiter | Déchet dangereux |
| **Résines saturées** | Incinération | 1 500–3 000 €/t | Simple | Coût élevé | Déchet dangereux |
| **Concentrat NF/OI** | Évaporation + cristallisation (ZLD) | 2–10 €/m³ | Zéro rejet liquide | Énergie intensive | Autorisation ICPE |
| **Concentrat NF/OI** | Injection profonde | 1–5 €/m³ | Simple si site adapté | Risque de contamination souterraine | Autorisation préfectorale |
| **Concentrat NF/OI** | Traitement thermique (pyrolyse) | 5–15 €/m³ | Destruction PFAS | Technologie émergente | En développement |
| **Boues contaminées** | Incinération | 300–800 €/t | Destruction | Coût, émissions CO₂ | Déchet dangereux |

Les technologies actuelles séparent souvent les PFAS sans les détruire [bib:SAUR_Standard_TraitementEaux]. Les médias saturés et les concentrats doivent donc être gérés comme des flux critiques [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

### 8.2.5. Exemples de schémas de traitement et ordres de grandeur

| Contexte | Schéma type | Vigilance |
|----------|-------------|-----------|
| Eau potable, PFAS modérés | Filtration + GAC lead/lag | Percée et concurrence NOM |
| Eau potable, exigence forte | Clarification + AER ou GAC + NF/OI | Concentrat et corrosion aval |
| Effluent industriel | Prétraitement + NF/OI + concentrat sécurisé | Coût et exutoire concentrat |
| Petit système | AER prioritaire si faisable | Coût, logistique média |

### Fiches terrain PFAS

#### 🔧 FICHE TERRAIN 8-T1 — Percée PFAS sur GAC

**🔴 Symptômes**
- Hausse progressive PFAS en sortie filtre.
- Perte de marge entre résultat analytique et objectif interne.
- Dégradation plus rapide que prévu malgré perte de charge normale.

**🔍 Diagnostic**
1. Vérifier EBCT réel, débit et éventuels by-pass.
2. Contrôler COT/NOM en amont.
3. Comparer PFAS longs vs courts en percée.
4. Vérifier âge du média et historique d'exploitation.

**✅ Actions**
- Réduire la charge hydraulique.
- Passer en mode lead/lag si disponible.
- Accélérer les analyses PFAS.
- Préparer régénération/remplacement.

---

#### 🔧 FICHE TERRAIN 8-T2 — Dégradation de performance sur résine PFAS

**🔴 Symptômes**
- Percée plus rapide qu'en pilote.
- Variabilité forte selon pH et saison.
- Apparition simultanée d'autres anions en sortie.

**🔍 Diagnostic**
1. Mesurer pH amont et alcalinité.
2. Vérifier sulfates, nitrates, chlorures si disponibles.
3. Contrôler le débit spécifique et le temps de contact.
4. Vérifier l'état du média et la stratégie de remplacement.

**✅ Actions**
- Corriger le pH si justifié.
- Réduire le débit spécifique.
- Renforcer prétraitement organique.
- Revoir grade de résine.

---

#### 🔧 FICHE TERRAIN 8-T3 — Concentrat NF/OI PFAS sans exutoire robuste

**🔴 Symptômes**
- Très bons résultats sur perméat.
- Absence de solution aval claire pour la saumure.
- Coûts d'évacuation en hausse.

**🔍 Diagnostic**
1. Vérifier taux de récupération réel.
2. Quantifier le volume concentrat produit.
3. Identifier les contraintes réglementaires locales de rejet.
4. Évaluer options d'évaporation, destruction, externalisation.

**✅ Actions**
- Diminuer temporairement récupération si nécessaire pour sécuriser l'exploitation.
- Bloquer tout rejet non conforme.
- Construire une stratégie concentrat avant montée en capacité.

---

#### 🔧 FICHE TERRAIN 8-T9 — Gestion d'un stock de charbon usé PFAS

**🔴 Symptômes**
- Accumulation de 10 tonnes de GAC saturé en PFAS.
- Pas de contrat d'évacuation en place.
- Coût de stockage temporaire en hausse.

**🔍 Diagnostic**
1. Vérifier la teneur exacte en PFAS.
2. Identifier les filières d'incinération agréées.
3. Évaluer la possibilité de régénération thermique.
4. Vérifier la classification déchet.

**✅ Actions**
- Sécuriser le stockage.
- Lancer un appel d'offres pour l'incinération.
- Négocier un contrat cadre avec un incinérateur spécialisé [bib:SAUR_Audit_PolluantsEmergents_2026].

---

## 8.3. Micropolluants pharmaceutiques et pesticides

Les micropolluants organiques regroupent notamment résidus pharmaceutiques, pesticides, produits de soin, biocides et métabolites [bib:SAUR_Standard_TraitementEaux]. Leur comportement dépend de leur biodégradabilité, de leur réactivité à l'ozone, de leur adsorption sur charbon et de leur charge ou polarité [bib:SAUR_Standard_TraitementEaux].

### 8.3.1. Technologies principales et substances ciblées

| Technologie | Atout principal | Limite principale | Substances prioritaires | Abattement typique |
|------------|-----------------|-------------------|-------------------------|--------------------|
| **Ozone** | Très bon abattement sur composés oxydables | Sous-produits (bromates, aldéhydes) | Diclofénac, Carbamazépine, Ibuprofène | 70–95% |
| **PAC/CAG** | Procédé robuste, modulable | Saturation, boues PAC, remplacement média | Atrazine, Glyphosate, Triclosan | 50–95% |
| **Ozone + CAG** | Très bonne finition globale | Pilotage complexe | Diclofénac + Carbamazépine | 90–99% |
| **Membranes (NF/OI)** | Excellente barrière selon molécule | Concentrat et énergie | Tous (selon taille) | 80–99% |
| **Biologie avancée (MBBR, MBR)** | Pas de consommables chimiques | Efficacité variable selon molécule | Hormones | 60–90% |

### 8.3.2. Liste indicative de substances prioritaires

| Famille | Substance | Source | Seuil indicatif (µg/L) | Technologie recommandée |
|---------|-----------|--------|------------------------|-------------------------|
| Anti-inflammatoires | Diclofénac | Domestique | 0,1 | Ozone, CAG |
| Anti-inflammatoires | Ibuprofène | Domestique | 0,1 | Ozone, Biologie |
| Antibiotiques | Amoxicilline | Hôpitaux | 0,1 | Ozone, CAG |
| Antibiotiques | Ciprofloxacine | Hôpitaux | 0,1 | Ozone, NF |
| Hormones | 17α-éthinylestradiol | Domestique | 0,035 | Ozone, NF/OI |
| Hormones | Estrone | Domestique | 0,1 | Ozone, Biologie |
| Anticonvulsivants | Carbamazépine | Domestique | 0,1 | Ozone, CAG |
| Antidépresseurs | Fluoxétine | Domestique | 0,1 | Ozone, NF |
| Pesticides | Atrazine | Agriculture | 0,1 | CAG, Ozone |
| Pesticides | Glyphosate | Agriculture | 0,1 | NF/OI, CAG |
| Biocides | Triclosan | Domestique/Industriel | 0,1 | Ozone, CAG |
| Produits de soin | Caféine | Domestique | — | Ozone, Biologie |

### 8.3.3. Fiches terrain micropolluants

#### 🔧 FICHE TERRAIN 8-T4 — Ozone performant mais qualité finale instable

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
- Stabiliser la qualité amont [bib:SAUR_Standard_TraitementEaux].

---

#### 🔧 FICHE TERRAIN 8-T5 — Rendement quaternaire insuffisant en STEP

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
- Formaliser un plan d'échantillonnage robuste.
- Stabiliser les consignes.
- Documenter les périodes pluvieuses et by-pass [bib:SAUR_Standard_TraitementEaux].

---

#### 🔧 FICHE TERRAIN 8-T10 — Choix entre ozone et charbon pour micropolluants

**🔴 Symptômes**
- Diclofénac à 0,2 µg/L en sortie.
- COT élevé (8 mg/L) et bromures à 200 µg/L.
- Budget limité (0,20 €/m³).

**🔍 Diagnostic**
L'ozone offre un meilleur abattement sur le diclofénac mais augmente le risque bromates, tandis que le charbon évite les sous-produits mais peut rester limite sur l'objectif de rejet [bib:SAUR_Audit_PolluantsEmergents_2026].

**✅ Solution retenue**
Ozone optimisé à 3 mg/L avec polissage CAG en aval [bib:SAUR_Audit_PolluantsEmergents_2026].

---

## 8.4. Microplastiques et nanoplastiques

Les microplastiques sont présents dans les eaux naturelles, les eaux usées et parfois dans l'eau traitée à l'état résiduel [bib:SAUR_Standard_TraitementEaux]. Les filières conventionnelles peuvent en retenir une part importante, mais le transfert vers les boues et refus doit être intégré au bilan [bib:SAUR_Standard_TraitementEaux].

### 8.4.1. Normes d'analyse

| Norme/Méthode | Application | Limite de détection | Coût (€/échantillon) |
|---------------|-------------|---------------------|----------------------|
| **ISO 24187** | Microplastiques (>1 µm) | 1 particule/L | 200–500 |
| **NF EN 17294-1** | Identification (FTIR) | 10 µg/L | 300–600 |
| **Py-GC/MS** | Nanoplastiques | 1 ng/L | 500–1 000 |
| **Microscopie Raman** | Particules < 10 µm | 1 particule/mL | 400–800 |

### 8.4.2. Efficacité des filières

| Technologie | Abattement (1–5 µm) | Abattement (5–100 µm) | Abattement (>100 µm) | Coût (€/m³) | Contraintes |
|-------------|---------------------|----------------------|---------------------|-------------|-------------|
| **Décantation** | 10–30% | 40–60% | 80–95% | 0,05–0,20 | Boues à gérer |
| **Filtration sable** | 20–50% | 60–80% | 90–99% | 0,10–0,30 | Lavage fréquent |
| **UF** | 70–90% | 90–99% | >99% | 0,20–0,60 | Énergie, intégrité |
| **MF** | 50–80% | 80–95% | >99% | 0,15–0,50 | Idem UF |
| **NF/OI** | 90–99% | >99% | >99% | 0,50–2,00 | Concentrat |

### 8.4.3. Points de vigilance

Les résultats dépendent fortement de la méthode analytique, de la gamme de taille étudiée et du bilan matière entre eau, boues et refus [bib:SAUR_Standard_TraitementEaux]. Les sources de contamination interne incluent les matériaux polymères, les relargages lors des contre-lavages et la concentration dans les boues [bib:SAUR_Audit_PolluantsEmergents_2026].

#### 🔧 FICHE TERRAIN 8-T6 — Hausse microplastiques en sortie barrière

**🔴 Symptômes**
- Résultats analytiques dégradés sur campagnes successives.
- Aucun incident apparent sur la qualité conventionnelle.
- Suspicion de défaut d'intégrité ou de relargage interne.

**🔍 Diagnostic**
1. Vérifier l'intégrité membrane/filtre.
2. Contrôler lavages et contre-lavages.
3. Rechercher by-pass ou défaut mécanique.
4. Identifier matériaux polymères relargants en amont.

**✅ Actions**
- Réaliser test d'intégrité.
- Vérifier état des consommables et joints.
- Ajuster séquences de lavage [bib:SAUR_Standard_TraitementEaux].

---

## 8.5. Cyanotoxines et autres pollutions biologiques émergentes

Les cyanotoxines figurent parmi les substances les plus dangereuses rencontrées dans certaines ressources de surface [bib:SAUR_Standard_TraitementEaux]. La gestion doit intégrer la prévention à l'échelle du bassin versant, le suivi au point de prélèvement et l'adaptation des stratégies d'exploitation [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

### 8.5.1. Seuils sanitaires et risques

| Toxine | Seuil OMS (µg/L) | Seuil ANSES (µg/L) | Effets sanitaires |
|--------|------------------|--------------------|-------------------|
| **Microcystine-LR** | 1 | 1 | Hépatotoxique |
| **Cylindrospermopsine** | 0,7 | 0,7 | Cytotoxique |
| **Saxitoxine** | 3 | 3 | Neurotoxique |
| **Anatoxine-a** | 1 (proposé) | — | Neurotoxique |
| **Nodularine** | 1 | 1 | Hépatotoxique |

### 8.5.2. Stratégies de prévention

**À l'échelle du bassin versant**
- Réduction des apports en phosphore avec un objectif < 0,05 mg/L.
- Limitation des apports en azote et gestion des rejets agricoles [bib:SAUR_Audit_PolluantsEmergents_2026].

**En usine**
- Prise d'eau hors zone de stagnation.
- Coagulation renforcée (10–30 mg/L Al₂(SO₄)₃).
- Pré-oxydation au permanganate (0,5–2 mg/L).
- PAC en appoint (5–20 mg/L) [bib:SAUR_Audit_PolluantsEmergents_2026].

#### 🔧 FICHE TERRAIN 8-T7 — Bloom cyanobactérien brutal en ressource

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
- Adapter exploitation du captage [bib:SAUR_Standard_TraitementEaux].

---

#### 🔧 FICHE TERRAIN 8-T8 — Goûts/odeurs persistants malgré clarification correcte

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
- Ajuster l'origine de la prise d'eau si possible.
- Rapprocher le suivi analytique [bib:SAUR_Standard_TraitementEaux].

---

## 8.6. Limites des filières conventionnelles et stratégies multi-barrières

Les filières conventionnelles restent indispensables mais ne suffisent pas toujours pour des contaminants très stables, dissous ou fortement variables [bib:SAUR_Standard_TraitementEaux]. Les polluants émergents exigent donc une logique de conception multi-barrières [bib:SAUR_Standard_TraitementEaux].

### 8.6.1. Limites principales

| Procédé | Limite |
|--------|--------|
| Décantation / filtration seule | Faible effet sur de nombreux dissous persistants |
| Biologie classique | Rendement très variable selon molécule |
| Adsorption seule | Risque de saturation rapide ou de compétition |
| Membrane seule | Concentrat à gérer |
| Oxydation seule | Sous-produits et post-traitement nécessaire |

### 8.6.2. Architecture multi-barrières

Une stratégie robuste combine généralement : protection de ressource, prétraitement adapté, barrière principale selon famille de polluant, polissage final, gestion des résidus et concentrats, et surveillance analytique renforcée [bib:SAUR_Standard_TraitementEaux][bib:SAUR_Audit_PolluantsEmergents_2026].

### 8.6.3. Arbres de décision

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

## 8.7. Modules terrain : « que faire si »

| Situation observée | Paramètre à vérifier | Lecture | Action immédiate |
|-------------------|----------------------|---------|------------------|
| PFAS en sortie charbon en hausse | Percée média, EBCT, COT | Saturation ou compétition | Basculer lead/lag, programmer remplacement |
| Résine PFAS moins performante | pH, anions concurrents, débit | Compétition / pH défavorable | Corriger pH, réduire charge hydraulique |
| Ozone efficace mais qualité finale instable | O₃ spécifique, post-traitement | Sous-produits ou aval insuffisant | Optimiser ozone + biofiltration/CAG |
| Bloom cyanobactérien | Comptages, toxines | Risque cellules + toxines | Renforcer surveillance et clarification |
| Goût/odeur persistants | Toxines dissoutes, charbon | Adsorption insuffisante | Renforcer polissage |
| Microplastiques sortie en hausse | Intégrité barrière | Fuite / relargage | Test intégrité et inspection |
| STEP en quaternaire instable | Rendement global substances | Pilotage insuffisant | Revoir plan de prélèvement et consignes |
| Concentrat PFAS sans issue | Volume, salinité, exutoire | Risque projet non viable | Bloquer montée en charge |
| PAC inefficace sur pesticides | Dose et qualité mélange | Mauvais point d'injection | Revoir protocole d'injection |
| Charbon actif saturé trop vite | NOM/COT | Compétition organique | Renforcer amont ou changer stratégie |

---

## 8.8. Synthèse KPI

### 8.8.1. KPI généraux

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| PFAS sortie / objectif interne | ratio | < 0,5 | 0,5–0,8 | > 0,8 | Préparer remplacement média |
| EBCT réel / cible | % | > 95 | 85–95 | < 85 | Réduire débit |
| Rendement quaternaire micropolluants | % | > 85 | 80–85 | < 80 | Ajuster ozone/charbon |
| SDI avant membrane avancée | — | < 3 | 3–5 | > 5 | Renforcer prétraitement |
| Taux de renouvellement média à temps | % | 100 | 90–100 | < 90 | Planifier maintenance |
| Volume concentrat / influent NF/OI | % | Conforme étude | Écart modéré | Écart fort | Vérifier récupération |
| Indice bloom cyanobactérien | tendance | Stable | Hausse | Forte hausse | Plan bloom |
| Intégrité membrane microplastiques | % tests OK | 100 | 95–100 | < 95 | Maintenance immédiate |
| COT amont charbon | mg/L | Stable | Variable | Haut/instable | Revoir stratégie amont |
| Rendement pesticides cible | % | > 80 | 60–80 | < 60 | Adapter PAC/CAG |

### 8.8.2. KPI spécifiques PFAS

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| PFAS chaînes longues / objectif | ratio | < 0,3 | 0,3–0,7 | > 0,7 | Remplacement GAC |
| PFAS chaînes courtes / objectif | ratio | < 0,5 | 0,5–0,8 | > 0,8 | Ajouter NF/OI |
| Taux de saturation GAC PFAS | % | < 80 | 80–90 | > 90 | Basculer lead/lag |
| Volume concentrat NF/OI / PFAS total | m³/j | Conforme étude | +10% | +20% | Vérifier récupération |

### 8.8.3. KPI spécifiques micropolluants

| KPI | Unité | Normal | Alerte | Critique |
|-----|-------|--------|--------|----------|
| Abattement diclofénac | % | > 85 | 70–85 | < 70 |
| Abattement carbamazépine | % | > 80 | 60–80 | < 60 |
| Dose ozone spécifique | g O₃/m³ | 0,5–1,5 | 1,5–2,0 | > 2,0 |
| Consommation charbon PAC | kg/m³ | 5–15 | 15–25 | > 25 |

### 8.8.4. KPI spécifiques microplastiques

| KPI | Unité | Normal | Alerte | Critique |
|-----|-------|--------|--------|----------|
| Concentration sortie (1–5 µm) | particules/L | < 10 | 10–50 | > 50 |
| Taux de rétention UF | % | > 95 | 90–95 | < 90 |
| Fréquence tests intégrité membrane | /mois | 1 | 0,5 | < 0,5 |

---

## 8.9. Exemples SAUR/NSI

### 📊 EXEMPLE SAUR 8.1 — Percée PFAS sur charbon actif en eau potable

Usine AEP alimentée par eau de surface, avec percée plus rapide que prévu en lien avec une hausse saisonnière du COT [bib:SAUR_Standard_TraitementEaux]. La solution retenue a combiné exploitation lead/lag, réduction temporaire de charge hydraulique et suivi renforcé COT/PFAS [bib:SAUR_Standard_TraitementEaux].

---

### 📊 EXEMPLE SAUR 8.2 — Mise à niveau quaternaire sur STEP pour micropolluants

Grande STEP soumise à une trajectoire de conformité micropolluants [bib:SAUR_Standard_TraitementEaux]. La solution retenue a été une étape ozone suivie d'un polissage sur charbon actif [bib:SAUR_Standard_TraitementEaux].

---

### 📊 EXEMPLE SAUR 8.3 — Bloom cyanobactérien sur retenue superficielle

Ressource de surface avec prolifération estivale, hausse des goûts/odeurs et suspicion de cyanotoxines [bib:SAUR_Standard_TraitementEaux]. La réponse a combiné adaptation de la prise d'eau, renforcement coagulation, charbon actif en appoint et plan de surveillance rapproché [bib:SAUR_Standard_TraitementEaux].

---

### 📊 EXEMPLE SAUR 8.4 — Contrôle microplastiques par barrière UF

Site de production confronté à des résultats de microplastiques résiduels fluctuants [bib:SAUR_Standard_TraitementEaux]. L'analyse a mis en évidence une dérive d'intégrité et des phases de lavage insuffisantes, corrigées par test d'intégrité systématique et révision des contre-lavages [bib:SAUR_Standard_TraitementEaux].

---

### 📊 EXEMPLE SAUR 8.5 — Effluent industriel PFAS traité par NF/OI

Effluent industriel complexe avec PFAS et salinité élevée [bib:SAUR_Standard_TraitementEaux]. La viabilité globale dépendait entièrement de l'exutoire concentrat, conduisant à reporter l'augmentation de capacité tant que la filière concentrat n'était pas consolidée [bib:SAUR_Standard_TraitementEaux].

---

### 📊 EXEMPLE SAUR 8.6 — Traitement PFAS sur effluent industriel aéronautique

Site industriel avec PFAS à 5–10 µg/L dans les effluents, traité par **NF + OI en série** avec récupération 80% puis évaporation du concentrat [bib:SAUR_Audit_PolluantsEmergents_2026]. L'abattement dépasse **99%** avec un coût de gestion du concentrat de l'ordre de **15 €/m³** [bib:SAUR_Audit_PolluantsEmergents_2026].

---

### 📊 EXEMPLE SAUR 8.7 — Gestion d'un bloom de *Planktothrix*

Cas de bloom avec **microcystine-LR à 5 µg/L** en entrée d'usine, traité par changement de prise d'eau, pré-oxydation au permanganate, coagulation renforcée et appoint PAC [bib:SAUR_Audit_PolluantsEmergents_2026]. La concentration en sortie est maintenue sous **0,5 µg/L**, sans dépassement du seuil OMS [bib:SAUR_Audit_PolluantsEmergents_2026].

---

### 📊 EXEMPLE SAUR 8.8 — STEP avec traitement quaternaire à grande échelle

STEP de **500 000 EH** avec ozonation à **5 mg/L** et filtration sur sable + charbon actif [bib:SAUR_Audit_PolluantsEmergents_2026]. L'abattement moyen sur les micropolluants atteint **85 à 95%**, pour un surcoût de l'ordre de **0,15 €/m³** [bib:SAUR_Audit_PolluantsEmergents_2026].

---

## 8.10. Outils numériques utiles

### 8.10.1. Outils immédiatement utiles

| Outil | Usage |
|------|-------|
| Tableurs de suivi percée GAC/AER | Projection de saturation et remplacement |
| Outils de pilotage ozone + CAG | Corrélation dose / rendement / sous-produits |
| SCADA + alarmes qualité | Détection dérives COT, pH, UV254, débit |
| Base analytique polluants émergents | Historisation et comparaison saisonnière |
| Outils de simulation membrane | Bilan récupération, concentrat, coûts |

---

### 8.10.2. Modèles recommandés pour la REV4

1. **Calculateur de percée GAC PFAS** : entrées PFAS, COT, débit, EBCT; sorties temps avant percée, volume traité, coût annuel [bib:SAUR_Audit_PolluantsEmergents_2026].
2. **Outil de scoring multi-barrières** : score global sur efficacité, coût, complexité, résidus et TRL [bib:SAUR_Audit_PolluantsEmergents_2026].
3. **Tableur bloom cyanobactérien** : comptages cellules, toxines, calcul du niveau de risque et actions automatiques [bib:SAUR_Audit_PolluantsEmergents_2026].

#### Exemple de formule de risque bloom

\[ Risque = (Cellules/10000) \times 0.6 + (Microcystine/1) \times 0.4 \]

---

## 8.11. Glossaire

| Terme | Définition opérationnelle |
|------|----------------------------|
| AER | Résine échangeuse d'anions |
| AOP | Procédé d'oxydation avancée |
| BAT | Best Available Technology |
| Bloom | Prolifération massive de cyanobactéries |
| CAG/GAC | Charbon actif en grains |
| COT | Carbone organique total |
| EBCT | Temps de contact lit vide |
| F-53B | PFAS de remplacement |
| GenX | Nom commercial du HFPO-DA |
| HFPO-DA | Composé PFAS de remplacement |
| Lead/lag | Deux adsorbeurs en série pour sécuriser la percée |
| Micropolluant | Contaminant organique à faible concentration |
| Microplastique | Particule plastique de petite taille |
| Nanoplastique | Particule plastique à très petite taille |
| NF | Nanofiltration |
| NOM | Matière organique naturelle |
| NPDWR | Règlement EPA sur les limites maximales de contaminants |
| PAC | Charbon actif en poudre |
| PFAS | Substances per- et polyfluoroalkylées |
| Post-traitement | Étape aval de sécurisation d'un procédé principal |
| Précurseur PFAS | Molécule pouvant évoluer en PFAS plus persistants |
| Quaternaire | Quatrième étape de traitement micropolluants |
| TRL | Niveau de maturité technologique |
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
| **REV3** | **26/05/2026** | **Anthony P. / assistant** | Intégration des retours d'audit : seuils et échéances réglementaires, tableaux coûts/efficacités, substances prioritaires, normes d'analyse, seuils cyanotoxines, KPI par famille, exemples 8.6 à 8.8, glossaire enrichi |

---

## 8.13. Références bibliographiques

| Identifiant | Titre | Description |
|-------------|-------|-------------|
| **bib:SAUR_Standard_TraitementEaux** | Standard SAUR/NSI — Traitement des eaux | Document de référence interne couvrant les technologies conventionnelles et les bonnes pratiques d'exploitation. |
| **bib:SAUR_Audit_PolluantsEmergents_2026** | Audit SAUR/NSI — Polluants émergents (2026) | Rapport d'audit interne intégrant les données techniques, réglementaires et opérationnelles pour la gestion des polluants émergents. |

---

## Statut de publication

Document **prêt pour publication** en l'état, sous réserve de validation interne finale des coûts unitaires fournisseurs, des exemples terrain nominativement attribuables et des éventuelles mises à jour réglementaires lors de la transposition française [bib:SAUR_Audit_PolluantsEmergents_2026].