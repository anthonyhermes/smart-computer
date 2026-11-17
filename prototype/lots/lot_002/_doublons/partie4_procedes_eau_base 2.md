# Partie 4 – Dossiers procédés « eau de base »

> **Conventions** : 📐 Formule validée terrain · ⚠️ Point critique · 🔧 Application pratique · 📊 Donnée de référence  
> Équations numérotées **(4.x)**. Concentrations en **mg/L** sauf mention contraire.

Cette partie regroupe les procédés fondamentaux rencontrés en traitement de l’eau et des eaux usées : prétraitements, clarification physico-chimique, filtration granulaire, traitement biologique et désinfection. L’approche retenue est volontairement opérationnelle : pour chaque procédé, le mécanisme, les variables de commande, les fenêtres usuelles de fonctionnement, les dérives typiques et les actions correctives sont explicités.

---

## 4.1. Dossier « Prétraitements »

Les **prétraitements** protègent les équipements aval, réduisent l’abrasion, limitent les obstructions et stabilisent le fonctionnement de la filière globale.[web:577][web:587] En station d’épuration, ils concernent principalement le dégrillage, le dessablage, le déshuilage-dégraissage et l’égalisation hydraulique.[web:577]

### 4.1.1 Dégrillage

Le dégrillage a pour objectif de retenir les flottants, lingettes, plastiques, morceaux fibreux et corps grossiers susceptibles d’endommager les pompes, de colmater les conduites ou de perturber les ouvrages biologiques.[web:577]

📐 La vitesse à travers la section libre d’une grille se vérifie par :
\[
V_g = \frac{Q}{S_{libre}} \quad \text{(4.1)}
\]

Les vitesses usuelles sont :
- **Canal amont** : 0,3–0,6 m/s, pour éviter la décantation dans le canal d’approche.
- **À travers grille propre** : 0,6–1,2 m/s en pointe, afin d’éviter les dépôts excessifs tout en assurant une capture correcte des refus.[web:590]

| Type de grille | Espacement | Usage |
|---|---:|---|
| Dégrillage grossier | 20–50 mm | Protection pompes / by-pass |
| Dégrillage moyen | 10–20 mm | STEP urbaine standard |
| Dégrillage fin | 3–10 mm | Protection équipements sensibles, MBR |
| Tamisage très fin | < 3 mm | Réutilisation, procédés spéciaux |

⚠️ Une grille dimensionnée trop serrée sans système de nettoyage adapté augmente les pertes de charge, provoque un débordement du canal et crée un risque d’entraînement de refus vers l’aval. En exploitation, la surveillance du **niveau amont/aval** est le meilleur indicateur de colmatage.

### 4.1.2 Dessablage

Le dessablage extrait les particules minérales denses, typiquement de granulométrie supérieure à 200 µm, afin de limiter l’usure des pompes et la formation de dépôts dans les canaux et ouvrages.[web:587] Le domaine normal de dessablage concerne principalement les particules de densité voisine de 2,65, assimilées à des grains minéraux.[web:587]

Pour un dessableur horizontal, le principe repose sur la comparaison entre vitesse horizontale et vitesse de chute. La condition simplifiée de capture est :

📐
\[
\frac{H}{V_s} \leq \frac{L}{V_h} \quad \text{(4.2)}
\]

avec :
- \(H\) : hauteur d’eau (m)
- \(V_s\) : vitesse de chute de la particule (m/s)
- \(L\) : longueur du dessableur (m)
- \(V_h\) : vitesse horizontale (m/s)

Ordres de grandeur usuels :
- vitesse horizontale contrôlée : **0,25–0,40 m/s** ;
- temps de séjour : **30–90 s** ;
- cible granulométrique : **≥ 200 µm**.[web:587]

🔧 Le dessableur aéré améliore la séparation organique/minérale grâce à une turbulence contrôlée. L’air injecté crée un mouvement hélicoïdal qui maintient les matières organiques en suspension tout en laissant déposer les particules minérales plus denses.[web:587][web:590]

### 4.1.3 Déshuilage – dégraissage

Le déshuilage vise l’élimination des huiles libres et des graisses flottantes. Il est souvent couplé au dessablage sur eaux usées urbaines ou utilisé en traitement industriel sur effluents agroalimentaires, garages, ateliers mécaniques et traitements de surface.

