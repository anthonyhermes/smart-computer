# Partie 3 — Outils de conception et de calcul pour le traitement de l'eau

## Légende des niveaux de lecture

| Icône | Signification | Usage |
|-------|--------------|-------|
| 📐 | Formule validée terrain | Référence technique validée |
| ⚠️ | Piège à éviter | Erreur fréquente — vigilance |
| 🔧 | Astuce exploitation | Conseil exploitation |
| 📊 | Exemple chiffré | Calcul illustratif |
| 🔗 | Renvoi croisé | Vers autre section/partie |
| 🟢 | Fiche terrain | Fiche opérationnelle |
| 🌳 | Arbre de décision | Aide au diagnostic visuel |
| ⭐ | KPI | Indicateur clé de performance |
| 🛡️ | Consigne sécurité | HSE — obligatoire |
| 📜 | Réglementation | Norme ou arrêté applicable |

## Index des formules et protocoles

- §3.1 Bilans de matière et de débit
- §3.2 Bases de dimensionnement hydraulique et opérations unitaires
- §3.3 Formules transversales de traitement
- §3.4 Indices et critères d’interprétation
- §3.5 Outils numériques, templates et retours d’expérience

---

## 3.1 Bilans de matière et de débit

### 3.1.1 Principe général

📐 **d(V·C)/dt = Qin·Cin − Qout·Cout + r·V** (3.1)

En régime permanent :
- Sans réaction : **Qin·Cin = Qout·Cout** (3.2)
- Sans variation de concentration et sans réaction : **Qin = Qout**
- Avec nitrification : **r = −kNH·X**

📊 **Exemple avec réaction — bassin d’aération avec nitrification**
- Q = 2000 m³/j
- [NH₄⁺]in = 40 mg/L
- V = 1200 m³
- X = 2500 mg/L
- kNH = 0,05 gN/(gMVS·j)
- r = −125 gN/(m³·j)
- Bilan en régime permanent : Q·Cin − Q·Cout + r·V = 0
- [NH₄⁺]out = 15 mg/L N-NH₄

⚠️ En présence de by-pass, purge, concentrat, filtrat ou recirculation, tous les flux doivent être inventoriés avant d’appliquer le bilan.

### 🟢 FICHE TERRAIN 3.1.1 — Calcul du débit de pointe

| | |
|---|---|
| 🔴 **Symptômes** | Surcharge hydraulique, dépassement de charge surfacique, turbidité en sortie |
| 🔍 **Diagnostic** | 1. Relever Qph max sur l’automate (m³/h). 2. Calculer fp = Qph / (Qmoy·jour/24). 3. Comparer au débit de conception. 4. Vérifier le volume du bassin d’égalisation si présent. |
| ✅ **Actions** | Ajuster la régulation pompe, activer le by-pass tampon, ou prévoir un bassin tampon si fp reste trop élevé. |
| ⚠️ **Piège terrain** | Ne pas confondre débit de pointe horaire avec débit journalier moyen ramené à l’heure. |
| 📊 **Référence** | fp domestique : 1,5–2,5 ; fp industriel : 2,0–3,5 ; agroalimentaire : 3,5–5,0 |

| Type d’effluent | fp typique | Bassin tampon requis ? |
|----------------|-----------|----------------------|
| EU domestiques | 1,5–2,5 | Non si fp < 2,5 |
| EU mixte | 2,0–3,0 | Recommandé si fp > 2,5 |
| Industriel agroalimentaire | 3,0–5,0 | Oui |
| Lixiviat CET | 1,5–2,0 | Non |
| Eaux de pluie collectées | 5,0–15,0 | Oui |

### 3.1.2 Mélange de flux

📐 **Cmix = (Q₁·C₁ + Q₂·C₂) / (Q₁ + Q₂)** (3.3)

📊 Exemple : Q₁ = 500 m³/h, DCO₁ = 300 mg/L, Q₂ = 50 m³/h, DCO₂ = 800 mg/L → **Cmix = 345 mg/L**

🔧 Pour trois flux ou plus, appliquer le bilan par itération ou sous forme matricielle.

