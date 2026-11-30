# PARTIE 5 — DOSSIER MEMBRANES (MF, UF, NF, OI)
## Outils de conception et de calcul pour le traitement de l'eau
**REV2 — Document de référence opérationnelle SAUR/NSI**
Généré le 21/05/2026 — Auteur : Anthony Palairet

---

## 📋 LÉGENDE DES NIVEAUX DE LECTURE

| Icône | Signification |
|-------|---------------|
| 📐 | Formule validée terrain |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain opérationnelle |
| 📊 | Exemple chiffré SAUR/NSI |
| 🔗 | Renvoi croisé |
| 🟢 | Fiche terrain (encadré vert) |
| 🌳 | Arbre de décision |
| ⭐ | Priorité opérationnelle |
| 🛡️ | Consigne sécurité |
| 📜 | Référence réglementaire |

---

## 📌 NOUVEAUTÉS REV2

- ✅ Index des formules et renvois croisés renforcés.
- ✅ Ajout de protocoles terrain supplémentaires : SDI, autotest PTM/flux, intégrité UF, séquence CIP OI.
- ✅ Ajout de fiches terrain complémentaires sur biofouling, dérive conductivité, colmatage silice et diagnostic anti-scalant.
- ✅ Ajout d'un arbre de décision Mermaid pour le choix du CIP.
- ✅ Ajout d'exemples membranes supplémentaires : REUSE industriel, colmatage silice, PFAS concentrat.
- ✅ Ajout d'une synthèse KPI enrichie et d'un tableau “Que faire si…” élargi.
- ✅ Ajout d'un encadré durabilité et d'un renforcement sécurité/réglementation.

---

## 📌 RÉSUMÉ EXÉCUTIF — 10 FORMULES CLÉS & 5 KPI CRITIQUES

### 10 Formules indispensables

| N° | Formule | Unité | Section |
|----|---------|-------|---------|
| 5.01 | **Flux perméat** : J = Qp / A | L/m²/h (LMH) | §5.1 |
| 5.02 | **Taux de récupération** : τ = Qp / Qf × 100 | % | §5.1 |
| 5.03 | **PTM** : PTM = (Pf + Pc)/2 − Pp | bar | §5.1 |
| 5.04 | **Facteur de concentration** : CF = 1/(1−τ) | — | §5.1 |
| 5.05 | **SDI₁₅** : SDI = (1 − ti/tf) × 100/15 | — | §5.3 |
| 5.06 | **PTM normalisé** : PTMn = PTM × μ(20°C)/μ(T) | bar | §5.5 |
| 5.07 | **Flux normalisé** : Jn = J × μ(T)/μ(20°C) | LMH | §5.5 |
| 5.08 | **Anti-scalant** : m_as = Q × C_as × 10⁻³ | kg/j | §5.6 |
| 5.09 | **Production boues concentrat** : Cc = Cf/(1−τ) | mg/L ou g/L | §5.7 |
| 5.10 | **Perméabilité hydraulique** : Lp = J/PTM | LMH/bar | §5.5 |

### 5 KPI critiques SAUR/NSI

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Flux perméat normalisé (ΔJn) | % vs initial | < −10% | −10 à −20% | > −20% | CIP |
| ΔPTM normalisé | % vs initial | < +15% | +15 à +25% | > +25% | CIP urgent |
| SDI₁₅ alimentation RO/NF | — | < 3 | 3–5 | > 5 | Améliorer prétraitement |
| Taux de récupération | % | 70–80% | 60–70% | < 60% | Réviser système |
| Conductivité perméat (OI AEP) | µS/cm | < 50 | 50–100 | > 100 | Intégrité membranes |

---

## 📚 INDEX DES FORMULES

| Formule | Intitulé | Section |
|---------|----------|---------|
| 5.01 | Flux perméat | §5.1 |
| 5.02 | Taux de récupération | §5.1 |
| 5.03 | PTM | §5.1 |
| 5.04 | Facteur de concentration | §5.1 |
| 5.05 | SDI₁₅ | §5.3 |
| 5.06 | PTM normalisé | §5.5 |
| 5.07 | Flux normalisé | §5.5 |
| 5.08 | Dose anti-scalant | §5.6 |
| 5.09 | Concentration du concentrat | §5.7 |
| 5.10 | Perméabilité hydraulique | §5.5 |
| 5.11 | Taux de rejet ionique | §5.1 |
| 5.12 | Rendement CIP | §5.6 |

