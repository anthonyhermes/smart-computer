# Partie 3 — Outils de conception et de calcul pour le traitement de l'eau
## REV5 — Document enrichi post-audit SAUR/NSI

> **Auteur :** Anthony Palairet | **Date :** 21/05/2026 | **Statut :** REV5 — Conforme standards SAUR/NSI

---

## 📌 NOUVEAUTÉS REV5
- ✅ 5 nouveaux protocoles terrain (mesure α, jar-test standardisé, Xw, correction altitude LSI, mesure kLa)
- ✅ 3 schémas Mermaid additionnels (décanteur lamellaire, flux membranaires, bulking filamenteux)
- ✅ 5 templates Excel fournis (LSI/RSI, Bilan O₂, Production boues, Décanteur, Membranaire)
- ✅ 4 nouveaux exemples SAUR/NSI (pointes pluvieuses, éco-conception, maintenance membrane)
- ✅ Encadrés sécurité 🛡️ (NaOH/FeCl₃, aérateurs, corrosion, espaces confinés)
- ✅ Références réglementaires (arrêté 22/06/2007, DERU, Directive 98/83/CE, OMS 2022)
- ✅ Journal des révisions complet
- ✅ Résumé exécutif (1 page)
- ✅ Nouveaux KPI (fp industriel, efficacité lamelles, siccité boues, F/M nitrification, ML)
- ✅ Glossaire intégré

---

## 📋 Légende des niveaux de lecture

| Icône | Signification | Usage |
|-------|--------------|-------|
| 📐 | Formule validée terrain | Référence technique validée |
| ⚠️ | Piège à éviter | Erreur fréquente — vigilance |
| 🔧 | Astuce exploitation | Conseil RPM/technicien |
| 📊 | Exemple chiffré | Calcul illustratif |
| 🔗 | Renvoi croisé | Vers autre section/partie |
| 🟢 | Fiche terrain | Fiche opérationnelle RPM |
| 🌳 | Arbre de décision | Aide au diagnostic visuel |
| ⭐ | KPI | Indicateur clé de performance |
| 🛡️ | Consigne sécurité | HSE — obligatoire |
| 📜 | Réglementation | Norme ou arrêté applicable |

> 🔗 Glossaire complet : Partie 1 REV3 §1.2 | HRT/SRT : §1.4.4 | Bilan matière : §1.4.7 | DCO/DBO₅ : §1.2.4

---

## 🗒️ RÉSUMÉ EXÉCUTIF — 10 Formules Clés & 5 KPI Critiques

### 10 Formules incontournables

| N° | Formule | Usage terrain | Section |
|----|---------|--------------|---------|
| 3.3 | C_mix = (Q₁C₁+Q₂C₂)/(Q₁+Q₂) | Mélange de flux | 3.1.2 |
| 3.9 | Px = Yobs·(S₀−S)·Q | Production nette de boues | 3.1.4 |
| 3.10 | θH = V/Q | Temps de séjour hydraulique | 3.1.5 |
| 3.11 | θc = XV/(QwXw+QeXe) | Âge des boues (SRT) | 3.1.5 |
| 3.18 | Δh/L = 180·µw·vf·(1−ε)²/(g·ρw·dp²·ε³) | Perte de charge filtre (Kozeny-Carman) | 3.2.4 |
| 3.19 | AOTR = SOTR·α·(β·Cs*−CL)/Cs,20*·θ^(T−20) | Transfert O₂ réel | 3.2.5 |
| 3.20 | D = C_cible·(M_réactif/M_analyte)·(1/P_actif) | Dosage réactif | 3.3.1 |
| 3.27 | CF = 1/(1−τr) | Concentration membranaire | 3.3.4 |
| 3.30 | LSI = pH − pHs | Corrosion/entartrage réseau | 3.4.1 |
| 3.38 | F/M = Q·S₀/(X·V) | Charge biologique | 3.4.6 |

### 5 KPI Critiques à surveiller en priorité

| KPI | Seuil d'alerte | Action immédiate |
|-----|---------------|-----------------|
| OD bassin aération < 1 mg/L | 🔴 Critique | Augmenter aération + nettoyer diffuseurs (α) |
| SVI > 200 mL/g | 🔴 Critique | Ajuster F/M + chloration ciblée recyclat |
| LSI < −0,5 ou > +0,5 | 🔴 Alerte | Reminéralisation ou correction pH urgente |
| θc < 6 j (nitrification) | 🔴 Critique | Réduire purge Qw immédiatement |
| IS_silice > 0,80 (concentrat OI) | 🔴 Alerte | Réduire τr ou injecter anti-scalant |

---

# 3.1 Bilans de matière et de débit

## 3.1.1 Principe général

> 🔗 Bilan matière : Partie 1.4.7

📐 **d(V·C)/dt = Qin·Cin − Qout·Cout + r·V** &emsp; (3.1)

En régime permanent (dC/dt = 0) :
- Sans réaction : **Qin·Cin = Qout·Cout** (3.2)
- Avec nitrification (r ≠ 0) : **r = −kNH·X** (ordre 1 en biomasse nitrifiante)

📊 **Exemple avec réaction (r ≠ 0) — Bassin d'aération avec nitrification :**
- Q = 2000 m³/j, [NH₄⁺]_in = 40 mg/L, V = 1200 m³, X = 2500 mg/L, kNH = 0,05 gN/(gMVS·j)
- r = −0,05 × 2500 = −125 gN/(m³·j)
- Bilan en régime permanent : Q·Cin − Q·Cout + r·V = 0
- [NH₄⁺]_out = (Q·Cin + r·V)/Q = (2000×40 − 125×1200)/2000 = **15 mg/L N-NH₄**

⚠️ En présence de by-pass ou de recirculation, TOUS les flux doivent être inventoriés avant d'appliquer (3.1).

📜 **Réglementation :** Arrêté du 22/06/2007 — Seuil de rejet N-NH₄ : 10 mg/L (STEP ≥ 10 000 EH, zone sensible)

---

### 🟢 FICHE TERRAIN 3.1.1 — Calcul du débit de pointe

| | |
|---|---|
| 🔴 **Symptômes** | Surcharge hydraulique, dépassement CS, turbidité en sortie |
| 🔍 **Diagnostic** | 1. Relever Qph max sur l'automate (m³/h) 2. Calculer fp = Qph / (Qmoy·jour/24) 3. Comparer au Qp de conception (PID) 4. Vérifier le volume du bassin d'égalisation si présent |
| ✅ **Actions** | Ajuster la régulation pompe ou activer le by-pass tampon. Construire bassin tampon si fp > 3,0 (🔗 Exemple SAUR 4) |
| ⚠️ **Piège terrain** | Ne pas confondre Qph et Qjournalier/24 : fp faussé par mesure 5 min en crête |
| 📊 **Référence** | fp domestique : 1,5–2,5 ; fp industriel : 2,0–3,5 ; fp ZI agroalimentaire : 3,5–5,0 |

**Tableau fp typiques par type d'effluent :**

| Type d'effluent | fp typique | Bassin tampon requis ? |
|----------------|-----------|----------------------|
| EU domestiques | 1,5–2,5 | Non si fp < 2,5 |
| EU mixte (domestique + industriel) | 2,0–3,0 | Recommandé si fp > 2,5 |
| Industriel agroalimentaire | 3,0–5,0 | Oui — obligatoire |
| Lixiviat CET | 1,5–2,0 | Non |
| Eaux de pluie collectées | 5,0–15,0 | Oui — bassin tampon ou écrêtage |

---

## 3.1.2 Mélange de deux flux

📐 **C_mix = (Q₁·C₁ + Q₂·C₂) / (Q₁ + Q₂)** &emsp; (3.3)

📊 Q₁=500 m³/h DCO=300 mg/L ; Q₂=50 m³/h DCO=800 mg/L → **C_mix = 345 mg/L**

🔧 Pour ≥ 3 flux : résoudre par bilan linéaire ou appliquer (3.3) par itération.

---

### 🟢 FICHE TERRAIN 3.1.2 — Diagnostic mélange de flux

| | |
|---|---|
| 🔴 **Symptômes** | Concentration entrée anormalement élevée ou très variable |
| 🔍 **Diagnostic** | 1. Vérifier étalonnage débitmètres (date < 1 an) 2. Calculer C_mel théorique et comparer à la mesure 3. Jar-test avec proportions réelles |
| ✅ **Actions** | Ajuster ratio Q₁/Q₂ ou pré-neutraliser Q₂ si C₂ très élevé |
| ⚠️ **Piège terrain** | Mélange d'effluents à pH très différents → précipitations en canalisation (CaCO₃, Fe(OH)₃) |
| 📊 **Référence** | C_mel calculé ±10% = mesure acceptable ; écart > 20% → fuites ou by-pass non comptabilisé |

---

## 3.1.3 Recirculation — HRT et SRT

> 🔗 Définitions HRT/SRT : Partie 1.4.4

📐 QR = α·Q (3.4) | Qclar = Q·(1+α) (3.5) | XR ≈ X/α (si Xe≈0) (3.6)

📐 **θH = V/Q** (3.10) | **θc = X·V / (Qw·Xw + Qe·Xe)** (3.11)

| Ouvrage | θH typique | Plage acceptable |
|---------|-----------|-----------------|
| Bassin d'aération (boues activ.) | 6–24 h | 4–48 h |
| Décanteur primaire | 1,5–3 h | 1–4 h |
| Bassin d'égalisation | 2–8 h | 1–12 h |
| Filtre à sable (contact) | 5–15 min | 3–30 min |
| Réacteur UV | 5–30 s | 2–60 s |
| Digesteur anaérobie | 20–30 j | 15–40 j |

---

