# Partie 5 — Dossier Membranes (MF, UF, NF, OI)

**REV3 — Document de référence opérationnelle SAUR/NSI**  
Généré le 21/05/2026  
Auteur : Anthony Palairet  
Contributeurs : À compléter

---

## Légende des niveaux de lecture

| Icône | Signification |
|------|---------------|
| 📐 | Formule validée terrain |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain opérationnelle |
| 📊 | Exemple chiffré SAUR/NSI |
| 🔗 | Renvoi croisé |
| 🟢 | Fiche terrain encadrée vert |
| 🌳 | Arbre de décision |
| ⭐ | Priorité opérationnelle |
| 🛡️ | Consigne sécurité |
| 📜 | Référence réglementaire |

---

## Nouveautés REV3

- Renforcement des protocoles terrain avec ajout de procédures PTM continue, test de rejet ionique OI, suivi ATP/biofouling, contrôle d’intégrité UF et vérification anti-scalant.
- Ajout de nouvelles fiches terrain pour la dérive de récupération, la dégradation oxydative polyamide et le pilotage des concentrats salins/PFAS.
- Ajout de deux arbres de décision Mermaid supplémentaires : diagnostic perte de rejet sel et choix de gestion du concentrat.
- Ajout de deux exemples complémentaires : OI industrielle sous contrainte silice et UF de sécurisation REUSE tertiaire.
- Renforcement de la section réglementation avec liens croisés vers REUT, PFAS et gestion des déchets de médias.
- Consolidation des KPI membranes avec seuils d’alerte plus lisibles et actions associées.
- Alignement renforcé avec 🔗 Partie 3.3.4, 🔗 Partie 6.2, 🔗 Partie 8.2 et 🔗 Partie 9.5.

---

## Résumé exécutif — 12 formules clés, 8 KPI critiques

### Formules indispensables

| N° | Formule | Intitulé | Section |
|---|---|---|---|
| 5.01 | \(J = Q_p/A\) | Flux perméat | §5.1 |
| 5.02 | \(\tau = Q_p/Q_f \times 100\) | Taux de récupération | §5.1 |
| 5.03 | \(PTM = (P_f + P_c)/2 - P_p\) | Pression transmembranaire | §5.1 |
| 5.04 | \(CF = 1/(1-\tau)\) | Facteur de concentration | §5.1 |
| 5.05 | \(SDI_{15} = (1-t_i/t_f)\times 100/15\) | Silt Density Index | §5.3 |
| 5.06 | \(PTM_n = PTM \times (\mu_{20}/\mu_T)\) | PTM normalisée | §5.5 |
| 5.07 | \(J_n = J \times (\mu_T/\mu_{20})\) | Flux normalisé | §5.5 |
| 5.08 | \(\dot m_{AS} = Q \times C_{AS}/10^6\) | Dose anti-scalant | §5.6 |
| 5.09 | \(C_c = C_f/(1-\tau)\) | Concentration concentrat | §5.7 |
| 5.10 | \(L_p = J/PTM\) | Perméabilité hydraulique | §5.5 |
| 5.11 | \(R = (1-C_p/C_f)\times 100\) | Taux de rejet ionique | §5.1 |
| 5.12 | \(\eta_{CIP} = (J_{après}-J_{avant})/(J_{ref}-J_{avant})\times 100\) | Rendement CIP | §5.6 |

### KPI critiques SAUR/NSI

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| Flux normalisé Jn | % dérive | < 8 | 8–15 | > 15 | CIP / audit colmatage |
| PTM normalisée | % dérive | < 10 | 10–15 | > 15 | Contrôle colmatage / CIP |
| SDI alimentation OI | - | < 3 | 3–5 | > 5 | Renforcer prétraitement |
| Conductivité perméat OI AEP | µS/cm | < 50 | 50–80 | > 80 | Test intégrité / rejet ionique |
| ATP surface membrane | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | Traitement biofouling |
| LSI concentrat | - | -0,3 à +0,3 | ±0,3–0,5 | > +0,5 | Ajuster récupération / antitartre |
| IS silice | % saturation | < 70 | 70–80 | > 80 | Réduire τ / abaisser T |
| PDT UF | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Localiser fuite |