---

## §5.1 PRINCIPES ET DÉFINITIONS (MF, UF, NF, OI, FLUX, RÉCUPÉRATION, PTM)

### 5.1.1 Classification des procédés membranaires

Les procédés membranaires sont classifiés par la taille des pores, la pression d'opération et le niveau de rétention recherché.

| Procédé | Pores | Pression | Mécanisme | Rétentats |
|---------|-------|----------|-----------|-----------|
| MF (Microfiltration) | 0,1–10 µm | 0,1–2 bar | Tamisage | MES, bactéries, protozoaires |
| UF (Ultrafiltration) | 0,001–0,1 µm | 1–5 bar | Tamisage + exclusion stérique | Virus, colloïdes, macromolécules |
| NF (Nanofiltration) | ~0,001 µm | 5–15 bar | Exclusion de charge + diffusion | Ions divalents, NOM, pesticides polaires |
| OI (Osmose Inverse) | ~0,0001 µm | 15–80 bar | Diffusion solutif | Sels, ions monovalents, PFAS, micropolluants |

> 🔗 Partie 3.3.4 pour les bilans membranaires détaillés.
> 🔗 Partie 8.2 pour les PFAS et stratégies multi-barrières.

### 5.1.2 Formules fondamentales

**📐 Formule 5.01 — Flux perméat (J)**

\[
J = \frac{Q_p}{A}
\]

**📐 Formule 5.02 — Taux de récupération (τ)**

\[
\tau = \frac{Q_p}{Q_f} \times 100
\]

**📐 Formule 5.03 — Pression transmembranaire (PTM)**

\[
PTM = \frac{P_f + P_c}{2} - P_p
\]

**📐 Formule 5.04 — Facteur de concentration (CF)**

\[
CF = \frac{1}{1-\tau}
\]

**📐 Formule 5.11 — Taux de rejet ionique (R)**

\[
R = \left(1-\frac{C_p}{C_f}\right) \times 100
\]

### 5.1.3 Vocabulaire clé

| Terme | Définition | Unité |
|-------|------------|-------|
| Perméat | Eau filtrée (eau produite) | m³/h |
| Concentrat / Rétentat | Flux rejeté concentré | m³/h |
| MWCO | Masse moléculaire de coupure (UF/NF) | Da |
| Lp | Perméabilité hydraulique de la membrane | LMH/bar |
| Taux de rejet (R) | R = (1 − Cp/Cf) × 100 | % |
| Polarisation de concentration | Accumulation locale de solutés près de la surface membranaire | — |
| Biofouling | Colmatage biologique par biofilm | — |

---

## §5.2 CRITÈRES DE CHOIX PAR APPLICATION

### 5.2.1 Tableau de sélection par usage

| Application | Procédé | Paramètre de choix | Performance attendue |
|-------------|---------|-------------------|----------------------|
| Eau potable surface turbide | MF/UF | Turbidité, protozoaires | NTU < 0,1 |
| Eau potable avec NOM | UF + coagulation ou NF | COT, THMFP | Réduction COT 20–60% |
| Adoucissement partiel | NF | TH, sulfates | TH réduit 70–90% |
| Dessalement eau saumâtre | OI BW | TDS 1 000–10 000 mg/L | TDS perméat < 500 mg/L |
| Dessalement eau de mer | OI SW | TDS > 35 000 mg/L | TDS perméat < 200 mg/L |
| REUSE industriel | UF + OI | MES, microbiologie, sels | Stabilité process |
| Effluents PFAS | NF/OI + traitement concentrat | PFAS dissous | Barrière complémentaire |
| Agroalimentaire | MF/UF/NF | Protéines, graisses, COD | Valorisation et séparation |
| Pharmaceutique | UF + OI + polissage | TOC, conductivité | Eau de process haute pureté |
| Microélectronique | OI + EDI + polissage | Silice, bore, sodium | Ultra pure water |