### 🟢 FICHE TERRAIN 3.1.2 — Diagnostic mélange de flux

| | |
|---|---|
| 🔴 **Symptômes** | Concentration d’entrée anormalement élevée ou très variable |
| 🔍 **Diagnostic** | 1. Vérifier l’étalonnage des débitmètres. 2. Calculer Cmix théorique. 3. Comparer à la mesure en ligne. 4. Réaliser un jar-test si nécessaire. |
| ✅ **Actions** | Ajuster le ratio Q₁/Q₂ ou neutraliser/prétraiter le flux le plus concentré. |
| ⚠️ **Piège terrain** | Des pH très différents peuvent provoquer une précipitation dans la canalisation avant traitement. |
| 📊 **Référence** | Écart acceptable calcul/mesure : ±10 % ; alerte au-delà de 20 % |

### 3.1.3 Recirculation, HRT et SRT

📐 **QR = α·Q** (3.4)

📐 **Qclar = Q·(1+α)** (3.5)

📐 **XR ≈ X/α** si Xe ≈ 0 (3.6)

📐 **θH = V/Q** (3.10)

📐 **θc = X·V / (Qw·Xw + Qe·Xe)** (3.11)

| Ouvrage | θH typique | Plage acceptable |
|---------|-----------|-----------------|
| Bassin d’aération | 6–24 h | 4–48 h |
| Décanteur primaire | 1,5–3 h | 1–4 h |
| Bassin d’égalisation | 2–8 h | 1–12 h |
| Filtre à sable | 5–15 min | 3–30 min |
| Réacteur UV | 5–30 s | 2–60 s |
| Digesteur anaérobie | 20–30 j | 15–40 j |

### 🟢 FICHE TERRAIN 3.1.3 — Temps de séjour hydraulique

| | |
|---|---|
| 🔴 **Symptômes** | Rendement biologique insuffisant, charge hydraulique trop forte |
| 🔍 **Diagnostic** | 1. Relever V. 2. Relever Q moyen journalier. 3. Calculer θH. 4. Comparer aux plages nominales. |
| ✅ **Actions** | Si θH est trop court, réduire le débit ou activer l’égalisation. Si θH est trop long, surveiller la fermentation et purger si besoin. |
| ⚠️ **Piège terrain** | Les courts-circuits hydrauliques faussent fortement le θH théorique. |
| 📊 **Référence** | Test au traceur recommandé périodiquement pour vérifier le volume utile réel. |

### 3.1.4 Bilan de solides — production de boues

📐 **Yobs = Y / (1 + kd·θc)** (3.8)

📐 **Px = Yobs·(S₀−S)·Q** (3.9)

📐 **Qw = X·V / (θc·Xw)** (3.39)

| Paramètre | Définition | Unité | Valeur typique |
|-----------|-----------|-------|---------------|
| Y | Rendement de synthèse brut | g MVS/g DCO | 0,45–0,60 |
| kd | Taux de déclin endogène | j⁻¹ | 0,04–0,10 |
| θc | Âge des boues | j | 5–20 (carbone), 15–30 (nitrification) |
| Yobs | Rendement net | g MVS/g DCO | 0,20–0,40 |

📊 Exemple : Q = 2000 m³/j, S₀−S = 270 mg/L DCO, Yobs = 0,29 → **Px = 157 à 159 kg MVS/j**

⚠️ Intégrer les MES inertes et la fuite de MES en sortie si elles sont significatives.

### 🟢 FICHE TERRAIN 3-T2 — Bilan rapide de production de boues

| | |
|---|---|
| 🔴 **Symptômes** | Dérive du SRT, surcharge du filtre-presse, excès ou défaut de boues |
| 🔍 **Diagnostic** | 1. Mesurer X et V. 2. Relever Qw et Xw. 3. Calculer θc. 4. Comparer à la cible. 5. Déduire Qw cible. |
| ✅ **Actions** | Ajuster immédiatement la purge Qw. Vérifier Xw par mesure directe. |
| ⚠️ **Piège terrain** | Intégrer Qe·Xe si les MES effluent dépassent 10 mg/L. |
| 📊 **Référence** | Exemple type : V = 2000 m³, X = 3000 mg/L, θc = 12 j, Xw = 15000 mg/L → Qw ≈ 33 m³/j |

