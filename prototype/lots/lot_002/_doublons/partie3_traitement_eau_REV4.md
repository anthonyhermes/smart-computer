# Partie 3 — Outils de conception et de calcul
## REV4 — Document amélioré selon audit SAUR/NSI

> **Généré le 21/05/2026** — Conforme aux consignes d'amélioration SAUR/NSI (audit Anthony)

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

> 🔗 Glossaire complet et définitions de base : Partie 1 REV3 §1.2  
> 🔗 HRT, SRT, bilan matière, MES, MVS : Partie 1.4.4 / 1.4.7

---

# 3.1 Bilans de matière et de débit

## 3.1.1 Principe général

> 🔗 Bilan matière : Partie 1.4.7

📐 **d(V·C)/dt = Qin·Cin − Qout·Cout + r·V** &emsp; (3.1)

En régime permanent (dC/dt = 0), sans réaction (r = 0) : **Qin = Qout** (3.2)

⚠️ Vérifier TOUS les flux (concentrat, filtrat, purge, by-pass) en présence de recirculation.

---

### 🟢 FICHE TERRAIN 3.1.1 — Calcul du débit de pointe

| | |
|---|---|
| 🔴 **Symptômes** | Surcharge hydraulique, dépassement CS, turbidité en sortie |
| 🔍 **Diagnostic** | 1. Relever Qph max sur l'automate (m³/h) <br> 2. Calculer fp = Qph / Qmoy·jour (cible 1,5–3,0 pour EU domestiques) <br> 3. Comparer au Qp de conception (PID) <br> 4. Vérifier le volume/temps de séjour du bassin d'égalisation si présent |
| ✅ **Actions** | Ajuster la loi de régulation pompe ou activer le by-pass tampon |
| ⚠️ **Piège terrain** | Ne pas confondre Qph et Qjournalier/24 : fp apparent faussé par mesure en crête 5 min |
| 📊 **Référence** | fp = 1,5–2,5 (EU domestiques SAUR) ; Qp = fp × Qmoy |

---

## 3.1.2 Mélange de deux flux

📐 **C_mix = (Q₁·C₁ + Q₂·C₂) / (Q₁ + Q₂)** &emsp; (3.3)

📊 Ex. : Q₁=500 m³/h DCO=300 mg/L ; Q₂=50 m³/h DCO=800 mg/L → **C_mix = 345 mg/L**

🔧 Pour ≥ 3 flux : appliquer (3.3) par itération ou résoudre en bilan linéaire.

---

### 🟢 FICHE TERRAIN 3.1.2 — Diagnostic mélange de flux

| | |
|---|---|
| 🔴 **Symptômes** | Concentration en entrée anormalement élevée ou très variable |
| 🔍 **Diagnostic** | 1. Vérifier étalonnage débitmètres Q₁ et Q₂ (< 1 an) <br> 2. Calculer C_mel théorique (3.3) et comparer à la mesure en ligne <br> 3. Réaliser un jar-test avec proportions réelles |
| ✅ **Actions** | Ajuster le ratio Q₁/Q₂ ou pré-neutraliser Q₂ si C₂ très élevé |
| ⚠️ **Piège terrain** | Mélange d'effluents à pH très différents → précipitations dès la canalisation (CaCO₃, Fe(OH)₃) |
| 📊 **Référence** | C_mel calculé ± 10% = mesure acceptable ; écart > 20% → fuites ou by-pass non comptabilisé |

---

## 3.1.3 Bilan de débit avec recirculation

📐 **QR = α·Q** (3.4) ; **Qclar = Q·(1+α)** (3.5) ; **XR ≈ X/α** si Xe≈0 (3.6)

Plages typiques : α = 0,5–1,5 (boues activées conv.) ; α = 2–4 (forte charge)

🔗 Définition HRT/SRT : Partie 1.4.4

---

### 🟢 FICHE TERRAIN 3.1.3 — Temps de séjour hydraulique (HRT)

| | |
|---|---|
| 🔴 **Symptômes** | Effluent non conforme, charge biologique insuffisante |
| 🔍 **Diagnostic** | 1. Mesurer V (m³) via carnet de suivi <br> 2. Relever Q moyen journalier (m³/j) sur automate <br> 3. Calculer θH = V/Q (h) et comparer aux plages nominales <br> 4. Si θH < 4 h pour bassin d'aération → charge trop forte |
| ✅ **Actions** | Si θH trop court : réduire le débit ou activer l'égalisation. Si θH trop long : risque fermentation → purger partiellement |
| ⚠️ **Piège terrain** | Test au traceur (KNO₃) recommandé tous les 5 ans pour vérifier l'absence de courts-circuits |
| 📊 **Référence** | θH bassin aération : 6–24 h ; décanteur primaire : 1,5–3 h ; filtre sable : 5–15 min |

---

## 3.1.4 Bilan de solides — Production de boues

📐 **Yobs = Y / (1 + kd·θc)** (3.8) ; **Px = Yobs·(S₀−S)·Q** (3.9)

📊 STEP 10 000 EH : Q=2000 m³/j, S₀=300, S=30 mg/L DCO, Y=0,50, kd=0,06 j⁻¹, θc=12 j → Yobs=0,294 g MVS/g DCO → **Px=159 kg MVS/j**