### 5.2.2 Arbre de décision — Choix du type de membrane

```mermaid
flowchart TD
    A[Besoin de membrane] --> B{Objectif principal}
    B --> C[Clarification]
    B --> D[Réduction NOM / dureté]
    B --> E[Dessalement]
    B --> F[Micropolluants / PFAS]
    C --> G[MF ou UF]
    D --> H[NF]
    E --> I[OI]
    F --> J[NF ou OI + traitement concentrat]
```

---

## §5.3 PRÉTRAITEMENTS SPÉCIFIQUES POUR MEMBRANES (SDI, PARTICULES, COLLOÏDES, ORGANIQUE)

### 5.3.1 SDI — Silt Density Index

**📐 Formule 5.05 — Calcul du SDI₁₅**

\[
SDI_{15} = \frac{(1 - t_i/t_f) \times 100}{15}
\]

| SDI₁₅ | Interprétation | Action |
|--------|----------------|--------|
| < 1 | Excellente qualité | Aucune |
| 1–3 | Bonne qualité | Surveillance |
| 3–5 | Acceptable limite | Renforcer filtration |
| > 5 | Inacceptable pour OI | Corriger prétraitement |

### 5.3.2 Chaînes de prétraitement par type d'eau

| Eau source | Prétraitement recommandé | SDI cible | Commentaire |
|------------|--------------------------|-----------|-------------|
| Eau souterraine propre | Cartouche 5 µm | < 2 | Vérifier Fe/Mn |
| Eau de surface | Coag/floc + filtration + cartouche | < 3 | Contrôle turbidité |
| Eau chargée algues | Coagulation + UF | < 2 | Réduction EPS |
| Eau de mer | DAF + UF + cartouche | < 3 | Biofouling à surveiller |
| Effluent tertiaire | Filtration tertiaire + UF | < 3 | REUSE / OI |
| Industriel chargé | DAF + UF + ajustement chimique | < 2 | Graisses et colloïdes |

### 5.3.3 Ajustement chimique pré-membranaire

| Paramètre | Problème | Réactif | Cible |
|-----------|----------|---------|-------|
| pH élevé | Scaling CaCO₃ | HCl ou H₂SO₄ | 6,5–7,0 |
| Chlore libre | Oxydation polyamide | SBS | 0 mg/L |
| Fe/Mn | Oxydes métalliques | Oxydation/filtration | Fe < 0,05 mg/L |
| Organique | Biofouling | Coagulation / CAP | COT réduit |
| Silice | Entartrage | Antitartre spécifique / pilotage τ | < seuil critique |

> 🛡️ **Sécurité — SBS et acides** : ne jamais mélanger directement métabisulfite et acide concentré. Risque de dégagement SO₂.

### 🟢 FICHE TERRAIN 5-T1 — Prétraitement défaillant (SDI hors seuil)

**🔴 Symptômes** : SDI₁₅ > 5 ; colmatage rapide après CIP.

**🔍 Diagnostic** :
1. Vérifier NTU alimentation.
2. Contrôler filtres cartouches.
3. Vérifier coagulant et polymère.
4. Analyser COT/EPS.
5. Contrôler Fe/Mn/silice.

**✅ Actions** : renforcer clarification, vérifier rétrolavages UF, revoir dose de coagulant, ajouter étape UF si nécessaire.

**⚠️ Piège terrain** : un SDI correct n'exclut pas un biofouling organique.

### 🟢 FICHE TERRAIN 5-T1b — Protocole terrain SDI

**Objectif** : fiabiliser la mesure SDI avant OI/NF.

1. Utiliser une membrane SDI neuve 0,45 µm.
2. Stabiliser pression à 2,1 bar.
3. Chronométrer 500 mL au temps initial puis à 15 min.
4. Faire 2 essais et retenir l'écart < 10%.
5. Si dispersion > 10%, suspecter bulles ou défaut de pression.

---

## §5.4 DIMENSIONNEMENT DE BASE ET POINTS DE CONSIGNE

### 5.4.1 Dimensionnement UF/MF

\[
A_{UF} = \frac{Q_p}{J_{net}}
\]

**Exemple UF — eau de surface 500 m³/h**