**Protocole de mesure de Xw**
1. Prélever 1 L de boues à la purge.
2. Homogénéiser 30 s.
3. Filtrer sur papier pré-taré.
4. Sécher à 105°C pendant 24 h.
5. Calculer Xw en mg/L à partir de la masse sèche.
6. Calciner à 550°C si détermination MVS nécessaire.

🛡️ Porter les EPI adaptés et désinfecter le poste de travail après manipulation.

### 3.1.5 Vérification du rendement de filière

📐 **η = (1 − Cout/Cin) × 100 %** (3.24)

📐 **ηtotal = 1 − Π(1−ηi)** (3.25)

### 🟢 FICHE TERRAIN 3.1.5 — Vérification du rendement

| | |
|---|---|
| 🔴 **Symptômes** | Effluent hors norme sur DCO, MES ou azote |
| 🔍 **Diagnostic** | 1. Mesurer Cin et Cout pour chaque étape. 2. Calculer ηi. 3. Calculer ηtotal. 4. Identifier l’étape limitante. |
| ✅ **Actions** | Revoir les paramètres de l’étape défaillante : dosage, temps de contact, lavage, aération. |
| ⚠️ **Piège terrain** | Un bon rendement global peut masquer une étape défaillante compensée par les suivantes. |
| 📊 **Référence** | Toujours analyser le rendement étape par étape. |

### ⭐ Synthèse KPI — §3.1

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| fp débit de pointe | — | 1,5–2,5 | 2,5–3,5 | > 3,5 | Activer égalisation |
| θH bassin aération | h | 6–24 | 4–6 | < 4 | Réduire débit ou augmenter volume utile |
| θc | j | 10–20 | 5–10 | < 5 | Réduire Qw, vérifier décanteur |
| Yobs | g MVS/g DCO | 0,20–0,35 | 0,35–0,45 | > 0,45 | Vérifier inhibition et paramètres cinétiques |
| Px | kg MVS/j | Selon calcul | ±20 % | ±40 % | Mesure directe Qw × Xw |
| η filière DCO | % | > 90 | 80–90 | < 80 | Diagnostic par étape |

### Tableau diagnostic §3.1

| Problème | Paramètre à vérifier | Seuil normal | Seuil alerte | Action |
|----------|---------------------|-------------|-------------|--------|
| SRT trop haut | Qw, Xw | θc 10–20 j | > 25 j | Augmenter Qw |
| SRT trop bas | Qw trop élevé | θc 10–20 j | < 6 j | Réduire Qw |
| Cmix anormal | Débitmètres, by-pass | ±10 % | > 20 % | Vérifier comptage et fuites |
| θH trop court | Débit entrant | 6–24 h | < 4 h | Activer égalisation |
| Production de boues trop forte | Yobs, kd | ±15 % | > 40 % | Revoir hypothèses et inhibition |
| Rendement DCO faible | ηi | > 90 % | < 80 % | Identifier l’étape limitante |

### 🌳 Arbre de décision — Diagnostic bilans de matière

```mermaid
flowchart TD
    A[Effluent non conforme] --> B{Rendement global < 90 % ?}
    B -->|Oui| C{Étape limitante identifiée ?}
    B -->|Non| D[Vérifier dosage réactifs]
    C -->|Biologie| E{θc dans la plage ?}
    C -->|Physico-chimie| F[Reprendre jar-test]
    E -->|Trop court| G[Réduire purge Qw]
    E -->|Trop long| H[Augmenter purge Qw]
    E -->|Oui| I{θH correct ?}
    I -->|Non| J[Adapter débit d'alimentation]
    I -->|Oui| K[Rechercher inhibition ou défaut analytique]
```

---

## 3.2 Bases de dimensionnement hydraulique et opérations unitaires

### 3.2.1 Vitesses caractéristiques