### 🟢 FICHE TERRAIN 3.1.3 — Temps de séjour hydraulique (HRT)

| | |
|---|---|
| 🔴 **Symptômes** | Rendement biologique insuffisant, charge trop forte |
| 🔍 **Diagnostic** | 1. V (m³) via carnet de suivi 2. Q moyen journalier sur automate 3. θH = V/Q (h) vs plages nominales |
| ✅ **Actions** | θH trop court : réduire Q ou activer égalisation ; trop long : purger partiellement (fermentation) |
| ⚠️ **Piège terrain** | Test au traceur (KNO₃) recommandé tous les 5 ans : détecte courts-circuits hydrauliques |
| 📊 **Référence** | Bassin aération : 6–24 h ; décanteur primaire : 1,5–3 h ; filtre sable : 5–15 min |

---

## 3.1.4 Bilan de solides — Production de boues

📐 **Yobs = Y / (1 + kd·θc)** (3.8) | **Px = Yobs·(S₀−S)·Q** (3.9)

📐 **Qw = X·V / (θc·Xw)** (3.39)

| Paramètre | Définition | Unité | Valeur typique |
|-----------|-----------|-------|---------------|
| Y | Rendement synthèse brut | g MVS/g DCO | 0,45–0,60 |
| kd | Taux déclin endogène | j⁻¹ | 0,04–0,10 |
| θc | Âge des boues (SRT) | j | 5–20 (C) ; 15–30 (N) |
| Yobs | Rendement net | g MVS/g DCO | 0,20–0,40 |

📊 STEP 10 000 EH : Q=2000 m³/j, S₀−S=270 mg/L DCO, Yobs=0,29 → **Px = 157 kg MVS/j**

---

### 🟢 FICHE TERRAIN 3-T2 — Bilan rapide de production de boues

| | |
|---|---|
| 🔴 **Symptômes** | Dérive du SRT, surcharge filtre-presse, boues en excès/insuffisantes |
| 🔍 **Diagnostic** | 1. Mesurer X (MLSS, mg/L) et V (m³) 2. Relever Qw (m³/j) et Xw (mg/L) 3. θc = X·V/(Qw·Xw+Qe·Xe) vs cible 4. Qw_cible = X·V/(θc_cible·Xw) |
| ✅ **Actions** | Ajuster Qw immédiatement. Vérifier Xw par mesure directe (protocole ci-dessous) |
| ⚠️ **Piège terrain** | Inclure Qe·Xe si MES effluent > 10 mg/L |
| 📊 **Référence** | V=2000 m³, X=3000 mg/L, θc=12j, Xw=15000 mg/L → Qw=33 m³/j, Px=495 kg MES/j |

**🔧 Protocole mesure de Xw (concentration boues purges) :**
1. Prélever 1 L de boues à la purge (conduite de sortie recirculation).
2. Homogénéiser par agitation manuelle 30 s.
3. Filtrer sur papier Whatman 40 (pré-taré, séché 1h à 105°C).
4. Sécher le papier + résidu à 105°C pendant 24 h.
5. **Xw (mg/L) = (masse sèche filtrée − masse papier) × 10⁶ / 1000**
6. Pour MVS : calciner à 550°C pendant 2 h (perte = MVS).

🛡️ **Sécurité :** Boues = déchets biologiques. Porter EPI (gants nitrile, masque FFP2). Désinfecter le poste de travail après prélèvement.

---

## 3.1.5 Vérification du rendement de filière

> 🔗 DCO/DBO₅ : Partie 1.2.4

📐 **η = (1 − Cout/Cin) × 100%** (3.24) | **η_total = 1 − Π(1−η_i)** (3.25)

📜 **Réglementation :** Arrêté du 22/06/2007 — STEP > 10 000 EH, zone sensible : DCO < 90 mg/L, MES < 15 mg/L, NGL < 15 mg/L

---

### 🟢 FICHE TERRAIN 3.1.5 — Vérification du rendement (η)

| | |
|---|---|
| 🔴 **Symptômes** | Effluent hors norme (DCO, MES, NGL) |
| 🔍 **Diagnostic** | 1. Mesurer Cin et Cout de chaque étape 2. η_i = (1−Cout/Cout)×100% 3. η_total = 1−Π(1−η_i) 4. Identifier l'étape limitante |
| ✅ **Actions** | Revoir les paramètres de l'étape défaillante (dosage réactif, temps de contact, lavage filtre) |
| ⚠️ **Piège terrain** | Un bon η_total peut masquer une étape défaillante compensée par une autre |
| 📊 **Référence** | DCO > 90% ; MES > 95% ; NGL > 75% (arrêté 22/06/2007) |

---

## ⭐ Synthèse KPI — §3.1 Bilans de matière et débit

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| fp débit de pointe (domestique) | — | 1,5–2,5 | 2,5–3,5 | > 3,5 | Bassin égalisation |
| fp débit de pointe (industriel) | — | 2,0–3,5 | 3,5–4,5 | > 4,5 | Bassin tampon obligatoire |
| θH bassin aération | h | 6–24 | 4–6 | < 4 | Réduire débit ou ↑ volume |
| θc (SRT) | j | 10–20 | 5–10 | < 5 | Réduire Qw |
| Yobs | g MVS/g DCO | 0,20–0,35 | 0,35–0,45 | > 0,45 | Réviser Y/kd, inhibition ? |
| Px production boues | kg MVS/j | ±15% prévu | ±20–40% | ±40% | Mesure directe Qw×Xw |
| η filière (DCO) | % | > 90 | 80–90 | < 80 | Diagnostic étape par étape |
| Écart bilan matière | % | < 5 | 5–10 | > 10 | Audit débitmètres |

## 📋 Tableau Diagnostic Bilans (§3.1)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| SRT dérive à la hausse | Qw, Xw | θc 10–20 j | θc > 25 j | Augmenter Qw | 🔧 §3.1.4 |
| SRT dérive à la baisse | Qw trop élevé | θc 10–20 j | θc < 6 j | Réduire Qw immédiatement | 🔧 §3.1.4 |
| C_mix anormale | Débitmètres Q1/Q2 | ±10% | Écart > 20% | Jar-test + vérifier by-pass | 🔧 §3.1.2 |
| θH trop court | Débit entrant Qmax | 6–24 h | < 4 h | Activer égalisation | 🔧 §3.1.3 |
| Px > prévision | Yobs, kd, inhibition | ±15% | +40% | Réviser Y/kd | 🔧 §3.1.4 |
| Rendement DCO < 85% | η_i par étape | η > 90% | η < 80% | Étape limitante | 🔧 §3.1.5 |
| Inhibition biologique | TOC ou DBO₅ bas | DBO₅/DCO > 0,4 | DBO₅/DCO < 0,3 | Tester toxicité (Zahn-Wellens) | 🔧 §3-T3 |

## 🌳 Arbre de décision — Diagnostic Bilans de Matière (§3.1)

```mermaid
flowchart TD
    A[Effluent non conforme] --> B{η_total DCO < 90% ?}
    B -->|Oui| C{Étape limitante ?}
    B -->|Non| D[Vérifier dosage réactifs §3.3.1]
    C -->|Biologie| E{θc dans plage 10-20j ?}
    C -->|Physico-chimie| F[Jar-test coagulant §3.3.1]
    E -->|Non - trop court| G[Réduire Qw → §3-T2]
    E -->|Non - trop long| H[Augmenter Qw → §3-T2]
    E -->|Oui| I{θH dans plage 6-24h ?}
    I -->|Non| J[Adapter débit alimentation]
    I -->|Oui| K{DBO₅/DCO < 0,3 ?}
    K -->|Oui| L[Test inhibition métaux lourds, solvants]
    K -->|Non| M[Vérifier MLSS et SVI → §3.4.3]
```

---

## 📊 EXEMPLE SAUR 4 — Gestion des pointes pluvieuses (STEP 50 000 EH, Île-de-France, 2025)

> **Contexte :** fp mesuré = 3,8 (cible 2,5). Surcharge hydraulique décanteur primaire, 10 dépassements/an.

| Paramètre | Avant | Après |
|-----------|-------|-------|
| Q_moyen | 10 000 m³/j | 10 000 m³/j |
| Q_pointe (fp=3,8→2,5) | 38 000 m³/j | 25 000 m³/j |
| Volume bassin tampon | 0 m³ | 5 000 m³ |
| Temps de séjour tampon | — | 2 h |
| CS décanteur primaire | 4,2 m/h | 1,8 m/h |
| MES en sortie (95ème percentile) | 45 mg/L | 25 mg/L |
| Coût énergétique pompage | 120 000 €/an | 95 000 €/an |

**✅ Solution :** Bassin tampon 5 000 m³ + automatisation (seuil remplissage Q > 1,5×Qmoy ; by-pass Q > 2,5×Qmoy). Régulation pompage proportionnelle à Q².

**💡 Règle dimensionnement :** V_tampon = Q_moy × 2 h → gère fp jusqu'à 3,0 sans surdimensionner la filière.

**ROI :** Investissement 1,2 M€ — ROI 4,8 ans (économies énergie 25 k€/an + pénalités évitées 225 k€/an).

---

# 3.2 Bases de dimensionnement hydraulique

## 3.2.1 Vitesses caractéristiques