---

## Index des formules

| Formule | Intitulé | Section |
|---|---|---|
| 5.01 | Flux perméat | §5.1 |
| 5.02 | Taux de récupération | §5.1 |
| 5.03 | PTM | §5.1 |
| 5.04 | Facteur de concentration | §5.1 |
| 5.05 | SDI | §5.3 |
| 5.06 | PTM normalisée | §5.5 |
| 5.07 | Flux normalisé | §5.5 |
| 5.08 | Dose anti-scalant | §5.6 |
| 5.09 | Concentration concentrat | §5.7 |
| 5.10 | Perméabilité hydraulique | §5.5 |
| 5.11 | Taux de rejet ionique | §5.1 |
| 5.12 | Rendement CIP | §5.6 |
| 5.13 | Débit de backwash spécifique | §5.4 |
| 5.14 | Charge massique PFAS concentrat | §5.7 |

---

## 5.1 Principes et définitions (MF, UF, NF, OI, flux, récupération, PTM)

### 5.1.1 Classification des procédés membranaires

| Procédé | Taille de pores / coupure | Pression typique | Mécanisme dominant | Principaux rétentats |
|---|---|---|---|---|
| MF | 0,1 à 10 µm | 0,1–2 bar | Tamisage | MES, bactéries, protozoaires |
| UF | 0,001 à 0,1 µm | 1–5 bar | Exclusion stérique | Virus, colloïdes, macromolécules |
| NF | ~0,001 µm | 5–15 bar | Exclusion de charge + diffusion | Ions divalents, NOM, certains pesticides |
| OI | < 0,001 µm | 15–80 bar | Solution-diffusion | Sels, PFAS, micropolluants dissous |

🔗 Partie 3.3.4 pour les bilans membranaires détaillés.  
🔗 Partie 8.2 pour les PFAS et les combinaisons multi-barrières.  
🔗 Partie 9.5 pour les logiques near-ZLD et ZLD.

### 5.1.2 Formules fondamentales

📐 **Formule 5.01 — Flux perméat**  
\[J = \frac{Q_p}{A}\]

📐 **Formule 5.02 — Taux de récupération**  
\[\tau = \frac{Q_p}{Q_f} \times 100\]

📐 **Formule 5.03 — Pression transmembranaire**  
\[PTM = \frac{P_f + P_c}{2} - P_p\]

📐 **Formule 5.04 — Facteur de concentration**  
\[CF = \frac{1}{1-\tau}\]

📐 **Formule 5.11 — Taux de rejet ionique**  
\[R = \left(1-\frac{C_p}{C_f}\right)\times 100\]

⚠️ Un rejet ionique dégradé avec PTM stable oriente plus souvent vers un défaut d’intégrité, un joint torique défectueux, une oxydation de polyamide ou un bypass interne qu’un colmatage classique.

### 5.1.3 Vocabulaire clé

| Terme | Définition | Unité |
|---|---|---|
| Perméat | Eau produite après membrane | m³/h |
| Concentrat | Rétentat enrichi en solutés | m³/h |
| MWCO | Masse molaire de coupure | Da |
| Lp | Perméabilité hydraulique | LMH/bar |
| Polarisation de concentration | Enrichissement local de solutés à la surface | - |
| Biofouling | Colmatage biologique par biofilm | - |
| Recovery | Fraction convertie en perméat | % |
| Baseline | Valeur de référence après mise en service/CIP | - |

---

## 5.2 Critères de choix par application

### 5.2.1 Tableau de sélection par usage