| Ouvrage | Paramètre | Formule | Plage typique |
|---------|-----------|---------|--------------|
| Canal d’amenée | v = Q/A | vitesse d’écoulement | 0,3–1,0 m/s |
| Dégrilleur | v = Q/(n·e·h) | vitesse inter-barreaux | 0,6–1,2 m/s |
| Dessableur | vh = Q/(L·h) | vitesse horizontale | 0,15–0,30 m/s |
| Décanteur lamellaire | vs = Q/Aplan | vitesse de montée | 2–10 m/h |
| Décanteur statique | CS = Q/A | charge surfacique | 0,5–3 m/h |
| Filtre à sable | vf = Q/A | vitesse de filtration | 5–12 m/h |
| DAF | CSDAF = Q/A | charge surfacique | 5–20 m/h |

⚠️ La charge surfacique est le paramètre central des ouvrages de séparation liquide/solide.

### 🟢 FICHE TERRAIN 3-T4 — Vérification clarificateur secondaire

| | |
|---|---|
| 🔴 **Symptômes** | Boues en suspension dans l’effluent, pertes de MES |
| 🔍 **Diagnostic** | 1. Calculer la charge surfacique massique. 2. Comparer au flux limite selon le SVI. 3. Vérifier α et Qpointe. |
| ✅ **Actions** | Augmenter la surface ou réduire la charge hydraulique et massique. |
| ⚠️ **Piège terrain** | Vérifier l’indice de boue avant de conclure à un sous-dimensionnement hydraulique. |
| 📊 **Référence** | SVI 100–150 mL/g → flux limite 5–7 kg/m²·h ; SVI > 200 → < 3 kg/m²·h |

### 3.2.2 Charge surfacique et décantation

📐 **η = vs/CS** si vs < CS ; **η = 1** si vs ≥ CS (3.12–3.13)

📐 **vs = g·dp²·(ρp−ρw) / (18·µw)** (3.14)

📊 Exemple : particule argileuse de 5 µm à 20°C → vs ≈ 0,079 m/h.

🔧 Pour les particules fines, une coagulation-floculation ou une flottation est souvent nécessaire avant séparation.

### 3.2.3 Décantation lamellaire

📐 **VH = Q / Ssol**

📐 **Seff = N × Slamelle × cos(α)**

Paramètres géométriques critiques :
- angle des lamelles : 55 à 60°
- espacement entre plaques : 40 à 80 mm

📊 Indicateurs de performance : turbidité eau décantée < 2 NTU avant filtration, stabilité du voile de boues, absence de colmatage.

### 3.2.4 Filtration granulaire

📐 **Δh/L = 180·µw·vf·(1−ε)² / (g·ρw·dp²·ε³)** (3.18)

### 🟢 FICHE TERRAIN 3.2.4b — Optimisation de la fréquence de lavage

| Critère | Filtre sable | Filtre bicouche |
|---------|--------------|-----------------|
| Δh maximale | 1,5–2,0 m | 1,0–1,5 m |
| Turbidité effluent | > 0,3 NTU alerte ; > 0,5 lavage | > 5 NTU |
| Durée cycle max | 48–96 h | 12–36 h |
| Volume filtré/lavage | 600–1000 m³/m² | 200–400 m³/m² |

**Procédure de lavage air + eau**

| Étape | Action | Durée | Débit |
|-------|--------|-------|-------|
| 1 | Rinçage eau | 2 min | 3–5 m/h |
| 2 | Air seul | 3–5 min | 50–60 Nm³/m²·h |
| 3 | Air + eau | 8–12 min | air 50 Nm³/m²·h + eau 8–10 m/h |
| 4 | Eau seule | 5–8 min | 10–15 m/h |
| 5 | Remise en service | 5 min | vf nominale |

📊 Consommation eau de lavage : 4–6 m³/m²/lavage en air+eau contre 8–12 m³/m²/lavage en eau seule.

📊 **Exemple d’optimisation**