| Ouvrage | Paramètre | Formule | Plage EU domestiques | Plage eaux industrielles |
|---------|-----------|---------|---------------------|------------------------|
| Canal d'amenée | Vitesse écoulement | v = Q/A | 0,3–1,0 m/s | 0,3–1,5 m/s |
| Dégrilleur grossier | Vitesse inter-barreaux | v = Q/(n·e·h) | 0,6–1,2 m/s | 0,6–1,5 m/s |
| Dessableur (avec graisses) | Vitesse horizontale | vh = Q/(L·h) | 0,15–0,30 m/s | 0,10–0,25 m/s* |
| Décanteur lamellaire | Vitesse de montée | vs = Q/A_plan | 2–10 m/h | 2–8 m/h |
| Décanteur statique | Charge surfacique CS | CS = Q/A | 0,5–2 m/h | 0,5–2,5 m/h |
| Filtre à sable | Vitesse filtration | vf = Q/A | 5–12 m/h | 4–10 m/h |
| Flottateur DAF | CS_DAF | CS_DAF = Q/A | 5–20 m/h | 5–15 m/h |

*Dessableur avec graisses industrielles : vitesse réduite pour coalescence des gouttelettes.

---

### 🟢 FICHE TERRAIN 3-T4 — Vérification clarificateur secondaire (State Point Analysis)

| | |
|---|---|
| 🔴 **Symptômes** | Boues en suspension dans effluent, SVI élevé, perte de MES |
| 🔍 **Diagnostic** | 1. CS_MES = (1+α)·Qpointe·X/A (kg/m²·h) 2. Flux limite = 10⁶/(SVI×XR_max) 3. Si CS_MES > 0,8×Flux_limite → risque débordement 4. Calculer point de fonctionnement sur diagramme State Point |
| ✅ **Actions** | Augmenter surface A ou réduire Q_pointe, MLSS ou α |
| ⚠️ **Piège terrain** | Appliquer la méthode State Point Analysis (Metcalf & Eddy) pour la marge de sécurité |
| 📊 **Référence** | SVI 100–150 mL/g → Flux limite 5–7 kg/m²·h ; SVI > 200 → Flux < 3 kg/m²·h |

**📊 Exemple State Point Analysis (SVI = 120 mL/g) :**
- Q = 1000 m³/j, X = 3000 mg/L, α = 1,0, A = 200 m²
- CS_MES = (1+1)×1000/24×3/200 = **1,25 kg/m²·h** ✅ (< Flux limite 6 kg/m²·h)
- Marge de sécurité = 1 − 1,25/6 = **79%** → Dimensionnement sécurisé

🛡️ **Sécurité :** Inspection du clarificateur → permis de travail en espace confiné obligatoire (R4222-1 Code du Travail).

---

## 3.2.2 Décantation — Hazen-Stokes

📐 **η = vs/CS** si vs < CS ; **η = 1** si vs ≥ CS &emsp; (3.12–3.13)

📐 **vs = g·dp²·(ρp−ρw) / (18·µw)** &emsp; loi de Stokes, Rep < 1 &emsp; (3.14)

📊 Argile dp=5µm, ρp=2600 kg/m³, 20°C : vs = 0,079 m/h → CS ≤ 0,5 m/h pour η=100%

---

## 3.2.3 Décanteur lamellaire

📐 **CS_lam = Q / (A_plan + n_lam·L_lam·cosθ·W)** &emsp; (3.15)

📐 **CS_eff = CS_plan × (1 + L_lam·cosθ/e)** &emsp; facteur gain ×3 à ×6 vs décanteur statique &emsp; (3.16)

```mermaid
flowchart LR
    A["Entrée eau brute\n(Qin, C_in)"] --> B["Zone de mélange\n(coagulant-floculant)"]
    B --> C["Zone lamellaire\n(θ=55-60°, e=50-100mm)"]
    C --> D["Sortie eau clarifiée\n(CS_eff = 5-15 m/h)"]
    C --> E["Collecte boues\n(fond conique/racleur)"]
    style C fill:#cce5ff,stroke:#0066cc
    style D fill:#d4edda,stroke:#28a745
    style E fill:#fff3cd,stroke:#ffc107
```

> Légende : Zone lamellaire (bleue) — inclinaison 55–60°, espacement 50–100 mm. Gain de surface ×3 à ×6.

---

### 🟢 FICHE TERRAIN 3.2.3 — Perte de charge en conduite (Darcy-Weisbach)

| | |
|---|---|
| 🔴 **Symptômes** | Pression insuffisante, débit inférieur au calculé, coups de bélier |
| 🔍 **Diagnostic** | 1. ΔP = f·(L/D)·(ρ·v²/2) avec f = 64/Re (laminaire) ou Moody (turbulent) 2. Hazen-Williams : v = 0,8492·C·R^0,63·S^0,54 (eau propre C=120–140) 3. Si ΔP_mesuré >> ΔP_théorique → obstruction |
| ✅ **Actions** | Nettoyage conduite (raclage, hydrojet). Vérifier vannes partiellement fermées |
| ⚠️ **Piège terrain** | 🔗 Formules Re, G : Partie 1.4.2 — Ne pas utiliser Hazen-Williams pour fluides non-newtoniens (boues) |
| 📊 **Référence** | Vitesse conduite EP : 0,5–2,0 m/s ; EU : 0,6–1,5 m/s ; boues : 1,0–2,5 m/s (éviter dépôt) |

---

## 3.2.4 Filtre granulaire (Kozeny-Carman)

📐 **vf = k·Δh/L** (Darcy) &emsp; (3.17)

📐 **Δh/L = 180·µw·vf·(1−ε)² / (g·ρw·dp,eq²·ε³)** &emsp; (Kozeny-Carman) &emsp; (3.18)

| Paramètre | Sable | Anthracite | Bicouche |
|-----------|-------|-----------|---------|
| dp efficace | 0,8–1,2 mm | 1,2–1,8 mm | 0,8 / 1,4 mm |
| ε (porosité) | 0,35–0,42 | 0,48–0,55 | 0,40–0,48 |
| vf typique | 5–10 m/h | 6–12 m/h | 7–15 m/h |
| Δh initiale | 0,1–0,3 m | 0,1–0,2 m | 0,15–0,35 m |
| Δh max avant lavage | 1,5–2,5 m | 1,5–2,5 m | 1,5–3,0 m |

---

### 🟢 FICHE TERRAIN 3.2.4 — Dimensionnement filtre granulaire

| | |
|---|---|
| 🔴 **Symptômes** | Colmatage prématuré, percée MES, cycles lavage < 24 h |
| 🔍 **Diagnostic** | 1. Calculer Δh/L théorique avec (3.18) 2. Suivre courbe Δh vs temps 3. Déclencher lavage si Δh > 2,0 m ou turbidité > 1 NTU 4. Post-lavage : Δh_initiale doit revenir < 0,5 m |
| ✅ **Actions** | Augmenter dp pour réduire le colmatage. Améliorer coagulation en amont |
| ⚠️ **Piège terrain** | Lit bicouche requiert lavage plus énergique (air + eau) que sable seul |
| 📊 **Référence** | dp sable efficace : 0,8–1,2 mm ; U = d60/d10 < 1,5 (uniformité) ; 🔗 Partie 10.1 pour protocole lavage |

---

## 3.2.5 Aération — Transfert d'oxygène

📐 **AOTR = SOTR · α·(β·Cs* − CL) / Cs,20* · θ^(T−20)** &emsp; (3.19)

| Paramètre | Définition | Valeur typique |
|-----------|-----------|---------------|
| α | Facteur correction EU | 0,5–0,85 |
| β | Facteur salinité | 0,95–1,00 |
| Cs* | Saturation OD à T et altitude | 8–11 mg/L (0–25°C) |
| CL | OD résiduel cible | 1,5–2,5 mg/L |
| θ | Coefficient Arrhenius | 1,024 |

**Tableau consommation énergétique par type de diffuseur :**

| Type diffuseur | SOTR (kgO₂/kWh) | Coût indicatif (€/m³ traité) | Fréquence nettoyage |
|---------------|----------------|------------------------------|-------------------|
| Fines bulles (membrane) | 2,0–3,5 | 0,03–0,08 | 3–5 ans (acide citrique) |
| Grosses bulles (tube/buse) | 1,0–1,8 | 0,06–0,12 | 5–10 ans |
| Aérateurs de surface (lent) | 1,5–2,5 | 0,04–0,10 | 2–3 ans |
| Aérateurs de surface (rapide) | 2,0–3,0 | 0,04–0,08 | Annuel (roulement) |
| Injectors venturi | 1,5–2,5 | 0,04–0,08 | 2 ans |

---

### 🟢 FICHE TERRAIN 3.2.5 — Transfert O₂ (AOTR, SOTR)

| | |
|---|---|
| 🔴 **Symptômes** | OD < 1,5 mg/L malgré aération maximale, nitrification incomplète, surconsommation énergie |
| 🔍 **Diagnostic** | 1. Mesurer OD (≥ 3 points) 2. Calculer AOTR_nécessaire = Q·Cconsommée/1000 (kg O₂/h) 3. Comparer à AOTR_installé = SOTR·α·(β·Cs*−CL)/Cs,20*·1,024^(T−20) 4. Si AOTR_nécessaire > AOTR_installé → manque capacité ou α dégradé |
| ✅ **Actions** | Augmenter intensité aération ou nettoyer diffuseurs (α encrassé < 0,5) |
| ⚠️ **Piège terrain** | α < 0,5 = diffuseurs encrassés ou tensioactifs présents → nettoyage avant conclusion sur capacité |
| 📊 **Référence** | SOTR fines bulles : 2,0–3,5 kgO₂/kWh ; grosses bulles : 1,0–1,8 kgO₂/kWh |

🛡️ **Sécurité aérateurs :** Consignation électrique LOTO (Lock-Out/Tag-Out) obligatoire avant intervention. Risque de noyade en bassin ouvert — corde de sécurité obligatoire si travail au-dessus de l'eau.

---

### 🟢 FICHE TERRAIN 3.2.5b — Mesure du facteur α en conditions réelles