| Application | Procédé recommandé | Paramètre de choix | Performance attendue |
|---|---|---|---|
| Eau potable turbide | MF / UF | Turbidité, protozoaires | NTU < 0,1 |
| Eau potable avec NOM | UF + coagulation ou NF | COT, THMFP | Réduction COT 20–60 % |
| Adoucissement partiel | NF | TH, sulfates | Réduction TH 70–90 % |
| Dessalement eau saumâtre | OI BW | TDS 1 000–10 000 mg/L | TDS perméat < 500 mg/L |
| Dessalement eau de mer | OI SW | TDS ~35 000 mg/L | TDS perméat < 200 mg/L |
| REUSE industriel | UF + OI | MES, microbiologie, sels | Eau stable process |
| Effluents PFAS | NF/OI + traitement concentrat | PFAS dissous | Barrière complémentaire |
| Agroalimentaire | MF/UF/NF | Graisses, protéines, DCO | Séparation / valorisation |
| Pharmaceutique | UF + OI + polissage | TOC, conductivité | Eau de haute pureté |
| Microélectronique | OI + EDI + polissage | Silice, sodium, bore | UPW |

### 5.2.2 Arbre de décision — Choix du type de membrane

```mermaid
flowchart TD
A[Besoin de membrane] --> B{Objectif principal}
B -->|Clarification| C[MF ou UF]
B -->|Réduction NOM / dureté| D[NF]
B -->|Dessalement| E[OI]
B -->|Micropolluants / PFAS| F[NF ou OI + traitement concentrat]
B -->|Réutilisation industrielle| G[UF + OI]
```

---

## 5.3 Prétraitements spécifiques pour membranes (SDI, particules, colloïdes, organique)

### 5.3.1 SDI — Silt Density Index

📐 **Formule 5.05 — SDI15**  
\[SDI_{15} = \left(1-\frac{t_i}{t_f}\right)\times\frac{100}{15}\]

| SDI | Interprétation | Action |
|---|---|---|
| < 1 | Excellente qualité | Aucune |
| 1–3 | Bonne qualité | Surveillance |
| 3–5 | Acceptable limite | Renforcer filtration |
| > 5 | Inacceptable pour OI | Corriger prétraitement |

### 5.3.2 Chaînes de prétraitement par type d’eau

| Eau source | Prétraitement recommandé | SDI cible | Commentaire |
|---|---|---:|---|
| Eau souterraine propre | Cartouche 5 µm | < 2 | Vérifier Fe/Mn |
| Eau de surface | Coag-floc + filtration + cartouche | < 3 | Contrôle turbidité |
| Eau chargée en algues | Coagulation + UF | < 2 | Réduire EPS |
| Eau de mer | DAF + UF + cartouche | < 3 | Biofouling à surveiller |
| Effluent tertiaire | Filtration tertiaire + UF | < 3 | REUSE OI |
| Industriel chargé | DAF + UF + ajustement chimique | < 2 | Graisses et colloïdes |

### 5.3.3 Ajustement chimique pré-membranaire

| Paramètre | Problème | Réactif / action | Cible |
|---|---|---|---|
| pH élevé | Scaling CaCO₃ | HCl ou H₂SO₄ | 6,5–7,0 |
| Chlore libre | Oxydation polyamide | SBS | 0 mg/L |
| Fe/Mn | Oxydes métalliques | Oxydation + filtration | Fe < 0,05 mg/L |
| Organique biodégradable | Biofouling | Coagulation / CAP | COT réduit |
| Silice | Entartrage | Antitartre spécifique | sous seuil critique |

🛡️ **Sécurité — SBS et acides**  
Ne jamais mélanger directement métabisulfite et acide concentré. Risque de dégagement de SO₂ et d’exposition inhalatoire.

🔧 **FICHE TERRAIN 5-T1 — Prétraitement défaillant (SDI hors seuil)**

- **Symptômes** : SDI > 5, colmatage rapide, cycles CIP rapprochés.
- **Diagnostic** : vérifier NTU, filtres cartouches, coagulant/polymère, COT/EPS, Fe/Mn/silice.
- **Actions** : renforcer clarification, vérifier rétrolavages UF, revoir dose coagulant, ajouter étape UF si nécessaire.
- **⚠️ Piège terrain** : un SDI correct n’exclut pas un biofouling organique.
- **📊 Référence** : objectif SDI < 3 avant OI/NF.

