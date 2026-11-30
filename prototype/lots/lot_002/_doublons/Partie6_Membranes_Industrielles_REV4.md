# Partie 6 — Dossier membranes industrielles (extrait)

**REV4 — Document de référence opérationnelle SAUR/NSI**  
Généré le 21/05/2026  
Auteur : Anthony Palairet  
Contributeurs : à compléter

> Cet extrait constitue le **volet industriel** de la Partie 6 globale. Les sections **6.1 à 6.4** sont réservées aux membranes industrielles (MF, UF, NF, OI). Les sections **6.5 et suivantes** sont réservées au futur fichier **AEP / réseaux**.

---

## Légende des niveaux de lecture

| Icône | Signification |
|------|----------------|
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

## Nouveautés REV4

- Renumérotation complète du dossier membranes pour intégration directe dans la **Partie 6 globale**.
- Conversion de l’ancienne structure **5.1 à 5.10** vers une structure **6.1 à 6.4**.
- Conservation du contenu technique REV3 : formules, protocoles, fiches terrain, arbres de décision, KPI, exemples SAUR/NSI, sécurité et réglementation.
- Réorientation éditoriale explicite vers le **périmètre industriel**, avec réserve des sections **6.5+** pour le futur volet **AEP / réseaux**.
- Mise à jour des renvois croisés internes en cohérence avec l’architecture globale de l’ouvrage.

---

## Résumé exécutif — 12 formules clés, 8 KPI critiques

### Formules indispensables

| Formule | Intitulé | Section |
|---------|----------|---------|
| 6.01 | Flux perméat | 6.1 |
| 6.02 | Taux de récupération | 6.1 |
| 6.03 | Pression transmembranaire (PTM) | 6.1 |
| 6.04 | Facteur de concentration | 6.1 |
| 6.05 | SDI15 | 6.3 |
| 6.06 | PTM normalisée | 6.4 |
| 6.07 | Flux normalisé | 6.4 |
| 6.08 | Dose anti-scalant | 6.4 |
| 6.09 | Concentration du concentrat | 6.4 |
| 6.10 | Perméabilité hydraulique | 6.4 |
| 6.11 | Taux de rejet ionique | 6.1 |
| 6.12 | Rendement CIP | 6.4 |

### KPI critiques SAUR/NSI

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Flux normalisé Jn dérive | % | < 8 | 8–15 | > 15 | CIP / audit colmatage |
| PTM normalisée dérive | % | < 10 | 10–15 | > 15 | Contrôle colmatage / CIP |
| SDI alimentation OI | - | < 3 | 3–5 | > 5 | Renforcer prétraitement |
| Conductivité perméat OI | µS/cm | < 50 | 50–80 | > 80 | Test intégrité / rejet ionique |
| ATP surface membrane | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | Traitement biofouling |
| LSI concentrat | - | -0,3 à +0,3 | ±0,3 à 0,5 | > +0,5 | Ajuster récupération / antitartre |
| IS silice saturation | % | < 70 | 70–80 | > 80 | Réduire récupération / abaisser T |
| PDT UF | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Localiser fuite |

---

## Index des formules

| N° | Formule | Intitulé | Section |
|----|---------|----------|---------|
| 6.01 | \(J = Q_p / A\) | Flux perméat | 6.1 |
| 6.02 | \(\tau = Q_p / Q_f \times 100\) | Taux de récupération | 6.1 |
| 6.03 | \(PTM = (P_f + P_c)/2 - P_p\) | Pression transmembranaire | 6.1 |
| 6.04 | \(CF = 1 / (1-\tau)\) | Facteur de concentration | 6.1 |
| 6.05 | \(SDI_{15} = (1 - t_i/t_f) \times 100 / 15\) | Silt Density Index | 6.3 |
| 6.06 | \(PTM_n = PTM \times 20/T\) | PTM normalisée | 6.4 |
| 6.07 | \(J_n = J \times T/20\) | Flux normalisé | 6.4 |
| 6.08 | \(m_{AS} = Q \times C_{AS} / 10^6\) | Dose anti-scalant | 6.4 |
| 6.09 | \(C_c = C_f / (1-\tau)\) | Concentration du concentrat | 6.4 |
| 6.10 | \(L_p = J / PTM\) | Perméabilité hydraulique | 6.4 |
| 6.11 | \(R = (1 - C_p/C_f) \times 100\) | Taux de rejet ionique | 6.1 |
| 6.12 | \(CIP = (J_{après} - J_{avant}) / (J_{ref} - J_{avant}) \times 100\) | Rendement CIP | 6.4 |
| 6.13 | \(J_{BW} = Q_{BW}/A\) | Débit spécifique de backwash | 6.4 |
| 6.14 | \(m_{PFAS} = Q_c \times C_{PFAS,c}\) | Charge PFAS concentrat | 6.4 |