Le mécanisme repose sur la flottation gravitaire ou assistée des gouttelettes de densité inférieure à l’eau. La vitesse de remontée théorique d’une goutte sphérique en régime de Stokes est :

📐
\[
V_r = \frac{g \cdot d^2 \cdot (\rho_e - \rho_h)}{18\mu} \quad \text{(4.3)}
\]

avec \(d\) le diamètre de goutte, \(\rho_e\) la masse volumique de l’eau, \(\rho_h\) celle de l’huile et \(\mu\) la viscosité dynamique.

⚠️ Cette relation n’est valable que pour des gouttes libres et non émulsionnées. Dès qu’il existe une émulsion stable, un simple séparateur gravitaire ne suffit plus ; il faut alors envisager ajustement de pH, coagulant, polymère ou flottation à air dissous.

### 4.1.4 Bassin d’égalisation

Le bassin d’égalisation amortit les variations de débit, de charge organique, de pH et parfois de température. Il protège en particulier les filières biologiques, les membranes et les traitements physico-chimiques sensibles aux pointes.

📐 Le volume minimal d’égalisation peut être approché par le bilan différentiel entre débit entrant et débit sortant cible :
\[
V_{eq,min} = \int (Q_{in}(t) - Q_{out,cible})\,dt \quad \text{(4.4)}
\]

En pratique, un premier pré-dimensionnement peut être obtenu par :
\[
V_{eq} \approx (Q_{pointe} - Q_{traité}) \cdot \Delta t \quad \text{(4.5)}
\]

🔧 Le bassin d’égalisation doit presque toujours être **agité ou aéré faiblement** afin d’éviter la décantation des MES, la fermentation, la production de sulfures et les odeurs. Un mélange trop intense augmente en revanche la consommation énergétique et peut remettre en émulsion des graisses.

### 4.1.5 Fiches terrain – pathologies et réglages

| Symptôme | Cause probable | Vérification | Action corrective |
|---|---|---|---|
| Débordement en tête | Grille colmatée | ΔH amont/aval | Nettoyage, augmentation fréquence ratissage |
| Sable organique mal lavé | Aération dessableur insuffisante | Teneur MO sur sable | Ajuster débit d’air |
| Graisses en aval | Temps de séjour insuffisant | Observation flottants | Réduire débit instantané, raclage plus fréquent |
| Odeurs bassin d’égalisation | Zone morte / anoxie | Redox, H₂S | Reprendre brassage, aération légère |

---

## 4.2. Dossier « Coagulation – clarification – filtration granulaires »

La coagulation-floculation transforme une suspension colloïdale stable en flocs séparables par décantation, flottation ou filtration.[web:38][web:582] La clarification et la filtration granulaire constituent ensuite les barrières de séparation solide-liquide de base.

### 4.2.1 Bases physico-chimiques

Les colloïdes sont stabilisés par leur charge de surface et leur potentiel zêta. La coagulation vise la **déstabilisation** par neutralisation de charge, compression de double couche, adsorption ou pontage polymérique.[web:38][web:582]

📐 Le gradient de vitesse en mélange rapide s’exprime par :
\[
G = \sqrt{\frac{P}{\mu V}} \quad \text{(4.6)}
\]

Ordres de grandeur usuels :
- coagulation flash-mix : **G = 300–1 000 s⁻¹**, temps 10–60 s ;
- floculation lente : **G = 20–80 s⁻¹**, temps 10–30 min.

Le critère de Camp est :
\[
G \cdot t \quad \text{(4.7)}
\]
avec des plages typiques de **10⁴ à 10⁵** pour la floculation, selon la nature de l’eau et des polymères.

⚠️ Le **pH de coagulation** est déterminant, car il contrôle la spéciation de l’aluminium ou du fer et donc la formation des hydroxydes adsorbants. Une eau alcaline faible peut nécessiter un apport d’alcalinité.

### 4.2.2 Jar-tests : protocole, calculs, interprétation

Le **jar-test** est l’outil de référence pour déterminer la dose optimale de coagulant, de floculant et éventuellement le pH cible.[web:435][web:581] Il permet aussi d’observer la cinétique de formation du floc, sa densité et la clarté du surnageant.[web:580][web:49]