🔧 **FICHE TERRAIN 5-T1b — Protocole terrain SDI**

1. Utiliser une membrane SDI neuve à 0,45 µm.  
2. Stabiliser la pression à 2,1 bar.  
3. Chronométrer 500 mL au temps initial puis après 15 min.  
4. Réaliser deux essais.  
5. Si dispersion > 10 %, suspecter bulles, défaut de pression ou température instable.

---

## 5.4 Dimensionnement de base et points de consigne

### 5.4.1 Dimensionnement UF/MF

📊 **Exemple chiffré — UF 500 m³/h**

| Paramètre | Valeur |
|---|---:|
| Débit cible | 500 m³/h |
| Flux net retenu | 44,4 LMH |
| Surface totale | 11 261 m² |
| Modules 80 m² | 150 modules |

📐 **Formule 5.13 — Débit spécifique de backwash**  
\[J_{BW} = \frac{Q_{BW}}{A}\]

### 5.4.2 Dimensionnement OI/NF

| Paramètre | NF | OI BW | OI SW |
|---|---:|---:|---:|
| Flux nominal | 18–25 LMH | 18–22 LMH | 12–16 LMH |
| Pression | 5–15 bar | 10–20 bar | 55–70 bar |
| Énergie | 0,3–1,0 kWh/m³ | 0,5–1,5 kWh/m³ | 2,5–4,5 kWh/m³ |

### 5.4.3 Points de consigne recommandés

| Paramètre | UF | NF | OI BW | OI SW |
|---|---:|---:|---:|---:|
| PTM nominale | 0,3–0,8 | 4–8 | 10–16 | 55–65 |
| PTM alarme CIP | 1,5 | 12 | 20 | 70 |
| Jn dérive CIP | 15 % | 10 % | 10 % | 10 % |

🔧 **FICHE TERRAIN 5-T2 — Vérification rapide PTM / Flux / Rejet**

1. Relever température, pressions, conductivité et débits.  
2. Normaliser PTM et flux à 20 °C.  
3. Comparer à la baseline post-CIP.  
4. Si PTMn > 15 % ou Jn < -10 %, déclencher diagnostic colmatage.  
5. Si le rejet salin dérive, contrôler joints, chlore libre et conductivité inter-étage.

---

## 5.5 Colmatage : types, diagnostics, stratégies anti-colmatage

### 5.5.1 Typologie des colmatages

| Type | Cause dominante | Symptôme clé | Réponse CIP |
|---|---|---|---|
| Particulaire | MES, colloïdes | PTM rapide | Faible / rinçage |
| Organique | NOM, humiques, EPS | Baisse Jn progressive | Alcalin |
| Biofouling | Biofilm | ΔP étage 1–2, ATP + | Alcalin oxydant si compatible |
| Scaling | CaCO₃, CaSO₄, BaSO₄, silice | PTM fin de train | Acide / spécifique |
| Oxyde métallique | Fe, Mn, Al | Dépôts bruns | Acide / chélatant |

### 5.5.2 Diagnostic différentiel

| Indicateur | Particulaire | Organique | Biofouling | Scaling |
|---|---|---|---|---|
| PTM rapide | Oui | Non | Parfois | Fin de train |
| ATP positif | Non | Non | Oui | Non |
| Réponse acide | Faible | Faible | Faible | Bonne |
| Réponse alcaline | Faible | Bonne | Bonne | Faible |

📐 **Formule 5.06 — PTM normalisée**  
\[PTM_n = PTM_{op}\times\frac{\mu_{20}}{\mu_T}\]

📐 **Formule 5.07 — Flux normalisé**  
\[J_n = J_{op}\times\frac{\mu_T}{\mu_{20}}\]

📐 **Formule 5.10 — Perméabilité hydraulique**  
\[L_p = \frac{J}{PTM}\]

### 5.5.3 Stratégies anti-colmatage