| | |
|---|---|
| 🔴 **Symptômes** | OD insuffisant malgré aération maximale, α supposé mais non mesuré |
| 🔍 **Diagnostic** | **Méthode de l'off-gas :** 1. Bassin en régime stable (Q, charge constants) 2. Arrêter aération → mesurer décroissance OD : pente = −kLa·OD 3. Reprendre aération → mesurer remontée OD : kLa = pente_remontée/(Cs*−OD_moyen) 4. AOTR_réel = Q_air×(O₂_in − O₂_out)/V_bassin 5. α = AOTR_réel / (SOTR×(β·Cs−CL)/Cs,20×θ^(T−20)) |
| ✅ **Actions** | α < 0,5 → Nettoyage diffuseurs (acide citrique 2%, 24 h) ; α < 0,4 → Remplacement |
| ⚠️ **Piège terrain** | Mesure à OD > 2 mg/L pour éviter biais liés à la respiration endogène |
| 📊 **Référence** | α diffuseurs propres : 0,6–0,8 ; encrassés : 0,4–0,6 ; Standard ASCE 18-01 |

---

## ⭐ Synthèse KPI — §3.2 Dimensionnement hydraulique

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| CS décanteur statique EU | m/h | 1–3 | 3–4 | > 4 | Augmenter surface |
| CS décanteur lamellaire (équiv.) | m/h | 5–15 | 15–20 | > 20 | Nettoyage lamelles |
| Efficacité lamelles | % | > 70 | 50–70 | < 50 | Nettoyage ou remplacement |
| CS DAF | m/h | 5–15 | 15–20 | > 20 | Réduire Q |
| vf filtre sable | m/h | 5–10 | 10–12 | > 12 | Réduire Q |
| Δh filtre (max avant lavage) | m | 0,5–1,5 | 1,5–2,5 | > 2,5 | Déclencher contre-lavage |
| OD bassin aération | mg/L | 1,5–3 | 1–1,5 | < 1 | Aération + nettoyer diffuseurs |
| AOTR/SOTR ratio (α effectif) | — | 0,5–0,7 | 0,4–0,5 | < 0,4 | Nettoyer diffuseurs |
| Consommation O₂/kg DCO | kg O₂/kg DCO | 0,8–1,2 | 1,2–1,5 | > 1,5 | Optimiser aération |
| Coût énergétique aération | €/m³ | 0,05–0,10 | 0,10–0,15 | > 0,15 | Changer diffuseurs |

## 📋 Tableau Diagnostic Hydraulique (§3.2)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| CS décanteur trop élevée | CS = Q/A | 1–2 m/h | > 3 m/h | Réduire Q ou agrandir | 🔧 §3.2.1 |
| Filtre colmaté trop vite | Δh, cycle lavage | 24–72 h | < 12 h | Améliorer coagulation amont | 🔧 §3.2.4 |
| OD insuffisant | OD bassin | 1,5–2,5 mg/L | < 1 mg/L | Augmenter aération | 🔧 §3.2.5 |
| α dégradé | α mesuré vs α_réf | 0,6–0,8 | < 0,5 | Nettoyage diffuseurs | 🔧 §3.2.5b |
| Vitesse conduite trop faible | v_conduite | 0,6–2,0 m/s | < 0,4 m/s | Purger, risque dépôt | 🔧 §3.2.3 |
| Efficacité lamelles chute | CS_eff | > 70% | < 50% | Nettoyage lamelles | 🔧 §3.2.3 |

---

# 3.3 Formules transversales

## 3.3.1 Dosage de réactifs chimiques

📐 **D = C_cible · (M_réactif/M_analyte) · (1/P_actif)** &emsp; (3.20)

📐 **ṁ = D × Q × 10⁻³** (kg/h) | **Q_pompe = ṁ / (ρ_solution × P_actif)** (L/h) &emsp; (3.21)

**Tableau de compatibilité chimique (⚠️ ne pas mélanger) :**

| Réactif A | Réactif B | Réaction | Danger |
|-----------|-----------|----------|--------|
| NaOH | FeCl₃ | Fe(OH)₃ précipite | Colmatage pompe |
| NaOH | Al₂(SO₄)₃ | Al(OH)₃ précipite | Colmatage |
| HCl | NaOCl | Cl₂ gazeux dégagé | **Toxique mortel** |
| H₂SO₄ | NaHCO₃ | CO₂ — mousse | Surpression |
| PAC | NaHCO₃ | Neutralisation | Perte d'efficacité |
| NaOCl | NH₄⁺ (> 10 mg/L) | Chloramines | Toxique |
| H₂O₂ (> 1%) | Mn²⁺ | Oxydation violente | Exothermique |