| Paramètre | Avant | Après | Gain |
|-----------|-------|-------|------|
| Fréquence lavage | 72 h | 120 h | –42 % |
| Eau de lavage | 14640 m³/an | 8496 m³/an | –6144 m³/an |
| Énergie pompes | 48000 kWh/an | 27900 kWh/an | –20100 kWh/an |
| Économie annuelle | — | — | +7500 €/an |
| Durée de vie sable | 8 ans | 12 ans | +50 % |

⚠️ Piloter le lavage sur perte de charge et turbidité, pas à heure fixe.

### 3.2.5 Aération et oxygénation

📐 **dC/dt = kLa × (Csat − C) − OUR**

📐 **kLaprocess = α × kLaeau claire**

📐 **AOTR = SOTR·α·(β·Cs*−CL)/Cs,20*·θ^(T−20)** (3.19)

### 🟢 FICHE TERRAIN 3.2.5c — Mesure du kLa in situ

**Quand mesurer kLa ?**
- OD < 1,5 mg/L malgré aération maximale
- rendement énergétique insuffisant
- après nettoyage/remplacement des diffuseurs
- si α < 0,50 suspecté

**Méthode A — eau claire**
1. Pré-aérer le bassin.
2. Positionner et étalonner les sondes.
3. Désoxygéner au sulfite de sodium avec catalyseur cobalt.
4. Relancer l’aération et enregistrer C(t).
5. Arrêter à 98 % de saturation.
6. Réaliser la régression exponentielle et corriger à 20°C.

📐 **kLa20 = kLaT · θ^-(T−20)** avec **θ = 1,024**

📐 **SOTR = kLa20 · Cs,20 · V · 10^-3**

| Paramètre | Valeur typique | Unité |
|-----------|----------------|-------|
| kLa20 fines bulles plancher | 3,0–8,0 | h⁻¹ |
| kLa20 fines bulles chenal | 4,0–10,0 | h⁻¹ |
| kLa20 brosses | 1,5–4,0 | h⁻¹ |
| ASB plancher | 2,5–3,5 | kgO₂/kWh |
| ASB chenal | 3,0–4,0 | kgO₂/kWh |

**Méthode B — en présence de boues avec H₂O₂**
1. Stabiliser les conditions de station.
2. Injecter 100 à 200 mg/L de H₂O₂.
3. Suivre la décroissance de l’OD.
4. Ajuster l’exponentielle pour obtenir kLa’T.
5. Calculer α.

📐 **α = kLa'T / kLaT,eau claire × 1/θ^(T−20)**

⚠️ Maintenir un OD > 2 mg/L pendant la mesure pour limiter le biais de respiration endogène.

---

## 3.3 Formules transversales de traitement

### 3.3.1 Dosage des réactifs

📐 **D = Ccible · (Mréactif / Manalyte) · (1 / Pactif)** (3.20)

Le dosage doit toujours être confirmé par jar-test sur eau réelle.

### 3.3.2 Coagulation, alcalinité et boues chimiques

| Coagulant | Dose typique (mg/L) | Boues sèches (mg/L) | Conso TAC (mg CaCO₃/mg réactif) | Siccité boues (%) |
|-----------|-------------------|--------------------|----------------------------------|------------------|
| Alun 18H₂O | 10–50 | 2,5–13 | 0,50 | 18–24 |
| PAC | 5–20 | 2–8 | 0,35 | 18–24 |
| FeCl₃ | 5–30 | 2–10 | 0,92 | 20–28 |
| PIX-113 | 10–40 | 3–12 | 0,36 | 20–26 |
| Chaux | 100–500 | 50–250 | 0 | 25–35 |

⚠️ Maintenir un TAC résiduel suffisant pour éviter l’effondrement de pH après coagulation.

### 3.3.3 Rendement global d’une filière

📐 **η = (1 − Cout/Cin) × 100 %** (3.24)

📐 **ηtotal = 1 − Π(1−ηi)** (3.25)

📊 Exemple : coagulation-filtration 2 log + UV 4 log + chloration 3 log → total 9 log.

### 3.3.4 Bilan membranaire

📐 **τr = Qp/Qf × 100 %** (3.26)

📐 **CF = 1/(1−τr)** (3.27)