| Paramètre | Valeur |
|-----------|--------|
| Débit cible | 500 m³/h |
| Flux net retenu | 44,4 LMH |
| Surface totale | 11 261 m² |
| Modules 80 m² | 150 modules |

### 5.4.2 Dimensionnement OI/NF

\[
N_{éléments} = \frac{Q_p}{J \times A_{elem}}
\]

| Paramètre | OI saumâtre | OI eau de mer |
|-----------|-------------|---------------|
| Flux nominal | 18–22 LMH | 12–16 LMH |
| Pression | 10–20 bar | 55–70 bar |
| Énergie | 0,5–1,5 kWh/m³ | 2,5–4,5 kWh/m³ |

### 5.4.3 Points de consigne recommandés

| Paramètre | UF | NF | OI BW | OI SW |
|-----------|----|----|-------|-------|
| PTM nominal | 0,3–0,8 | 4–8 | 10–16 | 55–65 |
| PTM alarme | 1,5 | 12 | 20 | 70 |
| CIP ΔPTMn | +15% | +15% | +10–15% | +10% |
| CIP ΔJn | −15% | −10% | −10% | −10% |

### 🟢 FICHE TERRAIN 5-T2 — Vérification rapide PTM / Flux / Rejet

1. Relever température, pression, conductivité, débits.
2. Normaliser PTM et flux à 20°C.
3. Comparer à la baseline après dernier CIP.
4. Si ΔPTMn > +15% ou ΔJn < −10%, lancer diagnostic colmatage.
5. Si rejet salin dérive, vérifier O-rings et chlore libre.

---

## §5.5 COLMATAGE : TYPES, DIAGNOSTICS, STRATÉGIES ANTI-COLMATAGE

### 5.5.1 Typologie des colmatages

| Type | Cause | Symptôme | Réponse CIP |
|------|-------|----------|-------------|
| Particulaire | MES, colloïdes | PTM ↑ rapide | Faible / BW |
| Organique | NOM, humiques, EPS | Jn ↓ progressif | Alcalin |
| Biofouling | Biofilm | ΔP ↑ + ATP | Alcalin oxydant |
| Scaling | CaCO₃, CaSO₄, BaSO₄, SiO₂ | PTM ↑ fin de train | Acide / spécifique |
| Oxyde métallique | Fe, Mn, Al | Dépôts bruns | Acide/chélatant |

**📐 Formule 5.06 — PTM normalisé**

\[
PTM_n = PTM_{op} \times \frac{\mu(20°C)}{\mu(T)}
\]

**📐 Formule 5.07 — Flux normalisé**

\[
J_n = J_{op} \times \frac{\mu(T)}{\mu(20°C)}
\]

**📐 Formule 5.10 — Perméabilité hydraulique**

\[
L_p = \frac{J}{PTM}
\]

### 5.5.2 Diagnostic différentiel

| Indicateur | Particulaire | Organique | Biofouling | Scaling |
|------------|-------------|-----------|------------|---------|
| PTM ↑ rapide | ✅ | ✗ | ✗ | ✗ |
| ΔP étage 1 | ✅ | ✗ | ✅ | ✗ |
| ATP positif | ✗ | ✗ | ✅ | ✗ |
| Réponse acide | ✗ | ✗ | ✗ | ✅ |
| Réponse alcaline | ✗ | ✅ | ✅ | ✗ |

### 5.5.3 Stratégies anti-colmatage

- Optimiser le prétraitement et maintenir SDI < 3.
- Doser anti-scalant avec vérification régulière du point d'injection.
- Ajuster pH alimentation et récupération selon saturation concentrat.
- Contrôler ATP ou indicateurs biofilm si dérive répétée.
- Déclencher CEB/CIP sur critères normalisés et non sur impressions de terrain.

### 🟢 FICHE TERRAIN 5-T3 — Diagnostic biofouling

**🔴 Symptômes** : hausse progressive ΔP étage 1–2, odeur, ATP élevé.

**🔍 Diagnostic** :
1. Mesurer ATP ou hétérotrophes.
2. Contrôler chlore résiduel avant déchloration.
3. Vérifier stagnations lors arrêts prolongés.
4. Contrôler COT biodégradable.