- Optimiser le prétraitement et maintenir SDI < 3.
- Vérifier régulièrement le point d’injection de l’anti-scalant.
- Ajuster pH alimentation et récupération selon la saturation du concentrat.
- Contrôler ATP ou indicateurs biofilm si dérive répétée.
- Déclencher CEB/CIP sur critères normalisés et non sur simple ressenti d’exploitation.

🔧 **FICHE TERRAIN 5-T3 — Diagnostic biofouling**

- **Symptômes** : hausse progressive ΔP étage 1–2, odeur, ATP élevé.
- **Diagnostic** : mesurer ATP, contrôler chlore résiduel avant déchloration, vérifier stagnations, contrôler COT biodégradable.
- **Actions** : choc amont compatible, nettoyage alcalin oxydant si membrane compatible, rinçage d’arrêt au perméat, revoir consignes de conservation.
- **⚠️ Piège terrain** : un CIP acide répété sur biofouling retarde la résolution.

🔧 **FICHE TERRAIN 5-T3b — Diagnostic scaling silice / sulfates**

- **Symptômes** : hausse PTM fin de train, CIP acide peu efficace, IS silice élevé.
- **Actions** : baisser τ, vérifier température, revoir antitartre spécifique, recalculer saturation du concentrat.
- **⚠️ Piège terrain** : la silice peut ne pas répondre à un CIP acide standard.

🔧 **FICHE TERRAIN 5-T3c — Dégradation oxydative polyamide**

- **Symptômes** : perte de rejet sel, PTM peu modifiée, conductivité perméat en hausse.
- **Diagnostic** : mesurer chlore libre avant membrane, vérifier pompe SBS, contrôler ORP, historique d’arrêt/redémarrage.
- **Actions** : isoler le train, confirmer le rejet ionique, remplacer les éléments atteints, sécuriser la déchloration.
- **⚠️ Piège terrain** : un défaut SBS intermittent peut endommager la membrane sans alarme évidente.

---

## 5.6 Nettoyages chimiques (CIP) : familles de réactifs, séquences type

### 5.6.1 Familles de réactifs CIP

| Famille | Réactif | Cible | pH | Température |
|---|---|---|---|---|
| Alcalin | NaOH | Organiques | 11–12 | 30–35 °C |
| Alcalin oxydant | NaOH + NaOCl | Biofilm sévère | 11–12 | 25–30 °C |
| Acide minéral | HCl | Carbonates | 1,5–2 | 25 °C |
| Acide organique | Citrique | Carbonates / Fe | 2–4 | 30–35 °C |
| Chélatant | EDTA | Métaux | 4–10 | 25–35 °C |
| Enzymatique | Protéase / lipase | Industrie agro | 7–9 | 35–40 °C |
| Détergent | SDS | Huiles / graisses | 11–12 | 30–35 °C |

🛡️ **Sécurité CIP**  
Incompatibilité absolue entre NaOCl et acide. Risque de dégagement de chlore gazeux.

### 5.6.2 Séquence CIP standard OI/NF

1. Rinçage au perméat.  
2. Circulation alcaline.  
3. Trempage.  
4. Rinçage intermédiaire.  
5. Circulation acide.  
6. Rinçage final et remise en service progressive.

📐 **Formule 5.12 — Rendement CIP**  
\[\eta_{CIP} = \frac{J_{après\,CIP}-J_{avant\,CIP}}{J_{baseline}-J_{avant\,CIP}}\times 100\]

### 5.6.3 Arbre de décision — Choix du CIP

```mermaid
flowchart TD
A[Dégradation membrane] --> B{Symptôme dominant}
B -->|PTM fin de train| C[CIP acide]
B -->|ΔP étage 1-2 / ATP +| D[CIP alcalin oxydant]
B -->|Jn baisse sans ATP| E[CIP alcalin]
C --> F{Amélioration > 80 % ?}
D --> F
E --> F
F -->|Oui| G[Retour exploitation]
F -->|Non| H[Diagnostic avancé / autopsie membrane]
```

🔧 **FICHE TERRAIN 5-T4 — Protocole CIP OI**