---

## 6.1 Principes et définitions des procédés membranaires

### 6.1.1 Classification des procédés membranaires

| Procédé | Taille de pores / coupure | Pression typique | Mécanisme dominant | Principaux rétentats |
|---------|---------------------------|------------------|--------------------|----------------------|
| MF | 0,1 à 10 µm | 0,1–2 bar | Tamisage | MES, bactéries, protozoaires |
| UF | 0,001 à 0,1 µm | 1–5 bar | Exclusion stérique | Virus, colloïdes, macromolécules |
| NF | ~0,001 µm | 5–15 bar | Exclusion de charge / diffusion | Ions divalents, NOM, certains pesticides |
| OI | < 0,001 µm | 15–80 bar | Solution-diffusion | Sels, PFAS, micropolluants dissous |

🔗 Partie 3.3.4 pour les bilans membranaires détaillés.  
🔗 Partie 8.2 pour les PFAS et les combinaisons multi-barrières.  
🔗 Partie 9.5 pour les logiques near-ZLD et ZLD.

### 6.1.2 Formules fondamentales

📐 **Formule 6.01 — Flux perméat**  
\(J = Q_p / A\)

📐 **Formule 6.02 — Taux de récupération**  
\(\tau = Q_p / Q_f \times 100\)

📐 **Formule 6.03 — Pression transmembranaire**  
\(PTM = (P_f + P_c)/2 - P_p\)

📐 **Formule 6.04 — Facteur de concentration**  
\(CF = 1 / (1-\tau)\)

📐 **Formule 6.11 — Taux de rejet ionique**  
\(R = (1 - C_p/C_f) \times 100\)

Un rejet ionique dégradé avec PTM stable oriente plus souvent vers un défaut d’intégrité, un joint torique défectueux, une oxydation de polyamide ou un bypass interne qu’un colmatage classique.

### 6.1.3 Vocabulaire clé

| Terme | Définition | Unité |
|------|------------|-------|
| Perméat | Eau produite après membrane | m³/h |
| Concentrat | Rétentat enrichi en solutés | m³/h |
| MWCO | Masse molaire de coupure | Da |
| Lp | Perméabilité hydraulique | LMH/bar |
| Polarisation de concentration | Enrichissement local de solutés à la surface | - |
| Biofouling | Colmatage biologique par biofilm | - |
| Recovery | Fraction convertie en perméat | % |
| Baseline | Valeur de référence après mise en service / CIP | - |

---

## 6.2 Critères de choix par application

### 6.2.1 Tableau de sélection par usage industriel

| Application | Procédé recommandé | Paramètre de choix | Performance attendue |
|------------|--------------------|--------------------|----------------------|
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

### 6.2.2 Arbre de décision — Choix du type de membrane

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

## 6.3 Prétraitements et sécurisation amont

### 6.3.1 SDI — Silt Density Index

📐 **Formule 6.05 — SDI15**  
\(SDI_{15} = (1 - t_i/t_f) \times 100 / 15\)

| SDI | Interprétation | Action |
|-----|----------------|--------|
| < 1 | Excellente qualité | Aucune |
| 1–3 | Bonne qualité | Surveillance |
| 3–5 | Acceptable limite | Renforcer filtration |
| > 5 | Inacceptable pour OI | Corriger prétraitement |

### 6.3.2 Chaînes de prétraitement par type d’eau