Protocole type :
1. Mesurer à t₀ : pH, turbidité, alcalinité, UV254, température, éventuellement zêta potentiel.[web:580]
2. Réaliser un balayage de dose coagulant.
3. Ajuster si nécessaire le pH.
4. Ajouter le polymère après la phase de mélange rapide.
5. Effectuer agitation rapide puis lente.
6. Laisser décanter 20–30 min et mesurer le surnageant.[web:49]

📐 La dose massique de réactif est calculée par :
\[
\dot m = D \cdot Q \cdot 10^{-3} \quad \text{(4.8)}
\]

Critères d’optimisation du jar-test :
- turbidité résiduelle minimale ;
- flocs denses et rapides à décanter ;
- pH final compatible avec la filière ;
- consommation minimale de réactifs ;
- volume de boues acceptable.[web:580][web:581]

### 4.2.3 Décanteurs, flottateurs et filtres à sable

#### Décantation

Le critère fondamental est la charge surfacique :
\[
C_s = \frac{Q}{S} \quad \text{(4.9)}
\]

Pour une eau coagulée :
- décanteur conventionnel : **1–3 m/h** ;
- lamellaire : **5–15 m/h**.

#### Flottation à air dissous (DAF)

La flottation est particulièrement performante sur eaux riches en algues, graisses ou flocs légers. Le Mémento SUEZ indique qu’en eau de surface peu chargée mais riche en algues, la flottation peut être préférable à la décantation, avec parfois des boues plus concentrées et une dose de coagulant réduite.[web:400]

#### Filtration granulaire

La vitesse de filtration vaut :
\[
V_f = \frac{Q}{S_f} \quad \text{(4.10)}
\]

Valeurs usuelles :
- sable rapide : **5–10 m/h** ;
- bicouche sable/anthracite : **8–15 m/h** ;
- filtration directe : uniquement pour eaux faiblement turbides et avec coagulation correctement maîtrisée.[web:400]

⚠️ Une “crevaison” de filtre se traduit par une hausse brutale de turbidité en sortie. Les causes typiques sont une mauvaise expansion au lavage, des boules de boues, un média usé ou une répartition hydraulique dégradée.[web:400]

### 4.2.4 Fiches terrain : réglages et défauts typiques

| Défaut | Cause dominante | Indicateur | Réponse |
|---|---|---|---|
| Floc fin, cassant | Sous-dose polymère ou G trop élevé | Observation jar-test | Réduire énergie de floculation, ajuster polymère |
| Floc volumineux et léger | Surdose polymère | DAF surchargé, décantation lente | Diminuer polymère |
| Turbidité sortie décanteur | Coagulation instable | pH, TAC, turbidité | Refaire jar-test, corriger alcalinité |
| Filtre qui colmate vite | Clarification insuffisante | ΔP rapide | Corriger amont, revoir lavage |

---

## 4.3. Dossier « Traitement biologique »

Le traitement biologique convertit la pollution carbonée et azotée grâce à l’activité microbienne. Les filières à boues activées, MBBR et MBR reposent sur le même socle : croissance microbienne, transfert d’oxygène, temps de séjour des boues et maîtrise des équilibres nitrification/dénitrification.[web:528][web:530]

### 4.3.1 Boues activées : F/M, SRT, OD, charges

Le ratio charge massique / biomasse se calcule par :

📐
\[
F/M = \frac{Q \cdot S_0}{V \cdot X} \quad \text{(4.11)}
\]

avec :
- \(Q\) : débit (m³/j)
- \(S_0\) : substrat entrant, souvent DBO₅ ou DCO biodégradable (kg/m³)
- \(V\) : volume du bassin (m³)
- \(X\) : biomasse (kg MVS/m³)

Le **temps de séjour des boues** est :
\[
SRT = \theta_c = \frac{V X}{Q_w X_w + Q_e X_e} \quad \text{(4.12)}
\]

Plages usuelles :
- faible charge : **F/M = 0,05–0,20 kg DBO₅/(kg MVS·j)** ;
- nitrification stable : **SRT > 8–12 j** à 20°C, plus élevé à basse température ;
- OD en zone aérée : **1,5–2,5 mg/L**.

### 4.3.2 Nitrification – dénitrification

La nitrification consomme alcalinité et oxygène. La stœchiométrie globale conduit à une consommation théorique de l’ordre de **4,57 g O₂/g N-NH₄⁺ oxydé**, avec une plage pratique de **4,3–4,6** en exploitation selon les rendements de croissance. La dénitrification restitue une partie de l’alcalinité et réduit la demande nette en oxygène.