1. Isoler le train et vidanger partiellement.  
2. Préparer la solution avec eau perméat.  
3. Vérifier compatibilité membrane / réactif / T°.  
4. Circuler à faible pression et recirculation complète.  
5. Tremper puis rincer jusqu’à pH et conductivité conformes.  
6. Refaire baseline flux / rejet / PTM.

🔧 **FICHE TERRAIN 5-T4b — Vérification du rendement CIP**

- **Critère cible** : 
  - ηCIP > 80 % : nettoyage satisfaisant ;
  - 50–80 % : causes mixtes ;
  - < 50 % : mauvaise chimie, incompatibilité ou membrane dégradée.
- **Action** : comparer par type de colmatage avant de répéter le CIP.

---

## 5.7 Gestion des concentrats (dont cas PFAS et sels)

### 5.7.1 Caractéristiques du concentrat

📐 **Formule 5.09 — Concentration du concentrat**  
\[C_c = \frac{C_f}{1-\tau}\]

📐 **Formule 5.14 — Charge massique PFAS dans le concentrat**  
\[\dot m_{PFAS} = Q_c \times C_{PFAS,c}\]

### 5.7.2 Filières de gestion

| Option | Avantages | Limites |
|---|---|---|
| Rejet milieu | Simple | Autorisation, dilution |
| Raccordement STEP | Traçable | Salinité, inhibition possible |
| Irrigation | Valorisation | Restrictions agronomiques |
| Évaporation | Réduction volume | Foncier / énergie |
| EVMD + cristallisation | Near-ZLD / ZLD | Coût élevé |
| Filière spécifique PFAS | Maîtrise polluants | Déchets secondaires |

### 5.7.3 Cas PFAS

Les PFAS se concentrent dans le concentrat avec un facteur voisin du facteur de concentration hydraulique. Une OI à 75 % de récupération peut conduire à un concentrat environ 4 fois plus chargé que l’alimentation.

🔗 Partie 8.2 pour la typologie PFAS et les médias adsorbants.  
🔗 Partie 11.5 pour la gestion des résidus PFAS.  
🔗 Partie 9.5 pour les schémas near-ZLD / ZLD.

🔧 **FICHE TERRAIN 5-T5 — Contrôle LSI et silice concentrat**

- **Actions** : calculer CF, recalculer LSI et IS silice, vérifier dosage anti-scalant, réduire τ si nécessaire.

🔧 **FICHE TERRAIN 5-T5b — PFAS concentrat : conduite à tenir**

1. Identifier le niveau PFAS alimentation et concentrat.  
2. Éviter toute dilution opportuniste non tracée.  
3. Orienter vers résine / charbon / destruction externe selon niveau.  
4. Sécuriser stockage et traçabilité déchets.

🔧 **FICHE TERRAIN 5-T5c — Concentrat salin incompatible rejet**

- **Symptômes** : conductivité ou chlorures incompatibles avec rejet direct.
- **Diagnostic** : comparer charge saline, débit, fenêtre réglementaire locale et dilution disponible.
- **Actions** : réduire récupération, dériver vers filière dédiée, étudier évaporation ou concentration complémentaire.
- **⚠️ Piège terrain** : un volume faible ne signifie pas un impact faible si la charge est élevée.

### 5.7.4 Arbre de décision — Gestion du concentrat

```mermaid
flowchart TD
A[Concentrat membrane] --> B{Pollution dominante}
B -->|Salinité élevée| C[Evaporation / near-ZLD / ZLD]
B -->|PFAS| D[Filière dédiée + traçabilité déchets]
B -->|Charge minérale modérée| E[Raccordement STEP ou rejet autorisé]
B -->|Valorisation possible| F[Réutilisation encadrée]
```

---

## 5.8 Fiches terrain : alarmes typiques, actions correctives, bonnes pratiques

### Tableau « Que faire si… » — Diagnostic membranes enrichi