| Eau source | Prétraitement recommandé | SDI cible | Commentaire |
|------------|--------------------------|-----------|-------------|
| Eau souterraine propre | Cartouche 5 µm | 2 | Vérifier Fe/Mn |
| Eau de surface | Coag-floc + filtration + cartouche | 3 | Contrôle turbidité |
| Eau chargée en algues | Coagulation + UF | 2 | Réduire EPS |
| Eau de mer | DAF + UF + cartouche | 3 | Biofouling à surveiller |
| Effluent tertiaire | Filtration tertiaire + UF | 3 | REUSE OI |
| Industriel chargé | DAF + UF + ajustement chimique | 2 | Graisses et colloïdes |

### 6.3.3 Ajustement chimique pré-membranaire

| Paramètre | Problème | Réactif / action | Cible |
|----------|----------|------------------|-------|
| pH élevé | Scaling CaCO₃ | HCl ou H₂SO₄ | 6,5–7,0 |
| Chlore libre | Oxydation polyamide | SBS | 0 mg/L |
| Fe/Mn | Oxydes métalliques | Oxydation + filtration | Fe < 0,05 mg/L |
| Organique biodégradable | Biofouling | Coagulation / CAP | COT réduit |
| Silice | Entartrage | Antitartre spécifique | Sous seuil critique |

🛡️ **Sécurité SBS et acides**  
Ne jamais mélanger directement métabisulfite et acide concentré. Risque de dégagement de SO₂ et d’exposition inhalatoire.

### 🟢 Fiche terrain 6-T1 — Prétraitement défaillant, SDI hors seuil

- **Symptômes** : SDI > 5, colmatage rapide, cycles CIP rapprochés.
- **Diagnostic** : vérifier NTU, filtres cartouches, coagulant/polymère, COT/EPS, Fe/Mn/silice.
- **Actions** : renforcer clarification, vérifier rétrolavages UF, revoir dose coagulant, ajouter étape UF si nécessaire.
- **⚠️ Piège terrain** : un SDI correct n’exclut pas un biofouling organique.
- **📊 Référence** : objectif SDI < 3 avant OI/NF.

### 🟢 Fiche terrain 6-T1b — Protocole terrain SDI

1. Utiliser une membrane SDI neuve 0,45 µm.  
2. Stabiliser la pression à 2,1 bar.  
3. Chronométrer 500 mL au temps initial puis après 15 min.  
4. Réaliser deux essais.  
5. Si dispersion > 10 %, suspecter bulles, défaut de pression ou température instable.

---

## 6.4 Dimensionnement, exploitation, colmatage, CIP et concentrats

### 6.4.1 Dimensionnement UF/MF

| Paramètre | Valeur |
|----------|--------|
| Débit cible | 500 m³/h |
| Flux net retenu | 44,4 LMH |
| Surface totale | 11 261 m² |
| Modules 80 m² | 150 modules |

📐 **Formule 6.13 — Débit spécifique de backwash**  
\(J_{BW} = Q_{BW}/A\)

📊 **Exemple chiffré UF 500 m³/h** : le dimensionnement doit intégrer la perte de disponibilité liée aux séquences backwash/CEB et la marge hiver/été sur viscosité.

### 6.4.2 Dimensionnement OI/NF

| Paramètre | NF | OI BW | OI SW |
|----------|----|-------|-------|
| Flux nominal | 18–25 LMH | 18–22 LMH | 12–16 LMH |
| Pression | 5–15 bar | 10–20 bar | 55–70 bar |
| Énergie | 0,3–1,0 kWh/m³ | 0,5–1,5 kWh/m³ | 2,5–4,5 kWh/m³ |

### 6.4.3 Points de consigne recommandés

| Paramètre | UF | NF | OI BW | OI SW |
|----------|----|----|-------|-------|
| PTM nominale | 0,3–0,8 | 4–8 | 10–16 | 55–65 |
| PTM alarme CIP | 1,5 | 12 | 20 | 70 |
| Jn dérive CIP | 15 % | 10 % | 10 % | 10 % |

### 🟢 Fiche terrain 6-T2 — Vérification rapide PTM / Flux / Rejet

1. Relever température, pressions, conductivité et débits.  
2. Normaliser PTM et flux à 20 °C.  
3. Comparer à la baseline post-CIP.  
4. Si PTMn > 15 % ou Jn < -10 %, déclencher diagnostic colmatage.  
5. Si le rejet salin dérive, contrôler joints, chlore libre et conductivité inter-étage.