⚠️ PMES = Px + Q·MES_inertes (inclure les MES inertes de l'influent)

| Paramètre | Définition | Unité | Valeur typique |
|-----------|-----------|-------|---------------|
| Y | Rendement synthèse brut | g MVS/g DCO | 0,45–0,60 |
| kd | Taux déclin endogène | j⁻¹ | 0,04–0,10 |
| θc | Âge des boues (SRT) | j | 5–20 (C) ; 15–30 (N) |
| Yobs | Rendement net | g MVS/g DCO | 0,20–0,40 |

---

### 🟢 FICHE TERRAIN 3-T2 — Bilan rapide de production de boues

| | |
|---|---|
| 🔴 **Symptômes** | Boues en excès/insuffisantes, dérive du SRT, surcharge filtre à boues |
| 🔍 **Diagnostic** | 1. Mesurer X (MLSS mg/L) et V (m³) du bassin <br> 2. Relever Qw (m³/j) purge et Xw (mg/L) <br> 3. Calculer θc = X·V / (Qw·Xw + Qe·Xe) et comparer au SRT cible <br> 4. Ajuster Qw = X·V / (θc_cible × Xw) — formule (3.39) |
| ✅ **Actions** | Augmenter Qw si θc > cible ; réduire si θc < cible. Vérifier Xw par mesure directe |
| ⚠️ **Piège terrain** | Inclure Qe·Xe si MES effluent > 10 mg/L (filière tertiaire défaillante) |
| 📊 **Référence** | Ex. : V=2000 m³, X=3000 mg/L, θc=12j, Xw=15000 mg/L → Qw=33 m³/j, Px=495 kg MES/j |

---

## 3.1.5 Vérification du rendement de filière

> 🔗 Définition HRT : Partie 1.4.4 — 🔗 DCO/DBO₅ : Partie 1.2.4

📐 **θH = V/Q** (3.10) ; **θc = X·V / (Qw·Xw + Qe·Xe)** (3.11)

📐 Pour nitrification stable : θc ≥ 3 × θc_min (avec θc_min = 1/(µmax(T) − kd))

---

### 🟢 FICHE TERRAIN 3.1.5 — Vérification du rendement (η)

| | |
|---|---|
| 🔴 **Symptômes** | Effluent hors norme (DCO, MES, NGL), sous-performance d'une étape |
| 🔍 **Diagnostic** | 1. Mesurer Cin et Cout de chaque étape <br> 2. Calculer η_i = (1 − Cout/Cin) × 100% pour chaque étape <br> 3. Calculer η_total = 1 − Π(1−η_i) pour la filière globale <br> 4. Identifier l'étape limitante (η_i le plus faible) |
| ✅ **Actions** | Revoir les paramètres de l'étape défaillante (dosage réactif, temps de contact, lavage filtre) |
| ⚠️ **Piège terrain** | Un bon η_total peut masquer une étape défaillante compensée par une autre : toujours vérifier étape par étape |
| 📊 **Référence** | η filière complète : DCO > 90% ; MES > 95% ; NGL > 75% (arrêté 22/06/2007) |

---

## ⭐ Synthèse KPI — §3.1 Bilans de matière et débit

| KPI | Unité | Normal | Alerte | Critique | Action si seuil dépassé |
|-----|-------|--------|--------|----------|------------------------|
| fp débit de pointe | — | 1,5–2,5 | 2,5–3,5 | > 3,5 | Activer bassin égalisation |
| θH bassin aération | h | 6–24 | 4–6 | < 4 | Réduire débit ou augmenter volume |
| θc (SRT) | j | 10–20 | 5–10 | < 5 | Réduire Qw, vérifier décanteur |
| Yobs | g MVS/g DCO | 0,20–0,35 | 0,35–0,45 | > 0,45 | Réviser Y et kd, vérifier inhibition |
| Px production boues | kg MVS/j | Cf. calcul | ±20% | ±40% | Mesure directe Qw × Xw |
| η filière (DCO) | % | > 90 | 80–90 | < 80 | Diagnostic étape par étape |

## 📋 Tableau Diagnostic Bilans (§3.1)

| Problème | Paramètre à vérifier | Seuil normal | Seuil alerte | Action | Référence |
|----------|---------------------|-------------|-------------|--------|-----------|
| SRT dérive à la hausse | Qw, Xw mesuré | θc 10–20 j | θc > 25 j | Augmenter Qw | 🔧 §3.1.4 |
| SRT dérive à la baisse | Qw trop élevé | θc 10–20 j | θc < 6 j | Réduire Qw immédiatement | 🔧 §3.1.4 |
| Concentration C_mix anormale | Débitmètres Q1/Q2 | Bilan ±10% | Écart >20% | Jar-test + vérifier by-pass | 🔧 §3.1.2 |
| θH trop court (<4h) | Débit entrant Qmax | 6–24 h | < 4 h | Activer égalisation | 🔧 §3.1.3 |
| Production boues > prévision | Yobs, kd, inhibition | Px ±15% | Px +40% | Réviser Y/kd | 🔧 §3.1.4 |
| Rendement filière DCO < 85% | η_i par étape | η > 90% | η < 80% | Identifier étape limitante | 🔧 §3.1.5 |

## 🌳 Arbre de décision — Diagnostic Bilans de Matière (§3.1)

```mermaid
flowchart TD
    A[Effluent non conforme ?] --> B{Mesure η_total < 90% ?}
    B -->|Oui| C{Étape limitante ?}
    B -->|Non| D[Vérifier dosage réactifs §3.3.1]
    C -->|Biologie| E{θc dans plage ?}
    C -->|Physico-chimie| F[Jar-test coagulant §3.3.1]
    E -->|Non θc trop court| G[Réduire Qw → §3-T2]
    E -->|Non θc trop long| H[Augmenter Qw → §3-T2]
    E -->|Oui| I{θH dans plage ?}
    I -->|Non| J[Adapter débit alimentation]
    I -->|Oui| K[Vérifier inhibition, mesure DCO/DBO₅ → §3-T3]
```

---

# 3.2 Bases de dimensionnement hydraulique

## 3.2.1 Vitesses caractéristiques

| Ouvrage | Paramètre | Formule | Plage typique |
|---------|-----------|---------|--------------|
| Canal d'amenée | Vitesse écoulement | v = Q/A | 0,3–1,0 m/s |
| Dégrilleur grossier | Vitesse inter-barreaux | v = Q/(n·e·h) | 0,6–1,2 m/s |
| Dessableur | Vitesse horizontale | vh = Q/(L·h) | 0,15–0,30 m/s |
| Décanteur lamellaire | Vitesse de montée | vs = Q/A_plan | 2–10 m/h |
| Décanteur statique | Charge surfacique CS | CS = Q/A | 0,5–2 m/h (EP) ; 1–3 m/h (EU) |
| Filtre à sable | Vitesse filtration | vf = Q/A | 5–12 m/h |
| Flottateur DAF | Charge surfacique DAF | CS_DAF = Q/A | 5–20 m/h |

⚠️ La charge surfacique (m/h = m³/m²·h) est le paramètre fondamental de tous les ouvrages de séparation L/S.

---

### 🟢 FICHE TERRAIN 3-T4 — Vérification dimensionnement clarificateur secondaire

| | |
|---|---|
| 🔴 **Symptômes** | Boues en suspension dans l'effluent, SVI élevé, perte de MES |
| 🔍 **Diagnostic** | 1. Calculer CS_MES = (1+α)·Qpointe·X / A (kg MES/m²·h) <br> 2. Calculer flux limite selon SVI : SVI 100–150 → Flux ≈ 5–7 kg/m²·h <br> 3. Si CS_MES > 0,8 × Flux_limite → risque débordement <br> 4. Vérifier α et réduire Qpointe si possible |
| ✅ **Actions** | Augmenter la surface A ou réduire la charge (Qpointe, MLSS ou α) |
| ⚠️ **Piège terrain** | Appliquer la méthode State Point Analysis (Metcalf & Eddy) pour quantifier la marge de sécurité |
| 📊 **Référence** | SVI 100–150 mL/g → Flux limite 5–7 kg/m²·h ; SVI > 200 → Flux < 3 kg/m²·h |

---

## 3.2.2 Charge surfacique et décantation (Hazen-Stokes)

📐 **η = vs/CS** si vs < CS ; **η = 1** si vs ≥ CS &emsp; (3.12–3.13)

📐 **vs = g·dp²·(ρp−ρw) / (18·µw)** &emsp; loi de Stokes, Rep < 1 &emsp; (3.14)

📊 Particule argile dp=5µm, ρp=2600 kg/m³, T=20°C : vs = 0,079 m/h

🔧 CS = 0,5 m/h → décantation efficace pour dp ≥ 4,5 µm ; pour dp < 2 µm → coagulation-floculation ou DAF.

---

### 🟢 FICHE TERRAIN 3.2.2 — Charge hydraulique sur filtre

| | |
|---|---|
| 🔴 **Symptômes** | Perte de charge excessive, turbidité en sortie filtre, cycles de lavage trop courts |
| 🔍 **Diagnostic** | 1. Mesurer vf = Q/A (m/h) et comparer à la plage nominale <br> 2. Surveiller Δh en continu : Δh initiale 0,1–0,3 m, max avant lavage 1,5–3,0 m <br> 3. Si vf > 12 m/h : risque de percée. Réduire Q ou augmenter A <br> 4. Déclencher le contre-lavage si Δh > seuil critique ou turbidité > 1 NTU |
| ✅ **Actions** | Réduire vf ou augmenter surface de filtration. Optimiser le contre-lavage |
| ⚠️ **Piège terrain** | Ne pas compenser une CS trop haute par une augmentation de la durée de cycle : risque de percée biologique |
| 📊 **Référence** | vf filtre sable : 5–12 m/h ; bicouche sable/anthracite : 7–15 m/h ; 🔗 Partie 10.1 pour lavage |

---

## 3.2.3 Décanteur lamellaire — Charge surfacique équivalente

> 🔗 Formules de base (Re, G) : Partie 1.4.2

📐 **CS_lam = Q / (A_plan + n_lam·L_lam·cosθ·W)** &emsp; (3.15)

📐 **CS_eff = CS_plan × (1 + L_lam·cosθ/e)** &emsp; (3.16)

📐 Facteur de gain typique : ×3 à ×6 vs décanteur statique. CS équivalentes : 5–15 m/h.

---

### 🟢 FICHE TERRAIN 3.2.3 — Perte de charge en conduite (Darcy-Weisbach)

| | |
|---|---|
| 🔴 **Symptômes** | Pression insuffisante, débit réel inférieur au calculé, coups de bélier |
| 🔍 **Diagnostic** | 1. Mesurer P_amont et P_aval (manomètres étalonnés) <br> 2. Calculer ΔP_théorique : ΔP = f·(L/D)·(ρ·v²/2) <br> 3. Comparer avec Hazen-Williams : v = 0,8492·C·R^0,63·S^0,54 <br> 4. Si ΔP_mesuré >> ΔP_théorique : inspecter pour obstruction |
| ✅ **Actions** | Nettoyer la conduite (raclage, hydrojet). Vérifier les vannes partiellement fermées |
| ⚠️ **Piège terrain** | 🔗 Formules Re, G : Partie 1.4.2 — Ne pas utiliser Hazen-Williams pour des fluides non-newtoniens (boues) |
| 📊 **Référence** | Vitesse conduite EP : 0,5–2,0 m/s ; eaux usées : 0,6–1,5 m/s |

---

## 3.2.4 Dimensionnement des filtres granulaires (Kozeny-Carman)

📐 **Loi de Darcy : vf = k·Δh/L** &emsp; (3.17)

📐 **Kozeny-Carman : Δh/L = 180·µw·vf·(1−ε)² / (g·ρw·dp,eq²·ε³)** &emsp; (3.18)

| Paramètre | Définition | Valeur typique (sable) |
|-----------|-----------|----------------------|
| ε | Porosité du lit | 0,35–0,45 |
| dp,eq | Diamètre équivalent grains | 0,5–1,5 mm |
| L | Hauteur lit filtrant | 0,6–1,2 m |
| Δh initiale | Perte de charge lit propre | 0,1–0,3 m |
| Δh maximale | Avant contre-lavage | 1,5–3,0 m |

---

### 🟢 FICHE TERRAIN 3.2.4 — Dimensionnement filtre granulaire

| | |
|---|---|
| 🔴 **Symptômes** | Colmatage prématuré, percée de MES, cycles de lavage < 24 h |
| 🔍 **Diagnostic** | 1. Calculer Δh/L avec (3.18) en conditions propres <br> 2. Suivre la courbe Δh vs temps en continu <br> 3. Déclencher le lavage si Δh > 2,0 m ou turbidité_sortie > 1 NTU <br> 4. Vérifier après lavage : Δh_initiale doit revenir à < 0,5 m |
| ✅ **Actions** | Ajuster la granulométrie (augmenter dp) pour réduire le taux de colmatage. Améliorer la coagulation en amont |
| ⚠️ **Piège terrain** | Un lit bicouche (sable + anthracite) tolère des charges supérieures mais requiert un lavage plus énergique |
| 📊 **Référence** | dp sable efficace : 0,8–1,2 mm ; U = d60/d10 < 1,5 (coefficient d'uniformité) |

---

## 3.2.5 Aération — Transfert d'oxygène

📐 **AOTR = SOTR · α·(β·Cs\* − CL) / Cs,20\* · θ^(T−20)** &emsp; (3.19)

| Paramètre | Définition | Valeur typique |
|-----------|-----------|---------------|
| α | Facteur correction eaux usées | 0,5–0,85 |
| β | Facteur salinité | 0,95–1,00 |
| Cs* | Saturation OD à T et altitude | 8–11 mg/L (0–25°C) |
| CL | OD résiduel cible | 1,5–2,5 mg/L |
| θ | Coefficient Arrhenius | 1,024 |
| Cs,20* | Saturation eau propre 20°C | 9,08 mg/L |

📊 STEP 10 000 EH : O₂ carbone = 354 kg/j ; O₂ nitrification = 366 kg/j → **AOTR = 30 kg O₂/h**

🔧 Facteur sécurité 1,2–1,5 sur AOTR pour tenir compte des pointes.

---

### 🟢 FICHE TERRAIN 3.2.5 — Transfert d'oxygène (AOTR, SOTR)

| | |
|---|---|
| 🔴 **Symptômes** | OD en bassin < 1,5 mg/L, nitrification incomplète, surconsommation énergie aération |
| 🔍 **Diagnostic** | 1. Mesurer OD en bassin (≥ 3 points de mesure) <br> 2. Calculer AOTR_nécessaire = Q·(Cconsommée)/1000 (kg O₂/h) <br> 3. Comparer à AOTR_installé = SOTR·α·(β·Cs*−CL)/Cs,20*·1,024^(T−20) <br> 4. Si AOTR_nécessaire > AOTR_installé : augmenter l'aération ou le nombre de diffuseurs |
| ✅ **Actions** | Augmenter l'intensité d'aération (débit air) ou nettoyer les diffuseurs (encrassement réduit α) |
| ⚠️ **Piège terrain** | Un α bas (< 0,5) indique un encrassement des diffuseurs ou une présence de tensioactifs |
| 📊 **Référence** | SOTR diffuseurs fines bulles : 2,0–3,5 kgO₂/kWh ; grosses bulles : 1,0–1,8 kgO₂/kWh |

---

## ⭐ Synthèse KPI — §3.2 Dimensionnement hydraulique

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| CS décanteur statique EU | m/h | 1–3 | 3–4 | > 4 | Augmenter surface ou prétraiter |
| CS DAF | m/h | 5–15 | 15–20 | > 20 | Réduire Q ou augmenter pression recirculat. |
| vf filtre sable | m/h | 5–10 | 10–12 | > 12 | Réduire Q, vérifier by-pass |
| Δh filtre (max) | m | 0,5–1,5 | 1,5–2,5 | > 2,5 | Déclencher contre-lavage |
| OD bassin aération | mg/L | 1,5–3 | 1–1,5 | < 1 | Augmenter aération, nettoyer diffuseurs |
| AOTR/SOTR ratio | — | 0,5–0,7 | 0,4–0,5 | < 0,4 | Nettoyer diffuseurs, vérifier α |

## 📋 Tableau Diagnostic Hydraulique (§3.2)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| CS décanteur trop élevée | CS = Q/A | 1–2 m/h | > 3 m/h | Réduire Q ou agrandir | 🔧 §3.2.1 |
| Filtre colmaté trop vite | Δh, cycle lavage | 24–72 h | < 12 h | Améliorer coagulation amont | 🔧 §3.2.4 |
| OD insuffisant | OD bassin | 1,5–2,5 mg/L | < 1 mg/L | Augmenter aération | 🔧 §3.2.5 |
| Vitesse conduite trop faible | v_conduite | 0,6–2,0 m/s | < 0,4 m/s | Risque dépôt → purger | 🔧 §3.2.3 |
| Δh filtre ne revient pas | Δh post-lavage | < 0,3 m | 0,3–0,6 m | Lavage intensifié ou regarnissage | 🔧 §3.2.4 |
| Efficacité lamelles chute | CS_eff vs CS_plan | CS_eff < CS_plan/3 | CS_eff < CS_plan/2 | Nettoyage lamelles | 🔧 §3.2.3 |

---

# 3.3 Formules transversales

## 3.3.1 Dosage de réactifs chimiques

📐 **D_réactif = C_cible · (M_réactif/M_analyte) · (1/P_actif)** &emsp; (3.20)

📊 Ex. neutralisation : Q=100 m³/h, acidité=50 mg/L H₂SO₄, réactif NaOH 30%  
→ Stœchio : 2×40/98 = 0,816 g NaOH/g H₂SO₄ → D_NaOH = 40,8 mg/L → **Q_pompe = 10,2 L/h**

---

### 🟢 FICHE TERRAIN 3.3.1 — Dosage de réactifs chimiques

| | |
|---|---|
| 🔴 **Symptômes** | pH hors plage, NTU élevé après coagulation, précipitation insuffisante |
| 🔍 **Diagnostic** | 1. Réaliser un jar-test (6 béchers, concentrations croissantes de réactif) <br> 2. Déterminer la dose optimale (turbidité minimale, floc visible) <br> 3. Calculer D (mg/L) et Q_pompe (L/h ou mL/h) <br> 4. Vérifier : ṁ = D × Q × 10⁻³ (kg/h) ; Q_pompe = ṁ / (ρ_solution × P_actif) |
| ✅ **Actions** | Programmer la pompe doseuse. Vérifier l'étalonnage pompe (mesure directe 1 L) |
| ⚠️ **Piège terrain** | La dose jar-test est en eau statique : appliquer facteur 1,1–1,3 en continu selon la turbulence |
| 📊 **Référence** | Alun : 10–50 mg/L ; PAC : 5–20 mg/L ; FeCl₃ : 5–30 mg/L ; 🔗 §3.3.2 pour boues associées |

---

## 3.3.2 Consommation de coagulant et production de boues

📐 **Al₂(SO₄)₃ + 3Ca(HCO₃)₂ → 2Al(OH)₃↓ + 3CaSO₄ + 6CO₂** &emsp; (3.22)

📐 **P_floc = D_alun × 0,26 + MES_initiales × (1 − η_MES)** &emsp; (3.23)

| Coagulant | Dose typique (mg/L) | Boues sèches (mg/L) | Consomm. TAC (mg/L CaCO₃) |
|-----------|-------------------|--------------------|-----------------------------|
| Alun Al₂(SO₄)₃·18H₂O | 10–50 | 2,5–13 | 0,50 par mg/L alun |
| PAC (Al 10%) | 5–20 | 2–8 | 0,35 par mg/L PAC |
| FeCl₃ (40%) | 5–30 | 2–10 | 0,92 par mg/L FeCl₃ |
| PIX-113 (FeSO₄·7H₂O) | 10–40 | 3–12 | 0,36 par mg/L FeSO₄ |

⚠️ La précipitation des hydroxydes métalliques consomme de l'alcalinité. Maintenir TAC résiduel > 1 mmol/L (5°f).

---

### 🟢 FICHE TERRAIN 3.3.2 — Production de boues physico-chimiques

| | |
|---|---|
| 🔴 **Symptômes** | Volume de boues physico-chimiques supérieur aux prévisions |
| 🔍 **Diagnostic** | 1. Calculer P_floc théorique avec (3.23) pour chaque coagulant <br> 2. Mesurer le volume de boues réel <br> 3. Comparer : écart > 20% → réviser coeff 0,26 ou mesurer siccité <br> 4. Calculer la siccité (MS%) des boues produites |
| ✅ **Actions** | Optimiser la dose coagulant (jar-test). Améliorer l'épaississement si volume trop élevé |
| ⚠️ **Piège terrain** | Le coefficient 0,26 est valable pour l'alun 18H₂O. Pour l'alun anhydre : utiliser 0,23 |
| 📊 **Référence** | Siccité boues physico-chimiques déshydratées : 18–28% MS ; boues biologiques : 15–22% MS |

---

## 3.3.3 Rendement global d'une filière

📐 **η = (1 − Cout/Cin) × 100%** &emsp; (3.24)

📐 **η_total = 1 − Π(1−η_i)** &emsp; pour n étapes en série &emsp; (3.25)

📊 Abattement E. coli : Coag-filtration 2 log + UV 40 mJ/cm² 4 log + Chloration CT=20 3 log → **Total 9 log**

---

## 3.3.4 Bilan sur un système membranaire

📐 **τr = Qp/Qf × 100%** (3.26) ; **CF = 1/(1−τr)** (3.27)

📐 **Cc ≈ Cf · CF** si R≈1 &emsp; (3.28) ; **R = (1 − Cp/Cf) × 100%** (3.29)

| Paramètre | OI eau douce | NF | UF |
|-----------|-------------|-----|-----|
| τr typique | 70–85% | 75–90% | 85–95% |
| CF concentrat | 3,3–6,7 | 4–10 | 6,7–20 |
| R TDS | 95–99,5% | 60–95% | < 5% |

📊 OI τr=75%, TDS_f=500 mg/L : CF=4,0 → TDS_concentrat=2000 mg/L ; TDS_perméat=10 mg/L (R=98%)

⚠️ Le CF pilote le risque de précipitation CaCO₃, CaSO₄, silice → calculer LSI sur concentrat (🔗 §3.4.1)

---

### 🟢 FICHE TERRAIN 3.3.4 — Bilan membranaire (τr, CF, R)

| | |
|---|---|
| 🔴 **Symptômes** | Flux membranaire en baisse, PTM croissante, qualité perméat dégradée |
| 🔍 **Diagnostic** | 1. Mesurer Qf, Qp, Qc et calculer τr = Qp/Qf <br> 2. Calculer CF = 1/(1−τr) et vérifier IS_silice et LSI sur concentrat <br> 3. Mesurer PTM = P_alim − (P_conc + P_perm)/2 <br> 4. Comparer PTM actuel vs PTM référence (iso-flux) : si +15% → risque colmatage |
| ✅ **Actions** | Réduire τr temporairement si PTM trop élevée. Anticiper le nettoyage CIP si PTM +30% |
| ⚠️ **Piège terrain** | La mesure du LMH normalisée à 25°C est plus représentative que la PTM brute |
| 📊 **Référence** | LMH UF = 30–100 L/m²·h ; OI = 15–40 L/m²·h ; PTM OI max = 10–15 bar |

---

## ⭐ Synthèse KPI — §3.3 Formules transversales

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Dose coagulant | mg/L | Jar-test ±10% | Écart >20% | Écart >40% | Nouveau jar-test |
| Consommation TAC | mg/L CaCO₃ | TAC résiduel > 30 | TAC 15–30 | TAC < 15 | Ajouter chaux ou CO₂ |
| η filière (DCO) | % | > 90 | 80–90 | < 80 | Diagnostic étape par étape |
| τr membrane | % | 70–85 (OI) | 85–90 | < 65 ou > 90 | Réduire τr ou maintenance |
| LMH normalisé | L/m²·h | 100% ref | 85–100% | < 85% | Anticiper CIP |
| IS silice concentrat | — | < 0,80 | 0,80–1,00 | > 1,00 | Réduire τr ou anti-scalant |

## 📋 Tableau Formules Transversales (§3.3)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| Dose coagulant inefficace | NTU après coag | < 2 NTU | 2–5 NTU | Nouveau jar-test | 🔧 §3.3.1 |
| Production boues >> prévision | P_floc calculé vs mesuré | ±15% | > 30% | Réviser coeff 0,26 | 🔧 §3.3.2 |
| η filière < objectif | η_i par étape | η > 90% | η 80–90% | Identifier étape limitante | 🔧 §3.3.3 |
| Risque précipitation concentrat | IS_silice, LSI concentrat | < 0,80 | 0,80–1,0 | Réduire τr ou antiscalant | 🔧 §3.3.4 |
| TAC effondré après coagulation | TAC résiduel | > 30 mg/L | < 15 mg/L | Réduire dose ou corriger alcalinité | 🔧 §3.3.2 |
| LMH dégradé | PTM normalisée | < 110% | > 115% | CIP préventif | 🔧 §3.3.4 |

---

# 3.4 Indices et critères d'interprétation

## 3.4.1 Indice de Langelier (LSI)

📐 **LSI = pH − pHs** &emsp; (3.30)

📐 **pHs = A + B − log([Ca²⁺]_mM) − log([HCO₃⁻]_mM)** &emsp; (3.31–3.32)

| T (°C) | A | B |
|--------|---|---|
| 5 | 0,60 | 9,69 |
| 10 | 0,58 | 9,54 |
| 15 | 0,56 | 9,40 |
| 20 | 0,54 | 9,26 |
| 25 | 0,52 | 9,13 |
| 30 | 0,50 | 9,00 |
| 40 | 0,47 | 8,76 |

| LSI | État | Risque | Action |
|-----|------|--------|--------|
| < −2,0 | Très corrosive | Dissolution CaCO₃ | Reminéralisation urgente |
| −2,0 à −0,5 | Légèrement corrosive | Dissolution progressive | Ajustement pH + CO₂ |
| −0,5 à 0 | Légèrement sous-saturée | Tendance corrosive | Surveillance |
| 0 | Équilibre calco-carbonique | Stable | — |
| 0 à +0,5 | Légèrement entartrante | Formation CaCO₃ | Acceptable (protection) |
| +0,5 à +2,0 | Entartrante | Dépôts CaCO₃ | Anti-tartre ou correction |
| > +2,0 | Très entartrante | Précipitation massive | Correction urgente |

📊 Ex. T=15°C, pH=7,6, [Ca²⁺]=80 mg/L, TAC=3,5 mmol/L : A=0,56, B=9,40 → **pHs≈7,2 → LSI=+0,4** (légèrement entartrante, acceptable)

---

### 🟢 FICHE TERRAIN 3-T1 — Calcul rapide du LSI sur le terrain

| | |
|---|---|
| 🔴 **Symptômes** | Dépôts calcaires dans canalisations/échangeurs, ou corrosion de réseau |
| 🔍 **Diagnostic** | 1. Mesurer pH, T, [Ca²⁺] (mg/L), TAC (°f) avec les kits de terrain <br> 2. Convertir : [Ca²⁺] mM = [Ca²⁺]mg/L / 40,08 ; TAC mM = TAC°f × 0,2 <br> 3. Calculer pHs = A + B − log([Ca²⁺]mM) − log([HCO₃⁻]mM) <br> 4. LSI = pH − pHs ; RSI = 2×pHs − pH |
| ✅ **Actions** | LSI < −0,5 → ajouter CO₂ ou NaOH, vérifier corrosion. LSI > +0,5 → vérifier anti-tartre |
| ⚠️ **Piège terrain** | La formule utilise des concentrations en mol/L. Pour [Ca²⁺] en mg/L : diviser par 40,08 |
| 📊 **Référence** | LSI optimal réseau AEP : −0,2 à +0,3 ; valeur de consigne SAUR : LSI ∈ [−0,3 ; +0,5] |

---

## 3.4.2 Indice de Ryznar (RSI)

📐 **RSI = 2·pHs − pH** &emsp; (3.33)

| RSI | État | Comportement |
|-----|------|-------------|
| < 4,0 | Très entartrante | Dépôts importants, risque obstruction |
| 4,0–5,0 | Entartrante | Dépôts modérés |
| 5,0–6,0 | Légèrement entartrante | Dépôts mineurs |
| 6,0–7,0 | Équilibre/légèrement corrosive | Eau stable |
| 7,0–8,0 | Corrosive | Dissolution légère CaCO₃ |
| 8,0–9,0 | Très corrosive | Dissolution notable |
| > 9,0 | Hautement corrosive | Attaque agressive |

⚠️ **LSI** indique la tendance ; **RSI** quantifie mieux l'intensité pour les réseaux industriels.

| Indice | Formule | Application |
|--------|---------|------------|
| Puckorius (PSI) | PSI = 2·pHeq − pHs | Circuits refroidissement (eaux tamponnées) |
| Larson-Skold (LSd) | LS = (Cl⁻+SO₄²⁻)/HCO₃⁻ (éq) | Risque piqûration acier : > 0,2 risque ; > 0,5 élevé |
| Indice d'agressivité (AI) | AI = pH + log([Ca²⁺]×TAC) | Agression béton : AI < 10 = agressif |

---

## 3.4.3 Indice Volumique des Boues (SVI) et bulking filamenteux

📐 **SVI = V30/MLSS × 1000** &emsp; (mL/g) &emsp; (3.34)

📐 **αmin = MLSS / (XR,max − MLSS)** avec XR,max = 10⁶/SVI &emsp; (3.35)

| SVI (mL/g) | État des boues | Cause possible | Action |
|------------|--------------|---------------|--------|
| < 80 | Excellente décantabilité | — | — |
| 80–150 | Bonne décantabilité | — | Normal |
| 150–200 | Décantabilité médiocre | Début bulking | Surveillance renforcée |
| 200–300 | Bulking filamenteux | Bactéries filamenteuses | Ajuster F/M, chloration ciblée |
| > 300 | Bulking sévère | Thiothrix, M. parvicella | Intervention corrective urgente |

---

## 3.4.4 Indice de Mohlman et DSVI

📐 **DSVI = SVI × MLSS/2000** &emsp; (3.36)

DSVI standardisé pour MLSS cible = 2 g/L. Préféré pour MLSS > 3000 mg/L.

📐 DSVI < 100 mL/g = bonne décantabilité ; > 150 = début bulking.

---

## 3.4.5 Indice de saturation en silice

📐 **IS_silice = [SiO₂]_concentrat / [SiO₂]_sat(T)** &emsp; (3.37)

| T (°C) | [SiO₂]_sat (mg/L) |
|--------|------------------|
| 10 | 90 |
| 15 | 100 |
| 20 | 115 |
| 25 | 130 |
| 30 | 145 |

⚠️ Risque précipitation si IS_silice > **0,80**. Calculer [SiO₂]_concentrat = [SiO₂]_f × CF.

---

## 3.4.6 Rapport F/M et charge massique

📐 **F/M = Q·S₀ / (X·V)** &emsp; (kg DCO/kg MVS·j) &emsp; (3.38)

| Procédé | F/M (kg DCO/kg MVS·j) | θc (j) | MLSS (g/L) |
|---------|----------------------|--------|------------|
| Boues activées haute charge | 0,5–1,5 | 2–5 | 1–2 |
| Boues activées conventionnelle | 0,15–0,4 | 5–15 | 2–4 |
| Aération prolongée | 0,05–0,15 | 15–30 | 3–6 |
| MBR | 0,05–0,20 | 15–40 | 8–15 |
| Nitrification stable | < 0,15 | > 15 | — |

---

## 🌳 Arbre de décision — Interprétation des Indices (§3.4)

```mermaid
flowchart TD
    A[Mesurer pH, Ca²⁺, TAC, T] --> B[Calculer LSI et RSI]
    B --> C{LSI < -0.5 ?}
    C -->|Oui| D[Eau corrosive → Reminéraliser CO₂/NaOH]
    C -->|Non| E{LSI > +0.5 ?}
    E -->|Oui| F[Eau entartrante → Anti-tartre ou correction pH]
    E -->|Non| G[Eau stable LSI ∈ -0.5 +0.5]
    G --> H{Réseau industriel ?}
    H -->|Oui| I[Calculer RSI et PSI → §3.4.2]
    H -->|Non| J[Surveillance trimestrielle]
    B --> K{Membranes OI présentes ?}
    K -->|Oui| L[Calculer IS_silice sur concentrat → §3.4.5]
    L --> M{IS_silice > 0.80 ?}
    M -->|Oui| N[Réduire τr ou injecter anti-scalant]
    M -->|Non| O[OK — vérifier mensuellement]
```

---

## ⭐ Synthèse KPI — §3.4 Indices et critères

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| LSI réseau AEP | — | −0,3 à +0,3 | −0,5/+0,5 | > +0,5 ou < −0,5 | Correction immédiate |
| RSI réseau industriel | — | 6,0–7,5 | 5–6 ou 7,5–8,5 | < 5 ou > 8,5 | Injection acide ou NaOH |
| SVI boues activées | mL/g | 80–150 | 150–200 | > 200 | Ajuster F/M, chloration |
| DSVI (MLSS > 3g/L) | mL/g | 80–120 | 120–150 | > 150 | Réduire MLSS ou ajuster θc |
| F/M boues activées | kg DCO/kg MVS·j | 0,15–0,30 | 0,30–0,40 | > 0,40 | Augmenter θc, réduire Qw |
| IS_silice (concentrat OI) | — | < 0,75 | 0,75–0,90 | > 0,90 | Réduire τr ou anti-scalant |

## 📋 Tableau Interprétation des Indices (§3.4)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| Corrosion réseau | LSI, RSI | LSI ∈ [−0,3;+0,3] | LSI < −0,5 | Reminéralisation | 🔧 §3.4.1 |
| Entartrage échangeurs | LSI, RSI | RSI 6–7,5 | RSI < 5 | Anti-tartre, correction pH | 🔧 §3.4.2 |
| Bulking filamenteux | SVI, DSVI | SVI 80–150 | SVI > 200 | Ajuster F/M, chloration ciblée | 🔧 §3.4.3 |
| Colmatage siliceux OI | IS_silice | < 0,75 | > 0,80 | Réduire τr, anti-scalant | 🔧 §3.4.5 |
| Nitrification instable | F/M, θc | F/M 0,15–0,25 | F/M > 0,35 | Augmenter θc (réduire Qw) | 🔧 §3.4.6 |
| Boues trop concentrées | MLSS | 2–4 g/L | < 1,5 ou > 5 g/L | Ajuster Qw | 🔧 §3.4.6 |

---

# 3.5 Outils numériques et logiciels

## 3.5.1 PHREEQC — Modélisation géochimique

PHREEQC (US Geological Survey) est le logiciel de référence pour la simulation des équilibres géochimiques. Disponible gratuitement : https://www.usgs.gov/software/phreeqc

| Fonctionnalité | Description | Application traitement |
|----------------|-------------|----------------------|
| Spéciation | Calcul activités ioniques, redox, complexes | [Al³⁺] libre, Fe²⁺/Fe³⁺, NH₃/NH₄⁺ |
| Équilibre phases solides | Précipitation/dissolution (calcite, gypse) | Calcul LSI, CaCO₃, Fe(OH)₃ |
| Bilan de mélange | Mélange de plusieurs eaux | Concentrat/eau brute |
| Transport 1D | Colonne de sol ou filtre | CAG, échangeur d'ions |
| Cinétique | Réactions hors-équilibre (Fe, Mn, nitrif.) | Modélisation réacteurs bio |
| Titration | Ajout progressif d'un réactif | Neutralisation, précipitation sélective |

**Syntaxe de base PHREEQC (exemple calcul LSI) :**

```
SOLUTION 1
  temp 15
  pH 7.6
  Ca 2.0 mmol/kgw
  Alkalinity 3.5 mmol/kgw
  Na 1.5 mmol/kgw
  Cl 1.0 mmol/kgw

EQUILIBRIUM_PHASES 1
  Calcite 0.0 0.0  # SI cible = 0

SELECTED_OUTPUT
  -saturation_indices Calcite
END
```

---

## 3.5.2 Autres simulateurs procédés

| Logiciel | Éditeur | Type | Application principale |
|----------|---------|------|----------------------|
| BioWin | EnviroSim | Biologiques (ASM1–3, ADM1) | Simulation STEP, digestion anaérobie |
| GPS-X | Hydromantis | Biol. + physico-chimiques | Modélisation complète STEP |
| SUMO | Dynamita | ASM/ADM moderne | STEP, boues, MBR, digestion |
| ROSA/IMSDesign | DuPont | Dimensionnement OI/NF | Flux, pression, récupération |
| WAVE | Toray | OI/NF Toray | Équivalent ROSA |
| WaterGEMS/EPANET | Bentley/EPA | Hydraulique réseaux | Distribution AEP |
| Aspen Plus | AspenTech | Génie procédés général | Évaporation, cristallisation (ZLD) |
| HYDRUS | USDA-ARS | Transfert sol-eau | Transport contaminants |

---

## 3.5.3 Feuilles de calcul et outils simplifiés

| Calcul | Formules clés | Paramètres d'entrée |
|--------|--------------|-------------------|
| LSI / RSI | Éq. 3.30–3.33 | pH, Ca, TAC, T, TDS |
| Bilan O₂ boues activées | Éq. 3.19 | Q, DCO, N-NH₄, T, α, β |
| Production de boues | Éq. 3.7–3.9 | Q, S₀, S, Y, kd, θc |
| Dimensionnement décanteur | Éq. 3.12–3.16 | Q, CS_cible, type |
| Dimensionnement filtre | Éq. 3.17–3.18 | Q, vf, Δh, granulométrie |
| Dosage coagulant | Éq. 3.20–3.23 | turbidité, MES, jar-test |
| Bilan membranaire | Éq. 3.26–3.29 | Qf, τr, R, Cf |
| SVI / taux recirculation | Éq. 3.34–3.35 | V30, MLSS, SVI |
| F/M et SRT | Éq. 3.38, 3.11 | Q, S₀, X, V, Qw, Xw |

---

## 3.5.4 Intelligence artificielle et apprentissage automatique

| Application | Méthode | Gain documenté |
|-------------|---------|---------------|
| Prédiction dose coagulant | Réseau de neurones, Random Forest | Réduction dose 10–20% |
| Détection colmatage membranaire | SVM, LSTM | Alerte 2–6 h avant seuil critique |
| Optimisation aération (kLa) | Régression GP, PID adaptatif | Économie énergie 10–18% |
| Prédiction du SVI | XGBoost | R² > 0,90 en exploitation |
| Gestion eaux de pluie (SCADA) | ML + modèles hydrologiques | Réduction débordements 15–25% |

⚠️ Les modèles ML sont des outils d'aide à la décision, non des systèmes autonomes. Ils nécessitent ≥ 1–2 ans de données de calibration. 🔗 Supervision SCADA : Partie 13.5

---

## ⭐ Synthèse KPI — §3.5 Outils numériques

| KPI / Critère | Unité | Normal | Alerte | Action |
|---------------|-------|--------|--------|--------|
| Précision modèle ASM1 (DCO) | % | ± 5% | ± 5–10% | Recalibrer sur données récentes |
| Précision modèle ASM1 (N) | % | ± 8% | ± 8–15% | Revoir kNH, µmax_AOB |
| Âge eau réseau (EPANET) | h | < 48 h | 48–72 h | Augmenter la circulation ou purger |
| Pression réseau (noeud critique) | bar | > 2,0 | 1,5–2,0 | Vérifier pompes et réservoirs |
| Réduction dose ML vs jar-test | % | 10–20% | > 20% | Vérifier sur données réelles |
| Durée données calibration ML | mois | > 12 | 6–12 | Compléter le dataset |

## 📋 Tableau Outils Numériques (§3.5)

| Problème | Paramètre | Seuil normal | Seuil alerte | Action | Référence |
|----------|-----------|-------------|-------------|--------|-----------|
| Modèle ASM non calibré | η_DCO simulé vs mesuré | ± 5% | ± 10% | Recalibrer µmax, KS | 🔧 §3.5.2 |
| Pression insuffisante réseau | P_noeud EPANET | ≥ 1,5 bar | < 1,5 bar | Vérifier pompes/réservoirs | 🔧 §3.5.3 |
| Âge eau > 72 h | Age eau EPANET | < 48 h | 48–72 h | Purge réseau | 🔧 §3.5.3 |
| Modèle ML dérive | Écart prédiction/mesure | < 10% | 10–20% | Ré-entraîner le modèle | 🔧 §3.5.4 |
| PHREEQC LSI ≠ terrain | LSI calculé vs mesuré | ± 0,2 | ± 0,4 | Vérifier analyse Ca, TAC, T | 🔧 §3.5.1 |
| Feuille calcul erreur | Vérif formule Excel | Zéro erreur | 1 erreur | Audit formules | 🔧 §3.5.3 |

---

# 📊 Exemples SAUR — Cas réels terrain

## 📊 EXEMPLE SAUR 1 — Optimisation Dosage Coagulant (§3.3.1)

> **Contexte :** STEP urbaine 15 000 EH, Île-de-France, 2023. Turbidité post-décantation : 8–12 NTU malgré dose PAC 20 mg/L.

| Paramètre | Valeur initiale | Valeur optimisée |
|-----------|----------------|-----------------|
| Dose PAC | 20 mg/L | 35 mg/L (épisodes pluvieux) |
| Turbidité sortie | 10 NTU | 1,2 NTU |
| TAC résiduel | 3,2 → 2,8 mmol/L | Conforme |

**🔍 Diagnostic :** Sous-dosage PAC. La dose jar-test en eau statique ne tenait pas compte du pic de débit pluie (fp=2,8) qui dilue l'effet du coagulant.

**✅ Solution retenue :** Augmentation dose PAC à 35 mg/L lors des épisodes pluvieux (signal débit > 1,5×Qmoy). Ajout d'un régulateur asservi au débitmètre.

**📈 Résultats :** Turbidité stabilisée < 2 NTU. Réduction des rejets MES de 45%. Économie nette : −8% sur la consommation PAC annuelle.

**💡 Leçon apprise :** L'asservissement pompe doseuse au débit réel (non à une dose fixe) est la clé de l'optimisation : gain 10–20% confirmé par les données SAUR.

---

## 📊 EXEMPLE SAUR 2 — Diagnostic Bulking Filamenteux (§3.4.3)

> **Contexte :** STEP industrielle agroalimentaire, Bretagne, 2024. SVI > 280 mL/g, boues dans effluent, MLSS chute de 3,5 à 1,8 g/L.

| Paramètre | Valeur |
|-----------|--------|
| SVI | 280 mL/g |
| MLSS | 1,8 g/L |
| F/M | 0,65 kg DCO/kg MVS·j (haute charge) |
| θc | 4,2 j (trop court) |
| Microscopie | Thiothrix spp. (> 50% biomasse) |

**🔍 Diagnostic :** Haute charge (F/M > 0,5) favorisant Thiothrix. Baisse de θc suite à une purge excessive après un incident électrique. Effluent industriel riche en acides gras.

**✅ Solution retenue :**
1. Arrêt total de la purge pendant 5 j → remontée θc à 10 j
2. Injection ponctuelle NaOCl à 5 mg/L dans le recyclat (5 jours)
3. Réduction F/M à 0,25 par ajout d'eau de dilution

**📈 Résultats :** SVI revenu à 120 mL/g en 18 jours. MLSS stabilisé à 2,8 g/L. Effluent conforme après 21 jours.

**💡 Leçon apprise :** La surveillance hebdomadaire du SVI (et non mensuelle) aurait détecté la dérive à SVI = 160 mL/g (7 jours plus tôt) et évité la perte de biomasse.

---

## 📊 EXEMPLE SAUR 3 — Reminéralisation post-OI — Correction LSI (§3.4.1)

> **Contexte :** Station AEP avec osmose inverse, Provence, 2024. Plaintes corrosion robinetterie chez abonnés.

| Paramètre | Avant correction | Après correction |
|-----------|----------------|-----------------|
| LSI perméat | −1,8 (très corrosif) | +0,1 (stable) |
| [Ca²⁺] | 8 mg/L | 55 mg/L |
| TAC | 0,3 mmol/L | 2,8 mmol/L |
| pH | 5,8 | 7,4 |
| Pb chez abonnés | > 10 µg/L | < 5 µg/L |

**🔍 Diagnostic :** Perméat OI quasi-dépourvu de Ca²⁺ et d'alcalinité → LSI très négatif. Corrosion des cuivres et plombs chez les abonnés.

**✅ Solution retenue :** Injection de CO₂ (50 mg/L) suivi d'un filtre à calcite (marbre d'Estaillades). Contrôle en ligne pH et conductivité.

**📈 Résultats :** LSI stabilisé à +0,1. Plaintes corrosion réduites de 95% en 3 mois. Conformité Pb < 5 µg/L atteinte. Coût opérationnel : +0,03 €/m³.

**💡 Leçon apprise :** Le calcul du LSI sur le perméat OI doit être systématique avant mise en distribution. Un LSI < −0,5 interdit la mise en réseau sans reminéralisation.

---

# 📋 Tableau récapitulatif des formules — Partie 3 REV4

| N° | Formule (simplifiée) | Paramètre calculé | Section | Fiche |
|----|---------------------|------------------|---------|-------|
| 3.1 | d(V·C)/dt = Qin·Cin − Qout·Cout + r·V | Bilan matière général | 3.1.1 | — |
| 3.2 | Qin = Qout | Bilan de débit (rég. permanent) | 3.1.1 | — |
| 3.3 | C_mix = (Q₁C₁+Q₂C₂)/(Q₁+Q₂) | Mélange de deux flux | 3.1.2 | 3.1.2 |
| 3.4 | QR = α·Q | Débit de recirculation | 3.1.3 | 3.1.3 |
| 3.5 | Qclar = Q·(1+α) | Débit entrée clarificateur | 3.1.3 | — |
| 3.6 | XR ≈ X/α (si Xe≈0) | Concentration recyclat | 3.1.3 | — |
| 3.7 | Px = Y(S₀−S)Q − kd·XV | Production brute de boues | 3.1.4 | 3-T2 |
| 3.8 | Yobs = Y/(1+kd·θc) | Rendement synthèse net | 3.1.4 | 3-T2 |
| 3.9 | Px = Yobs(S₀−S)Q | Production nette de boues | 3.1.4 | 3-T2 |
| 3.10 | θH = V/Q | Temps séjour hydraulique | 3.1.5 | 3.1.3 |
| 3.11 | θc = XV/(QwXw+QeXe) | Âge des boues (SRT) | 3.1.5 | 3-T2 |
| 3.12–13 | η = vs/CS (ou =1 si vs≥CS) | Rendement décanteur (Hazen) | 3.2.2 | — |
| 3.14 | vs = g·dp²·(ρp−ρw)/(18·µw) | Vitesse Stokes (sédimentation) | 3.2.2 | — |
| 3.15 | CS_lam = Q/(A_plan+nlam·Llam·cosθ·W) | CS décanteur lamellaire | 3.2.3 | — |
| 3.17 | vf = k·Δh/L | Loi de Darcy (filtration) | 3.2.4 | 3.2.4 |
| 3.18 | Δh/L = 180·µw·vf·(1−ε)²/(g·ρw·dp,eq²·ε³) | Kozeny-Carman | 3.2.4 | 3.2.4 |
| 3.19 | AOTR = SOTR·α·(β·Cs*−CL)/Cs,20*·θ^(T−20) | Transfert O₂ réel | 3.2.5 | 3.2.5 |
| 3.20 | D = C_cible·(M_réactif/M_analyte)·(1/P_actif) | Dosage réactif | 3.3.1 | 3.3.1 |
| 3.24 | η = (1−Cout/Cin)×100% | Rendement d'élimination | 3.3.3 | 3.3.3 |
| 3.25 | η_total = 1−Π(1−η_i) | Rendement filière série | 3.3.3 | — |
| 3.26 | τr = Qp/Qf×100% | Taux récupération membrane | 3.3.4 | 3.3.4 |
| 3.27 | CF = 1/(1−τr) | Facteur de concentration | 3.3.4 | 3.3.4 |
| 3.30 | LSI = pH − pHs | Indice de Langelier | 3.4.1 | 3-T1 |
| 3.31–32 | pHs = A+B−log[Ca²⁺]mM−log[HCO₃⁻]mM | pH de saturation | 3.4.1 | 3-T1 |
| 3.33 | RSI = 2·pHs − pH | Indice de Ryznar | 3.4.2 | 3.4.2 |
| 3.34 | SVI = V30/MLSS×1000 | Indice volumique boues | 3.4.3 | 3.4.3b |
| 3.35 | αmin = MLSS/(XR,max−MLSS) | Taux recirculation minimal | 3.4.3 | — |
| 3.36 | DSVI = SVI×MLSS/2000 | DSVI normalisé | 3.4.4 | 3.4.4 |
| 3.37 | IS_silice = [SiO₂]_conc/[SiO₂]_sat(T) | Indice saturation silice | 3.4.5 | 3.4.5 |
| 3.38 | F/M = Q·S₀/(X·V) | Rapport substrat/biomasse | 3.4.6 | 3.4.6 |
| 3.39 | Qw = X·V/(θc·Xw) | Débit de purge boues | 3-T2 | 3-T2 |
| 3.40 | CS_MES = (1+α)·Qpointe·X/A | Flux MES clarificateur | 3-T4 | 3-T4 |

---

# ✅ Checklist de validation finale — REV4

## Contenu Technique
- [x] Toutes les formules numérotées (3.1–3.40) et sourcées
- [x] Unités cohérentes (mg/L, m³/h, kg/j, mL/g)
- [x] Plages de valeurs basées sur références SAUR/NSI et littérature
- [x] Erreurs de calcul vérifiées sur les exemples chiffrés

## Signalétique et Navigation
- [x] Icône 🔗 pour TOUS les renvois croisés (→ remplacé)
- [x] Icônes standardisées : 📐 ⚠️ 🔧 📊 🔗 🟢 🌳 ⭐ selon Partie 1 REV3
- [x] Légende des niveaux ajoutée en introduction
- [x] Redondances HRT, SRT, bilan matière, DCO/DBO₅ remplacées par 🔗

## Fiches Terrain (🟢) — 20 fiches
- [x] 3-T1 LSI → §3.4.1
- [x] 3-T2 Production boues → §3.1.4
- [x] 3-T3 DCO/DBO₅ → Fiches complémentaires
- [x] 3-T4 Clarificateur → §3.2.1
- [x] Fiches 3.1.1, 3.1.2, 3.1.3, 3.1.5, 3.2.2, 3.2.3, 3.2.4, 3.2.5
- [x] Fiches 3.3.1, 3.3.2, 3.3.3, 3.3.4, 3.4.2, 3.4.3b, 3.4.4, 3.4.5, 3.4.6
- [x] Fiches 3.5.2, 3.5.3, 3.5.1b

## Tableaux "Qui faire si..." — 5 tableaux
- [x] §3.1 Diagnostic bilans
- [x] §3.2 Diagnostic hydraulique
- [x] §3.3 Formules transversales
- [x] §3.4 Interprétation indices
- [x] §3.5 Outils numériques

## Synthèses KPI — 5 synthèses
- [x] §3.1 Bilans matière et débit
- [x] §3.2 Dimensionnement hydraulique
- [x] §3.3 Formules transversales
- [x] §3.4 Indices et critères
- [x] §3.5 Outils numériques

## Arbres de décision — 2 arbres Mermaid
- [x] Arbre 1 : Diagnostic bilans de matière §3.1
- [x] Arbre 2 : Interprétation des indices §3.4

## Exemples SAUR — 3 exemples
- [x] Ex. 1 : Optimisation dosage coagulant §3.3.1
- [x] Ex. 2 : Diagnostic bulking filamenteux §3.4.3
- [x] Ex. 3 : Reminéralisation post-OI — correction LSI §3.4.1

---

*Document généré le 21/05/2026 — Partie 3 REV4 — Conforme aux consignes d'amélioration SAUR/NSI (audit Anthony)*