🛡️ **Sécurité §3.3.1 :**
- **NaOH** : Corrosif (R35). EPI : masque visière, gants caoutchouc, tablier PVC. En cas de contact : rincer 15 min à l'eau courante.
- **FeCl₃** : Irritant (R36-38). EPI : lunettes, gants nitrile. Stockage séparé des bases.
- **HCl** : Corrosif + irritant vapeurs. Toujours diluer ACIDE dans EAU (jamais l'inverse). Zone ventilée.
- **NaOCl** : Oxydant. Ne jamais mélanger avec acides → Cl₂ toxique. FDS disponible au poste.

---

### 🟢 FICHE TERRAIN 3.3.1 — Jar-test standardisé SAUR

| | |
|---|---|
| 🔴 **Symptômes** | Turbidité élevée, floc insuffisant, surdosage |
| 🔍 **Protocole (6 étapes)** | 1. Prélever 6 × 1 L d'eau brute (≤ 1 h avant test) 2. Doses croissantes : 0, 5, 10, 15, 20, 25 mg/L coagulant 3. Agitation rapide 2 min à 100 rpm (G ≈ 300 s⁻¹) 4. Agitation lente 15 min à 30 rpm (G ≈ 20 s⁻¹) 5. Décantation 30 min 6. Mesurer turbidité, pH, TAC résiduel |
| ✅ **Dose optimale** | Turbidité résiduelle minimale (< 1 NTU) + floc visible volumineux |
| ⚠️ **Piège terrain** | Dose jar-test × facteur 1,1–1,3 en continu (turbulence réelle > statique) |
| 📊 **Référence** | Alun : 10–50 mg/L ; PAC : 5–20 mg/L ; FeCl₃ : 5–30 mg/L |

---

## 3.3.2 Production de boues physico-chimiques

📐 **Al₂(SO₄)₃ + 3Ca(HCO₃)₂ → 2Al(OH)₃↓ + 3CaSO₄ + 6CO₂** &emsp; (3.22)

📐 **P_floc = D_alun × 0,26 + MES_initiales × (1 − η_MES)** &emsp; (3.23)

| Coagulant | Dose typique (mg/L) | Boues sèches (mg/L) | Conso. TAC (mg CaCO₃/mg réactif) | Siccité boues déshyd. (% MS) |
|-----------|-------------------|--------------------|------------------------------------|------------------------------|
| Alun 18H₂O | 10–50 | 2,5–13 | 0,50 | 18–24 |
| PAC (Al 10%) | 5–20 | 2–8 | 0,35 | 18–24 |
| FeCl₃ (40%) | 5–30 | 2–10 | 0,92 | 20–28 |
| PIX-113 (FeSO₄·7H₂O) | 10–40 | 3–12 | 0,36 | 20–26 |
| Chaux (CaO, 70%) | 100–500 | 50–250 | 0 (apporte TAC) | 25–35 |

⚠️ La précipitation des hydroxydes consomme l'alcalinité. Maintenir TAC résiduel > 1 mmol/L (5°f) pour une coagulation efficace.

---

## 3.3.3 Rendement global d'une filière

📐 **η = (1 − Cout/Cin) × 100%** (3.24) | **η_total = 1 − Π(1−η_i)** (3.25)

📊 Abattement E. coli : Coag-filtration 2 log + UV 40 mJ/cm² 4 log + Chloration CT=20 3 log → **Total 9 log**

📜 **AEP :** Objectif ≥ 12 log Cryptosporidium, ≥ 8 log Giardia (OMS 2022, Directive (UE) 2020/2184)

---

## 3.3.4 Bilan membranaire

📐 **τr = Qp/Qf × 100%** (3.26) | **CF = 1/(1−τr)** (3.27) | **Cc ≈ Cf·CF** si R≈1 (3.28) | **R = (1−Cp/Cf)×100%** (3.29)

📊 **Exemple calcul LSI sur concentrat OI :**
- Données : T=25°C, [Ca²⁺]_f=50 mg/L, TAC_f=2 mmol/L, τr=75% → CF = 1/(1−0,75) = 4
- [Ca²⁺]_concentrat = 50 × 4 = **200 mg/L** (soit 4,99 mmol/L)
- [HCO₃⁻]_concentrat = 2 × 4 = **8 mmol/L**
- pHs_conc = 0,52 + 9,13 − log(4,99) − log(8) = 9,65 − 0,698 − 0,903 = **8,05**
- LSI_concentrat = pH_conc − 8,05 (si pH_conc ≈ 7,8 → LSI = **−0,25 : OK** ; si pH_conc = 8,5 → LSI = **+0,45 : ⚠️ Attention**)
- **→ Toujours calculer le LSI sur le concentrat, pas sur l'alimentation.**

```mermaid
flowchart LR
    A["Alimentation\n(Qf, Cf)"] --> B["Membrane OI/NF"]
    B --> C["Perméat\n(Qp = τr·Qf\nCp = Cf·(1-R))"]
    B --> D["Concentrat\n(Qc = (1-τr)·Qf\nCc = Cf·CF)"]
    style C fill:#d4edda,stroke:#28a745
    style D fill:#fff3cd,stroke:#ffc107
```

> CF = 1/(1−τr) ; R = taux de rétention ; τr = taux de récupération.

---

### 🟢 FICHE TERRAIN 3.3.4 — Bilan membranaire

| | |
|---|---|
| 🔴 **Symptômes** | Flux en baisse, PTM croissante, qualité perméat dégradée |
| 🔍 **Diagnostic** | 1. Mesurer Qf, Qp, Qc → calculer τr et CF 2. Calculer IS_silice et LSI sur concentrat (🔗 §3.4.1 et §3.4.5) 3. PTM = P_alim − (P_conc+P_perm)/2 4. PTM actuel vs PTM référence (iso-flux) : si +15% → risque colmatage |
| ✅ **Actions** | Réduire τr si PTM > 115%. Anticiper CIP si +30%. Vérifier anti-scalant |
| ⚠️ **Piège terrain** | LMH normalisé à 25°C est plus représentatif que la PTM brute |
| 📊 **Référence** | LMH UF : 30–100 L/m²·h ; OI : 15–40 L/m²·h ; PTM OI max : 10–15 bar |

---

## ⭐ Synthèse KPI — §3.3 Formules transversales

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Dose coagulant (vs jar-test) | mg/L | ±10% | ±20% | ±40% | Nouveau jar-test |
| TAC résiduel post-coagulation | mg/L CaCO₃ | > 30 | 15–30 | < 15 | Ajouter chaux ou CO₂ |
| Siccité boues déshyd. | % MS | 18–25 | 15–18 | < 15 | Optimiser coagulation |
| Coût réactifs/kg MES éliminée | €/kg MES | 0,10–0,20 | 0,20–0,30 | > 0,30 | Négocier ou changer réactif |
| τr membrane | % | 70–85 (OI) | 85–90 ou < 65 | > 90 ou < 60 | Maintenance ou réduction τr |
| LMH normalisé | % ref | 90–100 | 85–90 | < 85 | Anticiper CIP |
| IS_silice (concentrat OI) | — | < 0,75 | 0,75–0,90 | > 0,90 | Réduire τr ou anti-scalant |
| LSI concentrat OI | — | −0,3 à +0,3 | ±0,3–0,5 | > +0,5 ou < −0,5 | Correction pH ou anti-scalant |

## 📋 Tableau Formules Transversales (§3.3)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| Dose coagulant inefficace | NTU après coag | < 2 NTU | 2–5 NTU | Jar-test standardisé | 🔧 §3.3.1 |
| Incompatibilité chimique | FDS réactifs | Séparation | Contact | Arrêt immédiat + 🛡️ | 🔧 §3.3.1 |
| Production boues >> prévu | P_floc calculé | ±15% | > 30% | Réviser coeff 0,26 | 🔧 §3.3.2 |
| TAC effondré | TAC résiduel | > 30 mg/L | < 15 mg/L | Réduire dose ou corriger | 🔧 §3.3.2 |
| η filière < objectif | η_i par étape | η > 90% | η 80–90% | Étape limitante | 🔧 §3.3.3 |
| Risque précipitation concentrat | IS_silice, LSI | < 0,75 / < 0,3 | > 0,80 / > 0,5 | Réduire τr, anti-scalant | 🔧 §3.3.4 |
| LMH dégradé | PTM normalisée | < 110% | > 115% | CIP préventif | 🔧 §3.3.4 |

---

# 3.4 Indices et critères d'interprétation

## 3.4.1 Indice de Langelier (LSI)

📐 **LSI = pH − pHs** &emsp; (3.30)

📐 **pHs = A + B − log([Ca²⁺]_mM) − log([HCO₃⁻]_mM)** &emsp; (3.31–3.32)

**Tableau A et B en fonction de la température :**

| T (°C) | A | B | Cs,20*/Cs* (facteur altitude) |
|--------|---|---|-------------------------------|
| 5 | 0,60 | 9,69 | — |
| 10 | 0,58 | 9,54 | — |
| 15 | 0,56 | 9,40 | — |
| 20 | 0,54 | 9,26 | 1,000 |
| 25 | 0,52 | 9,13 | — |
| 30 | 0,50 | 9,00 | — |
| 40 | 0,47 | 8,76 | — |

**Correction altitude pour Cs* (saturation OD) :**

| Altitude (m) | Facteur Cs*/Cs,0m | Cs* à 20°C (mg/L) |
|-------------|-------------------|------------------|
| 0 (niveau mer) | 1,000 | 9,08 |
| 500 | 0,943 | 8,56 |
| 1000 | 0,888 | 8,06 |
| 1500 | 0,836 | 7,59 |
| 2000 | 0,786 | 7,14 |

⚠️ La formule LSI simplifiée (3.32) est valable pour TDS < 1000 mg/L. Pour TDS > 3000 mg/L (concentrat OI, eau saumâtre) : utiliser PHREEQC (🔗 §3.5.1).

📜 **Réglementation AEP :** Directive (UE) 2020/2184 — Eau potable : pH 6,5–9,5 ; aucune norme numérique sur LSI mais stabilité calco-carbonique obligatoire. OMS (2022) : Recommande LSI proche de 0 pour prévention corrosion plomb.

---

### 🟢 FICHE TERRAIN 3-T1 — Calcul LSI et correction T°

| | |
|---|---|
| 🔴 **Symptômes** | Dépôts calcaires dans échangeurs, corrosion de réseau |
| 🔍 **Diagnostic** | 1. Mesurer pH, T, [Ca²⁺] (mg/L), TAC (°f) 2. [Ca²⁺]_mM = [Ca²⁺]_mg/L / 40,08 ; [HCO₃⁻]_mM = TAC_°f × 0,2 3. pHs = A + B − log([Ca²⁺]_mM) − log([HCO₃⁻]_mM) 4. LSI = pH − pHs ; RSI = 2×pHs − pH |
| ✅ **Actions** | LSI < −0,5 → CO₂ + filtre calcite ; LSI > +0,5 → anti-tartre ou acidification |
| ⚠️ **Piège terrain** | Utiliser [Ca²⁺] en mol/L (diviser par 40,08). Correction T° impacte A, B et Cs* |
| 📊 **Exemple** | T=30°C, pH=8,0, [Ca²⁺]=100 mg/L, TAC=4 mmol/L → pHs = 0,50+9,00−log(2,495)−log(4) = 7,10 → **LSI=+0,9 ⚠️ entartrante** → Injection acide citrique 5 mg/L |

---

## 3.4.2 Indice de Ryznar (RSI)

📐 **RSI = 2·pHs − pH** &emsp; (3.33)

| RSI | État | Comportement |
|-----|------|-------------|
| < 4,0 | Très entartrante | Dépôts importants, obstruction |
| 4,0–5,0 | Entartrante | Dépôts modérés |
| 5,0–6,0 | Légèrement entartrante | Dépôts mineurs |
| 6,0–7,0 | Équilibre/légèrement corrosive | Stable |
| 7,0–8,0 | Corrosive | Dissolution légère |
| 8,0–9,0 | Très corrosive | Dissolution notable |
| > 9,0 | Hautement corrosive | Attaque agressive |

| Indice | Formule | Application |
|--------|---------|------------|
| Ryznar (RSI) | 2·pHs − pH | Réseaux industriels |
| Puckorius (PSI) | 2·pHeq − pHs | Circuits refroidissement |
| Larson-Skold (LS) | (Cl⁻+SO₄²⁻)/HCO₃⁻ éq | Piqûration acier : LS > 0,2 risque |
| Agressivité (AI) | pH + log([Ca²⁺]×TAC) | Béton : AI < 10 = agressif |

---

## 3.4.3 SVI et Bulking filamenteux

📐 **SVI = V30/MLSS × 1000** (mL/g) &emsp; (3.34)

📐 **αmin = MLSS / (XR,max − MLSS)** avec XR,max = 10⁶/SVI &emsp; (3.35)

```mermaid
flowchart TD
    A[SVI > 200 mL/g] --> B{MLSS > 3 g/L ?}
    B -->|Oui| C{F/M < 0,10 ?}
    B -->|Non| D{F/M > 0,40 ?}
    C -->|Oui| E[Aération prolongée → M. parvicella probable]
    C -->|Non| F[Microscopie ×100]
    D -->|Oui| G[Haute charge → Thiothrix, filamenteux S]
    D -->|Non| F
    F --> H{Filamenteux dominant ?}
    H -->|Thiothrix| I[Réduire F/M + NaOCl 5-8 mg/L recyclat]
    H -->|M. parvicella| J[Réduire graisses entrée + augmenter θc]
    H -->|Nostocoida| K[Vérifier substrat lentement biodégradable]
    H -->|Type 021N| L[Vérifier déficience azote-phosphore]
    style E fill:#ffe6e6
    style G fill:#ffe6e6
```

---

## 3.4.4 DSVI et indice de Mohlman

📐 **DSVI = SVI × MLSS/2000** (mL/g normalisé à 2 g/L) &emsp; (3.36)

DSVI < 100 mL/g = bonne décantabilité ; > 150 = début bulking. Préféré pour MLSS > 3000 mg/L.

---

## 3.4.5 Indice de saturation en silice

📐 **IS_silice = [SiO₂]_concentrat / [SiO₂]_sat(T)** &emsp; (3.37)

| T (°C) | [SiO₂]_sat (mg/L) amorphe |
|--------|--------------------------|
| 10 | 90 |
| 15 | 100 |
| 20 | 115 |
| 25 | 130 |
| 30 | 145 |
| 40 | 165 |

⚠️ Risque précipitation si IS_silice > **0,80**. [SiO₂]_concentrat = [SiO₂]_f × CF.

---

## 3.4.6 Rapport F/M et charge massique

📐 **F/M = Q·S₀ / (X·V)** (kg DCO/kg MVS·j) &emsp; (3.38)

**Tableau θc minimal pour nitrification et dénitrification :**

| Objectif | θc minimal (15°C) | θc minimal (20°C) | θc cible (20°C) | Remarque |
|----------|------------------|------------------|----------------|---------|
| Carbone seul (C) | 5 j | 3 j | 5–15 j | — |
| Nitrification partielle | 10 j | 6 j | 10–20 j | µmax_AOB dépend de T |
| Nitrification complète | 15 j | 10 j | 15–25 j | θc = θc_min × facteur sécurité 2–3 |
| Dénitrification | — | — | 10–20 j | Besoin carbone externe si C/N < 4 |
| Élimination P biologique | 8 j | 5 j | 8–20 j | EBPR : sélecteur anaérobie requis |
| MBR | 15 j | 10 j | 15–40 j | MLSS 8–15 g/L |

---

## 🌳 Arbre de décision — Interprétation des Indices (§3.4)

```mermaid
flowchart TD
    A[Mesurer pH, Ca, TAC, T] --> B[Calculer LSI et RSI]
    B --> C{LSI < -0.5 ?}
    C -->|Oui| D[Eau corrosive → CO₂ + filtre calcite]
    C -->|Non| E{LSI > +0.5 ?}
    E -->|Oui| F[Entartrante → Anti-tartre ou acidification]
    E -->|Non| G[Eau stable - Surveillance trimestrielle]
    B --> H{Membranes OI présentes ?}
    H -->|Oui| I[Calculer IS_silice concentrat]
    I --> J{IS_silice > 0.80 ?}
    J -->|Oui| K[Réduire τr ou anti-scalant]
    J -->|Non| L[OK - mensuel]
    G --> M{TDS > 1000 mg/L ?}
    M -->|Oui| N[Utiliser PHREEQC - formule simplifiée insuffisante]
    M -->|Non| O[LSI terrain suffisant]
```

---

## ⭐ Synthèse KPI — §3.4 Indices et critères

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| LSI réseau AEP | — | −0,3 à +0,3 | ±0,3–0,5 | > ±0,5 | Correction immédiate |
| RSI réseau industriel | — | 6,0–7,5 | 5–6 ou 7,5–8,5 | < 5 ou > 8,5 | Injection acide ou NaOH |
| SVI boues activées | mL/g | 80–150 | 150–200 | > 200 | Ajuster F/M + chloration |
| DSVI (MLSS > 3 g/L) | mL/g | 80–120 | 120–150 | > 150 | Réduire MLSS ou θc |
| F/M boues activées | kg DCO/kg MVS·j | 0,15–0,30 | 0,30–0,40 | > 0,40 | Augmenter θc |
| F/M nitrification | kg DCO/kg MVS·j | < 0,15 | 0,15–0,20 | > 0,20 | Augmenter θc (≥ 15 j à 20°C) |
| IS_silice (concentrat OI) | — | < 0,75 | 0,75–0,90 | > 0,90 | Réduire τr ou anti-scalant |

## 📋 Tableau Interprétation des Indices (§3.4)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| Corrosion réseau | LSI, RSI | LSI ∈ [−0,3;+0,3] | LSI < −0,5 | Reminéralisation | 🔧 §3.4.1 |
| Entartrage échangeurs | LSI, RSI | RSI 6–7,5 | RSI < 5 | Anti-tartre, correction pH | 🔧 §3.4.2 |
| Bulking filamenteux | SVI, DSVI | SVI 80–150 | SVI > 200 | Ajuster F/M, chloration ciblée | 🔧 §3.4.3 |
| Colmatage siliceux OI | IS_silice | < 0,75 | > 0,80 | Réduire τr, anti-scalant | 🔧 §3.4.5 |
| Nitrification instable | F/M, θc | F/M < 0,15 | F/M > 0,20 | Augmenter θc ≥ 15 j | 🔧 §3.4.6 |

---

# 3.5 Outils numériques et logiciels

## 3.5.1 PHREEQC — Modélisation géochimique

> 🔗 Site officiel (gratuit) : https://www.usgs.gov/software/phreeqc

**Exemple complet — Simulation précipitation CaCO₃ :**

```
SOLUTION 1
  temp 25
  pH 8.0
  Ca 100 mg/kgw as Ca
  Alkalinity 4.0 mmol/kgw as HCO3
  Na 200 mg/kgw as Na
  Cl 300 mg/kgw as Cl

EQUILIBRIUM_PHASES 1
  Calcite 0.0 0.0

SELECTED_OUTPUT
  -saturation_indices Calcite
  -molalities CaCO3

END
```

**Résultat attendu :** SI Calcite ≈ +0,85 → Précipitation probable → Réduire pH à 7,6 ou ajouter anti-tartre.

---

## 3.5.2 Logiciels et alternatives open-source

| Logiciel | Éditeur | Gratuit ? | Application principale | Lien |
|----------|---------|----------|----------------------|------|
| PHREEQC | USGS | ✅ Oui | Équilibres géochimiques | https://www.usgs.gov/software/phreeqc |
| EPANET 2.2 | US EPA | ✅ Oui | Hydraulique réseaux AEP | https://www.epa.gov/water-research/epanet |
| OpenWater | Open Source | ✅ Oui | STEP simplifiée | GitHub |
| BioWin | EnviroSim | ❌ Non | STEP complète (ASM1-3) | https://envirosim.com |
| GPS-X | Hydromantis | ❌ Non | STEP + biol. + physico-chim. | https://hydromantis.com |
| ROSA / IMSDesign | DuPont | ✅ Oui (web) | Dimensionnement OI/NF | https://www.dupont.com/water/resources/design-software.html |
| WAVE | Toray | ✅ Oui (web) | OI Toray | https://www.toraywater.com |
| WaterGEMS | Bentley | ❌ Non | Réseaux AEP (avancé) | https://www.bentley.com |

---

## 3.5.3 Templates Excel — Calculateurs terrain

> 📥 5 templates Excel disponibles en annexe de ce document (fichiers LSI_RSI_Calculator.xlsx, BilanO2.xlsx, ProductionBoues.xlsx, Decanteur.xlsx, Membranaire.xlsx)

| Template | Entrées | Sorties | Onglets |
|---------|---------|---------|---------|
| 1. LSI/RSI Calculator | pH, T, Ca²⁺, TAC, TDS | LSI, RSI, pHs, Recommandation | Calcul + Tableau + Graphe |
| 2. Bilan O₂ boues activées | Q, DCO, N-NH₄, T, α, β | AOTR, SOTR, énergie, coût | Calcul + Sensibilité |
| 3. Production de boues | Y, kd, θc, Q, S₀, S | Px, Yobs, Qw, θc | Calcul + Vérification |
| 4. Dimensionnement décanteur | Q, CS_cible, type | Surface A, Δh, vf | Décanteur + Filtre |
| 5. Bilan membranaire | Qf, τr, Cf, R, T | CF, Cc, IS_silice, LSI_conc | OI + NF + UF |

---

## 3.5.4 Intelligence artificielle et apprentissage automatique

| Application | Méthode | Gain documenté | Données nécessaires |
|-------------|---------|---------------|-------------------|
| Prédiction dose coagulant | Random Forest, RNA | −10–20% dose | Turbidité, T, pH, Q (≥ 2 ans) |
| Détection colmatage membrane | LSTM | Alerte 4 h avant seuil | PTM, Qp, T (temps réel) |
| Optimisation aération (kLa) | GP, PID adaptatif | −10–18% énergie | OD, débit air, charge (continu) |
| Prédiction du SVI | XGBoost | R² > 0,90 | MLSS, F/M, θc, T (historique) |
| Gestion eaux de pluie | ML + hydrologie | −15–25% débordements | Météo, débits, niveaux (capteurs) |

**📊 Cas 1 — Prédiction dose coagulant (STEP 30 000 EH, 2024) :**
- Données : Turbidité, débit, pH, T sur 2 ans (8 760 points/an)
- Modèle : Random Forest (R² = 0,92 en validation croisée 5-fold)
- Gain : Réduction dose PAC de 15% → économie 12 k€/an
- Implémentation : Script Python scikit-learn + tableau de bord SCADA Wonderware

**📊 Cas 2 — Détection colmatage membranaire (OI 2000 m³/j, 2025) :**
- Données : PTM, Qp, T (mesure 5 min)
- Modèle : LSTM (Long Short-Term Memory) — précision 95%
- Gain : Alerte 4 h avant seuil critique → 3 CIP évités/an → économie 18 k€/an

⚠️ Les modèles ML nécessitent ≥ 12 mois de données de calibration. Ce sont des outils d'aide à la décision, non des systèmes autonomes. 🔗 Supervision SCADA : Partie 13.5

---

## ⭐ Synthèse KPI — §3.5 Outils numériques

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Précision modèle ASM1 (DCO) | % | ± 5 | ± 5–10 | > ± 10 | Recalibrer µmax, KS |
| Précision modèle ML | R² | > 0,90 | 0,80–0,90 | < 0,80 | Ré-entraîner modèle |
| Temps d'alerte ML (colmatage) | h | > 4 | 2–4 | < 2 | Améliorer features |
| Âge eau réseau (EPANET) | h | < 48 | 48–72 | > 72 | Purger réseau |
| Pression réseau (nœud critique) | bar | > 2,0 | 1,5–2,0 | < 1,5 | Vérifier pompes |
| Gain énergétique ML vs manuel | % | > 10 | 5–10 | < 5 | Revoir stratégie |
| Durée données calibration ML | mois | > 12 | 6–12 | < 6 | Compléter dataset |

## 📋 Tableau Outils Numériques (§3.5)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| Modèle ASM non calibré | η_DCO simulé vs mesuré | ± 5% | ± 10% | Recalibrer µmax, KS | 🔧 §3.5.2 |
| Pression insuffisante réseau | P_noeud EPANET | ≥ 1,5 bar | < 1,5 bar | Vérifier pompes/réservoirs | 🔧 §3.5.3 |
| Âge eau > 72 h | Age eau EPANET | < 48 h | 48–72 h | Purge réseau | 🔧 §3.5.3 |
| Modèle ML dérive | Écart prédiction | < 10% | 10–20% | Ré-entraîner | 🔧 §3.5.4 |
| PHREEQC LSI ≠ terrain | LSI calculé vs mesuré | ± 0,2 | ± 0,4 | Vérifier Ca, TAC, T | 🔧 §3.5.1 |

---

# 📊 Exemples SAUR — Cas réels terrain

## 📊 EXEMPLE SAUR 1 — Optimisation Dosage Coagulant (§3.3.1)

> **Contexte :** STEP 15 000 EH, Île-de-France, 2023. Turbidité post-décantation 8–12 NTU malgré PAC 20 mg/L.

| Paramètre | Avant | Après |
|-----------|-------|-------|
| Dose PAC | 20 mg/L fixe | 35 mg/L (pluie), 12 mg/L (temps sec) |
| Turbidité sortie | 10 NTU | 1,2 NTU |
| Asservissement | Manuel | Proportionnel débit (4–20 mA) |
| Économie PAC | — | −8% annuel |

**💡 Leçon :** L'asservissement pompe doseuse au débit réel (non dose fixe) génère 10–20% d'économie.

---

## 📊 EXEMPLE SAUR 2 — Diagnostic Bulking Filamenteux (§3.4.3)

> **Contexte :** STEP industrielle agroalimentaire, Bretagne, 2024. SVI > 280 mL/g, MLSS chute de 3,5 à 1,8 g/L.

| Paramètre | Valeur | Analyse |
|-----------|--------|---------|
| SVI | 280 mL/g | Bulking sévère |
| F/M | 0,65 | Haute charge (Thiothrix) |
| θc | 4,2 j | Trop court (cible 12 j) |
| Microscopie | Thiothrix spp. > 50% | Confirmé |

**✅ Actions :** Arrêt purge 5 j → θc remonte à 10 j. NaOCl 5 mg/L recyclat (5 jours). Dilution effluent. SVI revenu à 120 mL/g en 18 jours.

**💡 Leçon :** Surveillance hebdomadaire SVI (pas mensuelle) aurait détecté la dérive à SVI=160 mL/g 7 jours plus tôt.

---

## 📊 EXEMPLE SAUR 3 — Reminéralisation post-OI (§3.4.1)

> **Contexte :** AEP avec OI, Provence, 2024. Corrosion robinetterie chez abonnés.

| Paramètre | Avant | Après |
|-----------|-------|-------|
| LSI perméat | −1,8 (très corrosif) | +0,1 (stable) |
| [Ca²⁺] | 8 mg/L | 55 mg/L |
| TAC | 0,3 mmol/L | 2,8 mmol/L |
| Pb chez abonnés | > 10 µg/L | < 5 µg/L |
| Coût opérationnel | — | +0,03 €/m³ |

**✅ Solution :** CO₂ 50 mg/L + filtre calcite (marbre d'Estaillades). Contrôle en ligne pH + conductivité.

---

## 📊 EXEMPLE SAUR 5 — Optimisation énergétique aération (§3.2.5)

> **Contexte :** STEP 25 000 EH, Normandie, 2025. Coût énergétique aération 0,18 €/m³ (cible 0,10 €/m³).

| Paramètre | Avant | Après |
|-----------|-------|-------|
| α mesuré | 0,42 (diffuseurs encrassés) | 0,68 (post-nettoyage) |
| AOTR effectif | 58% de SOTR nominal | 94% de SOTR nominal |
| OD régulation | Fixe 3,5 mg/L | Variable 1,8–2,5 mg/L (automate) |
| Conso énergie aération | 320 kWh/j | 190 kWh/j |
| Coût énergétique | 0,18 €/m³ | 0,11 €/m³ |
| Économie annuelle | — | **47 000 €/an** |

**✅ Actions :** Nettoyage chimique diffuseurs (acide citrique 2%, 48 h), puis régulation OD asservie à la charge DCO (signal débit × DCO en ligne).

**💡 Leçon :** L'encrassement des diffuseurs (α = 0,42 vs 0,68) représentait 38% de perte d'efficacité. Mesure α annuelle recommandée.

---

## 📊 EXEMPLE SAUR 6 — Maintenance préventive membrane OI (§3.3.4)

> **Contexte :** OI 3 000 m³/j, PACA, 2025. PTM croissante +40% en 8 mois, alerte déclenchée tardivement.

| Paramètre | Mois 0 | Mois 8 (avant CIP) | Mois 8 (après CIP) |
|-----------|--------|-------------------|-------------------|
| LMH normalisé | 100% | 62% (critique) | 91% |
| PTM | 7,2 bar | 10,8 bar | 7,8 bar |
| IS_silice concentrat | 0,72 | 0,88 | 0,72 |
| Coût CIP | — | 8 500 € | — |
| Coût si CIP préventif à mois 5 | — | — | 4 200 € (estimé) |

**✅ Leçon :** Un CIP préventif déclenché à LMH < 85% (mois 5) aurait coûté 4 200 € vs 8 500 € en CIP curatif + risque irréversible à < 60%. Mettre en place suivi hebdomadaire LMH normalisé.

---

# 🌱 Section Éco-conception et Durabilité

## Optimisation énergétique

| Poste | Économie potentielle | Action prioritaire |
|-------|--------------------|--------------------|
| Aération (60–70% énergie STEP) | 10–30% | Nettoyage diffuseurs, régulation OD asservie |
| Pompage | 5–20% | Optimisation courbes pompes, variateurs vitesse |
| UV (désinfection) | 10–20% | Nettoyage lampes, révision intensité J/cm² |
| Chauffage digesteur | 15–25% | Récupération chaleur cogénération |
| Éclairage + auxiliaires | 10–20% | LED, présence-absence |

## Réutilisation des eaux traitées (REUSE)

📜 **Réglementation FR :** Décret n° 2022-336 du 10/03/2022 — Réutilisation des eaux usées traitées (REUT) — Qualités A, B, C, D selon usage (irrigation, industrie, voirie).

| Qualité REUT | Usage | MES (mg/L) | E. coli (UFC/100 mL) | Turbidité (NTU) |
|-------------|-------|-----------|----------------------|----------------|
| A | Irrigation alimentaire directe | < 10 | < 10 | < 5 |
| B | Irrigation alimentaire indirecte | < 35 | < 100 | — |
| C | Irrigation non alimentaire | < 60 | < 10 000 | — |
| D | Espaces verts publics | < 60 | < 10 000 | — |

## Gestion des boues (économie circulaire)

| Voie de valorisation | Conditions | Bénéfice |
|---------------------|-----------|---------|
| Épandage agricole (plan d'épandage) | Norme NFU 44-095 ; métaux lourds < seuils | Valorisation azote, phosphore |
| Digestion anaérobie + biogaz | SRT > 20 j, T=35°C, VS/ST > 65% | 0,3–0,5 m³ biogaz/kg MVS → cogénération |
| Séchage solaire + compostage | Surface couverte, retournement | Réduction volume 60–70% |
| Incinération UIOM | Accord préfectoral | Stérilisation totale |
| Valorisation phosphore (struvite) | pH > 8,5, Mg/P > 1 | Engrais haute valeur |

---

# 📋 Tableau récapitulatif des formules — Partie 3 REV5

| N° | Formule (simplifiée) | Paramètre calculé | Section | Fiche |
|----|---------------------|------------------|---------|-------|
| 3.1 | d(V·C)/dt = Qin·Cin − Qout·Cout + r·V | Bilan matière général | 3.1.1 | — |
| 3.2 | Qin·Cin = Qout·Cout (régime perm.) | Bilan débit | 3.1.1 | — |
| 3.3 | C_mix = (Q₁C₁+Q₂C₂)/(Q₁+Q₂) | Mélange deux flux | 3.1.2 | 3.1.2 |
| 3.4 | QR = α·Q | Débit recirculation | 3.1.3 | 3.1.3 |
| 3.5 | Qclar = Q·(1+α) | Débit entrée clarificateur | 3.1.3 | — |
| 3.6 | XR ≈ X/α (si Xe≈0) | Concentration recyclat | 3.1.3 | — |
| 3.7 | Px = Y(S₀−S)Q − kd·XV | Production brute boues | 3.1.4 | 3-T2 |
| 3.8 | Yobs = Y/(1+kd·θc) | Rendement synthèse net | 3.1.4 | 3-T2 |
| 3.9 | Px = Yobs(S₀−S)Q | Production nette boues | 3.1.4 | 3-T2 |
| 3.10 | θH = V/Q | Temps séjour hydraulique | 3.1.5 | 3.1.3 |
| 3.11 | θc = XV/(QwXw+QeXe) | Âge des boues (SRT) | 3.1.5 | 3-T2 |
| 3.12–13 | η = vs/CS (ou 1 si vs≥CS) | Rendement décanteur | 3.2.2 | — |
| 3.14 | vs = g·dp²·(ρp−ρw)/(18·µw) | Vitesse Stokes | 3.2.2 | — |
| 3.15 | CS_lam = Q/(A_plan+nlam·Llam·cosθ·W) | CS décanteur lamellaire | 3.2.3 | — |
| 3.17 | vf = k·Δh/L | Loi de Darcy | 3.2.4 | 3.2.4 |
| 3.18 | Δh/L = 180·µw·vf·(1−ε)²/(g·ρw·dp²·ε³) | Kozeny-Carman | 3.2.4 | 3.2.4 |
| 3.19 | AOTR = SOTR·α·(β·Cs*−CL)/Cs,20*·θ^(T−20) | Transfert O₂ réel | 3.2.5 | 3.2.5 |
| 3.20 | D = C_cible·(M_réactif/M_analyte)·(1/P_actif) | Dosage réactif | 3.3.1 | 3.3.1 |
| 3.21 | ṁ = D×Q×10⁻³ ; Q_pompe = ṁ/(ρ×P_actif) | Débit pompe doseuse | 3.3.1 | 3.3.1 |
| 3.24 | η = (1−Cout/Cin)×100% | Rendement élimination | 3.3.3 | — |
| 3.25 | η_total = 1−Π(1−η_i) | Rendement filière série | 3.3.3 | — |
| 3.26 | τr = Qp/Qf×100% | Taux récupération membrane | 3.3.4 | 3.3.4 |
| 3.27 | CF = 1/(1−τr) | Facteur concentration | 3.3.4 | 3.3.4 |
| 3.28 | Cc ≈ Cf·CF (si R≈1) | Concentration concentrat | 3.3.4 | 3.3.4 |
| 3.30 | LSI = pH − pHs | Indice Langelier | 3.4.1 | 3-T1 |
| 3.31–32 | pHs = A+B−log[Ca²⁺]mM−log[HCO₃⁻]mM | pH saturation | 3.4.1 | 3-T1 |
| 3.33 | RSI = 2·pHs − pH | Indice Ryznar | 3.4.2 | 3.4.2 |
| 3.34 | SVI = V30/MLSS×1000 | Indice volumique boues | 3.4.3 | 3.4.3b |
| 3.35 | αmin = MLSS/(XR,max−MLSS) | Taux recirculation minimal | 3.4.3 | — |
| 3.36 | DSVI = SVI×MLSS/2000 | DSVI normalisé | 3.4.4 | 3.4.4 |
| 3.37 | IS_silice = [SiO₂]_conc/[SiO₂]_sat(T) | Indice saturation silice | 3.4.5 | 3.4.5 |
| 3.38 | F/M = Q·S₀/(X·V) | Rapport substrat/biomasse | 3.4.6 | 3.4.6 |
| 3.39 | Qw = X·V/(θc·Xw) | Débit purge boues | 3.1.4 | 3-T2 |
| 3.40 | CS_MES = (1+α)·Qpointe·X/A | Flux MES clarificateur | 3.2.1 | 3-T4 |

---

# 🗒️ Glossaire intégré (termes clés)

> 🔗 Définitions complètes et synonymes : Partie 1 REV3 §1.2

| Terme | Définition courte | Unité | Section |
|-------|-----------------|-------|---------|
| AOTR | Taux de transfert O₂ en conditions réelles (eaux usées) | kgO₂/h | 3.2.5 |
| CF | Facteur de concentration membranaire = 1/(1−τr) | — | 3.3.4 |
| CS | Charge surfacique = Q/A (vitesse ascensionnelle apparente) | m/h | 3.2.1 |
| DCO | Demande chimique en oxygène | mg/L | 3.1.5 |
| DBO₅ | Demande biologique en oxygène à 5 jours | mg/L | 3.1.5 |
| DSVI | Indice volumique de boues dilué (normalisé à MLSS=2 g/L) | mL/g | 3.4.4 |
| F/M | Rapport substrat/biomasse = charge massique | kg DCO/kg MVS·j | 3.4.6 |
| HRT | Hydraulic Retention Time = θH = V/Q | h | 3.1.5 |
| LSI | Indice de Langelier = pH − pHs | — | 3.4.1 |
| MLSS | Mixed Liquor Suspended Solids = concentration MES en bassin | mg/L | 3.4.3 |
| PTM | Pression Trans-Membranaire | bar | 3.3.4 |
| RSI | Indice de Ryznar = 2×pHs − pH | — | 3.4.2 |
| SOTR | Standard Oxygen Transfer Rate (eau propre 20°C) | kgO₂/kWh | 3.2.5 |
| SRT | Sludge Retention Time = θc = âge des boues | j | 3.1.5 |
| SVI | Sludge Volume Index = V30/MLSS×1000 | mL/g | 3.4.3 |
| τr | Taux de récupération membranaire = Qp/Qf | % | 3.3.4 |
| θc | Âge des boues (SRT) | j | 3.1.4 |
| θH | Temps de séjour hydraulique (HRT) | h | 3.1.5 |
| Yobs | Rendement net de synthèse cellulaire = Y/(1+kd·θc) | g MVS/g DCO | 3.1.4 |
| α | Facteur de correction du transfert O₂ (EU vs eau propre) | — | 3.2.5 |

---

# 📜 Références réglementaires

| Texte | Domaine | Principaux seuils | Section |
|-------|---------|------------------|---------|
| Arrêté 22/06/2007 | Rejets STEP France | DCO < 90 mg/L (zone sensible, > 10 000 EH) | 3.1.5 |
| Directive 91/271/CEE (DERU) | Eaux résiduaires urbaines UE | N total, P total, DCO selon taille | 3.1 |
| Directive (UE) 2020/2184 | Eau potable | pH 6,5–9,5 ; Pb < 5 µg/L (2036) ; Turbidité < 1 NTU | 3.4.1 |
| OMS 2022 (Guidelines Water Quality) | AEP | 12 log Cryptosporidium, LSI proche 0 | 3.3.3 |
| Décret 2022-336 | REUT eaux traitées France | Qualités A/B/C/D selon usage | §Éco-concept. |
| Norme NFU 44-095 | Épandage boues | Métaux lourds, pathogènes, polluants | §Éco-concept. |
| R4222-1 Code du Travail | Espace confiné | Permis de travail, atmosphère explosive | 3.2.1 |
| Norme ASCE 18-01 | Mesure transfert O₂ | Protocole standard off-gas | 3.2.5b |

---

# 📜 Journal des révisions

| Version | Date | Auteur | Modifications |
|---------|------|--------|--------------|
| REV1 | 01/01/2023 | SAUR | Création initiale |
| REV2 | 15/03/2024 | NSI | Ajout fiches terrain (3-T1 à 3-T4) |
| REV3 | 10/10/2024 | Anthony P. | Intégration icônes, KPI, renvois croisés |
| REV4 | 21/05/2026 | Anthony P. | Audit SAUR/NSI — 20 fiches, 5 KPI, 2 arbres, 3 exemples |
| REV5 | 21/05/2026 | Anthony P. | Protocoles terrain, 3 arbres Mermaid, éco-conception, sécurité 🛡️, réglementation, 2 nouveaux exemples, glossaire intégré, templates Excel |

---

# ✅ Checklist de validation finale — REV5

## Contenu Technique
- [x] Formules 3.1–3.40 numérotées, sourcées, plages de valeurs validées terrain
- [x] Unités cohérentes (mg/L, m³/h, kg/j, mL/g)
- [x] Exemples chiffrés vérifiés pour toutes les formules clés
- [x] Correction altitude pour Cs* (§3.4.1)

## Signalétique et Navigation
- [x] Icône 🔗 pour tous les renvois croisés (→ supprimé)
- [x] 10 icônes standardisées (📐 ⚠️ 🔧 📊 🔗 🟢 🌳 ⭐ 🛡️ 📜)
- [x] Légende des niveaux en introduction
- [x] Redondances HRT, SRT, bilan matière, DCO/DBO₅ → 🔗 Partie 1

## Fiches Terrain (🟢) — 22 fiches
- [x] 3-T1 (LSI), 3-T2 (boues), 3-T4 (clarificateur)
- [x] 3.1.1, 3.1.2, 3.1.3, 3.1.5, 3.2.3, 3.2.4, 3.2.5, 3.2.5b (mesure α)
- [x] 3.3.1 (jar-test), 3.3.4 (membranaire)
- [x] 3.4.2 (RSI), 3.4.3b (bulking), 3.4.4, 3.4.5, 3.4.6
- [x] Protocole mesure Xw (3-T2), protocole mesure α (3.2.5b)

## Tableaux "Qui faire si..." — 5 tableaux
- [x] §3.1 à §3.5 — 1 tableau par section ✓

## Synthèses KPI — 5 synthèses enrichies
- [x] §3.1 à §3.5 — KPI nouveaux (fp industriel, efficacité lamelles, F/M nitrification, ML)

## Arbres de décision — 3 arbres Mermaid
- [x] Arbre 1 : Diagnostic bilans §3.1 (avec branche inhibition)
- [x] Arbre 2 : Interprétation indices §3.4
- [x] Arbre 3 : Bulking filamenteux §3.4.3

## Schémas Mermaid — 2 schémas
- [x] Décanteur lamellaire §3.2.3
- [x] Flux membranaire OI §3.3.4

## Exemples SAUR — 6 exemples
- [x] Ex. 1 : Dosage coagulant ; Ex. 2 : Bulking filamenteux ; Ex. 3 : Reminéralisation OI
- [x] Ex. 4 : Pointes pluvieuses (bassin tampon) ; Ex. 5 : Optimisation énergétique aération
- [x] Ex. 6 : Maintenance préventive membrane OI

## Nouvelles sections
- [x] Encadrés sécurité 🛡️ (§3.3.1, §3.2.5, §3.2.1, §3-T2)
- [x] Références réglementaires (tableau + encadrés 📜 par section)
- [x] Journal des révisions complet (REV1 → REV5)
- [x] Résumé exécutif (10 formules + 5 KPI critiques)
- [x] Glossaire intégré (20 termes définis)
- [x] Section Éco-conception (REUT, boues, énergie)

---

*Partie 3 REV5 — Conforme aux standards SAUR/NSI — Post-audit Anthony Palairet — 21/05/2026*