### 6.4.4 Colmatage — typologie, diagnostic, prévention

📐 **Formule 6.06 — PTM normalisée**  
\(PTM_n = PTM_{op} \times 20/T\)

📐 **Formule 6.07 — Flux normalisé**  
\(J_n = J_{op} \times T/20\)

📐 **Formule 6.10 — Perméabilité hydraulique**  
\(L_p = J/PTM\)

| Type | Cause dominante | Symptôme clé | Réponse CIP |
|------|-----------------|--------------|-------------|
| Particulaire | MES, colloïdes | PTM rapide | Faible rinçage |
| Organique | NOM, humiques, EPS | Baisse Jn progressive | Alcalin |
| Biofouling | Biofilm | P étage 1–2, ATP | Alcalin oxydant si compatible |
| Scaling | CaCO₃, CaSO₄, BaSO₄, silice | PTM fin de train | Acide spécifique |
| Oxyde métallique | Fe, Mn, Al | Dépôts bruns | Acide chélatant |

| Indicateur | Particulaire | Organique | Biofouling | Scaling |
|-----------|--------------|-----------|------------|---------|
| PTM rapide | Oui | Non | Parfois | Fin de train |
| ATP positif | Non | Non | Oui | Non |
| Réponse acide | Faible | Faible | Faible | Bonne |
| Réponse alcaline | Faible | Bonne | Bonne | Faible |

- Optimiser le prétraitement et maintenir SDI < 3.
- Vérifier régulièrement le point d’injection de l’anti-scalant.
- Ajuster pH alimentation et récupération selon la saturation du concentrat.
- Contrôler ATP ou indicateurs biofilm si dérive répétée.
- Déclencher CEB/CIP sur critères normalisés et non sur simple ressenti d’exploitation.

### 🟢 Fiche terrain 6-T3 — Diagnostic biofouling

- **Symptômes** : hausse progressive P étage 1–2, odeur, ATP élevé.
- **Diagnostic** : mesurer ATP, contrôler chlore résiduel avant déchloration, vérifier stagnations, contrôler COT biodégradable.
- **Actions** : choc amont compatible, nettoyage alcalin oxydant si membrane compatible, rinçage d’arrêt au perméat, revoir consignes de conservation.
- **⚠️ Piège terrain** : un CIP acide répété sur biofouling retarde la résolution.

### 🟢 Fiche terrain 6-T3b — Diagnostic scaling silice / sulfates

- **Symptômes** : hausse PTM fin de train, CIP acide peu efficace, IS silice élevé.
- **Actions** : baisser la récupération, vérifier température, revoir antitartre spécifique, recalculer saturation du concentrat.
- **⚠️ Piège terrain** : la silice peut ne pas répondre à un CIP acide standard.

### 🟢 Fiche terrain 6-T3c — Dégradation oxydative polyamide

- **Symptômes** : perte de rejet sel, PTM peu modifiée, conductivité perméat en hausse.
- **Diagnostic** : mesurer chlore libre avant membrane, vérifier pompe SBS, contrôler ORP, historique arrêt/redémarrage.
- **Actions** : isoler le train, confirmer le rejet ionique, remplacer les éléments atteints, sécuriser la déchloration.
- **⚠️ Piège terrain** : un défaut SBS intermittent peut endommager la membrane sans alarme évidente.

### 6.4.5 Nettoyages chimiques (CIP)

| Famille | Réactif | Cible | pH | Température |
|---------|---------|-------|----|-------------|
| Alcalin | NaOH | Organiques | 11–12 | 30–35 °C |
| Alcalin oxydant | NaOH + NaOCl | Biofilm sévère | 11–12 | 25–30 °C |
| Acide minéral | HCl | Carbonates | 1,5–2 | 25 °C |
| Acide organique | Citrique | Carbonates / Fe | 2–4 | 30–35 °C |
| Chélatant | EDTA | Métaux | 4–10 | 25–35 °C |
| Enzymatique | Protéase / lipase | Industrie agro | 7–9 | 35–40 °C |
| Détergent | SDS | Huiles / graisses | 11–12 | 30–35 °C |

🛡️ **Sécurité CIP**  
Incompatibilité absolue entre NaOCl et acide. Risque de dégagement de chlore gazeux.