⚠️ La nitrification est très sensible à la température, au SRT et aux toxiques. Une perte de nitrification doit conduire à vérifier en priorité : température, ammonium libre, pH, alcalinité, DO, charge toxique et âge des boues.

### 4.3.3 MBR et MBBR

Le **MBBR** augmente la biomasse totale grâce au biofilm supporté sur médias mobiles. Il est robuste aux variations de charge mais nécessite une bonne maîtrise hydraulique et du dégagement des médias.

Le **MBR** couple un réacteur biologique à une membrane MF/UF. Il permet un abattement poussé des MES et bactéries, avec un MLSS élevé, mais introduit des contraintes fortes de colmatage, d’aération de membrane et de nettoyage chimique.

### 4.3.4 Pathologies et dépannage

| Pathologie | Cause probable | Signal | Action |
|---|---|---|---|
| Bulking filamenteux | F/M faible, DO bas, carence nutritive | SVI élevé | Relever DO, corriger nutriments, diagnostic microscopique |
| Moussage | Nocardia, surfactants | Mousse brune stable | Écumer, réduire graisse amont, ajuster SRT |
| Pertes de nitrification | T faible, toxiques, SRT faible | NH₄ sortie | Augmenter SRT, vérifier toxiques et alcalinité |
| Boues diffuses | Flocs faibles | MES sortie | Réduire cisaillement, corriger charge / nutriments |

---

## 4.4. Dossier « Désinfection »

La désinfection vise l’inactivation des micro-organismes pathogènes par des moyens chimiques ou physiques. Le choix du procédé dépend du niveau d’abattement requis, de la qualité d’eau, du besoin ou non d’un résiduel, et du risque de sous-produits.[web:511][web:513][web:518]

### 4.4.1 Chlore, chloramines, dioxyde de chlore

Le concept central est le **CT** :

📐
\[
CT = C \times t \quad \text{(4.13)}
\]

avec \(C\) la concentration résiduelle (mg/L) et \(t\) le temps de contact effectif (min). Le CT requis dépend du micro-organisme, du pH et de la température.

- **Chlore libre** : désinfection rapide, mais sous-produits possibles.
- **Chloramines** : désinfection plus lente mais résiduel plus stable en réseau.
- **Dioxyde de chlore** : efficace sur biofilm et goûts/odeurs, mais chlorites/chlorates à surveiller.

### 4.4.2 UV : critères de conception

La dose UV est :
\[
D_{UV} = I \times t \quad \text{(4.14)}
\]

avec \(D_{UV}\) en mJ/cm², \(I\) l’intensité et \(t\) le temps d’exposition. Les UV sont particulièrement efficaces sur Cryptosporidium, avec des doses de l’ordre de 10–20 mJ/cm² pour plusieurs log d’abattement.[web:400][web:511]

⚠️ Le critère de conception réel est lié à la **transmittance UV (UVT)**, à l’encrassement des gaines et à l’hydraulique de la chambre, pas uniquement à la puissance installée.[web:512]

### 4.4.3 Ozone et AOP simples

L’ozone est à la fois oxydant et désinfectant. Son efficacité dépend du transfert gaz-liquide, du temps de contact et de la demande en ozone de l’eau.[web:513] Il est très utile pour goûts/odeurs, micropolluants et amélioration de la biodégradabilité, mais peut former des bromates si bromures et pH élevé sont présents.

### 4.4.4 Sous-produits et maîtrise

| Sous-produit | Procédé | Facteurs favorisants | Maîtrise |
|---|---|---|---|
| THM | Chloration | MON élevée, temps de contact | Réduire précurseurs, optimiser pH |
| AHA | Chloration | Même logique | Réduire MON, limiter surchloration |
| Bromates | Ozonation | Br⁻, pH élevé | Abaisser pH, réduire ozone spécifique |
| Chlorites/chlorates | ClO₂ / hypochlorite | Stockage réactif, dose | Contrôler qualité réactif |

---

## Intégration inter-parties

Cette partie doit être lue conjointement avec la Partie 3 pour les bilans de débit et de charge, avec la Partie 5 pour les membranes comme barrières avancées, avec la Partie 8 pour les micropolluants/PFAS et avec la Partie 10 pour les indicateurs d’exploitation et le dépannage.