**✅ Actions** : choc amont compatible, nettoyage alcalin oxydant si membrane le permet, rinçage d'arrêt au perméat, revoir consignes de conservation.

### 🟢 FICHE TERRAIN 5-T3b — Diagnostic scaling silice / sulfates

**🔴 Symptômes** : hausse PTM fin de train, CIP acide peu efficace, IS silice élevé.

**✅ Actions** : baisser τ, vérifier température, revoir antitartre spécifique, recalculer saturation sur concentrat.

---

## §5.6 NETTOYAGES CHIMIQUES (CIP) : FAMILLES DE RÉACTIFS, SÉQUENCES TYPE

### 5.6.1 Familles de réactifs CIP

| Famille | Réactif | Cible | pH | Température |
|---------|---------|-------|----|-------------|
| Alcalin | NaOH | Organiques | 11–12 | 30–35°C |
| Alcalin oxydant | NaOH + NaOCl | Biofilm sévère | 11–12 | 25–30°C |
| Acide minéral | HCl | Carbonates | 1,5–2 | 25°C |
| Acide organique | Citrique | Carbonates/Fe | 2–4 | 30–35°C |
| Chélatant | EDTA | Métaux | 4–10 | 25–35°C |
| Enzymatique | Protéase/lipase | Industrie agro | 7–9 | 35–40°C |
| Détergent | SDS | Huiles/graisses | 11–12 | 30–35°C |

> 🛡️ **Sécurité CIP** : incompatibilité absolue NaOCl + acide.

### 5.6.2 Séquence CIP standard OI/NF

1. Rinçage au perméat.
2. Circulation alcaline.
3. Trempage.
4. Rinçage intermédiaire.
5. Circulation acide.
6. Rinçage final et remise en service progressive.

**📐 Formule 5.12 — Rendement CIP**

\[
\eta_{CIP} = \frac{J_{après\ CIP} - J_{avant\ CIP}}{J_{baseline} - J_{avant\ CIP}} \times 100
\]

### 5.6.3 Arbre de décision — Choix du CIP

```mermaid
flowchart TD
    A[Dégradation membrane] --> B{Symptôme dominant}
    B --> C[PTM fin de train]
    B --> D[ΔP étage 1-2 + ATP]
    B --> E[Jn baisse sans ATP]
    C --> F[CIP acide]
    D --> G[CIP alcalin oxydant]
    E --> H[CIP alcalin]
    F --> I{Amélioration > 80% ?}
    G --> I
    H --> I
    I -->|Oui| J[Retour exploitation]
    I -->|Non| K[Diagnostic avancé / autopsie membrane]
```

### 🟢 FICHE TERRAIN 5-T4 — Protocole CIP OI

1. Isoler le train et vidanger partiellement.
2. Préparer solution chimique avec eau perméat.
3. Vérifier compatibilité membrane / réactif / T°.
4. Circuler à faible ΔP et recirculation complète.
5. Tremper puis rincer jusqu'à pH et conductivité conformes.

---

## §5.7 GESTION DES CONCENTRATS (DONT CAS PFAS ET SELS)

### 5.7.1 Caractéristiques du concentrat

**📐 Formule 5.09 — Concentration du concentrat**

\[
C_c = \frac{C_f}{1-\tau}
\]

### 5.7.2 Filières de gestion

| Option | Avantages | Limites |
|--------|-----------|---------|
| Rejet milieu | Simple | Autorisations, dilution |
| Raccordement STEP | Traçable | Salinité |
| Irrigation | Valorisation | Restrictions agronomiques |
| Évaporation | Réduction volume | Foncier/énergie |
| EVMD / cristallisation | Near-ZLD/ZLD | Coût élevé |
| Traitement spécifique PFAS | Maîtrise polluants | Déchets secondaires |

### 5.7.3 Cas PFAS

Les PFAS se concentrent dans le concentrat à un facteur voisin du facteur de concentration hydraulique. Une OI à τ = 75% peut conduire à un concentrat environ 4 fois plus chargé que l'alimentation.

### 🟢 FICHE TERRAIN 5-T5 — Contrôle LSI et silice concentrat