📐 **Formule 6.12 — Rendement CIP**  
\(CIP = (J_{après,CIP} - J_{avant,CIP}) / (J_{baseline} - J_{avant,CIP}) \times 100\)

**Séquence CIP standard OI/NF**

1. Rinçage au perméat.  
2. Circulation alcaline.  
3. Trempage.  
4. Rinçage intermédiaire.  
5. Circulation acide.  
6. Rinçage final et remise en service progressive.

### 🌳 Arbre de décision — Choix du CIP

```mermaid
flowchart TD
A[Dégradation membrane] --> B{Symptôme dominant}
B -->|PTM fin de train| C[CIP acide]
B -->|P étage 1-2 + ATP| D[CIP alcalin oxydant]
B -->|Jn baisse sans ATP| E[CIP alcalin]
C --> F{Amélioration > 80 % ?}
D --> F
E --> F
F -->|Oui| G[Retour exploitation]
F -->|Non| H[Diagnostic avancé / autopsie membrane]
```

### 🟢 Fiche terrain 6-T4 — Protocole CIP OI

1. Isoler le train et vidanger partiellement.  
2. Préparer la solution avec eau perméat.  
3. Vérifier compatibilité membrane / réactif / température.  
4. Circuler à faible pression et recirculation complète.  
5. Tremper puis rincer jusqu’à pH et conductivité conformes.  
6. Refaire baseline flux / rejet / PTM.

### 🟢 Fiche terrain 6-T4b — Vérification du rendement CIP

- **Critère cible** : CIP > 80 % → nettoyage satisfaisant.  
- **Zone intermédiaire** : 50–80 % → causes mixtes.  
- **Échec** : < 50 % → mauvaise chimie, incompatibilité ou membrane dégradée.  
- **Action** : comparer par type de colmatage avant de répéter le CIP.

### 6.4.6 Gestion des concentrats, sels et PFAS

📐 **Formule 6.09 — Concentration du concentrat**  
\(C_c = C_f/(1-\tau)\)

📐 **Formule 6.14 — Charge massique PFAS dans le concentrat**  
\(m_{PFAS} = Q_c \times C_{PFAS,c}\)

| Option | Avantages | Limites |
|--------|-----------|---------|
| Rejet milieu | Simple | Autorisation, dilution |
| Raccordement STEP | Traçable | Salinité, inhibition possible |
| Irrigation | Valorisation | Restrictions agronomiques |
| Évaporation | Réduction volume | Foncier, énergie |
| EVMD / cristallisation | Near-ZLD / ZLD | Coût élevé |
| Filière spécifique PFAS | Maîtrise polluants | Déchets secondaires |

Les PFAS se concentrent dans le concentrat avec un facteur voisin du facteur de concentration hydraulique. Une OI à 75 % de récupération peut conduire à un concentrat environ 4 fois plus chargé que l’alimentation.

🔗 Partie 8.2 pour la typologie PFAS et les médias adsorbants.  
🔗 Partie 11.5 pour la gestion des résidus PFAS.  
🔗 Partie 9.5 pour les schémas near-ZLD / ZLD.

### 🟢 Fiche terrain 6-T5 — Contrôle LSI et silice concentrat

- **Actions** : calculer CF, recalculer LSI et IS silice, vérifier dosage anti-scalant, réduire la récupération si nécessaire.

### 🟢 Fiche terrain 6-T5b — PFAS concentrat, conduite à tenir

1. Identifier le niveau PFAS alimentation et concentrat.  
2. Éviter toute dilution opportuniste non tracée.  
3. Orienter vers résine / charbon / destruction externe selon niveau.  
4. Sécuriser stockage et traçabilité déchets.

### 🟢 Fiche terrain 6-T5c — Concentrat salin incompatible rejet

- **Symptômes** : conductivité ou chlorures incompatibles avec rejet direct.
- **Diagnostic** : comparer charge saline, débit, fenêtre réglementaire locale et dilution disponible.
- **Actions** : réduire récupération, dévier vers filière dédiée, étudier évaporation ou concentration complémentaire.
- **⚠️ Piège terrain** : un volume faible ne signifie pas un impact faible si la charge est élevée.

### 🌳 Arbre de décision — Gestion du concentrat

