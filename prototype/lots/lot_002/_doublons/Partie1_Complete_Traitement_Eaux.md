# Partie 1 – Bases, cadre et mode d'emploi
### Manuel de référence en traitement des eaux – Niveau expert – Édition 2026

---

## 1.1. Périmètre, objectifs et public visé

### 1.1.1 Périmètre couvert

Cet ouvrage couvre l'ensemble des filières de traitement de l'eau, des eaux brutes superficielles et souterraines aux effluents industriels complexes, en passant par les eaux usées urbaines et les eaux de process. Sont traités : la production d'eau potable, l'assainissement collectif (stations d'épuration biologiques), les traitements industriels (galvanoplastie, agroalimentaire, pharmaceutique, microélectronique), la réutilisation des eaux épurées (*water reuse*), et les approches *Zero Liquid Discharge* (ZLD) pour les sites en stress hydrique. Les résidus produits — boues physico-chimiques et biologiques, concentrats membranaires, charbons actifs usés, résines — font l'objet de dossiers dédiés.

Le traitement des eaux repose sur la combinaison d'opérations unitaires :
- **Physiques** : tamisage, décantation, filtration, flottation, évaporation, adsorption sur charbon actif granulaire (GAC)
- **Chimiques** : coagulation-floculation, précipitation, oxydation (chloration, ozonation, AOP), neutralisation, échange d'ions
- **Biologiques** : boues activées, biofilm sur support fixe ou mobile (MBBR), digestion anaérobie, dénitrification, élimination biologique du phosphore (EBPR)

Ces opérations s'enchaînent en **filières** dont la conception doit répondre simultanément à des contraintes de qualité de l'eau produite, de performance d'abattement des polluants, de production de résidus, de consommation énergétique et de coût d'exploitation.

### 1.1.2 Contexte historique et réglementaire

Le traitement des eaux usées a évolué de la simple collecte et dilution au XIXe siècle vers des systèmes d'ingénierie sophistiqués. En 1843, le premier réseau d'assainissement officiel fut conçu à Hambourg. La première station à boues activées fut mise en service à San Marcos (Texas) en 1916. Depuis le milieu du XXe siècle, l'objectif s'est élargi de la simple réduction de la DBO₅ et des MES vers l'élimination des nutriments (N, P), des micropolluants organiques, des métaux et, depuis 2020, des PFAS et des microplastiques.

Sur le plan réglementaire, les principaux textes structurants sont :
- **USA** : Clean Water Act (CWA, 1972, amendé 1987) — normes de traitement secondaire : DBO₅ ≤ 30 mg/L, MES ≤ 30 mg/L, abattement ≥ 85%, pH 6–9
- **UE** : Directive eaux urbaines résiduaires 91/271/CEE, révisée par 2024/3019 du 27 novembre 2024 — exigences renforcées sur l'énergie, les micropolluants et les PFAS
- **UE** : Directive eau potable 2020/2184 — somme PFAS ≤ 0,10 µg/L depuis janvier 2026
- **OMS** : Guidelines for Drinking-water Quality, 4e éd., 2017 — valeurs guides et approche multi-barrières

Normes EPA de traitement secondaire (valeurs de référence internationales) :

| Paramètre | Moyenne 30 j | Moyenne 7 j |
|---|---|---|
| DBO₅ | 30 mg/L | 45 mg/L |
| MES (TSS) | 30 mg/L | 45 mg/L |
| Abattement DBO + MES | ≥ 85 % | — |
| pH | 6,0 à 9,0 | — |

Normes UE de rejet en zone normale et en zone sensible :

| Paramètre | Concentration (zone normale) | Abattement min. |
|---|---|---|
| DBO₅ | 25 mg/L | 70–90 % |
| DCO | 125 mg/L | 75 % |
| MES | 35 mg/L | 90 % |
| Ptotal (zone sensible) | 1–2 mg/L selon EH | 80 % |
| Ntotal (zone sensible) | 10–15 mg/L selon EH | 70–80 % |

### 1.1.3 Objectifs de l'ouvrage

- Fournir les bases théoriques nécessaires à la compréhension physico-chimique et biologique des procédés, avec les fondements de la cinétique réactionnelle et de la mécanique des fluides
- Proposer des outils de dimensionnement directement applicables sur le terrain : formules expliquées, hypothèses de validité, ordres de grandeur et exemples chiffrés pas à pas
- Décrire les pathologies les plus fréquentes, leurs causes et les actions correctives associées
- Intégrer les enjeux réglementaires actuels (PFAS, micropolluants émergents, ZLD, digitalisation)

### 1.1.4 Parcours de lecture par profil

| Profil | Sections prioritaires | Outils terrain clés |
|---|---|---|
| Exploitant STEP urbaine | 1.3, 4.1–4.3, 10.1–10.6 | Fiches 4.1.5, 4.3.4, 10.4–10.5 |
| Concepteur / Ingénieur BE | 1.4, 3.1–3.5, 4.2, 5.1–5.4, 6.1–6.5 | Sections dimensionnement de chaque dossier |
| Industriel (effluents spécifiques) | 2.3, 7.1–7.7, 8.1–8.7, 9.1–9.6 | Fiches 7.7, 8.7 |
| Collectivité / maître d'ouvrage | 1.1, 2.2, 12.1–12.4 | Tableaux réglementaires 12.4 |
| Technicien de maintenance | 4.1.5, 4.2.4, 5.8, 10.1–10.6 | Checklists 10.4, 12.3 |

---

## 1.2. Comment utiliser l'ouvrage

### 1.2.1 Architecture générale en quatre ensembles fonctionnels

**Ensemble 1 — Socle théorique (Parties 1–3)** : bases, cadre réglementaire, outils de calcul transversaux (cinétique, hydraulique, bilan de masse). Destiné à être lu avant d'aborder les dossiers procédés.

**Ensemble 2 — Dossiers procédés (Parties 4–9)** : chaque procédé est traité de la théorie à la pratique. La structure interne de chaque dossier est systématiquement : (a) bases physico-chimiques ou biologiques, (b) formules de dimensionnement, (c) exemple chiffré, (d) fiche terrain avec réglages et diagnostics.

**Ensemble 3 — Exploitation et résidus (Parties 10–11)** : instrumentation, SCADA, indicateurs de performance (KPI), gestion des boues et des sous-produits.

**Ensemble 4 — Ressources (Parties 12–13)** : cas d'études complets, annexes réglementaires, énergie, empreinte carbone, jumeaux numériques et machine learning.

### 1.2.2 Conventions typographiques

| Signalétique | Signification |
|---|---|
| 📐 *Formule validée* | Relation dimensionnelle ou empirique d'usage courant, applicable directement |
| ⚠️ *Attention terrain* | Point critique d'exploitation ou d'écart par rapport au modèle idéal |
| 🔧 *Fiche terrain* | Procédure opératoire, tableau pathologies/remèdes ou checklist |
| 📊 *Exemple chiffré* | Application numérique complète, pas à pas |
| 🔗 *Renvoi* | Lien vers une autre partie de l'ouvrage |

### 1.2.3 Utilisation des formules

Chaque formule présentée est accompagnée de :
- La définition complète de chaque variable avec son unité SI
- Les hypothèses de validité et les conditions limites d'application
- Au moins un exemple numérique résolu pas à pas
- Un tableau des ordres de grandeur des valeurs typiques rencontrées en pratique
- Un encadré ⚠️ signalant les erreurs fréquentes ou les pièges de dimensionnement

---

## 1.3. Principes de conception et d'exploitation

### 1.3.1 L'approche multi-barrières (*multiple barrier approach*)

Le concept fondateur de la sécurité sanitaire de l'eau est celui des **barrières multiples**. Il repose sur le principe qu'aucun procédé isolé ne peut garantir seul la qualité requise en toutes circonstances : chaque barrière représente un obstacle indépendant à la présence d'un contaminant dans l'eau produite. La défaillance d'une barrière ne doit pas entraîner la contamination de l'eau si les barrières suivantes fonctionnent correctement. Dans le domaine de l'eau potable, l'OMS identifie sept niveaux : protection du bassin versant, prétraitement des eaux brutes, stockage, coagulation-clarification, filtration, désinfection et surveillance du réseau de distribution.

En épuration des eaux usées, cette logique se transpose en filières de traitement successives :
- **Traitement primaire** : abattement des MES par sédimentation gravitaire (50–70% MES, 25–40% DBO₅)
- **Traitement secondaire** : élimination biologique de la DCO, de la DBO et des nutriments
- **Traitement tertiaire** : désinfection, filtration granulaire, traitement des micropolluants
- **Traitement quaternaire** (si requis) : membranes, GAC, procédés d'oxydation avancée (AOP)

### 1.3.2 Cinq principes directeurs de conception

**1 — Redondance hydraulique** : disposer au minimum de deux ouvrages en parallèle pour chaque étape critique afin de maintenir le service lors des maintenances et des pointes de charge. Pour les clarificateurs primaires et les bassins biologiques, la règle générale est N+1 (N ouvrages en service + 1 en réserve ou en maintenance).

**2 — Robustesse aux variations de débit** : dimensionner les ouvrages pour le débit de pointe. Le facteur de pointe *fp* caractérise le rapport du débit instantané maximum au débit moyen journalier :

\[
f_p = \frac{Q_{pointe}}{Q_{moyen}}
\]

Ordres de grandeur : *fp* = 2 à 3 pour les réseaux séparatifs urbains, 10 à 15 pour les réseaux unitaires par temps de pluie. Un **bassin d'égalisation** intercalé entre l'arrivée et les procédés avals amortit les variations de débit et réduit les contraintes hydrauliques sur l'ensemble de la filière.

**3 — Flexibilité opératoire** : permettre le réglage des paramètres clés (dosage de réactifs, âge des boues SRT, taux de recirculation des boues) dans des plages suffisamment larges pour s'adapter aux variations saisonnières de charge et de température.

**4 — Traçabilité et métrologie** : instrumenter chaque procédé avec les capteurs permettant le suivi en continu des paramètres déterminants. En traitement biologique, les capteurs minimum indispensables sont : débit, pH, température, oxygène dissous (OD) et redox. Ce qui n'est pas mesuré ne peut pas être maîtrisé.

**5 — Hiérarchie des polluants dimensionnants** : identifier en phase de conception les polluants *traceurs* ou *dimensionnants* qui gouvernent le choix et la taille des procédés. Dans une STEP urbaine, l'azote ammoniacal (NH₄⁺) peut imposer le SRT minimum à froid ; dans une filière industrielle, un métal lourd ou un composé organique récalcitrant peut contraindre l'ensemble de la filière.

### 1.3.3 Adimensionnels fondamentaux de la mécanique des fluides appliquée

#### Nombre de Reynolds

Le **nombre de Reynolds** *Re* caractérise le régime d'écoulement en comparant les forces d'inertie aux forces visqueuses :

\[
Re = \frac{\rho \cdot V \cdot L}{\mu} = \frac{V \cdot L}{\nu}
\]

**Variables :**
- \(\rho\) = masse volumique du fluide (kg/m³) — pour l'eau : ≈ 998 kg/m³ à 20°C
- \(V\) = vitesse caractéristique de l'écoulement (m/s)
- \(L\) = longueur caractéristique : diamètre hydraulique *D* pour un conduit, diamètre \(d_p\) pour une particule en sédimentation (m)
- \(\mu\) = viscosité dynamique (Pa·s = kg·m⁻¹·s⁻¹)
- \(\nu = \mu / \rho\) = viscosité cinématique (m²/s)

**Interprétation physique :** lorsque *Re* est faible, les forces visqueuses dominent et l'écoulement est laminaire, organisé en couches parallèles sans échange transversal. Lorsque *Re* est élevé, les forces d'inertie l'emportent et l'écoulement devient turbulent, avec des tourbillons et un mélange intense. La transition dépend de la géométrie de l'écoulement.

**Régimes d'écoulement :**

| Régime | *Re* (conduit circulaire) | *Re* (particule en chute) | Application en traitement des eaux |
|---|---|---|---|
| Laminaire | *Re* < 2 000 | *Re* < 1 | Loi de Stokes applicable — décantation de particules fines (argiles, colloïdes) |
| Transitoire | 2 000 < *Re* < 4 000 | 1 < *Re* < 10³ | Régime intermédiaire — sables moyens et grossiers |
| Turbulent | *Re* > 4 000 | *Re* > 10³ | Mélange intensif, floculation, chambres d'aération |

Pour la sédimentation d'une particule sphérique, le *Re* particulaire est :

\[
Re_p = \frac{v_t \cdot \rho_w \cdot d_p}{\mu_w \cdot \psi}
\]

où \(\psi\) est le facteur de forme (= 1 pour une sphère parfaite) et \(v_t\) la vitesse terminale de chute (m/s). La valeur de \(Re_p\) détermine quelle expression du coefficient de traînée \(C_D\) doit être utilisée pour le calcul de \(v_t\) (voir Section 4.2.1).

**Table de viscosité de l'eau en fonction de la température :**

| T (°C) | ρ_w (kg/m³) | μ_w (10⁻³ Pa·s) | ν (10⁻⁶ m²/s) |
|---|---|---|---|
| 5 | 999,97 | 1,519 | 1,519 |
| 10 | 999,70 | 1,307 | 1,307 |
| 15 | 999,10 | 1,139 | 1,140 |
| 20 | 998,20 | 1,002 | 1,004 |
| 25 | 997,00 | 0,890 | 0,893 |
| 30 | 995,65 | 0,798 | 0,801 |

#### Nombre de Froude

Le **nombre de Froude** *Fr* est le rapport des forces d'inertie aux forces de gravité et s'applique aux écoulements à surface libre :

\[
Fr = \frac{V}{\sqrt{g \cdot L_c}}
\]

où \(L_c\) est la profondeur hydraulique moyenne (m) et \(g = 9{,}81\) m/s².

| Régime | Valeur de *Fr* | Caractéristique | Application |
|---|---|---|---|
| Fluvial (sous-critique) | *Fr* < 1 | Écoulement lent et profond | Canaux d'amenée, ouvrages de décantation |
| Critique | *Fr* = 1 | Instable — à éviter | Calcul des sections de contrôle |
| Torrentiel (supercritique) | *Fr* > 1 | Écoulement rapide | Déversoirs, mesures de débit |

#### Gradient de vitesse de Camp *G*

Le **gradient de vitesse** *G* (s⁻¹) est le paramètre de conception central des ouvrages de mélange et de floculation. Il représente l'intensité du cisaillement dans un réacteur agité et détermine la fréquence de collision entre particules, donc l'efficacité de la coagulation-floculation :

\[
G = \sqrt{\frac{P}{\mu \cdot V}}
\]

**Variables :**
- \(P\) = puissance dissipée dans le fluide (W) — pour un agitateur mécanique, fraction de la puissance électrique après rendement mécanique et transmission
- \(\mu\) = viscosité dynamique du fluide (Pa·s) — dépend de la température (cf. table ci-dessus)
- \(V\) = volume utile du réacteur (m³)

**Interprétation physique :** *G* représente la vitesse moyenne de déformation du fluide. Un *G* trop faible ne génère pas assez de collisions entre particules ; un *G* trop élevé (cisaillement excessif) rompt les microflocs formés. Le **produit adimensionnel G·t** (où *t* est le temps de séjour hydraulique en secondes) représente le nombre total de collisions par particule et est le critère de conception principal des floculateurs.

> ⚠️ Dans la pratique, *P* doit être la puissance *effectivement transmise au fluide* (non la puissance installée). Pour un agitateur immergé, le rendement global (moteur × réducteur × transmission) est typiquement de 60 à 80%.

**Plages opérationnelles recommandées :**

| Étape | G (s⁻¹) | G·t (adimensionnel) |
|---|---|---|
| Mélange rapide (injection coagulant) | 300 – 1 000 | 10 000 – 100 000 |
| Floculation lente (turbine à faible vitesse) | 10 – 75 | 30 000 – 200 000 |
| Flottation DAF (zone de contact) | 50 – 100 | — |
| Bassin d'aération (boues activées) | 200 – 500 | — |

📊 **Exemple chiffré :** Un floculateur de volume \(V = 500\) m³ est agité par une turbine qui dissipe \(P = 2\) kW dans l'eau à 15°C (\(\mu = 1{,}139 \times 10^{-3}\) Pa·s). Le débit traité est \(Q = 5{,}0 \times 10^{-2}\) m³/s :

\[
G = \sqrt{\frac{2\,000}{1{,}139 \times 10^{-3} \times 500}} = \sqrt{3\,511} \approx 59 \text{ s}^{-1}
\]

Temps de séjour hydraulique : \(\theta = V/Q = 500/0{,}05 = 10\,000\) s

\[
G \cdot \theta = 59 \times 10\,000 = 590\,000 \quad \text{(dans la plage de floculation efficace)}
\]

---

## 1.4. Rappels de base : unités, conversions, notations

### 1.4.1 Tableau des unités pratiques en traitement des eaux

| Grandeur | Symbole | Unité SI | Unités pratiques courantes | Facteurs de conversion clés |
|---|---|---|---|---|
| Débit volumique | Q | m³/s | m³/h, m³/j, L/s, L/min | 1 m³/h = 2,778×10⁻⁴ m³/s ; 1 L/s = 3,6 m³/h |
| Concentration massique | C | kg/m³ | mg/L, g/m³, g/L | **1 mg/L = 1 g/m³ = 10⁻³ g/L** |
| Masse volumique | ρ | kg/m³ | — | eau à 20°C : 998,2 kg/m³ |
| Viscosité dynamique | μ | Pa·s | mPa·s = cP | eau à 20°C : 1,002×10⁻³ Pa·s = 1,002 cP |
| Viscosité cinématique | ν | m²/s | mm²/s = cSt | eau à 20°C : 1,004×10⁻⁶ m²/s |
| Pression | P | Pa | bar, kPa, mCE | 1 bar = 10⁵ Pa = 10,2 mCE |
| Charge surfacique hydraulique | v₀ | m/s | m/h, m/j, m³/(m²·j) | 1 m/h = 24 m/j |
| Charge organique volumique | CV | kg/(m³·s) | kg DBO ou DCO/(m³·j) | — |
| Flux de pollution massique | FM | kg/s | kg/j | FM (kg/j) = C (mg/L) × Q (m³/j) × 10⁻³ |
| Énergie | E | J | kWh | 1 kWh = 3,6×10⁶ J |
| Puissance | P | W | kW | — |

> ⚠️ **Conversion flux de pollution :** Pour convertir une concentration en flux massique : flux (kg/j) = concentration (mg/L) × débit (m³/j) × 10⁻³. Cette conversion est utilisée dans tous les bilans de masse de filière.

### 1.4.2 Cinétique des réactions chimiques et biochimiques

La **cinétique réactionnelle** est l'étude de la vitesse des réactions en fonction du temps, de la température et de la concentration des réactants. Elle constitue le fondement du dimensionnement de tout réacteur de traitement des eaux. Pour une réaction homogène (dans une seule phase) :

\[
A \rightarrow C
\]

La loi de vitesse générale s'écrit :

\[
r_A = -k \cdot [A]^n
\]

où \(r_A\) est la vitesse de consommation du réactif A (mg·L⁻¹·s⁻¹ ou mol·L⁻¹·s⁻¹), \(k\) la constante de vitesse (unité dépend de l'ordre *n*) et *n* l'**ordre de la réaction** (entier ou fraction, déterminé expérimentalement).

L'**ordre global** d'une réaction est la somme des exposants des concentrations dans la loi de vitesse. Pour une réaction \(aA + bB \rightarrow cC\), la loi de vitesse générale est :

\[
r_A = -k \cdot [A]^\alpha \cdot [B]^\beta \cdot [C]^\gamma
\]

L'ordre est \(\alpha + \beta\) par rapport aux réactifs. Les exposants α, β, γ sont déterminés empiriquement (non nécessairement égaux aux coefficients stœchiométriques a, b, c, sauf pour les réactions élémentaires en une seule étape).

#### Méthode de détermination de l'ordre d'une réaction

On réalise une expérience en mesurant la concentration de A à intervalles de temps réguliers. On calcule la vitesse instantanée \(r_A = \Delta[A]/\Delta t\) pour chaque intervalle. En prenant le logarithme de la loi de vitesse :

\[
\ln(-r_A) = \ln(k) + n \cdot \ln([A])
\]

Le tracé de \(\ln(-r_A)\) en fonction de \(\ln([A])\) donne une droite dont **la pente est l'ordre *n*** et l'ordonnée à l'origine est \(\ln(k)\).

#### Réaction d'ordre zéro

La vitesse est indépendante de la concentration du réactif :

\[
r_A = -\frac{d[A]}{dt} = k \quad \Rightarrow \quad [A]_t = [A]_0 - k \cdot t
\]

**Signification :** la vitesse de réaction est constante dans le temps. Application pratique : certaines réactions d'adsorption à saturation, photodégradation à forte concentration, dégazage contrôlé.

**Intégration entre \([A]_0\) et \([A]_t\) :**

\[
[A]_t = [A]_0 - k \cdot t
\]

Le tracé \([A]_t\) en fonction de *t* est une **droite de pente -k**. Unité de k : mg/(L·s) ou mg/(L·min).

#### Réaction d'ordre 1 (premier ordre)

La vitesse est proportionnelle à la concentration du réactif :

\[
r_A = -\frac{d[A]}{dt} = k \cdot [A]
\]

**Intégration :**

\[
[A]_t = [A]_0 \cdot e^{-k \cdot t}
\]

ou en forme logarithmique :

\[
\ln\frac{[A]_0}{[A]_t} = k \cdot t
\]

**Signification :** la vitesse diminue au fur et à mesure que le substrat est consommé. C'est le modèle de cinétique le plus fréquemment utilisé en traitement des eaux : désinfection (inactivation microbienne par le chlore, modèle Chick-Watson de premier ordre), biodégradation en boues activées pour les substrats facilement assimilables, réaction de nitrification à faible concentration d'ammonium.

Le tracé \(\ln([A]_t)\) en fonction de *t* est une **droite de pente -k**. Unité de k : s⁻¹, min⁻¹ ou j⁻¹.

#### Réaction d'ordre 2 (deuxième ordre)

La vitesse est proportionnelle au carré de la concentration :

\[
r_A = -\frac{d[A]}{dt} = k \cdot [A]^2
\]

**Intégration :**

\[
\frac{1}{[A]_t} = \frac{1}{[A]_0} + k \cdot t
\]

**Signification :** la réaction ralentit très fortement quand la concentration diminue. Application : certaines réactions d'oxydation chimique, réactions radicalaires dans les AOP (·OH + polluant), chimie des ions métalliques en précipitation à forte concentration. Le tracé \(1/[A]_t\) en fonction de *t* est une **droite de pente +k**. Unité de k : L/(mg·s) ou L/(mol·s).

**Tableau récapitulatif des cinétiques :**

| Ordre | Loi de vitesse | Intégration | Tracé linéaire | Unité de k |
|---|---|---|---|---|
| 0 | \(r_A = -k\) | \([A]_t = [A]_0 - kt\) | \([A]_t\) vs *t* | mg·L⁻¹·s⁻¹ |
| 1 | \(r_A = -k[A]\) | \([A]_t = [A]_0 e^{-kt}\) | \(\ln[A]_t\) vs *t* | s⁻¹ |
| 2 | \(r_A = -k[A]^2\) | \(1/[A]_t = 1/[A]_0 + kt\) | \(1/[A]_t\) vs *t* | L·mg⁻¹·s⁻¹ |

**Taux de conversion ou rendement d'élimination :**

\[
f = \frac{[A]_0 - [A]_t}{[A]_0} = 1 - \frac{[A]_t}{[A]_0}
\]

### 1.4.3 Théorie des réacteurs idéaux

Un **réacteur** est tout volume dans lequel se déroule une réaction chimique, biochimique ou biologique. En traitement des eaux, les principaux réacteurs sont : le décanteur, le bassin de coagulation-floculation, le bassin d'aération à boues activées, le filtre, le contacteur de désinfection, le digesteur anaérobie. Leur comportement hydraulique conditionne directement leur efficacité de traitement.

Le bilan de masse général sur tout réacteur à l'état permanent (*steady state*) s'écrit :

\[
\text{Flux entrant} - \text{Flux sortant} - \text{Flux consommé} = 0
\]

ou en cinétique :

\[
\frac{d[A]}{dt} = 0 = \frac{[A]_{in} - [A]_{out}}{\theta} + r_A
\]

#### Réacteur fermé — Réacteur batch

Dans un **réacteur batch**, le réactif est introduit en totalité au début de la réaction, aucune entrée ni sortie n'a lieu pendant la réaction. Tous les éléments de fluide ont le **même temps de séjour**. L'équation de bilan simplifie en :

\[
r_A = \frac{d[A]}{dt}
\]

Le réacteur batch est utilisé en laboratoire (essais jar-test, BMP, tests d'oxydation) et dans certaines applications industrielles (industries pharmaceutique, agroalimentaire). En traitement des eaux à grande échelle, il est peu utilisé sauf pour les réacteurs à alimentation séquentielle (SBR — Sequencing Batch Reactor).

#### Réacteur piston — PFR (*Plug Flow Reactor*)

Dans un **réacteur piston**, les éléments de fluide traversent le réacteur *dans l'ordre dans lequel ils sont entrés* : il n'y a pas de mélange longitudinal (axial). La concentration varie donc continûment de l'entrée vers la sortie. Tous les éléments de fluide ont le **même temps de séjour** \(\theta = V/Q\).

L'équation de bilan sur un élément différentiel de volume dV est identique à celle du réacteur batch :

\[
r_A = \frac{d[A]}{dt}
\]

Pour une réaction de premier ordre :

\[
k \cdot \theta = \ln\frac{[A]_0}{[A]_t}
\]

**Profil de concentration :** la concentration du réactif diminue continûment de [A]₀ à l'entrée à [A]_t à la sortie. Le gradient de concentration est maximal à l'entrée et nul à la sortie (si la réaction est d'ordre positif).

**Applications pratiques :** bassin d'aération à écoulement en bouchon (*plug-flow*), contacteur de désinfection à l'ozone ou aux UV, certains filtres biologiques.

> ⚠️ La vitesse de réaction moyenne dans un PFR est toujours supérieure à celle d'un CSTR de même volume pour une cinétique d'ordre positif, car le PFR maintient une concentration plus élevée en amont. Conséquence : à rendement égal, le PFR nécessite un volume inférieur à celui du CSTR.

📊 **Exemple chiffré — Dimensionnement d'un PFR :**
Réaction de premier ordre : \(k = 0{,}38\) s⁻¹, \([A]_0 = 0{,}25\) mol/L, objectif de conversion de 95%.
Avec 95% de conversion : \([A]_t = (1-0{,}95) \times 0{,}25 = 0{,}0125\) mol/L.

\[
\theta = \frac{1}{0{,}38} \ln\frac{0{,}25}{0{,}0125} = \frac{1}{0{,}38} \times \ln(20) = \frac{2{,}996}{0{,}38} = 7{,}88 \text{ s}
\]

Pour un débit \(Q = 5{,}0\) m³/s : volume du réacteur \(V = Q \times \theta = 5{,}0 \times 7{,}88 = 39{,}4\) m³.

#### Réacteur continu parfaitement agité — CSTR

Dans un **CSTR** (*Continuous-flow Stirred Tank Reactor*), le mélange est supposé instantané et parfait : la concentration dans le réacteur est *identique* à la concentration en sortie à tout instant. Contrairement au PFR, les éléments de fluide ont une **distribution large des temps de séjour** : une fraction du fluide quitte le réacteur très rapidement après y être entrée, tandis qu'une autre fraction reste beaucoup plus longtemps que le temps de séjour théorique.

L'équation de bilan à l'état permanent pour une réaction de premier ordre :

\[
\theta = \frac{[A]_0 - [A]_t}{k \cdot [A]_t} = \frac{1}{k}\left(\frac{[A]_0}{[A]_t} - 1\right)
\]

ou de façon équivalente :

\[
[A]_t = \frac{[A]_0}{1 + k \cdot \theta}
\]

**Applications pratiques :** bassin d'aération à boues activées à mélange complet, floculateur à agitation continue, réacteur de neutralisation, digesteur anaérobie à mélange complet. Le CSTR est **plus tolérant aux chocs de charge** que le PFR car la dilution immédiate de l'influent atténue les variations de concentration.

> ⚠️ Pour le même taux d'abattement d'un composé en cinétique de premier ordre, le CSTR nécessite un **volume supérieur** au PFR. À conversion de 90% avec k = 0,23 j⁻¹ : PFR donne θ = 10 j ; CSTR donne θ = 39 j. Cette différence explique la préférence pour les bassins à écoulement en bouchon dans les applications où le volume est contraignant.

📊 **Exemple chiffré — CSTR, détermination de k :**
Réacteur CSTR, [A]₀ = 45 mg/L, après θ = 5 min : [A]_t = 36 mg/L.
- Pour une cinétique de premier ordre : \(k = \frac{1}{\theta}\left(\frac{[A]_0}{[A]_t} - 1\right) = \frac{1}{5}\left(\frac{45}{36}-1\right) = 0{,}05\) min⁻¹
- Pour une cinétique de second ordre : \(k = \frac{1}{\theta \cdot [A]_t}\left(\frac{[A]_0}{[A]_t} - 1\right) = \frac{1}{5 \times 36}\left(\frac{45}{36}-1\right) = 1{,}4 \times 10^{-3}\) L/(mg·min)

#### Tableau de conception pour les trois réacteurs idéaux

| Ordre | Réacteur batch (ou PFR) | CSTR |
|---|---|---|
| 0 | \(k \cdot \theta = [A]_0 - [A]_t\) | \(k \cdot \theta = [A]_0 - [A]_t\) |
| 1 | \(k \cdot \theta = \ln\frac{[A]_0}{[A]_t}\) | \(k \cdot \theta = \frac{[A]_0}{[A]_t} - 1\) |
| 2 | \(k \cdot \theta = \frac{1}{[A]_0} \cdot \frac{[A]_0 - [A]_t}{[A]_t \cdot [A]_0} \cdot [A]_0\) | \(k \cdot \theta = \frac{1}{[A]_t} - \frac{1}{[A]_0}\) ... attendre : \(k\theta = \frac{[A]_0 - [A]_t}{[A]_t \cdot [A]_0}\) |

> **Note :** Pour l'ordre 2 en CSTR : \(k\theta = \frac{[A]_0/[A]_t - 1}{[A]_t}\) ; pour le batch/PFR : \(k\theta = \frac{1}{[A]_t} - \frac{1}{[A]_0}\).

#### CSTR en série (*cascade*)

Pour améliorer le rendement d'épuration sans atteindre le volume d'un PFR, on peut mettre **n réacteurs CSTR en cascade**. L'effluent de chaque réacteur devient l'influent du suivant. L'équation de bilan sur le i-ième réacteur est :

\[
r_{Ai} = \frac{[A]_{i-1} - [A]_i}{\theta_i}
\]

Le taux de conversion global d'une cascade de *n* réacteurs CSTR est supérieur à celui d'un seul CSTR de volume total identique et tend vers le rendement d'un PFR lorsque *n* augmente.

\[
f_{global} = \frac{[A]_0 - [A]_n}{[A]_0}
\]

📊 **Exemple chiffré — CSTR + PFR en série :**
Deux réacteurs en série, même volume (θ = 5 min chacun), k = 0,05 min⁻¹ (premier ordre), [A]₀ = 45 mg/L.

*Réacteur 1 (CSTR) :*
\([A]_1 = \frac{[A]_0}{1 + k\theta} = \frac{45}{1 + 0{,}05 \times 5} = \frac{45}{1{,}25} = 36\) mg/L

*Réacteur 2 (PFR) :*
\([A]_2 = [A]_1 \cdot e^{-k\theta} = 36 \cdot e^{-0{,}05 \times 5} = 36 \times 0{,}779 = 28{,}0\) mg/L

Conversion globale : \(f = (45 - 28{,}0)/45 = 37{,}7\%\)

*Si le second réacteur était un CSTR :* \([A]_2 = 36/(1+0{,}25) = 28{,}8\) mg/L → \(f = 36\%\). Le PFR en seconde position est légèrement plus efficace.

### 1.4.4 Temps de séjour hydraulique (HRT ou θ)

\[
\theta = \frac{V}{Q}
\]

**Variables :**
- \(V\) = volume utile de l'ouvrage (m³)
- \(Q\) = débit volumique (m³/s, m³/h ou m³/j selon l'unité choisie pour θ)
- \(\theta\) = temps de séjour hydraulique théorique, exprimé en secondes, minutes, heures ou jours

**Interprétation :** le HRT théorique est le temps moyen que passerait un élément de fluide dans un CSTR idéal. Dans un PFR idéal, c'est le temps de passage de chaque élément de fluide.

> ⚠️ **HRT théorique vs réel :** Le temps de séjour réel est toujours inférieur ou égal au temps théorique \(\theta = V/Q\). Les courts-circuits hydrauliques (stratification thermique, zones mortes, diffusion arrière dans un CSTR imparfait) réduisent l'efficacité de traitement. La mesure du HRT réel se fait par **essai traceur** : on injecte un traceur (sel, colorant fluorescent) en bolus à l'entrée de l'ouvrage et on mesure sa concentration en sortie en fonction du temps. Le centroïde de la courbe de concentration en sortie donne le temps de séjour réel moyen. Un fort décalage entre HRT théorique et réel indique un court-circuit hydraulique qui nécessite une correction géométrique (baffle, chicane).

### 1.4.5 Paramètres fondamentaux de qualité de l'eau

#### pH et ionisation de l'eau

Le pH est défini comme l'opposé du logarithme de l'activité des ions H⁺ (ou H₃O⁺) :

\[
\text{pH} = -\log_{10}[H^+]
\]

La constante d'ionisation de l'eau \(K_e\) vaut à 25°C :

\[
K_e = [H^+][OH^-] = 10^{-14} \text{ (mol/L)}^2
\]

d'où la relation fondamentale à 25°C :

\[
\text{pH} + \text{pOH} = 14
\]

> ⚠️ La valeur de \(K_e\) dépend de la température. À 10°C : \(K_e \approx 10^{-14{,}54}\), soit un pH de neutralité de 7,27. À 20°C : neutralité à pH 7,08. Cette variation est importante pour les calculs d'équilibre acide-base lors du traitement par chaulage ou de la décarbonatation.

#### Dureté totale (TH) et titre alcalimétrique complet (TAC)

Le **titre hydrotimétrique** (TH) mesure la somme des concentrations en ions calcium et magnésium :

\[
TH = [Ca^{2+}] + [Mg^{2+}]
\]

exprimé en mg/L de CaCO₃ équivalent ou en **degrés français** (°f) : **1 °f = 10 mg/L CaCO₃ = 0,2 mmol/L d'équivalent Ca²⁺**.

Le **titre alcalimétrique complet** (TAC) mesure la teneur totale en espèces alcalines carbonatées et bicarbonates :

\[
TAC = 2[CO_3^{2-}] + [HCO_3^-]
\]

exprimé en mg/L de CaCO₃ ou en °f (même conversion).

Ces deux grandeurs constituent les paramètres d'entrée essentiels pour le calcul des indices de stabilité calcique (Langelier, Ryznar — cf. Partie 6) et pour dimensionner les traitements de reminéralisation, de décarbonatation ou d'adoucissement.

#### DCO, DBO₅ et COT

| Paramètre | Définition complète | Méthode | Unité | Remarques pratiques |
|---|---|---|---|---|
| **DCO** | O₂ nécessaire à l'oxydation chimique totale de la MO par K₂Cr₂O₇ à chaud en milieu acide | Colorimétrie après reflux | mg O₂/L | Mesure rapide (2 h), inclut la MO non biodégradable |
| **DBO₅** | O₂ consommé par la biodégradation aérobie pendant 5 j à 20°C | Incubation en flacon fermé | mg O₂/L | Mesure de la fraction biodégradable |
| **DBO_ultimate (DBO∞ ou Lo)** | O₂ consommé lors de la biodégradation complète | Extrapolation cinétique | mg O₂/L | DBO₅ ≈ 0,68 × Lo pour k₁ = 0,23 j⁻¹ |
| **COT** | Carbone total des composés organiques | Combustion catalytique + NDIR | mg C/L | Mesure directe, indépendante de la biodégradabilité |

**Cinétique de la DBO (modèle de premier ordre) :**

\[
DBO_t = L_0 \cdot (1 - e^{-k_1 \cdot t})
\]

où \(L_0\) est la DBO ultime (mg O₂/L) et \(k_1\) la constante de réaction (j⁻¹, base *e*), mesurée à 20°C. La valeur typique de \(k_1\) pour les effluents urbains est de 0,15 à 0,30 j⁻¹.

La méthode de Thomas permet d'estimer \(k_1\) et \(L_0\) à partir d'une série de mesures de DBO sur 7 à 10 jours :

\[
k_1 = 2{,}61 \left(\frac{S}{I}\right) \quad \text{et} \quad L_0 = \frac{1}{2{,}3 \cdot k_1 \cdot I^3}
\]

où *S* est la pente et *I* l'ordonnée à l'origine du tracé de \((t/DBO_t)^{1/3}\) en fonction de *t*.

**Relations pratiques entre paramètres :**

Pour les eaux usées urbaines typiques en entrée de STEP :
- Rapport DCO/DBO₅ ≈ 2,0 – 2,5
- DCO ≈ 2,67 × COT (si la MO est assimilée à C₆H₁₂O₆)
- **Formule empirique de la biomasse bactérienne : C₅H₇O₂N** (PM = 113 g/mol)
- Équivalent DCO de la biomasse : **1,42 g O₂/g MVS** (MV = matières volatiles en suspension)

Ce dernier coefficient est fondamental pour les bilans DCO complets sur une filière biologique :

\[
DCO_{totale} = DCO_{oxydée} + 1{,}42 \times \Delta X
\]

où ΔX est la biomasse nette produite (kg MVS/j).

#### Demande théorique en oxygène (ThOD)

La ThOD d'un composé organique de formule \(C_n H_m O_p N_q\) est calculée par stœchiométrie de la réaction d'oxydation complète à CO₂, H₂O et NO₃⁻ :

\[
C_n H_m O_p N_q + \left(n + \frac{m}{4} - \frac{p}{2} - \frac{3q}{4}\right) O_2 \rightarrow n\,CO_2 + \frac{m-3q}{2}\,H_2O + q\,HNO_3
\]

📊 **Exemple :** Pour le glucose C₆H₁₂O₆ (PM = 180 g/mol), l'oxydation complète consomme 6 mol de O₂ par mol de glucose :

\[
ThOD = \frac{6 \times 32}{180} = \frac{192}{180} = 1{,}067 \text{ g O}_2/\text{g glucose}
\]

soit pour 250 mg/L de glucose : ThOD = 250 × 1,067 = **266,7 mg O₂/L** (= DBO ultime pour le glucose pur).

#### Turbidité

La turbidité caractérise l'atténuation de la lumière par les matières en suspension et les colloïdes. Mesurée en **NTU** (Nephelometric Turbidity Unit) ou en **FAU** (Formazin Attenuation Unit), ces unités sont numériquement équivalentes pour les turbidimètres modernes à 90°.

Ordres de grandeur :

| Source d'eau | Turbidité typique |
|---|---|
| Eau souterraine | < 1 NTU |
| Eau de rivière (basses eaux) | 1 – 10 NTU |
| Eau de surface (crue) | 100 – 1 000 NTU |
| Eau potable (seuil OMS) | < 1 NTU |
| Alimentation membranes OI | < 0,1 NTU |
| Eau usée brute urbaine | 50 – 200 NTU |

#### Oxygène dissous (OD) — Saturation

La concentration à saturation \(C_s\) de l'oxygène dans l'eau pure dépend de la température et de la pression atmosphérique :

| T (°C) | C_s (mg/L O₂) à 1 atm |
|---|---|
| 5 | 12,8 |
| 10 | 11,3 |
| 15 | 10,1 |
| 20 | 9,1 |
| 25 | 8,2 |
| 30 | 7,5 |

**Courbe de déficit en oxygène dissous (sag curve)** : lors du rejet d'un effluent organique dans un cours d'eau, l'OD diminue par consommation biochimique (débit de DBO) puis se rétablit par réaération atmosphérique. Le modèle de Streeter-Phelps (1925) décrit l'évolution du déficit \(D_t\) au cours du temps *t* de transit :

\[
D_t = \frac{k_1 \cdot L_0}{k_2 - k_1}\left(e^{-k_1 t} - e^{-k_2 t}\right) + D_0 \cdot e^{-k_2 t}
\]

où \(D_0\) est le déficit initial (mg/L), \(k_1\) la constante de désoxygenation (j⁻¹) et \(k_2\) la constante de réaération (j⁻¹). Le **point critique** (déficit maximum) survient au temps :

\[
t_c = \frac{1}{k_2 - k_1} \ln\left[\frac{k_2}{k_1}\left(1 - \frac{D_0(k_2 - k_1)}{k_1 L_0}\right)\right]
\]

Ce modèle sert à évaluer la capacité auto-épuratrice d'un cours d'eau et à fixer les niveaux de rejet admissibles.

### 1.4.6 Formules transversales de bilan de masse

#### Bilan général sur un procédé (état permanent)

\[
Q_{in} \cdot C_{in} = Q_{out} \cdot C_{out} + Q_{residu} \cdot C_{residu}
\]

Pour un procédé sans changement de volume (clarificateur, bassin de contact) à Q_in = Q_out = Q :

\[
Q \cdot C_{in} = Q \cdot C_{out} + \text{flux éliminé}
\]

Le **rendement d'élimination** :

\[
\eta = \frac{C_{in} - C_{out}}{C_{in}} \times 100\%
\]

#### Charge organique volumique et flux massique

La **charge volumique** d'un réacteur biologique :

\[
C_V = \frac{Q \cdot S_0}{V} \quad \text{(kg DBO ou DCO/m³/j)}
\]

Le **ratio F/M** (*Food to Microorganism ratio*) :

\[
F/M = \frac{Q \cdot (S_0 - S)}{V \cdot X_{MVS}} \quad \text{(kg DBO éliminée/(kg MVS·j))}
\]

#### Âge des boues (SRT — *Solids Retention Time*) et purge des boues

\[
SRT = \theta_c = \frac{V \cdot X}{Q_w \cdot X_w + Q_e \cdot X_e}
\]

où :
- \(V\) = volume du bassin d'aération (m³)
- \(X\) = concentration en MLSS dans le bassin (mg/L)
- \(Q_w\) = débit de purge des boues (m³/j)
- \(X_w\) = concentration en boues dans la purge (mg/L)
- \(Q_e\) = débit d'effluent traité (m³/j)
- \(X_e\) = concentration en MES dans l'effluent traité (mg/L)

Si les MES dans l'effluent traité sont négligeables (\(X_e \approx 0\)) :

\[
\theta_c \approx \frac{V \cdot X}{Q_w \cdot X_w}
\]

**Interprétation pratique du SRT :**

| SRT (j) | Régime biologique | Nitrification | Commentaire |
|---|---|---|---|
| < 3 | Haute charge | Non | Forte production de boues |
| 3 – 5 | Charge moyenne | Partielle (si T > 20°C) | Boues activées conventionnelles |
| 8 – 15 | Faible charge | Oui (si T > 12°C) | Nitrification stable |
| > 20 | Aération prolongée | Oui | Faible production de boues, MBR |

**Production nette de biomasse :**

\[
P_x = Y_{obs} \cdot Q \cdot (S_0 - S)
\]

avec le coefficient de rendement observé :

\[
Y_{obs} = \frac{Y}{1 + k_d \cdot \theta_c}
\]

où \(Y\) est le coefficient de rendement brut (kg MVS produits/kg DBO éliminée, typiquement 0,40–0,60) et \(k_d\) le coefficient de déclin endogène (j⁻¹, typiquement 0,04–0,08 j⁻¹ à 20°C).

#### Effet de la température sur les cinétiques biologiques

Le modèle de van't Hoff–Arrhenius corrige les constantes cinétiques biologiques en fonction de la température :

\[
k_T = k_{20} \cdot \theta_T^{(T - 20)}
\]

où \(\theta_T\) est le **coefficient de correction thermique** (sans dimension) :

| Réaction biologique | θ_T typique |
|---|---|
| Biodégradation DBO (hétérotrophes) | 1,02 – 1,08 |
| Nitrification (autotrophes) | 1,07 – 1,12 |
| Dénitrification | 1,06 – 1,10 |
| Digestion anaérobie (mésophile) | 1,04 – 1,08 |

> ⚠️ **Conséquence opérationnelle :** une baisse de 10°C (passage de 20°C à 10°C, courant en hiver) divise la vitesse de nitrification par 2 à 3 (θ_T = 1,10 → facteur = 1,10⁻¹⁰ ≈ 0,39). Le SRT doit être augmenté en proportion pour maintenir une nitrification complète.

### 1.4.7 Tableau des notations utilisées dans l'ouvrage

| Symbole | Grandeur | Unité SI |
|---|---|---|
| Q | Débit volumique | m³/j |
| V | Volume de l'ouvrage | m³ |
| θ (HRT) | Temps de séjour hydraulique | h ou j |
| θ_c (SRT) | Âge des boues | j |
| X | Concentration en MLSS dans le réacteur | mg/L |
| X_w, X_e | Concentration en boues (purge / effluent) | mg/L |
| S, S₀ | Concentration en substrat (sortie / entrée) | mg/L DCO ou DBO |
| Y | Coefficient de production de biomasse brut | kg MVS/kg DCO |
| Y_obs | Coefficient de rendement observé (net) | kg MVS/kg DCO |
| k_d | Coefficient de déclin endogène | j⁻¹ |
| k₁ | Constante cinétique (1er ordre) ou taux de désoxygenation | j⁻¹ |
| k₂ | Constante de réaération | j⁻¹ |
| L₀ (DBO∞) | DBO ultime | mg O₂/L |
| v_t | Vitesse terminale de chute (Stokes) | m/s |
| v₀ | Charge surfacique hydraulique (*overflow rate*) | m/h |
| C_V | Charge volumique | kg DCO/(m³·j) |
| F/M | Rapport nourriture/micro-organismes | kg DBO/(kg MVS·j) |
| G | Gradient de vitesse (Camp) | s⁻¹ |
| P_x | Production nette de biomasse | kg MVS/j |
| Re | Nombre de Reynolds | — |
| Fr | Nombre de Froude | — |
| TH | Titre hydrotimétrique (dureté) | °f ou mg/L CaCO₃ |
| TAC | Titre alcalimétrique complet | °f ou mg/L CaCO₃ |
| ρ_w | Masse volumique de l'eau | kg/m³ |
| μ_w | Viscosité dynamique de l'eau | Pa·s |
| ν | Viscosité cinématique | m²/s |
| η | Rendement d'épuration | % |
| C_s | Concentration à saturation en OD | mg/L O₂ |
| D₀ | Déficit initial en OD | mg/L |
| D_t | Déficit en OD au temps t | mg/L |
| θ_T | Coefficient de correction thermique | — |
| f | Taux de conversion / rendement d'élimination | — |
| k | Constante de réaction (générique) | variable selon ordre |
| r_A | Vitesse de consommation du réactif A | mg/(L·s) |
| [A]₀, [A]_t | Concentration initiale / au temps t | mg/L ou mol/L |
| C_D | Coefficient de traînée (particule) | — |
| d_p | Diamètre de particule | m |
| ψ | Facteur de sphéricité de particule | — |
| DCO | Demande chimique en oxygène | mg O₂/L |
| DBO₅ | Demande biochimique en oxygène (5 j, 20°C) | mg O₂/L |
| COT | Carbone organique total | mg C/L |
| MES | Matières en suspension | mg/L |
| MVS | Matières volatiles en suspension | mg/L |
| MLSS | Mixed Liquor Suspended Solids | mg/L |
| MLVSS | Mixed Liquor Volatile Suspended Solids | mg/L |
| TSS | Total Suspended Solids | mg/L |
| VSS | Volatile Suspended Solids | mg/L |
| CSTR | Continuous-flow Stirred Tank Reactor | — |
| PFR | Plug Flow Reactor | — |
| SBR | Sequencing Batch Reactor | — |
| MBR | Membrane Biological Reactor | — |
| MBBR | Moving Bed Biofilm Reactor | — |
| GAC | Granular Activated Carbon (charbon actif en grains) | — |
| DAF | Dissolved Air Flotation | — |
| AOP | Advanced Oxidation Processes | — |
| PFAS | Per- and Polyfluoroalkyl Substances | — |
| ZLD | Zero Liquid Discharge | — |

---

*Sources principales :*
- *Riffat R. (2013), Fundamentals of Wastewater Treatment and Engineering, CRC Press/IWA Publishing*
- *Metcalf & Eddy (2003), Wastewater Engineering: Treatment and Reuse, 4e éd., McGraw-Hill*
- *Mémento Degrémont®, SUEZ (édition numérique mise à jour)*
- *OMS, Guidelines for Drinking-water Quality, 4e éd., 2017*
- *Directive UE 2024/3019 (eaux urbaines résiduaires révisée, 27 novembre 2024)*
- *Directive UE 2020/2184 (eau potable, PFAS)*