**✅ Actions** : calculer CF, recalculer LSI et IS silice, vérifier dosage anti-scalant, réduire récupération si nécessaire.

### 🟢 FICHE TERRAIN 5-T5b — PFAS concentrat : conduite à tenir

1. Identifier niveau PFAS alimentation et concentrat.
2. Éviter dilution opportuniste non tracée.
3. Orienter vers résine/charbon ou destruction externe selon niveau.
4. Sécuriser stockage et traçabilité déchets.

---

## §5.8 FICHES TERRAIN : ALARMES TYPIQUES, ACTIONS CORRECTIVES, BONNES PRATIQUES

### 🟢 FICHE TERRAIN 5-T6 — Perte de rejet sel sur OI

**🔍 Diagnostic** : O-rings, chlore libre, élément endommagé, bypass interne, conductivité inter-étage.

**✅ Actions** : remplacer joint ou élément, sécuriser SBS, contrôler remise en service.

### 🟢 FICHE TERRAIN 5-T7 — Test d'intégrité UF (PDT)

1. Stabiliser module après filtration.
2. Pressuriser côté perméat.
3. Mesurer décroissance sur 5 min.
4. Comparer à la valeur constructeur.
5. Isoler module en défaut puis confirmer localement.

### Tableau "Que faire si…" — Diagnostic membranes enrichi

| Problème | Paramètre | Normal | Alerte | Critique | Action |
|----------|-----------|--------|--------|----------|--------|
| PTMn ↑ | ΔPTMn | < +10% | +10–15% | > +15% | CEB/CIP |
| Jn ↓ | ΔJn | > −8% | −8 à −15% | < −15% | CIP |
| Conductivité perméat ↑ | µS/cm | < 50 | 50–80 | > 80 | Intégrité |
| SDI ↑ | SDI₁₅ | < 3 | 3–5 | > 5 | Prétraitement |
| ATP ↑ | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | Anti-biofouling |
| LSI concentrat ↑ | indice | < +0,3 | +0,3–0,5 | > +0,5 | Antitartre |
| IS silice ↑ | % sat. | < 70 | 70–80 | > 80 | Réduire τ |
| PDT UF | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Localiser fuite |
| Fréquence CIP | /mois | < 0,5 | 0,5–1 | > 1 | Revoir exploitation |
| Chlore libre | mg/L | 0 | 0,05 | > 0,1 | Vérif. SBS |
| Débit concentrat anormal | m³/h | nominal | ±10% | > ±15% | Contrôle vanne |
| Rejet PFAS concentrat | µg/L | tracé | alerte | critique | filière dédiée |

---

## §5.9 EXEMPLES SAUR/NSI

### 📊 EXEMPLE SAUR 5.1 — Optimisation récupération OI eau saumâtre

Cas maintenu de la REV1 : gain par ajustement antitartre et pilotage récupération.

### 📊 EXEMPLE SAUR 5.2 — Transition MF → UF eau potable avec algues

Cas maintenu de la REV1 : réduction turbidité et amélioration maîtrise cyanotoxines.

### 📊 EXEMPLE SAUR 5.3 — REUSE industriel avec UF + OI

**Contexte** : réutilisation interne d'eau tertiaire clarifiée pour lavage industriel.

| Paramètre | Avant | Après |
|-----------|-------|-------|
| Achat eau réseau | 100% | 45% |
| Reuse interne | 0% | 55% |
| Conductivité eau réutilisée | — | stable process |
| Coût exploitation | — | compensé en < 3 ans |

**Leçon apprise** : la stabilité du prétraitement conditionne davantage la performance que la membrane elle-même.

### 📊 EXEMPLE SAUR 5.4 — Colmatage silice sur concentrat élevé

**Contexte** : montée PTM fin de train malgré CIP acides peu efficaces.

**Solution** : réduction τ, recalcul IS silice, ajout dispersant adapté, baisse température process.

### 📊 EXEMPLE SAUR 5.5 — Concentrat PFAS sous contrainte réglementaire

**Contexte** : alimentation faiblement impactée mais concentrat incompatible avec rejet direct.

**Solution** : traitement dédié du concentrat + filière externe tracée pour média usé.

---