📐 **Cc ≈ Cf·CF** si R ≈ 1 (3.28)

📐 **R = (1−Cp/Cf) × 100 %** (3.29)

📊 **Exemple concentrat OI**
- τr = 75 % → CF = 4
- [Ca²⁺] passe de 50 à 200 mg/L dans le concentrat
- toujours calculer LSI et autres indices sur le concentrat, pas uniquement sur l’alimentation

```mermaid
flowchart LR
    A[Alimentation Qf, Cf] --> B[Membrane OI/NF]
    B --> C[Perméat Qp, Cp]
    B --> D[Concentrat Qc, Cc]
```

### 🟢 FICHE TERRAIN 3.3.4 — Bilan membranaire

| | |
|---|---|
| 🔴 **Symptômes** | Flux en baisse, PTM croissante, qualité perméat dégradée |
| 🔍 **Diagnostic** | 1. Mesurer Qf, Qp, Qc. 2. Calculer τr et CF. 3. Calculer les indices de saturation sur le concentrat. 4. Comparer la PTM actuelle à la référence. |
| ✅ **Actions** | Réduire τr, anticiper le CIP, vérifier l’anti-scalant et le prétraitement. |
| ⚠️ **Piège terrain** | Le LMH normalisé à 25°C est plus représentatif que la PTM brute. |
| 📊 **Référence** | UF : 30–100 L/m²·h ; OI : 15–40 L/m²·h ; PTM OI max 10–15 bar |

### ⭐ Synthèse KPI — §3.3

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Dose coagulant vs jar-test | mg/L | ±10 % | ±20 % | ±40 % | Nouveau jar-test |
| TAC résiduel | mg/L CaCO₃ | > 30 | 15–30 | < 15 | Corriger alcalinité |
| Siccité boues | % MS | 18–25 | 15–18 | < 15 | Optimiser coagulation |
| Coût réactifs/kg MES | €/kg | 0,10–0,20 | 0,20–0,30 | > 0,30 | Optimiser achat/dose |
| τr membrane | % | 70–85 | 85–90 ou < 65 | > 90 ou < 60 | Réduire τr ou maintenance |
| LMH normalisé | % ref | 90–100 | 85–90 | < 85 | Anticiper CIP |
| IS silice | — | < 0,75 | 0,75–0,90 | > 0,90 | Réduire τr / anti-scalant |
| LSI concentrat | — | −0,3 à +0,3 | ±0,3–0,5 | au-delà | Corriger pH / anti-scalant |

---

## 3.4 Indices et critères d’interprétation

### 3.4.1 Indice de Langelier

📐 **LSI = pH − pHs** (3.30)

📐 **pHs = A + B − log([Ca²⁺]mM) − log([HCO₃⁻]mM)** (3.31–3.32)

Interprétation :
- LSI < 0 : eau corrosive
- LSI ≈ 0 : équilibre calco-carbonique
- LSI > 0 : eau entartrante

⚠️ Pour TDS > 3000 mg/L, utiliser un modèle de spéciation plus robuste de type PHREEQC.

### 3.4.2 Indice de Ryznar

📐 **RSI = 2 × pHs − pH** (3.33)

Le RSI affine l’interprétation du potentiel d’entartrage/corrosion.

### 3.4.3 Dysfonctionnements biologiques

Indicateurs à suivre :
- vitesse de nitrification
- oxygène dissous
- SVI
- F/M
- présence de composés toxiques
- dérive du pH

Des baisses simultanées de nitrification avec stagnation de l’OD peuvent signaler une inhibition enzymatique.

### 3.4.4 Indice de Mohlman

📐 **SVI = (Vboues / MLSS) × 1000** (3.34)

Repères opérationnels :
- 80–150 mL/g : fonctionnement correct
- 150–200 mL/g : vigilance
- > 200 mL/g : risque de bulking

### 3.4.5 Indices membranaires et saturation

Toujours évaluer le risque d’entartrage sur le concentrat, notamment pour silice, carbonates et sels peu solubles.

### 3.4.6 Charge massique

📐 **F/M = Q·S₀ / (X·V)** (3.38)