```mermaid
flowchart TD
A[Concentrat membrane] --> B{Pollution dominante}
B -->|Salinité élevée| C[Évaporation / near-ZLD / ZLD]
B -->|PFAS| D[Filière dédiée + traçabilité déchets]
B -->|Charge minérale modérée| E[Raccordement STEP ou rejet autorisé]
B -->|Valorisation possible| F[Réutilisation encadrée]
```

### 6.4.7 Tableau « Que faire si… » — Diagnostic membranes enrichi

| Problème | Paramètre à vérifier | Normal | Alerte | Critique | Action |
|---------|----------------------|--------|--------|----------|--------|
| PTMn élevée | PTMn | < 10 % | 10–15 % | > 15 % | CEB/CIP |
| Jn en baisse | Jn | < 8 % | 8–15 % | > 15 % | CIP |
| Conductivité perméat haute | µS/cm | < 50 | 50–80 | > 80 | Intégrité |
| SDI trop élevé | SDI | < 3 | 3–5 | > 5 | Prétraitement |
| ATP élevé | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | Anti-biofouling |
| LSI concentrat | Indice | -0,3 à +0,3 | ±0,3 à 0,5 | > +0,5 | Antitartre |
| IS silice | % sat. | < 70 | 70–80 | > 80 | Réduire τ |
| PDT UF | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Test bulle / fuite |
| Chlore libre avant OI | mg/L | 0 | 0–0,05 | > 0,05 | Vérif. SBS |
| Débit concentrat anormal | m³/h | nominal | ±10 % | ±15 % | Contrôle vanne |
| Rejet PFAS concentrat | conformité | conforme | vigilance | non conforme | Filière dédiée |
| Taux de rejet ionique | baseline | -2 pts | -2 à -5 pts | > -5 pts | Test intégrité |

### 🟢 Fiche terrain 6-T6 — Perte de rejet sel sur OI

- **Diagnostic** : joints toriques, chlore libre, élément endommagé, bypass interne, conductivité inter-étage.
- **Actions** : remplacer joint ou élément, sécuriser SBS, contrôler remise en service.

### 🟢 Fiche terrain 6-T7 — Test d’intégrité UF (PDT)

1. Stabiliser le module après filtration.  
2. Pressuriser côté perméat.  
3. Mesurer la décroissance sur 5 min.  
4. Comparer à la valeur constructeur.  
5. Isoler le module en défaut puis confirmer localement.

### 🟢 Fiche terrain 6-T8 — Contrôle rapide rejet ionique OI

1. Mesurer conductivité alimentation, perméat et concentrat à température stable.  
2. Calculer le taux de rejet R.  
3. Comparer la baseline du train et de l’élément.  
4. Si chute > 5 points, réaliser contrôle par étage puis par pressure vessel.  
5. Vérifier exposition oxydante avant conclusion.

### 6.4.8 Exemples SAUR/NSI

#### 📊 Exemple SAUR 6.1 — Optimisation récupération OI eau saumâtre

Cas maintenu de la REV1. Gain obtenu par ajustement de l’anti-scalant et pilotage de la récupération.

#### 📊 Exemple SAUR 6.2 — Transition MF/UF eau potable avec algues

Cas maintenu de la REV1. Réduction turbidité et amélioration de la maîtrise des cyanotoxines.

#### 📊 Exemple SAUR 6.3 — REUSE industriel avec UF + OI

| Paramètre | Avant | Après |
|-----------|-------|-------|
| Achat eau réseau | 100 | 45 |
| REUSE interne | 0 | 55 |
| Conductivité eau réutilisée | instable | stable process |

**Leçon apprise** : la stabilité du prétraitement conditionne davantage la performance que la membrane elle-même.

#### 📊 Exemple SAUR 6.4 — Colmatage silice sur concentrat élevé

Contexte : montée de PTM fin de train malgré CIP acides peu efficaces.  
Solution : réduction de la récupération, recalcul IS silice, ajout dispersant adapté, baisse température process.

#### 📊 Exemple SAUR 6.5 — Concentrat PFAS sous contrainte réglementaire

Contexte : alimentation faiblement impactée mais concentrat incompatible avec rejet direct.  
Solution : traitement dédié du concentrat et filière externe tracée pour médias usés.