| Problème | Paramètre à vérifier | Normal | Alerte | Critique | Action |
|---|---|---|---|---|---|
| PTMn élevée | PTMn | < 10 % | 10–15 % | > 15 % | CEB/CIP |
| Jn en baisse | Jn | < 8 % | 8–15 % | > 15 % | CIP |
| Conductivité perméat haute | µS/cm | < 50 | 50–80 | > 80 | Intégrité |
| SDI trop élevé | SDI | < 3 | 3–5 | > 5 | Prétraitement |
| ATP élevé | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | Anti-biofouling |
| LSI concentrat | indice | -0,3 à +0,3 | ±0,3–0,5 | > +0,5 | Antitartre |
| IS silice | % sat. | < 70 | 70–80 | > 80 | Réduire τ |
| PDT UF | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Test bulle / fuite |
| Chlore libre avant OI | mg/L | 0 | 0–0,05 | > 0,05 | Vérif. SBS |
| Débit concentrat anormal | m³/h | nominal | ±10 % | ±15 % | Contrôle vanne |
| Rejet PFAS concentrat | µg/L | tracé | alerte | critique | Filière dédiée |
| Taux de rejet ionique | % | baseline | -2 pts | -5 pts | Test intégrité |

🔧 **FICHE TERRAIN 5-T6 — Perte de rejet sel sur OI**

- **Diagnostic** : joints toriques, chlore libre, élément endommagé, bypass interne, conductivité inter-étage.
- **Actions** : remplacer joint ou élément, sécuriser SBS, contrôler remise en service.

🔧 **FICHE TERRAIN 5-T7 — Test d’intégrité UF (PDT)**

1. Stabiliser le module après filtration.  
2. Pressuriser côté perméat.  
3. Mesurer la décroissance sur 5 min.  
4. Comparer à la valeur constructeur.  
5. Isoler le module en défaut puis confirmer localement.

🔧 **FICHE TERRAIN 5-T8 — Contrôle rapide rejet ionique OI**

1. Mesurer conductivité alimentation, perméat et concentrat à température stable.  
2. Calculer le taux de rejet R.  
3. Comparer à la baseline du train et de l’élément.  
4. Si chute > 5 points, réaliser contrôle par étage puis par pressure vessel.  
5. Vérifier exposition oxydante avant conclusion.

---

## 5.9 Exemples SAUR/NSI

### 📊 Exemple SAUR 5.1 — Optimisation récupération OI eau saumâtre

Cas maintenu de la REV1. Gain obtenu par ajustement de l’anti-scalant et pilotage de la récupération.

### 📊 Exemple SAUR 5.2 — Transition MF → UF eau potable avec algues

Cas maintenu de la REV1. Réduction turbidité et amélioration de la maîtrise des cyanotoxines.

### 📊 Exemple SAUR 5.3 — REUSE industriel avec UF + OI

| Paramètre | Avant | Après |
|---|---:|---:|
| Achat eau réseau | 100 | 45 |
| REUSE interne | 0 | 55 |
| Conductivité eau réutilisée | instable | stable process |

**Leçon apprise** : la stabilité du prétraitement conditionne davantage la performance que la membrane elle-même.

### 📊 Exemple SAUR 5.4 — Colmatage silice sur concentrat élevé

Contexte : montée de PTM fin de train malgré CIP acides peu efficaces.  
Solution : réduction de τ, recalcul IS silice, ajout dispersant adapté, baisse température process.

### 📊 Exemple SAUR 5.5 — Concentrat PFAS sous contrainte réglementaire

Contexte : alimentation faiblement impactée mais concentrat incompatible avec rejet direct.  
Solution : traitement dédié du concentrat et filière externe tracée pour médias usés.

### 📊 Exemple SAUR 5.6 — UF de sécurisation REUSE tertiaire

Contexte : réutilisation d’un effluent tertiaire clarifié pour lavage industriel avec dérives microbiologiques saisonnières.  
Solution retenue : ajout UF en barrière avant stockage tampon, pilotage sur turbidité et intégrité.  
Résultat : amélioration de la stabilité sanitaire et réduction des arrêts process.

---

## 5.10 Éco-conception et efficacité énergétique