Repères :
- F/M élevé : risque de surcharge et mauvaise décantation
- F/M faible : risque de boues âgées, faible activité et suraération

### 🌳 Arbre de décision — Interprétation des indices

```mermaid
flowchart TD
    A[Indice hors plage] --> B{LSI ou RSI ?}
    B -->|Oui| C[Corriger pH, alcalinité ou reminéralisation]
    B -->|Non| D{SVI élevé ?}
    D -->|Oui| E[Revoir F/M, oxygène, filaments, purge]
    D -->|Non| F{F/M hors plage ?}
    F -->|Oui| G[Ajuster charge ou biomasse]
    F -->|Non| H[Analyser inhibition spécifique]
```

---

## 3.5 Outils numériques, templates et retours d’expérience

### 3.5.1 Outils de calcul spécialisés

Utiliser des outils de spéciation chimique avancée pour les eaux fortement salines, les concentrats d’osmose inverse et les situations multi-précipitations.

### 3.5.2 Tableaux de pilotage et KPI

Le pilotage doit combiner données process, coûts d’exploitation, énergie, consommation réactifs et qualité de rejet.

### 3.5.3 Templates de calcul

| N° | Nom du fichier | Formules couvertes | Usage terrain |
|----|---------------|-------------------|---------------|
| T1 | LSI_RSI_Calculator.xlsx | 3.30–3.33 | Corrosion/entartrage |
| T2 | BilanO2_BouesActivees.xlsx | 3.19 | Vérification capacité aération |
| T3 | Production_Boues.xlsx | 3.7–3.11, 3.39 | Pilotage purge et bilan boues |
| T4 | Dimensionnement_Decanteur_Filtre.xlsx | 3.12–3.18 | Vérification décanteur et filtre |
| T5 | Bilan_Membranaire.xlsx | 3.26–3.29, 3.37 | Pilotage OI/NF/UF |

**Instructions d’utilisation**
1. Saisir les données d’entrée.
2. Vérifier les unités.
3. Contrôler le diagnostic automatique.
4. Confirmer les résultats par confrontation au terrain.

### 3.5.4 Retours d’expérience et cas d’application

#### Réutilisation des eaux usées traitées pour irrigation

| Paramètre | Valeur |
|-----------|--------|
| Volume annuel réutilisé | 450000 m³/an |
| Coût traitement tertiaire | 0,18 €/m³ |
| Coût eau substituée | 0,45 €/m³ |
| Économie nette | 121500 €/an |
| Investissement | 1850000 € |
| ROI | 15,2 ans |

Points clés :
- autorisation administrative spécifique
- suivi microbiologique et physico-chimique régulier
- intérêt fort en zone sous stress hydrique
- anticipation réglementaire indispensable

#### Valorisation des boues par digestion anaérobie

| Paramètre | Valeur |
|-----------|--------|
| Boues brutes | 4800 t MS/an |
| Volume digesteur | 4300 m³ |
| Biogaz total | 770000 Nm³/an |
| CH₄ | 500000 Nm³/an |
| Production électricité | 1894300 kWh/an |
| Autosuffisance énergétique | 86 % |
| Gain annuel total | 485000 €/an |
| Investissement | 4200000 € |
| ROI | 8,7 ans |

Le gain peut être amélioré par co-digestion avec co-substrats si l’approvisionnement est sécurisé.

#### Cas IA/ML — prédiction de dose coagulant

Variables d’entrée recommandées :
- turbidité brute
- pH brut
- température
- COV
- débit
- conductivité

Variable cible : dose de coagulant.

Usage opérationnel :
- pré-ajustement de dose avant jar-test
- réduction de la variabilité opérateur
- anticipation des épisodes de crue ou variation de qualité d’eau brute

### Checklist de consolidation

- intégration des sections de calcul, d’exploitation et de diagnostic
- conservation des exemples, fiches terrain, KPI, arbres de décision et cas d’usage
- suppression des résumés exécutifs, blocs de description de version, noms d’auteur et journaux de révision
- conservation d’un format Markdown exploitable sans raccourci ni résumé