#### 📊 Exemple SAUR 6.6 — UF de sécurisation REUSE tertiaire

Contexte : réutilisation d’un effluent tertiaire clarifié pour lavage industriel avec dérives microbiologiques saisonnières.  
Solution retenue : ajout UF en barrière avant stockage tampon, pilotage sur turbidité et intégrité.  
Résultat : amélioration de la stabilité sanitaire et réduction des arrêts process.

### 6.4.9 Éco-conception et efficacité énergétique

| Levier | Effet attendu |
|--------|---------------|
| Pilotage flux à température réelle | Baisse des dérives et CIP inutiles |
| Optimisation récupération | Réduction du volume de rejet |
| ERD sur OI SW | Forte baisse kWh/m³ |
| Réduction CEB/CIP inutiles | Moins de réactifs et d’effluents |
| Couplage multi-barrières raisonné | Limitation du surdimensionnement |

---

## Synthèse KPI membranes

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Flux normalisé Jn | % | < 8 | 8–15 | > 15 | CIP |
| PTM normalisée | % | < 10 | 10–15 | > 15 | CIP urgent |
| SDI | - | < 3 | 3–5 | > 5 | Prétraitement |
| Récupération | % | 70–85 | 60–70 | < 60 | Diagnostic |
| Conductivité perméat | µS/cm | < 50 | 50–80 | > 80 | Intégrité |
| LSI concentrat | - | -0,3 à +0,3 | ±0,3 à 0,5 | > +0,5 | Antitartre |
| IS silice | % | < 70 | 70–80 | > 80 | Réduire τ |
| PDT | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Test bulle |
| ATP | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | CIP bio |
| Fréquence CIP | /mois | < 1 | 0,5–1 | > 0,5 | Audit process |
| Chlore libre | mg/L | 0 | 0–0,05 | > 0,05 | Vérif. SBS |
| Rejet PFAS concentrat | conformité | conforme | vigilance | non conforme | Filière dédiée |

---

## Checklist de validation finale

- [x] Formules principales restructurées et indexées.
- [x] Fiches terrain enrichies et protocoles intégrés.
- [x] Tableau « Que faire si… » élargi.
- [x] Sécurité renforcée : SBS, CIP, réactifs incompatibles.
- [x] Exemples complémentaires ajoutés.
- [x] Journal des révisions mis à jour.
- [x] Cohérence renforcée avec les Parties 3, 8, 9 et 11.
- [x] Numérotation convertie en **6.1 à 6.4** pour intégration à la Partie 6 globale.
- [x] Réservation explicite des sections **6.5+** pour le futur fichier AEP / réseaux.

---

## Glossaire intégré — Partie 6 membranes industrielles

| Terme | Définition |
|------|------------|
| BW | Backwash, rétrolavage |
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
|---------|------|--------|---------------|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale |
| REV2 | 21/05/2026 | Anthony Palairet | Intégration protocoles, fiches, exemples, arbre CIP, KPI enrichis |
| REV3 | 21/05/2026 | Anthony Palairet | Renforcement protocoles, nouvelles fiches, arbres complémentaires, exemples additionnels, cohérence inter-parties |
| REV4 | 21/05/2026 | Anthony Palairet | Renumérotation complète en Partie 6.1 à 6.4, intégration comme extrait industriel de la Partie 6 globale |

---

## Tableau réglementaire membranes et qualité des eaux

| Domaine | Texte | Paramètres clés |
|---------|-------|-----------------|
| Eau potable UE | Directive UE 2020/2184 | PFAS, microbiologie, sous-produits |
| Eau potable UE révisée | Directive déléguée / complémentaire 2024 | Renforcement PFAS |
| REUT UE | Règlement UE 2020/741 | Qualités A à D |
| REUT France | Décret 2022-336 + Arrêté 28/12/2023 | Usages et critères |
| Rejets ICPE | Arrêté du 02/02/1998 | Rejet concentrats |
| OMS | Guidelines 2022 | Qualité eau potable, PFAS |
| Membranes | Référentiels constructeurs / normes applicables | Intégrité, performance |
| Déchets PFAS / médias usés | 🔗 Partie 11.5 | Traçabilité et filières |