| Levier | Effet attendu |
|---|---|
| Pilotage flux à température réelle | Baisse des dérives et CIP inutiles |
| Optimisation récupération | Réduction du volume de rejet |
| ERD sur OI SW | Forte baisse kWh/m³ |
| Réduction CEB/CIP inutiles | Moins de réactifs et d’effluents |
| Couplage multi-barrières raisonné | Limitation du surdimensionnement |

---

## Synthèse KPI membranes

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| Flux normalisé Jn | % | < 8 | 8–15 | > 15 | CIP |
| PTM normalisée | % | < 10 | 10–15 | > 15 | CIP urgent |
| SDI | - | < 3 | 3–5 | > 5 | Prétraitement |
| Récupération | % | 70–85 | 60–70 | < 60 | Diagnostic |
| Conductivité perméat | µS/cm | < 50 | 50–80 | > 80 | Intégrité |
| LSI concentrat | - | -0,3 à +0,3 | ±0,3–0,5 | > +0,5 | Antitartre |
| IS silice | % | < 70 | 70–80 | > 80 | Réduire τ |
| PDT | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Test bulle |
| ATP | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | CIP bio |
| Fréquence CIP | mois | > 1 | 0,5–1 | < 0,5 | Audit process |
| Chlore libre | mg/L | 0 | 0–0,05 | > 0,05 | Vérif. SBS |
| Rejet PFAS concentrat | conformité | conforme | vigilance | non conforme | Filière dédiée |

---

## Checklist de validation finale

- [x] Formules principales structurées et indexées.
- [x] Fiches terrain enrichies et protocoles intégrés.
- [x] Tableau « Que faire si… » élargi.
- [x] Sécurité renforcée : SBS, CIP, réactifs incompatibles.
- [x] Exemples complémentaires ajoutés.
- [x] Journal des révisions mis à jour.
- [x] Cohérence renforcée avec les Parties 3, 6, 8, 9 et 11.

---

## Glossaire intégré — Partie 5

| Terme | Définition |
|---|---|
| BW | Backwash / rétrolavage |
| CEB | Chemically Enhanced Backwash |
| CIP | Clean In Place |
| CF | Facteur de concentration |
| ERD | Energy Recovery Device |
| IS | Indice de saturation |
| Jn | Flux normalisé |
| LMH | Litres par m² et par heure |
| Lp | Perméabilité hydraulique |
| MF | Microfiltration |
| MWCO | Molecular Weight Cut-Off |
| NF | Nanofiltration |
| OI | Osmose inverse |
| PDT | Pressure Decay Test |
| PTM | Pression transmembranaire |
| PTMn | PTM normalisée |
| R | Taux de rejet |
| SBS | Sodium bisulfite / métabisulfite |
| τ | Taux de récupération |
| ZLD | Zero Liquid Discharge |

---

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale |
| REV2 | 21/05/2026 | Anthony Palairet | Intégration protocoles, fiches, exemples, arbre CIP, KPI enrichis |
| REV3 | 21/05/2026 | Anthony Palairet | Renforcement protocoles, nouvelles fiches, arbres complémentaires, exemples additionnels, cohérence inter-parties |

---

## Tableau réglementaire membranes et qualité des eaux

| Domaine | Texte | Paramètres clés |
|---|---|---|
| Eau potable UE | Directive (UE) 2020/2184 | PFAS, microbiologie, sous-produits |
| Eau potable UE révisée | Directive déléguée/complémentaire 2024 | renforcement PFAS |
| REUT UE | Règlement (UE) 2020/741 | Qualités A–D |
| REUT France | Décret 2022-336 + Arrêté 28/12/2023 | usages et critères |
| Rejets ICPE | Arrêté du 02/02/1998 | rejet concentrats |
| OMS | Guidelines 2022 | qualité eau potable, PFAS |
| Membranes | Référentiels constructeurs / normes applicables | intégrité, performance |
| Déchets PFAS / médias usés | 🔗 Partie 11.5 | traçabilité et filières |

