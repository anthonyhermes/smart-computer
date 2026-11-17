# Partie 1 – Bases, cadre et mode d'emploi
### Ouvrage de référence en traitement des eaux — Niveau expert

---

## 1.1. Périmètre, objectifs et public visé

### 1.1.1 Périmètre couvert

Cet ouvrage couvre l'ensemble des filières de traitement de l'eau, des eaux brutes superficielles et souterraines aux effluents industriels complexes, en passant par les eaux usées urbaines et les eaux de process. Sont traités : la production d'eau potable, l'assainissement collectif (stations d'épuration biologiques), les traitements industriels (galvanoplastie, agroalimentaire, pharmaceutique, microélectronique), la réutilisation des eaux épurées, ainsi que les approches *Zero Liquid Discharge* (ZLD) pour les sites en stress hydrique. Les résidus produits — boues physico-chimiques et biologiques, concentrats membranaires, charbons actifs usés, résines — font l'objet de dossiers dédiés.

Le traitement des eaux repose sur la combinaison d'opérations unitaires physiques (tamisage, décantation, filtration, flottation, évaporation), chimiques (coagulation-floculation, précipitation, oxydation, adsorption, neutralisation) et biologiques (boues activées, biofilm, digestion anaérobie). Ces opérations s'enchaînent en **filières** dont la conception doit répondre simultanément à des contraintes de qualité de l'eau produite, de performance d'abattement des polluants, de production de résidus et de coût d'exploitation.

### 1.1.2 Objectifs

- Fournir au praticien les bases théoriques nécessaires à la compréhension physico-chimique et biologique des procédés
- Proposer des outils de dimensionnement applicables directement sur le terrain, avec formules expliquées, ordres de grandeur et exemples chiffrés
- Décrire les pathologies les plus fréquentes, leurs causes et les actions correctives associées
- Intégrer les enjeux réglementaires actuels (PFAS, micropolluants, directive eaux urbaines révisée 2024/3019)

### 1.1.3 Parcours de lecture par profil

| Profil | Sections prioritaires | Outils terrain |
|---|---|---|
| Exploitant STEP urbaine | 1.3, 4.1–4.3, 10.1–10.6 | Fiches 4.1.5, 4.3.4, 10.4–10.5 |
| Concepteur / Ingénieur bureau d'études | 1.4, 3.1–3.5, 4.2, 5.1–5.4, 6.1–6.5 | Sections dimensionnement de chaque dossier |
| Industriel (effluents spécifiques) | 2.3, 7.1–7.7, 8.1–8.7, 9.1–9.6 | Fiches 7.7, 8.7 |
| Collectivité / maître d'ouvrage | 1.1, 2.2, 12.1–12.4 | Tableaux réglementaires 12.4 |
| Technicien de maintenance | 4.1.5, 4.2.4, 5.8, 10.1–10.6 | Checklists 10.4, 12.3 |

---

## 1.2. Comment utiliser l'ouvrage

### 1.2.1 Architecture générale

L'ouvrage est structuré en quatre ensembles fonctionnels :

1. **Socle théorique** (Parties 1–3) : bases, cadre réglementaire, outils de calcul transversaux
2. **Dossiers procédés** (Parties 4–9) : chaque procédé est traité de la théorie au terrain, avec formules, exemples numériques, diagnostics et fiches de réglage
3. **Exploitation et résidus** (Parties 10–11) : instrumentation, SCADA, KPI, gestion des boues et des sous-produits
4. **Ressources** (Parties 12–13) : cas d'études, annexes réglementaires, énergie, empreinte carbone, digitalisation

### 1.2.2 Conventions typographiques

| Signalétique | Signification |
|---|---|
| 📐 *Formule validée* | Relation dimensionnelle ou empirique d'usage courant, applicable directement |
| ⚠️ *Attention terrain* | Point critique d'exploitation ou d'écart par rapport au modèle idéal |
| 🔧 *Fiche terrain* | Procédure opératoire, tableau pathologies/remèdes ou checklist |
| 📊 *Exemple chiffré* | Application numérique complète, pas à pas |
| 🔗 *Renvoi* | Lien vers une autre partie de l'ouvrage où le sujet est approfondi |

### 1.2.3 Utilisation des formules

Chaque formule présentée est accompagnée de :
- La définition précise de chaque variable avec son unité SI
- Les hypothèses de validité et les limites d'application
- Au moins un exemple numérique résolu pas à pas
- Un ordre de grandeur des valeurs typiques rencontrées en pratique

---

## 1.3. Principes de conception et d'exploitation

### 1.3.1 L'approche multi-barrières

Le concept fondateur de la sécurité sanitaire de l'eau est celui des **barrières multiples** (*multiple barrier approach*). Il repose sur l'idée qu'aucun procédé isolé ne peut garantir à lui seul la qualité requise en toutes circonstances : chaque barrière représente un obstacle indépendant à la présence d'un contaminant dans l'eau distribuée ou rejetée. L'OMS définit sept niveaux de protection dans la production d'eau potable : protection du bassin versant, traitement de l'eau brute, stockage avant traitement, coagulation-floculation-clarification, filtration, désinfection, distribution. La défaillance d'une barrière ne doit pas entraîner le franchissement du contaminant jusqu'à l'utilisateur final si les barrières suivantes fonctionnent correctement.

En épuration des eaux usées, cette logique se transpose sous forme de traitement primaire (abattement des MES), secondaire (élimination de la DCO/DBO et des nutriments), tertiaire (désinfection, filtration, traitement des micropolluants) et quaternaire si nécessaire (membranes, charbon actif, AOP).

### 1.3.2 Cinq principes directeurs de conception

1. **Redondance** : prévoir au minimum deux ouvrages en parallèle pour chaque étape critique afin de maintenir le service lors des maintenances et des pics de charge. Cette règle est particulièrement importante pour les clarificateurs primaires et les bassins biologiques.

2. **Robustesse hydraulique** : dimensionner les ouvrages pour le débit de pointe (facteur de pointe *fp* de 2 à 3 pour les réseaux séparatifs, pouvant atteindre 10 à 15 pour les réseaux unitaires par temps de pluie). Un bassin d'égalisation peut être intercalé pour amortir les variations de débit et réduire la contrainte sur les procédés avals.

3. **Flexibilité opératoire** : permettre le réglage des paramètres clés (dosage de réactifs, âge des boues, retour de boues) dans des plages suffisamment larges pour s'adapter aux variations saisonnières et aux évolutions de la charge.

4. **Traçabilité et mesure** : instrumenter chaque procédé avec les capteurs permettant le suivi en continu des paramètres déterminants. Ce qui n'est pas mesuré ne peut pas être maîtrisé ni optimisé.

5. **Hiérarchie des polluants** : identifier en phase de conception les polluants *traceurs* ou *dimensionnants* qui gouvernent le choix et la taille des procédés. Dans une STEP urbaine, l'azote ammoniacal peut imposer l'âge des boues ; dans une filière industrielle, un métal ou un composé organique spécifique peut contraindre l'ensemble de la filière.

### 1.3.3 Adimensionnels fondamentaux de conception hydraulique

#### Nombre de Reynolds

Le **nombre de Reynolds** \(Re\) caractérise le régime d'écoulement d'un fluide dans un conduit ou autour d'un obstacle. Il représente le rapport des forces d'inertie aux forces visqueuses :

\[
Re = \frac{\rho \cdot V \cdot L}{\mu} = \frac{V \cdot L}{\nu}
\]

où :
- \(\rho\) = masse volumique du fluide (kg/m³)
- \(V\) = vitesse caractéristique de l'écoulement (m/s)
- \(L\) = dimension caractéristique : diamètre \(D\) pour un conduit circulaire, diamètre \(d_p\) pour une particule en sédimentation (m)
- \(\mu\) = viscosité dynamique (Pa·s = kg/(m·s))
- \(\nu = \mu / \rho\) = viscosité cinématique (m²/s)

**Interprétation physique** : lorsque \(Re\) est faible, les forces visqueuses dominent et l'écoulement est laminaire, ordonné en couches parallèles. Lorsque \(Re\) est élevé, les forces d'inertie l'emportent et l'écoulement devient turbulent, caractérisé par des tourbillons et un mélange intense.

| Régime | Valeur de *Re* (conduit) | Valeur de *Re* (particule) | Application pratique |
|---|---|---|---|
| Laminaire | *Re* < 2 000 | *Re* < 1 | Loi de Stokes applicable (décantation fine) |
| Transitoire | 2 000 < *Re* < 4 000 | 1 < *Re* < 10³ | Régime intermédiaire (sables moyens) |
| Turbulent | *Re* > 4 000 | *Re* > 10³ | Mélange, floculation, turbulence |

Pour la sédimentation d'une particule sphérique, la force de traînée dépend du régime d'écoulement autour de la particule, caractérisé par le *Re* particulaire :

\[
Re_p = \frac{v_t \cdot \rho_w \cdot d_p}{\mu_w \cdot \psi}
\]

où \(\psi\) est le facteur de forme (= 1 pour une sphère parfaite), \(v_t\) la vitesse terminale de chute (m/s) et \(d_p\) le diamètre de la particule (m).

**Viscosité cinématique de l'eau** en fonction de la température (valeurs à retenir) :

| T (°C) | ρ_w (kg/m³) | μ_w (10⁻³ Pa·s) | ν (10⁻⁶ m²/s) |
|---|---|---|---|
| 5 | 999,97 | 1,519 | 1,519 |
| 10 | 999,70 | 1,307 | 1,307 |
| 15 | 999,10 | 1,139 | 1,140 |
| 20 | 998,20 | 1,002 | 1,004 |
| 25 | 997,00 | 0,890 | 0,893 |
| 30 | 995,65 | 0,798 | 0,801 |

#### Nombre de Froude

Le **nombre de Froude** \(Fr\) est le rapport des forces d'inertie aux forces de gravité et s'applique aux écoulements à surface libre (canaux, déversoirs) :

\[
Fr = \frac{V}{\sqrt{g \cdot L_c}}
\]

où \(L_c\) est la profondeur hydraulique moyenne (m) et \(g = 9,81\) m/s².

- \(Fr < 1\) : régime fluvial (sous-critique), caractéristique des canaux d'amenée et des ouvrages de décantation
- \(Fr = 1\) : régime critique, à éviter dans les ouvrages de traitement (instabilités hydrauliques)
- \(Fr > 1\) : régime torrentiel (supercritique), observé aux déversoirs

#### Gradient de vitesse (nombre de Camp) G

Le **gradient de vitesse** \(G\) (s⁻¹) est le paramètre de conception fondamental des ouvrages de mélange et de floculation. Il quantifie l'intensité du cisaillement dans un réacteur agité et détermine la fréquence de collision entre particules, donc l'efficacité de la floculation :

\[
G = \sqrt{\frac{P}{\mu \cdot V}}
\]

où :
- \(P\) = puissance dissipée dans le fluide (W)
- \(\mu\) = viscosité dynamique du fluide (Pa·s)
- \(V\) = volume du réacteur (m³)

**Interprétation physique** : \(G\) représente la vitesse moyenne de déformation du fluide. Un \(G\) trop faible ne génère pas assez de collisions entre particules ; un \(G\) trop élevé rompt les flocs déjà formés. Le produit adimensionnel \(G \cdot t\) (où \(t\) est le temps de séjour hydraulique en secondes) représente le nombre total de collisions par particule pendant son séjour dans l'ouvrage.

**Plages opérationnelles** :

| Étape | G (s⁻¹) | G·t (adimensionnel) |
|---|---|---|
| Mélange rapide (coagulation) | 300 – 1 000 | 10 000 – 100 000 |
| Floculation lente | 10 – 75 | 30 000 – 200 000 |
| Flottation (DAF) | 50 – 100 | — |

**Exemple de calcul** : Un floculateur de volume \(V = 500\) m³ est agité par une turbine qui dissipe \(P = 2\) kW dans l'eau à 15°C (\(\mu = 1{,}139 \times 10^{-3}\) Pa·s) :

\[
G = \sqrt{\frac{2\,000}{1{,}139 \times 10^{-3} \times 500}} = \sqrt{3\,511} \approx 59 \text{ s}^{-1}
\]

Le temps de séjour hydraulique est \(\theta = V/Q = 500/0{,}05 = 10\,000\) s, soit \(G \cdot \theta = 59 \times 10\,000 = 590\,000\) — dans la plage de floculation efficace.

---

## 1.4. Rappels de base : unités, conversions, notations

### 1.4.1 Tableau des unités pratiques en traitement des eaux

| Grandeur | Unité SI | Unités pratiques | Facteurs de conversion |
|---|---|---|---|
| Débit volumique | m³/s | m³/h, m³/j, L/s, L/min | 1 m³/h = 2,778×10⁻⁴ m³/s ; 1 L/s = 3,6 m³/h |
| Concentration massique | kg/m³ | mg/L, g/m³, g/L | 1 mg/L = 1 g/m³ = 10⁻³ g/L |
| Masse volumique | kg/m³ | — | eau à 20°C : 998,2 kg/m³ |
| Viscosité dynamique | Pa·s | mPa·s = cP | eau à 20°C : 1,002×10⁻³ Pa·s = 1,002 cP |
| Viscosité cinématique | m²/s | mm²/s = cSt | eau à 20°C : 1,004×10⁻⁶ m²/s |
| Pression | Pa | bar, kPa, mCE | 1 bar = 10⁵ Pa = 10,2 mCE |
| Charge hydraulique surfacique | m³/(m²·h) = m/h | m³/(m²·j) = m/j | 1 m/h = 24 m/j |
| Charge organique volumique | kg DCO/(m³·j) | — | — |
| Énergie | J | kWh | 1 kWh = 3,6×10⁶ J |

> ⚠️ **Point critique** : En pratique, 1 mg/L = 1 g/m³. Pour convertir un débit de pollution massique, utiliser : flux (kg/j) = concentration (mg/L) × débit (m³/j) × 10⁻³.

### 1.4.2 Paramètres fondamentaux de qualité de l'eau

#### pH et constante d'ionisation de l'eau

Le pH est défini comme :

\[
\text{pH} = -\log_{10}[H^+]
\]

La constante d'ionisation de l'eau à 25°C est :

\[
K_e = [H^+][OH^-] = 10^{-14} \text{ (mol/L)}^2
\]

D'où la relation fondamentale :

\[
\text{pH} + \text{pOH} = 14 \quad \text{(à 25°C)}
\]

> ⚠️ La valeur de \(K_e\) varie avec la température : à 10°C, \(K_e \approx 10^{-14{,}54}\), soit un pH de neutralité de 7,27. En pratique de traitement, les valeurs de pH sont toujours référencées à la température de mesure.

#### Dureté totale (TH) et titre alcalimétrique complet (TAC)

Le **titre hydrotimétrique** (TH) mesure la concentration totale en ions calcium Ca²⁺ et magnésium Mg²⁺ :

\[
TH = [Ca^{2+}] + [Mg^{2+}] \quad \text{exprimé en mg/L de CaCO}_3 \text{ ou en °f (degrés français)}
\]

> 1 °f = 10 mg/L de CaCO₃ = 0,2 mmol/L de Ca²⁺ équivalent

Le **titre alcalimétrique complet** (TAC) mesure la teneur en espèces alcalines carbonatées et bicarbonates :

\[
TAC = 2[CO_3^{2-}] + [HCO_3^-] \quad \text{exprimé en mg/L de CaCO}_3
\]

Ces deux grandeurs constituent les paramètres d'entrée essentiels pour le calcul des indices de stabilité calcique (Langelier, Ryznar) et pour dimensionner les traitements de reminéralisation ou de décarbonatation.

#### Turbidité

La turbidité caractérise l'atténuation de la lumière par les matières en suspension et les colloïdes. Elle est mesurée en **NTU** (Nephelometric Turbidity Unit) ou en **FAU** (Formazin Attenuation Unit, équivalentes numériquement aux NTU pour les instruments modernes).

Ordres de grandeur indicatifs :
- Eau de rivière en basses eaux : 1 – 10 NTU
- Eau de surface en crue : 100 – 1 000 NTU
- Eau potable distribuée : < 1 NTU (objectif OMS)
- Eau d'alimentation membranes OI : < 0,1 NTU

#### Oxygène dissous (OD) — Table de saturation

La concentration à saturation \(C_s\) de l'oxygène dans l'eau pure dépend de la température et de la pression atmosphérique. Valeurs à 1 atm :

| T (°C) | Cs (mg/L O₂) |
|---|---|
| 5 | 12,8 |
| 10 | 11,3 |
| 15 | 10,1 |
| 20 | 9,1 |
| 25 | 8,2 |
| 30 | 7,5 |

#### DCO, DBO₅ et COT — Définitions et relations

| Paramètre | Définition | Unité | Remarques |
|---|---|---|---|
| **DCO** (Demande Chimique en Oxygène) | Oxygène nécessaire à l'oxydation chimique totale de la MO par K₂Cr₂O₇ | mg O₂/L | Mesure globale, rapide (2 h), inclut MO non biodégradable |
| **DBO₅** (Demande Biochimique en Oxygène à 5 j) | Oxygène consommé par la biodégradation aérobie pendant 5 j à 20°C | mg O₂/L | Mesure de la fraction biodégradable |
| **COT** (Carbone Organique Total) | Carbone total des composés organiques | mg C/L | Mesure directe par combustion catalytique |

**Relations pratiques** entre paramètres :

Pour une eau usée urbaine typique :
- DCO/DBO₅ ≈ 2,0 – 2,5 en entrée de STEP
- DCO/DBO₅ > 3 en sortie (présence accrue de MO réfractaire)
- DCO ≈ 2,67 × COT (si la MO est assimilée à du glucose : C₆H₁₂O₆)

Pour les effluents industriels, ce rapport peut dépasser 5 à 10, indiquant une forte fraction de DCO non biodégradable qui limite l'efficacité du traitement biologique seul.

La **formule empirique de la biomasse bactérienne** utilisée pour les bilans stœchiométriques est C₅H₇O₂N. Sa DCO équivalente est de **1,42 g DCO/g MVS** (matières volatiles en suspension), ce qui permet d'établir des bilans DCO complets sur une filière biologique.

### 1.4.3 Formules transversales fondamentales

#### Débit volumique et vitesse d'écoulement

La relation fondamentale entre débit, section et vitesse est :

\[
Q = V_{éc} \cdot A
\]

où \(Q\) est le débit volumique (m³/s), \(V_{éc}\) la vitesse d'écoulement (m/s) et \(A\) la section transversale de l'écoulement (m²).

**Interprétation** : cette équation de continuité est la base de tout calcul hydraulique. Appliquée à un clarificateur, elle relie le débit traité, la surface utile et la charge surfacique (vitesse de chute nominale).

#### Temps de séjour hydraulique (TSH ou HRT)

Le temps de séjour hydraulique théorique est le rapport du volume de l'ouvrage au débit qui le traverse :

\[
\theta = \frac{V}{Q}
\]

où \(\theta\) est exprimé en heures ou en jours selon les procédés. La valeur théorique est toujours supérieure ou égale au temps de séjour réel, qui tient compte des courts-circuits hydrauliques et du brassage imparfait.

> ⚠️ En pratique, le temps de séjour réel peut être déterminé par un essai traceur (injection d'un colorant ou d'un sel en bolus à l'entrée et mesure de sa concentration en sortie en fonction du temps). Le centroïde de la courbe de sortie du traceur donne le temps de séjour réel, qui est souvent inférieur au temps théorique \(\theta = V/Q\) en raison des phénomènes de court-circuit.

#### Âge des boues (SRT) et ratio F/M

L'**âge des boues** (Solids Retention Time, SRT ou \(\theta_c\)) est le paramètre de contrôle central des procédés biologiques à boues activées. Il représente le temps moyen de séjour des micro-organismes dans le système :

\[
\theta_c = \frac{V \cdot X}{Q_w \cdot X_w + Q_e \cdot X_e}
\]

où \(X\) est la concentration en MLSS dans le réacteur (mg/L), \(X_w\) et \(X_e\) les concentrations en boues dans la purge et l'effluent (mg/L), \(Q_w\) le débit de purge (m³/j) et \(Q_e\) le débit d'effluent (m³/j).

**Interprétation** : le SRT gouverne la sélection des micro-organismes dans le réacteur. Un SRT court favorise les bactéries à croissance rapide (hétérotrophes, élimination DBO). Un SRT long est nécessaire pour la nitrification (bactéries nitrifiantes à croissance lente). Pour l'élimination de la DBO à 18–25°C, un SRT de 3 jours est généralement suffisant ; à 10°C, des valeurs de 5 à 6 jours sont requises.

Le **ratio F/M** (Food to Microorganism ratio, rapport nourriture/micro-organismes) est lié au SRT et caractérise le point de fonctionnement sur la courbe de croissance microbienne :

\[
F/M = \frac{Q \cdot (S_0 - S)}{V \cdot X}
\]

exprimé en kg DBO/(kg MVS·j) ou kg DCO/(kg MVS·j).

| Plage de F/M | Phase de croissance | Application typique |
|---|---|---|
| F/M > 1,0 | Phase exponentielle | Procédé haute charge |
| F/M = 0,2 – 0,4 | Phase stationnaire / fin de phase | Boues activées conventionnelles |
| F/M ≈ 0,05 | Phase de déclin | Aération prolongée (faible charge) |

#### Charge surfacique et charge volumique

La **charge surfacique hydraulique** (CSH, souvent notée \(v_0\) ou *overflow rate* en anglais) est le débit par unité de surface de l'ouvrage :

\[
v_0 = \frac{Q}{A_s}
\]

exprimée en m/h ou m³/(m²·h). Pour un décanteur rectangulaire idéal, la charge surfacique est strictement égale à la vitesse de chute critique des particules qui sont éliminées à 100%.

La **charge volumique** (CV) est la masse de substrat apportée par unité de volume et de temps :

\[
C_V = \frac{Q \cdot S_0}{V}
\]

exprimée en kg DBO₅/(m³·j) ou kg DCO/(m³·j).

**Exemple numérique complet** — Bassin d'aération à boues activées :

Données : \(Q = 1\,800\) m³/j, \(S_0 = 300\) mg/L DBO₅, \(S = 25\) mg/L (effluent), HRT = 7 h, MLSS \(X = 2\,500\) mg/L, purge \(Q_w = 34\) m³/j avec \(X_w = 9\,000\) mg/L.

- Volume : \(V = Q \cdot \theta = 1\,800 \times (7/24) = 525\) m³
- SRT : \(\theta_c = (525 \times 2\,500)/(34 \times 9\,000) = 4{,}29\) j
- F/M : \(F/M = 1\,800 \times (300-25)/(525 \times 2\,500) = 0{,}38\) kg DBO₅/(kg MVS·j)
- Charge volumique : \(C_V = 1\,800 \times 0{,}30/525 = 1{,}03\) kg DBO₅/(m³·j)

Le F/M de 0,38 correspond à un fonctionnement en phase stationnaire tardive, typique des boues activées conventionnelles à faible charge.

#### Rendement d'épuration

Le rendement d'élimination d'un paramètre est calculé par :

\[
\eta = \frac{C_{entrée} - C_{sortie}}{C_{entrée}} \times 100\%
\]

Pour un bilan de masse en régime continu et permanent (*steady state*) :

\[
Q_{entrée} \cdot C_{entrée} = Q_{sortie} \cdot C_{sortie} + \text{flux éliminé (résidu ou dégradé)}
\]

Cette relation est la base de tout bilan de masse sur une filière ou un ouvrage. Elle s'applique à la DCO, aux MES, à l'azote, au phosphore, aux métaux et à tout paramètre conservatif.

#### Réacteurs idéaux : CSTR et PFR

Deux modèles idéaux encadrent le comportement des ouvrages de traitement :

**Le réacteur parfaitement agité (CSTR — Continuous-flow Stirred Tank Reactor)** suppose un mélange instantané et parfait du contenu : la concentration dans le réacteur est identique à la concentration en sortie. L'équation de bilan à l'état permanent pour une réaction du premier ordre est :

\[
r_A = \frac{A_0 - A_t}{\theta} \quad \text{ou} \quad \theta = \frac{A_0 - A_t}{k \cdot A_t}
\]

**Le réacteur piston (PFR — Plug Flow Reactor)** suppose que les éléments de fluide avancent sans mélange axial, comme des pistons. L'équation de bilan pour une réaction du premier ordre est :

\[
\theta = \frac{1}{k} \ln\frac{A_0}{A_t}
\]

**Comparaison pratique** : pour le même taux d'abattement d'un composé en cinétique de premier ordre, le PFR nécessite un volume de réacteur plus faible que le CSTR. En revanche, le CSTR absorbe mieux les variations brusques de charge (*chocs*) grâce à sa dilution élevée. En pratique, les bassins d'aération à boues activées à écoulement en bouchon (*plug-flow*) présentent de meilleures performances que les bassins complètement mélangés, mais sont moins tolérants aux variations de charge.

Pour une série de \(n\) réacteurs CSTR en cascade, le taux de conversion global est supérieur à celui d'un seul CSTR de même volume total et tend vers celui d'un PFR lorsque \(n\) augmente. Le taux de conversion global est calculé à partir de la concentration de sortie du dernier réacteur :

\[
f = \frac{A_0 - A_n}{A_0}
\]

### 1.4.4 Effet de la température sur les cinétiques biologiques

La cinétique des réactions biologiques est sensible à la température selon le modèle de van't Hoff–Arrhenius :

\[
k_T = k_{20} \cdot \theta^{(T - 20)}
\]

où \(k_T\) est le coefficient de réaction à la température \(T\) (°C), \(k_{20}\) le coefficient à 20°C et \(\theta\) le coefficient de correction thermique (sans dimension), qui varie de **1,02 à 1,25** selon le substrat et le type de procédé biologique.

**Conséquences pratiques** : une baisse de 10°C de la température de l'eau (passage de 20°C à 10°C, courant en hiver) peut diviser par 2 à 3 la vitesse de nitrification, nécessitant une augmentation significative du SRT pour maintenir les performances.

### 1.4.5 Tableau des notations utilisées dans l'ouvrage

| Symbole | Grandeur | Unité |
|---|---|---|
| \(Q\) | Débit volumique | m³/j ou m³/h |
| \(V\) | Volume de l'ouvrage | m³ |
| \(\theta\) | Temps de séjour hydraulique (HRT) | h ou j |
| \(\theta_c\) | Âge des boues (SRT) | j |
| \(X\) | Concentration en MLSS dans le réacteur | mg/L ou g/m³ |
| \(X_w, X_e\) | Concentration en boues dans la purge / l'effluent | mg/L |
| \(S, S_0\) | Concentration en substrat (sortie / entrée) | mg/L DCO ou DBO |
| \(Y\) | Coefficient de production de biomasse | kg MVS/kg DCO |
| \(k_d\) | Coefficient de déclin endogène | j⁻¹ |
| \(v_t\) | Vitesse terminale de chute (Stokes) | m/s ou m/h |
| \(v_0, v_s\) | Charge surfacique hydraulique (*overflow rate*) | m/h ou m³/(m²·j) |
| \(C_V\) | Charge volumique | kg DCO ou DBO/(m³·j) |
| \(F/M\) | Rapport nourriture/micro-organismes | kg DBO/(kg MVS·j) |
| \(G\) | Gradient de vitesse (Camp) | s⁻¹ |
| \(Re\) | Nombre de Reynolds | — |
| \(Fr\) | Nombre de Froude | — |
| \(TH\) | Titre hydrotimétrique (dureté) | °f ou mg/L CaCO₃ |
| \(TAC\) | Titre alcalimétrique complet | °f ou mg/L CaCO₃ |
| \(\rho_w\) | Masse volumique de l'eau | kg/m³ |
| \(\mu_w\) | Viscosité dynamique de l'eau | Pa·s (mPa·s = cP) |
| \(\nu\) | Viscosité cinématique | m²/s |
| \(\eta\) | Rendement d'épuration | % |
| \(C_s\) | Concentration à saturation en OD | mg/L |
| DCO | Demande chimique en oxygène | mg O₂/L |
| DBO₅ | Demande biochimique en oxygène à 5 j | mg O₂/L |
| COT | Carbone organique total | mg C/L |
| MES | Matières en suspension | mg/L |
| MVS | Matières volatiles en suspension | mg/L |
| MLSS | Mixed Liquor Suspended Solids | mg/L |
| MLVSS | Mixed Liquor Volatile Suspended Solids | mg/L |
| TSS | Total Suspended Solids | mg/L |
| VSS | Volatile Suspended Solids | mg/L |
| HRT | Hydraulic Retention Time (= θ) | h ou j |
| SRT | Solids Retention Time (= θc) | j |
| CSTR | Completely Stirred Tank Reactor | — |
| PFR | Plug Flow Reactor | — |

---

*Sources principales : Riffat R. (2013), Fundamentals of Wastewater Treatment and Engineering, CRC Press/IWA Publishing ; Metcalf & Eddy (2003), Wastewater Engineering: Treatment and Reuse, 4e éd., McGraw-Hill ; Mémento Degrémont®, SUEZ (édition numérique) ; OMS, Guidelines for Drinking-water Quality, 4e éd.*