## §5.10 ÉCO-CONCEPTION ET EFFICACITÉ ÉNERGÉTIQUE

| Levier | Effet attendu |
|--------|---------------|
| Pilotage flux à température réelle | Baisse dérives et CIP inutiles |
| Optimisation récupération | Réduction rejet volume |
| ERD sur OI SW | Forte baisse kWh/m³ |
| Réduction CEB/CIP inutiles | Moins de réactifs et d'effluents |
| Couplage multi-barrières raisonné | Limitation surdimensionnement |

---

## 📊 SYNTHÈSE KPI MEMBRANES

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Flux normalisé Jn | % | > −8 | −8 à −15 | < −15 | CIP |
| PTM normalisé | % | < +10 | +10 à +15 | > +15 | CIP urgent |
| SDI₁₅ | — | < 3 | 3–5 | > 5 | Prétraitement |
| Récupération τ | % | 70–85 | 60–70 | < 60 | Diagnostic |
| Conductivité perméat | µS/cm | < 50 | 50–80 | > 80 | Intégrité |
| LSI concentrat | — | −0,3 à +0,3 | ±0,3–0,5 | > +0,5 | Antitartre |
| IS silice | % | < 70 | 70–80 | > 80 | Réduire τ |
| PDT | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Test bulle |
| ATP | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | CIP bio |
| Fréquence CIP | /mois | < 0,5 | 0,5–1 | > 1 | Audit process |
| Chlore libre | mg/L | 0 | 0,05 | > 0,1 | Vérif. SBS |
| Rejet PFAS concentrat | conforme | tracé | vigilance | non conforme | filière dédiée |

---

## 📜 TABLEAU RÉGLEMENTAIRE — MEMBRANES ET QUALITÉ DES EAUX

| Domaine | Texte | Paramètres clés |
|---------|-------|----------------|
| Eau potable UE | Directive (UE) 2020/2184 | PFAS, microbiologie, sous-produits |
| Eau potable UE révisée | Directive (UE) 2024/3019 | renforcement PFAS |
| REUT UE | Règlement (UE) 2020/741 | Qualités A–D |
| REUT France | Décret 2022-336 + Arrêté 28/12/2023 | usages et critères |
| Rejets ICPE | Arrêté 02/02/1998 | rejet concentrats |
| OMS | Guidelines 2022 | PFAS, qualité eau potable |
| Validation membranes | référentiels techniques constructeurs + normes applicables | intégrité/performance |

---

## 📝 GLOSSAIRE INTÉGRÉ PARTIE 5

| Terme | Définition |
|-------|------------|
| BW | Backwash / rétrolavage |
| CEB | Chemically Enhanced Backwash |
| CIP | Clean In Place |
| CF | Facteur de concentration |
| ERD | Energy Recovery Device |
| IS | Indice de saturation |
| Jn | Flux normalisé |
| LMH | Litre par m² et par heure |
| Lp | Perméabilité hydraulique |
| MF | Microfiltration |
| MWCO | Molecular Weight Cut-Off |
| NF | Nanofiltration |
| OI | Osmose inverse |
| PDT | Pressure Decay Test |
| PTM | Pression transmembranaire |
| PTMn | PTM normalisé |
| R | Taux de rejet |
| SBS | Sodium bisulfite / métabisulfite |
| τ | Taux de récupération |
| ZLD | Zero Liquid Discharge |

---

## 📋 JOURNAL DES RÉVISIONS

| Version | Date | Auteur | Modifications |
|---------|------|--------|---------------|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale |
| REV2 | 21/05/2026 | Anthony Palairet | Intégration des modifications demandées : protocoles, fiches, exemples, arbre CIP, KPI enrichis |

---

## ✅ CHECKLIST DE VALIDATION FINALE

- [x] Formules principales structurées et indexées.
- [x] Fiches terrain enrichies et protocoles intégrés.
- [x] Tableau “Que faire si…” élargi.
- [x] Sécurité renforcée (SBS, CIP, réactifs incompatibles).
- [x] Exemples supplémentaires ajoutés.
- [x] Journal des révisions mis à jour.
- [x] Cohérence avec les Parties 3, 4, 8 et 9 renforcée.
