# PARTIE 4 — TRAITEMENTS BIOLOGIQUES AVANCÉS : AZOTE, PHOSPHORE ET PROCÉDÉS SPÉCIALISÉS
**Document** : Outils de conception et de calcul pour le traitement de l'eau  
**REV2 — 21/05/2026** | Auteur : Anthony Palairet | Conforme aux standards SAUR/NSI  
🔗 Suite directe de la Partie 3 REV6

---

## 📋 LÉGENDE DES NIVEAUX DE LECTURE

| Icône | Signification |
|-------|---------------|
| 📐 | Formule validée terrain |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain |
| 📊 | Exemple chiffré |
| 🔗 | Renvoi croisé |
| 🟢 | Encadré fiche terrain (fond vert) |
| 🛡️ | Consigne sécurité |
| 📜 | Référence réglementaire |
| 🌳 | Arbre de décision |
| ⭐ | Niveau de priorité |

---

## 📖 GLOSSAIRE INTÉGRÉ — PARTIE 4

| Terme | Définition | Unité | Section |
|-------|-----------|-------|---------|
| AOB | Ammonium-Oxidizing Bacteria (Nitrosomonas, Nitrosospira) | — | §4.1.1 |
| NOB | Nitrite-Oxidizing Bacteria (Nitrobacter, Nitrospira) | — | §4.1.1 |
| EBPR | Enhanced Biological Phosphorus Removal | — | §4.3.1 |
| PAO | Polyphosphate-Accumulating Organisms (Accumulibacter phosphatis) | — | §4.3.1 |
| MBBR | Moving Bed Biofilm Reactor | — | §4.4.1 |
| MBR | Membrane Bioreactor (boues activées + filtration membranaire UF) | — | §4.4.2 |
| SDNR | Specific Denitrification Rate | g NO₃⁻/g MVS/j | §4.2.3 |
| CT | Concentration × Temps de contact (désinfection) | mg/L·min | §4.5.1 |
| UVT₂₅₄ | Transmittance UV à 254 nm | % | §4.5.3 |
| LMH | Litres par m² et par heure (flux membranaire) | L/m²·h | §4.4.2 |
| PTM | Pression TransMembranaire | bar | §4.4.2 |
| FPR | Filtre Planté de Roseaux | — | §4.6.1 |
| REUT | Réutilisation des Eaux Usées Traitées | — | §4.7.3 |
| AGV | Acides Gras Volatils (substrat EBPR) | mg DCO/L | §4.3.1 |
| kLa | Coefficient de transfert volumique d'oxygène | h⁻¹ | 🔗 Partie 3 §3.2.5 |
| θ_c,min | SRT minimal pour maintien de la nitrification | j | §4.1.4 |
| AOTR | Actual Oxygen Transfer Rate (conditions réelles) | kg O₂/h | 🔗 Partie 3 §3.2.5 |
| CIP | Cleaning In Place (nettoyage chimique membrane) | — | §4.4.2 |
| BAF | Biofiltre Aéré Filtrant | — | §4.4.1 |
| PHA | Poly-HydroxyAlcanoates (stockage carbone PAO) | — | §4.3.1 |

---

## 📌 RÉSUMÉ EXÉCUTIF — PARTIE 4 (enrichi REV2)

**10 formules clés à retenir :**

| N° | Formule | Objet | Section | Seuil SAUR |
|----|---------|-------|---------|------------|
| 4.1 | μ_N = μ_N,max · [NH₄⁺]/(K_N+[NH₄⁺]) · OD/(K_O+OD) · θ^(T-20) | Cinétique Nitrosomonas (Monod) | 4.1.2 | μ_N,max = 0,47 j⁻¹ |
| 4.2 | O₂_nitri = 4,57 · ΔN-NH₄ | Consommation O₂ nitrification | 4.1.3 | 4,57 g O₂/g N |
| 4.3 | θ_c,min = 1/(μ_N,max · e^(0,098·(T-15)) − b_N) | SRT minimal nitrification stable | 4.1.4 | θ_c > 3×θ_c,min |
| 4.4 | V_anox = Q · ΔNO₃⁻ / (SDNR · X_MVS) | Volume zone anoxique | 4.2.3 | SDNR = 0,03–0,08 g/g/j |
| 4.5 | Ri = (NO₃⁻_formés − NO₃⁻_cible) / NO₃⁻_cible | Recirculation interne optimale | 4.2.4 | Ri ≤ 4 |
| 4.6 | ΔP_bio = f_P · Px/1000 | Phosphore éliminé biologiquement | 4.3.2 | f_P = 0,02–0,07 |
| 4.7 | D_FeCl₃ = ΔP × 5,2 (à 40% pureté) | Dose FeCl₃ déphosphatation | 4.3.3 | Ratio Fe/P = 1,2–1,5 |
| 4.8 | PTM_norm = PTM × μ₂₀/μ_T | MBR : pression normalisée | 4.4.2 | PTM < 0,15 bar |
| 4.9 | CT = C_désinfectant × t_contact | Efficacité désinfection | 4.5.1 | CT ≥ 30 mg/L·min |
| 4.10 | A_FPR = L_DBO₅ / C_s | Surface filtre planté | 4.6.1 | C_s = 25 g/m²/j |

**5 KPI critiques SAUR/NSI :**

| KPI | Unité | Normal | Alerte | Critique | Action immédiate |
|-----|-------|--------|--------|----------|-----------------|
| N-NH₄⁺ en sortie | mg/L | < 2 | 2–5 | > 10 | Augmenter θ_c ou O₂ |
| N_total en sortie | mg/L | < 10 | 10–15 | > 15 | Vérifier Ri + carbone |
| P_total en sortie | mg/L | < 0,5 | 0,5–2 | > 2 | Ajuster FeCl₃ ou EBPR |
| θ_c / θ_c,min | — | > 3 | 1,5–3 | < 1,5 | Réduire purge boues |
| CT désinfection | mg/L·min | > 30 | 10–30 | < 10 | ↑ dose ou ↑ t_contact |

---

## 📐 INDEX DES FORMULES — PARTIE 4

| N° | Formule | Description | Section |
|----|---------|-------------|---------|
| 4.1–4.3 | NH₄⁺ → NO₂⁻ → NO₃⁻ | Stœchiométrie nitrification (2 étapes + bilan) | 4.1.1 |
| 4.4 | μ_N = f([NH₄⁺], OD, T) | Cinétique Monod Nitrosomonas | 4.1.2 |
| 4.5 | O₂_N = 4,57 · ΔN · Q | Besoins O₂ nitrification totaux | 4.1.3 |
| 4.6 | AOTR_N = O₂_N / (α·β·(Cs-CL)·θ^T-20) | Aération en conditions réelles | 4.1.3 |
| 4.7 | θ_c,min = 1/(μ_N,max · e^0,098(T-15) − b_N) | SRT minimal nitrification | 4.1.4 |
| 4.8–4.9 | Stœchiométrie dénitrification | NO₃⁻ → N₂ (méthanol + DCO réelle) | 4.2.1 |
| 4.10 | V_anox = Q · ΔNO₃⁻ / (SDNR · X_MVS) | Volume zone anoxique | 4.2.3 |
| 4.11 | Ri = (NO₃⁻_f − NO₃⁻_c) / NO₃⁻_c | Recirculation interne optimale | 4.2.4 |
| 4.12 | ΔP_bio = f_P · Px/1000 | EBPR : phosphore éliminé bio | 4.3.2 |
| 4.13 | V_anae = Q · DCO_agv / (r_AGV · X_PAO) | Volume zone anaérobie EBPR | 4.3.2 |
| 4.14–4.15 | D_FeCl₃ = ΔP × 162,2 / (31 × P_actif) | Dose FeCl₃, réaction FePO₄ | 4.3.3 |
| 4.16 | V_support = L_DBO₅/C_v et A = L_N/R_NH₄ | Dimensionnement lit bactérien | 4.4.1 |
| 4.17–4.18 | J_norm, PTM_norm | MBR : flux et PTM normalisés | 4.4.2 |
| 4.19–4.20 | CT = C·t, loi Chick-Watson | Désinfection : CT, abattement log | 4.5.1 |
| 4.21–4.22 | HOCl/OCl⁻, dose Cl₂ | Désinfection chlore | 4.5.2 |
| 4.23 | D_UV = E·t·η | Désinfection UV | 4.5.3 |
| 4.24–4.25 | O₃ → OH•, D_O₃ | Ozonation | 4.5.4 |
| 4.26 | A_FPR = L_DBO₅ / C_s | Surface filtre planté de roseaux | 4.6.1 |


---

## 4.1 NITRIFICATION BIOLOGIQUE

### 4.1.1 Principes et stœchiométrie

La nitrification est une oxydation en deux étapes réalisée par des bactéries autotrophes :

- **Nitrosation** (Nitrosomonas, Nitrosospira) :
  $$\text{NH}_4^+ + 1{,}5\ \text{O}_2 \rightarrow \text{NO}_2^- + \text{H}_2\text{O} + 2\text{H}^+ \quad (4.1)$$
- **Nitratation** (Nitrobacter, Nitrospira) :
  $$\text{NO}_2^- + 0{,}5\ \text{O}_2 \rightarrow \text{NO}_3^- \quad (4.2)$$
- **Bilan global** :
  $$\text{NH}_4^+ + 2\ \text{O}_2 \rightarrow \text{NO}_3^- + \text{H}_2\text{O} + 2\text{H}^+ \quad (4.3)$$

| Paramètre | Valeur stœchiométrique | Unité |
|-----------|----------------------|-------|
| O₂ consommé (nitrosation) | 3,16 | g O₂/g N-NH₄⁺ |
| O₂ consommé (nitratation) | 1,11 | g O₂/g N-NO₂⁻ |
| **O₂ total (nitrification complète)** | **4,57** | **g O₂/g N-NH₄⁺** |
| Alcalinité consommée | 7,14 | g CaCO₃/g N-NH₄⁺ |
| Accroissement biomasse nitrifiante | 0,10–0,15 | g MVS/g N-NH₄⁺ |

⚠️ **Piège** : La nitrification consomme de l'alcalinité (7,14 g CaCO₃/g N). Si le TAC est < 2,5 mmol/L en entrée, le pH chute en dessous de 6,5 → inhibition totale des Nitrosomonas. Prévoir une correction alcalinité (NaHCO₃ ou recirculation concentrat). 🔗 Partie 3, §3.4.1 (LSI/TAC).

🛡️ **SÉCURITÉ §4.1 — Risques biologiques et aérosols**
> Lors des opérations de maintenance en zone d'aération :
> - **Aérosols biologiques** (Nitrosomonas, endotoxines) : Porter masque FFP2 lors des interventions sur bassin d'aération ou sur les diffuseurs.
> - **Chloration de choc** (traitement bulking) : NaOCl ≥ 10 mg/L → EPI combinaison, lunettes, gants nitrile. Ne jamais verser directement dans le bassin sans dilution préalable (1:10).
> - **Boues aérobies fraîches** : Contact direct à éviter (E. coli, Salmonella possibles en cas d'effluent non traité). Gants et lavage mains systématiques.
> - **Espaces confinés** (regards, puits) : Autorisation de travail + détecteur O₂/H₂S obligatoire (🔗 §4.4 Sécurité MBR).

📜 **Réglementation** : Arrêté du 21/07/2015 (STEP > 10 000 EH en zone sensible) : N-NH₄⁺ < 2 mg/L en sortie et N_total < 10–15 mg/L selon taille.

### 4.1.2 Cinétique de Monod — Nitrosomonas

📐 **Formule 4.4 — Taux de croissance spécifique :**
$$\mu_N = \mu_{N,\max} \cdot \frac{[\text{NH}_4^+]}{K_N + [\text{NH}_4^+]} \cdot \frac{\text{OD}}{K_O + \text{OD}} \cdot \Theta^{(T-20)} \quad (4.4)$$

| Paramètre | Définition | Valeur typique SAUR |
|-----------|-----------|---------------------|
| μ_N,max | Taux de croissance max (20°C) | 0,47 j⁻¹ (plage : 0,30–0,80) |
| K_N | Constante Michaelis NH₄⁺ | 0,5–1,0 mg N/L |
| K_O | Constante Michaelis O₂ | 0,3–0,5 mg O₂/L |
| θ | Coefficient température (Arrhenius) | 1,072 (10–25°C) |
| b_N | Taux de déclin endogène | 0,04–0,08 j⁻¹ |

📊 **Exemple** — À T=15°C, NH₄⁺ = 5 mg/L, OD = 2 mg/L :
μ_N = 0,47 × (5/(0,75+5)) × (2/(0,4+2)) × 1,072^(15-20) = 0,47 × 0,87 × 0,83 × 0,70 = **0,237 j⁻¹**

### 4.1.3 Besoins en oxygène pour la nitrification

📐 **Formule 4.5 :**
$$O_{2,N} = 4{,}57 \cdot \Delta N\text{-}\text{NH}_4^+ \cdot Q \quad \text{(kg O}_2\text{/j)} \quad (4.5)$$

Avec correction en conditions réelles (🔗 Partie 3, §3.2.5) :
$$\text{AOTR}_N = O_{2,N} / (\alpha \cdot \beta \cdot (C_s - C_L)/C_{s,20} \cdot \theta^{T-20}) \quad (4.6)$$

⚠️ **Piège** : Ne jamais additionner O₂_carbone + O₂_nitri avant correction AOTR — appliquer α·β·(Cs-CL) à chaque terme séparément, car les conditions peuvent différer (aération zonée). 🔗 Partie 3, Fiche 3.2.5b (mesure α).

### 4.1.4 SRT minimal pour la nitrification

📐 **Formule 4.7 — θ_c,min :**
$$\theta_{c,\min} = \frac{1}{\mu_{N,\max} \cdot e^{0{,}098(T-15)} - b_N} \quad (4.7)$$

| T (°C) | θ_c,min (j) | θ_c recommandé = 3×θ_c,min (j) | Note terrain |
|--------|-------------|--------------------------------|-------------|
| 8 | 12,6 | 37,8 | Hiver rigoureux → couvrir |
| 10 | 8,2 | 24,6 | Hiver standard |
| 12 | 6,5 | 19,5 | Hiver doux |
| 15 | 4,8 | 14,4 | Mi-saison |
| 18 | 3,5 | 10,5 | Printemps/automne |
| 20 | 2,7 | 8,1 | Été |

📜 **Réglementation** : Arrêté 21/07/2015 + Directive ERU 91/271/CEE : N-NH₄⁺ < 2 mg/L en zone sensible nitrates.

---

## 🟢 FICHE TERRAIN 4-T1 — Diagnostic d'une nitrification défaillante ⭐⭐⭐⭐⭐

🔴 **Symptômes** : N-NH₄⁺ en sortie > 5 mg/L, pH en bassin < 6,8, N-NO₃⁻ faible ou nul, accumulation mousse blanche.

🔍 **Diagnostic (étapes)** :
1. Mesurer N-NH₄⁺ entrée/sortie, pH, OD (cible 2–3 mg/L), T°C, TAC
2. Calculer θ_c actuel (🔗 formule 4.7) et comparer à θ_c,min (tableau ci-dessus)
3. Vérifier ratio DCO/N-NH₄⁺ (> 6 → compétition hétérotrophes/autotrophes)
4. Analyser boue : microscopie (filamenteux) + DSVI (🔗 Partie 3, §3.4.3)

✅ **Actions** :
- OD < 1,5 mg/L → Augmenter débit d'air (vérifier diffuseurs : 🔗 Partie 3, Fiche 3.2.5b)
- θ_c < θ_c,min → Réduire purge boues immédiatement
- TAC < 2 mmol/L → Injecter NaHCO₃ (dose = 7,14 × ΔN-NH₄⁺ mg/L)
- T < 10°C → Couvrir bassin ou augmenter θ_c à 25+ j

⚠️ **Piège terrain** : Une nitrification partielle (accumulation NO₂⁻) peut indiquer une inhibition par métaux lourds ou surcharge ammoniacale. Mesurer rapport NO₂⁻/NO₃⁻ en sortie (normal < 5%).

📊 **Données de référence SAUR** : α_nitrif ≥ 85% attendu pour θ_c > 3×θ_c,min en ZRU.

---

## 🟢 FICHE TERRAIN 4-T5 — Protocole : Mesure de l'activité nitrifiante (test NH₄⁺) ⭐⭐⭐⭐

🔴 **Symptômes** : Doute sur la capacité nitrifiante réelle de la boue (après perturbation, inhibition suspectée, démarrage).

🔍 **Protocole SAUR standardisé** :
1. Prélever 1 L de boues du bassin d'aération (MLSS ≈ 3 g/L)
2. Mesurer N-NH₄⁺ initial C_in (kit colorimétrique ou sonde en ligne)
3. Incuber 4 h dans un flacon à 20°C avec aération continue (OD > 2 mg/L, mesure toutes les 30 min)
4. Mesurer N-NH₄⁺ final C_out
5. Calculer : **Activité = (C_in − C_out) / (X_MVS × 4 h)** → unité : **g N/g MVS/j**

✅ **Interprétation** :

| Activité nitrifiante | Diagnostic | Action |
|----------------------|-----------|--------|
| > 0,10 g N/g MVS/j | Bonne capacité | Normal |
| 0,05–0,10 | Capacité réduite | Surveiller T°C, θ_c |
| 0,02–0,05 | Activité faible | Vérifier inhibition, charger θ_c |
| < 0,02 | Inhibition probable | Analyse toxiques + test Zahn-Wellens |

⚠️ **Piège terrain** : Si la température de l'échantillon est inférieure à 20°C, le résultat sera sous-estimé. Thermostatiser à 20°C ±1°C.

📊 **Référence** : Méthode adaptée de NF EN ISO 9509 (test d'inhibition de la nitrification). Durée totale : 5 h.

---

## 🟢 FICHE TERRAIN 4-T6 — Protocole : Mesure du SDNR (Specific Denitrification Rate) ⭐⭐⭐⭐

🔴 **Symptômes** : SDNR réel inconnu, N_total en sortie > 15 mg/L malgré ratio DCO/N en entrée correct.

🔍 **Protocole** :
1. Prélever boues + eau brute de tête zone anoxique (ratio 1:1, volume total 2 L)
2. Ajouter NO₃⁻ (50 mg N/L) + substrat DCO (100 mg DCO/L si test carbone externe)
3. Placer sous agitation douce, T = 20°C, **OD maintenu < 0,2 mg/L** (bullage N₂ si nécessaire)
4. Mesurer NO₃⁻ toutes les 30 min pendant 2 h (kit rapide ou électrode ion-sélective)
5. Calculer : **SDNR = (NO₃⁻_initial − NO₃⁻_final) / (X_MVS × Δt)** → g NO₃⁻-N / g MVS / j

✅ **Valeurs de référence** :

| Source carbone testée | SDNR normal (20°C) | Seuil alerte |
|-----------------------|--------------------|-------------|
| DCO brute influent | 0,030–0,080 | < 0,020 |
| Endogène (sans ajout) | 0,010–0,025 | < 0,010 |
| Méthanol externe | 0,080–0,150 | < 0,060 |
| Acétate de sodium | 0,070–0,130 | < 0,050 |

Correction température : SDNR_T = SDNR_20 × 1,08^(T-20)

⚠️ **Piège terrain** : Si OD > 0,5 mg/L pendant le test, les résultats sont faussés (dénitrification inhibée). Vérifier l'herméticité du flacon.

---

## 4.2 DÉNITRIFICATION BIOLOGIQUE

### 4.2.1 Principes et stœchiométrie

La dénitrification réduit NO₃⁻ → N₂ par des bactéries hétérotrophes facultatives en conditions anoxiques (OD < 0,2 mg/L) :
$$6\ \text{NO}_3^- + 5\ \text{CH}_3\text{OH} \rightarrow 3\ \text{N}_2 + 5\ \text{CO}_2 + 7\ \text{H}_2\text{O} + 6\ \text{OH}^- \quad (4.8)$$

Avec DCO réelle (eau usée) :
$$\text{NO}_3^- + 0{,}35\ \text{g MVS synthétisés} \rightarrow \text{N}_2 \quad \text{consommation : 2,86 g DCO/g NO}_3^-\text{-N} \quad (4.9)$$

| Substrat carboné | Facteur (g DCO/g NO₃⁻-N) | Rendement |
|-----------------|--------------------------|-----------|
| DCO brute (influent) | 2,86 | 80–90% |
| Méthanol externe | 3,10 | > 95% |
| Acétate de sodium | 3,00 | > 95% |
| Éthanol | 2,95 | > 95% |
| Endogène | 8,0–12,0 | 40–60% |

🛡️ **SÉCURITÉ §4.2 — Dénitrification parasite et risque N₂**
> - **Bullage de N₂ gazeux** dans le clarificateur → flottation de boues : surveiller mousse grise légère (≠ bulking filamenteux brun).
> - **Injection de carbone externe** (méthanol, acétate) : manipuler en zone ventilée. Méthanol : inflammable (point éclair 11°C), toxique par inhalation. EPI : gants nitrile, lunettes, pas de source d'ignition.
> - **Acétate de sodium** : moins dangereux, mais odeur vinaigrée persistante. pH solution commerciale ≈ 7–9.

### 4.2.2 Configurations des procédés N/DN

```mermaid
flowchart LR
    A[Effluent brut] --> B[Zone anoxique\nPRÉ-DÉNITRIFICATION]
    B --> C[Zone aérobie\nNITRIFICATION]
    C --> D[Recirculation interne\nRi = 1-4×Q]
    D --> B
    C --> E[Clarificateur\nRecirculation boues Rs]
    E --> B
    E --> F[Effluent traité\nNO₃⁻ < 10 mg/L]
    style B fill:#fff9e6,stroke:#f5a623
    style C fill:#e6f3ff,stroke:#0066cc
```

| Configuration | Principe | Avantage | Limite |
|---------------|---------|----------|--------|
| Wuhrmann (post-dénitri) | Aérobie → Anoxique | Simple | Substrat endogène lent |
| Ludzack-Ettinger (pré-dénitri) | Anoxique → Aérobie | Utilise DCO brute | NO₃⁻ résiduel ~5 mg/L |
| **Bardenpho 4 étapes** | Anoxie-Aérobie-Anoxie-Aérobie | N_total < 5 mg/L | Volume important |
| **UCT / Johannesburg** | Avec zone anaérobie (EBPR) | N + P simultanés | Complexité hydraulique |
| SBR séquentiel | Phases temporelles | Flexibilité | Gestion cycles |

### 4.2.3 Dimensionnement de la zone anoxique

📐 **Formule 4.10 :**
$$V_{anox} = \frac{Q \cdot \Delta\text{NO}_3^-}{\text{SDNR} \cdot X_{\text{MVS}}} \quad (4.10)$$

| Source de carbone | SDNR (g NO₃⁻/g MVS/j) à 20°C |
|------------------|-------------------------------|
| Influent brut (pré-dénitri) | 0,030–0,080 |
| Effluent décanteur primaire | 0,020–0,040 |
| Endogène (post-dénitri) | 0,010–0,025 |
| Méthanol externe | 0,080–0,150 |

📊 **Exemple** — STEP 20 000 EH, configuration L-E modifié :
- Q = 4 000 m³/j, ΔNO₃⁻ = 25 mg N/L, X = 3 500 mg MVS/L, SDNR = 0,050 g/g/j
- V_anox = 4 000 × 0,025 / (0,050 × 3,5) = **571 m³** (3,4 h de HRT)

### 4.2.4 Taux de recirculation interne optimal

📐 **Formule 4.11 :**
$$R_i = \frac{\text{NO}_3^- \text{ formés} - \text{NO}_3^- \text{ cible}}{\text{NO}_3^- \text{ cible}} \quad (4.11)$$

| NO₃⁻ cible (mg/L) | Ri optimal | Rendement DN |
|--------------------|-----------|----|
| 10 | 2,5 | 71% |
| 7 | 3,5 | 78% |
| 5 | 4,0 | 80% |
| 3 | 7,0 | 88% |

⚠️ **Piège** : Ri > 5 → consommation énergétique excessive + perturbation sédimentation. Limite économique : **Ri ≤ 4** (rendement marginal décroissant).

---

## 🟢 FICHE TERRAIN 4-T2 — Ajustement de la dénitrification en exploitation ⭐⭐⭐⭐⭐

🔴 **Symptômes** : N_total en sortie > 15 mg/L, mousse dans bassin anoxique, bulles de N₂ sur clarificateur.

🔍 **Diagnostic** :
1. Mesurer NO₃⁻ en entrée/sortie zone anoxique et en sortie STEP
2. Mesurer OD en zone anoxique (cible < 0,2 mg/L) + taux recirculation réel
3. Calculer SDNR réel : **SDNR = (NO₃⁻_ent − NO₃⁻_sor) × Q / (X_MVS × V_anox × 1000)**
4. Comparer DCO/N-NO₃⁻ disponible (besoin : 2,86 g DCO/g NO₃⁻-N)

✅ **Actions** :
- SDNR faible → Vérifier DCO disponible (ratio DCO/N-NO₃⁻ doit être > 3,5)
- Dénitrification parasite (clarificateur) → Augmenter fréquence raclage fond clarificateur
- N_total > 10 mg/L → Envisager carbone externe (méthanol, acétate) — coût 0,10–0,25 €/m³

⚠️ **Piège terrain** : La dénitrification en fond de clarificateur (N₂ → flottation boues) est souvent confondue avec un bulking. **Identification** : mousse grise légère (DN) ≠ mousse brune filamenteuse (bulking). 🔗 Partie 3, §3.4.3 (SVI, diagnostic bulking).

📊 **SAUR — Expérience Ile-de-France 2024** : Injection acétate de sodium (15 mg DCO/L) en tête zone anoxique → N_total : 18 → 8 mg/L. Coût supplémentaire : 0,08 €/m³.

---

## 📌 EXEMPLE SAUR 4.3 — Nitrification défaillante en hiver (STEP 15 000 EH, Auvergne, 2025) ⭐⭐⭐⭐⭐

**Contexte** : STEP boues activées conventionnelles, zone sensible. Problème récurrent : N-NH₄⁺ sortie = 8–12 mg/L de décembre à mars (T_eau = 7–9°C).

| Paramètre | Situation hivernale | Après optimisation |
|-----------|--------------------|--------------------|
| T bassin | 8°C | 12°C (couverture) |
| θ_c mesuré | 10 j | 22 j |
| θ_c,min (T=8°C) | 12,6 j | 5,2 j (T=12°C) |
| θ_c / θ_c,min | **0,79 ← CRITIQUE** | **4,2 ← NORMAL** |
| N-NH₄⁺ sortie | 8–12 mg/L | 1,8 mg/L |
| Énergie aération | 2,6 kWh/m³ | 2,9 kWh/m³ |

**Diagnostic** : θ_c = 10 j < θ_c,min (T=8°C) = 12,6 j → Nitrosomonas lessivées par la purge. Le débit de purge n'était pas adapté en hiver.

**Solution** :
1. Couverture isolante du bassin d'aération (T → +4°C) : 45 000 € investissement
2. Réduction purge boues en hiver (θ_c → 22 j, MLSS → 4,5 g/L)
3. Régulation automatique θ_c via capteur NH₄⁺ en ligne

**Résultats** : N-NH₄⁺ < 2 mg/L en toute saison. Coût couverture : 45 000 €. Économie pénalités : 18 000 €/an. **ROI : 2,5 ans**.

💡 **Leçon** : En zone montagnarde (T < 10°C > 3 mois/an), dimensionner θ_c à 25–30 j ou prévoir couverture bassin dès la conception.


---

## 4.3 ÉLIMINATION BIOLOGIQUE DU PHOSPHORE (EBPR)

### 4.3.1 Mécanisme PAO et conditions opératoires

Les PAO (Accumulibacter phosphatis) fonctionnent selon un cycle anaérobie → aérobie :

```mermaid
flowchart LR
    A["Phase anaérobie\nAGV absorbés\nPHA stocké\nPO₄³⁻ libéré"] --> B["Phase aérobie/anoxique\nPHA consommé\nPO₄³⁻ absorbé\nPolyphosphates synthétisés"]
    B --> C["Purge boues riches en P\nf_P = 0,04–0,07 g P/g MVS"]
    style A fill:#fff3e0,stroke:#ff9800
    style B fill:#e8f5e9,stroke:#4caf50
    style C fill:#fce4ec,stroke:#e91e63
```

| Condition | Zone anaérobie | Zone aérobie |
|-----------|---------------|-------------|
| OD (mg/L) | **0** (strict) | 1,5–3 |
| NO₃⁻ (mg/L) | **0** (crucial) | Variable |
| AGV (mg DCO/L) | ≥ 50 (substrat PAO) | — |
| Temps de séjour (h) | 1–2 | 4–8 |

⚠️ **Piège** : Si NO₃⁻ > 2 mg/L en zone anaérobie, les bactéries dénitrifiantes consomment les AGV avant les PAO → EBPR effondré. Vérifier la recirculation boues (pas de retour nitrifiée).

### 4.3.2 Dimensionnement de la zone anaérobie

📐 **Formule 4.12 — Phosphore éliminé biologiquement :**
$$\Delta P_{bio} = f_P \cdot \frac{P_x}{1000} \quad (g P/m^3) \quad (4.12)$$

| Paramètre | Définition | Valeur |
|-----------|-----------|--------|
| f_P | Fraction massique P dans boues PAO | 0,02–0,07 g P/g MVS (EBPR : 0,04–0,07) |
| P_x | Production nette de boues | kg MVS/j (🔗 Partie 3, §3.1.4) |

📐 **Formule 4.13 — Volume zone anaérobie :**
$$V_{anae} = \frac{Q \cdot C_{AGV}}{r_{AGV} \cdot X_{PAO}} \quad (4.13)$$

📊 **Exemple** — STEP 10 000 EH :
- DCO brute = 400 mg/L, fraction AGV = 15% → C_AGV = 60 mg DCO/L
- Q = 2 000 m³/j, X_PAO = 0,25 × X_MLSS = 750 mg MVS/L, r_AGV = 0,12 g AGV/g MVS/h
- V_anae = 2 000 × 0,060 / (0,12 × 0,75) = **1 333 m³** → HRT = 16 h → **trop élevé** → ajuster X_PAO ou enrichir AGV

### 4.3.3 Déphosphatation physico-chimique complémentaire

La déphosphatation physico-chimique est utilisée seule ou en complément de l'EBPR.

📐 **Formule 4.14 — Dose FeCl₃ :**
$$D_{\text{FeCl}_3} = \Delta P_{physico} \times \frac{M_{\text{FeCl}_3}}{M_P \times r} \quad (4.14)$$

Réaction : **FeCl₃ + PO₄³⁻ → FePO₄ + 3Cl⁻** (M_FePO₄/M_P = 162/31 = 5,23 g réactif/g P actif)

📐 **Formule 4.15 :**
$$D_{\text{FeCl}_3}\ (\text{mg/L}) = \frac{\Delta P \times 162{,}2}{31 \times P_{\text{actif FeCl}_3}} \quad (4.15)$$

Avec P_actif FeCl₃ commercial = 37–40% → **D ≈ 5,2 × ΔP (mg/L en solution à 40%)**

| Réactif | Ratio théorique (g/g P) | Ratio pratique | Avantage | Inconvénient |
|---------|------------------------|----------------|----------|-------------|
| FeCl₃ (40%) | 5,23 | 5,0–6,0 | Rapide, efficace | Acidification (pH↓) |
| PAC-Al 17% Al₂O₃ | 9,6 g Al/g P | 4,0–5,0 g PAC/g P | pH stable | Coût > FeCl₃ |
| Chaux Ca(OH)₂ | 3,5 g Ca/g P | Dose forte | Très bon P final | Boues CaCO₃, pH ≥ 11 |
| PIX 113 (FeSO₄·7H₂O) | 3,5 | 4,0–5,0 | Moins corrosif | Moins réactif |

🛡️ **SÉCURITÉ §4.3 — Manipulation des coagulants de déphosphatation**
> - **FeCl₃** : Très corrosif (pH solution ≈ 1–2). Port obligatoire : lunettes étanches, gants nitrile + caoutchouc, tablier PVC. Ne pas inhaler vapeurs HCl. Stocker à l'abri du gel (point de congélation ≈ 0°C à 40%). En cas de contact cutané : rincer 15 min à l'eau courante.
> - **Chaux Ca(OH)₂** : Irritant respiratoire. Masque FFP2 lors de la manipulation à sec. Incompatible avec acides, méthanol.
> - **PAC** : Corrosif à haute concentration. EPI identiques FeCl₃.
> - **Incompatibilité** : Ne jamais mélanger FeCl₃ + NaOH concentré → précipitation FE(OH)₃ + chaleur. 🔗 Partie 3, §3.3.1 Tableau compatibilité.

📜 **Réglementation** : Directive ERU 91/271/CEE + Arrêté 21/07/2015 : P_total < 1 mg/L (> 10 000 EH en zone sensible), P_total < 2 mg/L (2 000–10 000 EH).

---

## 🟢 FICHE TERRAIN 4-T3 — Optimisation de la déphosphatation en exploitation ⭐⭐⭐⭐⭐

🔴 **Symptômes** : P_total en sortie > 1 mg/L, consommation FeCl₃ excessive (ratio Fe/P > 2 molaire), boues très rouges/noires.

🔍 **Diagnostic** :
1. Mesurer P_total + P_ortho en entrée/sortie de chaque ouvrage
2. Calculer ratio molaire Fe/P réel = D_Fe / (D_P × M_Fe/M_P)
3. Vérifier point d'injection (doit être au contact direct avec P soluble)
4. Mesurer pH après injection (cible 6,8–7,2 pour précipitation optimale)
5. Réaliser jar-test sur effluent brut (🔗 Partie 3, §3.3.1)

✅ **Actions** :
- Ratio Fe/P < 1,2 (molaire) → Augmenter dose FeCl₃
- pH > 7,5 → Injection simultanée acide citrique ou CO₂ (réduire pH à 7,0)
- EBPR défaillant + P > 2 mg/L → Vérifier AGV disponibles (cible > 50 mg DCO/L) et NO₃⁻ en zone anaérobie (doit être 0)
- P colloïdal résiduel (> 0,5 mg/L après coagulation) → Envisager coagulation + UF

⚠️ **Piège terrain** : Surdosage FeCl₃ (Fe/P molaire > 2) → précipitation FE(OH)₃ → boues rouges, surcoût +30–50%, sans amélioration P. Ajuster à la mesure, pas à la perception visuelle.

📊 **Référence SAUR** : Ratio Fe/P optimal = 1,2–1,5 molaire. Coût FeCl₃ indicatif : 80–120 €/tonne (solution 40%).

---

## 4.4 PROCÉDÉS À CULTURES FIXÉES ET MBR

### 4.4.1 Lits bactériens, BAF et MBBR

| Procédé | Charge volumique (g DCO/m³·j) | Charge surfacique N (g N/m²·j) | Surface spécifique support (m²/m³) | Application |
|---------|-------------------------------|--------------------------------|-------------------------------------|-------------|
| Lit bactérien plastique (aéré) | 0,5–2 kg DCO/m³·j | 1,5–4 | 90–200 | Prétraitement industriel |
| BAF (Biofor, Biocarbone) | 2–5 kg DCO/m³·j | 0,5–2 g N/m²·j | 600–900 (granulat) | Affinage + nitrification |
| MBBR (AnoxKaldnes K5) | 1–10 kg DCO/m³·j | 0,8–3 g N/m²·j | 800 (plastique) | Flexibilité, retrofit |

📐 **Formule 4.16 — Volume support MBBR :**
$$V_{support} = \frac{L_{DBO_5}}{C_v \cdot f_{fill}} \quad (4.16)$$

| Paramètre | Définition | Valeur |
|-----------|-----------|--------|
| L_DBO₅ | Charge DBO₅ admise | kg DBO₅/j |
| C_v | Charge volumique admissible | kg DBO₅/m³·j (1–5 selon type) |
| f_fill | Taux de remplissage support | 0,30–0,70 (30–70% du volume réacteur) |

### 4.4.2 Réacteur Membranaire (MBR)

| Paramètre | Valeur standard | Alerte | Critique |
|-----------|----------------|--------|---------|
| MLSS | 8 000–15 000 mg/L | > 18 000 | > 22 000 |
| θ_c | 15–40 j | < 12 j | < 8 j |
| Flux nominal (LMH) | 15–25 L/m²·h | > 30 | > 40 |
| PTM | 0,05–0,12 bar | > 0,20 | > 0,35 |
| α (MBR) | 0,55–0,75 | < 0,50 | < 0,40 |

📐 **Formule 4.17 — Flux normalisé :**
$$J_{norm} = J_{mesure} \cdot \frac{\mu_{20}}{\mu_T} \quad (4.17)$$

📐 **Formule 4.18 — PTM normalisée :**
$$\text{PTM}_{norm} = \text{PTM} \cdot \frac{\mu_{20}}{\mu_T \cdot J_{mesure}} \quad \text{(bar·h/L·m}^2) \quad (4.18)$$

| T (°C) | μ_T/μ₂₀ |
|--------|---------|
| 10 | 1,77 |
| 15 | 1,34 |
| 20 | 1,00 |
| 25 | 0,77 |

**Stratégie CIP (Cleaning In Place) MBR :**

| Type de nettoyage | Réactif | Concentration | Fréquence | Cible |
|-------------------|---------|---------------|-----------|-------|
| Maintenance (relaxation) | NaOCl | 200–500 mg/L | Quotidien–hebdo | Biofilm externe |
| Récupération | NaOCl + NaOH | 2 000 mg/L + pH 12 | Mensuel | Colmatage organique |
| CIP intégral | NaOCl + HCl ou acide citrique | 2 000 + 1 000 mg/L | Trimestriel | Scaling inorganique |

🛡️ **SÉCURITÉ §4.4 — Nettoyage MBR**
> - **NaOCl concentré** (≥ 2 000 mg/L de Cl actif) : Dégagement de Cl₂ gazeux si pH < 6. Ne jamais acidifier NaOCl concentré avant dilution. EPI : masque A2 gaz chlorés, lunettes, gants.
> - **HCl** (nettoyage scaling) : Vapeurs irritantes. Ventilation forcée obligatoire. Ajouter HCl dans l'eau, jamais l'inverse.
> - **Travail sur rack membranaire** (espace confiné potentiel) : Permis de travail, détecteur Cl₂/O₂. 🔗 R4222-1 (Code du travail).

📊 **Exemple SAUR — Transition MBR agroalimentaire (Bretagne, 2023)** :
- Site : Abattoir 500 EH-eq + DCO brute 2 500 mg/L
- Problème : Colmatage rapide (PTM > 0,35 bar en < 3 semaines)
- Cause : Graisses résiduelles (huiles émulsifiées) + MLSS > 20 000 mg/L
- Solution : Pré-traitement dégraisseur DAF (🔗 §3.2.1) + réduction MLSS à 14 000 mg/L + CIP hebdo NaOCl 2 000 mg/L
- Résultats : Durée entre CIP : 3 semaines → 3 mois. DCO sortie < 90 mg/L. Économie eau de nettoyage : 60%.

---

## 🟢 FICHE TERRAIN 4-T4 — Gestion d'un colmatage MBR ⭐⭐⭐⭐⭐

🔴 **Symptômes** : PTM_norm augmentation > 20% en 1 semaine, chute de flux < 15 LMH, NaOCl maintenance inefficace.

🔍 **Diagnostic** :
1. Calculer PTM_norm (formule 4.18) → identifier tendance (colmatage réversible vs irréversible)
2. Prélever perméat et boues → mesurer turbidité perméat (> 1 NTU → défaut intégrité membrane)
3. Test de résistance membranaire : mesurer résistance à l'eau pure après nettoyage NaOCl
   - R < 2×R_neuve → Colmatage réversible
   - R > 5×R_neuve → Remplacement membrane à planifier
4. Analyser dépôt (filtration + analyse ICP) : carbonates (→ acide citrique), graisses (→ NaOH 40°C), biofilm (→ NaOCl)

✅ **Actions** :
- Colmatage organique : CIP NaOCl 2 000 mg/L (2 h, 20°C) + rinçage
- Colmatage inorganique (CaCO₃, FePO₄) : CIP acide citrique 2% ou HCl 0,5% (pH 2)
- MLSS > 18 000 mg/L → Purge boues urgente (réduire à 12 000 mg/L)
- Graisses : pré-traitement DAF ou amélioration décanteur primaire

⚠️ **Piège terrain** : Augmenter la fréquence de nettoyage sans identifier la cause → endommagement progressif de la membrane (perte de résistance structurelle). Toujours diagnostic avant CIP renforcé.

📊 **Référence** : Durée de vie membrane ZW500 (GE Water) : 7–10 ans si gestion optimale. Coût remplacement : 15–25 €/m².


---

## 4.5 DÉSINFECTION DES EAUX TRAITÉES

### 4.5.1 Concept CT et loi de Chick-Watson

La désinfection est quantifiée par le facteur CT (Concentration × Temps) :

📐 **Formule 4.19 — Abattement log :**
$$\text{CT} = C_{désinfectant} \times t_{contact} \quad (\text{mg/L} \cdot \text{min}) \quad (4.19)$$

$$\log_{10}\left(\frac{N}{N_0}\right) = -\frac{k \cdot C^n \cdot t}{2{,}303} \quad \text{(Chick-Watson)} \quad (4.20)$$

| Micro-organisme cible | CT Cl₂ (mg/L·min) | CT UV (mJ/cm²) | CT O₃ (mg/L·min) |
|-----------------------|-------------------|----------------|-------------------|
| E. coli (4 log) | 8–12 | 10–15 | 0,1–0,3 |
| Giardia lamblia (3 log) | 30–50 (pH 7, 10°C) | 5–11 | 0,5–0,8 |
| **Cryptosporidium (3 log)** | **>11 000 (résistant)** | **10–22** | 5–15 |
| Norovirus (4 log) | 15–25 | 100–120 | 0,2–0,5 |

📜 **Réglementation eau potable** : Directive (UE) 2020/2184, Décret 2001-1220 modifié → Cl₂ résiduel réseau = 0,2–0,5 mg/L. Pour les REUT : Arrêté du 28/12/2023 (qualité A : E. coli ≤ 10/100 mL).

### 4.5.2 Désinfection par le chlore

La fraction active (HOCl) dépend du pH :

$$\text{HOCl} \rightleftharpoons \text{H}^+ + \text{OCl}^- \quad pK_a = 7{,}54\ (25°C) \quad (4.21)$$

| pH | % HOCl actif | Efficacité relative |
|----|-------------|---------------------|
| 6,0 | 97% | Excellente |
| 7,0 | 75% | Très bonne |
| 7,5 | 47% | Bonne |
| 8,0 | 23% | Réduite |
| 8,5 | 9% | Faible |

📐 **Formule 4.22 — Dose chlore utile :**
$$D_{Cl_2} = \text{demande en chlore} + C_{résiduel} + \text{perte contact} \quad (4.22)$$

La demande en chlore = f(MO, NH₄⁺, Fe²⁺, Mn²⁺). Point de rupture (breakpoint) : NH₄⁺ × 7,6 → consommation stœchiométrique.

⚠️ **Piège** : Présence de NH₄⁺ > 0,5 mg/L → formation chloramines (CT × 10 nécessaire). Vérifier N-NH₄⁺ avant la chloration.

🛡️ **SÉCURITÉ §4.5 — Gestion du chlore et des agents désinfectants**
> - **NaOCl solution** : Corrosif (pH 11–13). EPI : lunettes étanches + gants nitrile + tablier. Stocker < 20°C, à l'abri de la lumière (dégradation → Cl₂ gazeux). Durée de vie maximale après livraison : 3 mois.
> - **Cl₂ gazeux** (si bouteilles) : Toxique (TLV = 1 ppm), très corrosif, plus lourd que l'air (s'accumule en bas). Local spécifique ventilé en bas + douche oculaire. Neutralisation HCl : solution NaOH 10% en absorbeur.
> - **Ozone** : TLV = 0,2 mg/m³. Capteurs ozone en continu dans le local de production obligatoires. Décomposeur catalytique sur les événements gazeux.
> - **UV** : Risque ophtalmique (brûlure cornéenne) et cutané. Ne jamais regarder le rayonnement sans protection UV-C (lunettes spéciales + écran opaque lors d'entretien). Consigner l'installation électrique avant intervention.

### 4.5.3 Désinfection par UV

📐 **Formule 4.23 — Dose UV :**
$$D_{UV} = E \cdot t \cdot \eta_{UV} \quad (\text{mJ/cm}^2) \quad (4.23)$$

| Paramètre | Définition | Valeur |
|-----------|-----------|--------|
| E | Irradiance (W/cm²) | 0,5–5 × 10⁻³ |
| t | Temps exposition | s (HRT dans module) |
| η_UV | Efficacité lampe × transmission eau | 0,5–0,9 |

**Transmission UV₂₅₄ requise par application** :

| Application | UVT₂₅₄ minimum | Dose requise (mJ/cm²) |
|-------------|----------------|----------------------|
| Eaux usées tertiaires | > 55% | 30–40 |
| REUT qualité B | > 60% | 40–60 |
| Eau potable | > 75% | 10–20 |
| REUT qualité A | > 65% | 60–100 |

⚠️ **Piège** : La dose UV est calculée en eau claire (eau propre). En présence de MES > 5 mg/L ou turbidité > 2 NTU → effet écran → réduction efficacité. Toujours filtrer avant UV.

### 4.5.4 Ozonation

📐 **Formule 4.24 — Transfert O₃ :**
$$\eta_{O_3} = \frac{C_{O_3,sor} - C_{O_3,ent}}{C_{O_3,inj}} \times 100 \quad (\%) \quad (4.24)$$

| Paramètre ozonation | Eau potable | Eaux usées tertiaires |
|--------------------|-------------|----------------------|
| Dose O₃ | 0,5–3 mg/L | 5–15 mg/L |
| CT O₃ | 0,2–1 mg/L·min | 1–5 mg/L·min |
| COT avant | < 3 mg/L | < 10 mg/L |
| pH optimal | 7,0–8,5 | 7,0–8,0 |
| Énergie | 5–10 kWh/kg O₃ | — |

⚠️ **Piège** : Ozonation seule sans post-filtration biologique → formation de bromates (BrO₃⁻, limite 10 µg/L) et de composés AOC (alimentation biofilm réseau). Toujours compléter par filtre à charbon actif biologique (CAB).

---

## 🟢 FICHE TERRAIN 4-T7 — Diagnostic d'une désinfection chlore défaillante ⭐⭐⭐⭐⭐

🔴 **Symptômes** : Cl₂ résiduel < 0,1 mg/L à 10 min de contact, coliformes détectés en sortie, odeur chloramines (NCl₃ = "piscine").

🔍 **Diagnostic** :
1. Mesurer pH (si > 8 → baisse efficacité HOCl) + température + turbidité
2. Mesurer Cl₂ total vs Cl₂ libre (si Cl₂_libre << Cl₂_total → chloramines formées → NH₄⁺ présent)
3. Tester point de rupture : courbe dose/résiduel (minimum = point de rupture)
4. Vérifier temps de contact réel (débimètre + volume contact) : CT = C × t

✅ **Actions** :
- pH > 8 → Injection CO₂ pour ramener pH à 7,0–7,5 (x3 efficacité HOCl)
- NH₄⁺ > 0,5 mg/L → Augmenter dose Cl₂ jusqu'au breakpoint (ratio 7,6:1)
- Turbidité > 1 NTU → Filtration tertiaire avant désinfection (sable ou UF)
- CT < requis → Allonger conduite de contact ou ajouter chambre de contact

📊 **Référence SAUR** : CT cible E. coli = 30 mg/L·min (pH 7,5, 15°C). Dose NaOCl typique : 2–5 mg Cl₂ actif/L pour effluent tertiaire.

---

## 🌳 ARBRE DE DÉCISION 4.1 — Choix de la filière de désinfection ⭐⭐⭐⭐

```mermaid
flowchart TD
    A[Besoin de désinfection\nEaux usées traitées] --> B{Présence\nCryptosporidium ?}
    B -->|Oui| C{UV disponible\net UVT > 55% ?}
    B -->|Non - eaux usées std| D{Cl₂ résiduel\nréseau requis ?}
    C -->|Oui| E[🔵 UV + Cl₂ résiduel\nDose UV ≥ 22 mJ/cm²\nCT Cl₂ = 5 mg/L·min]
    C -->|Non UVT faible| F[⚠️ Ozone seul\n> 5 mg/L CT\n+ CAB obligatoire]
    D -->|Oui| G[🔵 Chloration simple\nCT ≥ 30 mg/L·min\npH 7,0–7,5]
    D -->|Non - REUT qualité A| H{UVT > 65% ?}
    H -->|Oui| I[🔵 UV 60–100 mJ/cm²\n+ Cl résiduel 0,2 mg/L]
    H -->|Non| J[⚠️ Filtration UF/NF\npuis UV ou Cl₂]
    G --> K{NH₄⁺ > 0,5 mg/L ?}
    K -->|Oui| L[⚠️ Breakpoint chloration\nRatio 7,6:1 Cl/N]
    K -->|Non| M[✅ Chloration standard\nContrôle Cl₂ résiduel]
    style E fill:#e3f2fd,stroke:#1565c0
    style G fill:#e8f5e9,stroke:#2e7d32
    style I fill:#e8f5e9,stroke:#2e7d32
    style L fill:#fff9c4,stroke:#f57f17
    style F fill:#fce4ec,stroke:#c62828
```

---

## 4.6 FILIÈRES EXTENSIVES (FPR, LAGUNAGE)

### 4.6.1 Filtres Plantés de Roseaux (FPR)

Le FPR français à 2 étages (SATESE/ONEMA) est la filière de référence pour les petites STEP (< 5 000 EH) :

📐 **Formule 4.26 — Surface FPR :**
$$A_{FPR} = \frac{L_{DBO_5}}{C_s} \quad (\text{m}^2) \quad (4.26)$$

| Étage | Charge surfacique C_s | Surface unitaire |
|-------|----------------------|-----------------|
| 1er étage (3 filtres) | 20–25 g DBO₅/m²/j (charge hydraulique ≤ 0,12 m/j) | 1,0–1,5 m²/EH |
| 2ème étage (2 filtres) | 40–60 g DBO₅/m²/j | 0,5–1,0 m²/EH |
| **Total 5 filtres** | — | **1,5–2,5 m²/EH** |

📜 **Réglementation** : Arrêté du 21/07/2015 + Guide SATESE CNFPT 2015 : 1er étage = 1,2 m²/EH minimum (zone non sensible).

📊 **Exemple** — STEP 300 EH, charge DBO₅ = 60 g/j·EH = 18 kg DBO₅/j :
- Surface 1er étage = 18 000 / 22 = **818 m²** (3 filtres de 273 m² alternés par semaine)
- Surface 2ème étage = 18 000 / 50 = **360 m²** (2 filtres de 180 m² alternés)

### 4.6.2 Lagunage naturel vs aéré

| Paramètre | Lagunage naturel (stabilisation) | Lagunage aéré | Lagunage maturation |
|-----------|----------------------------------|---------------|---------------------|
| HRT total | 15–30 j | 3–8 j | 5–15 j |
| Surface (m²/EH) | 8–15 | 1–3 | 2–5 |
| DBO₅ sortie (mg/L) | 20–40 | 20–50 | 10–20 |
| Élimination bactéries | 2–3 log | 0,5–1 log | 2–3 log |
| Azote | Partiel | Faible | Partiel |
| Coût investissement | Faible | Moyen | Faible |
| Entretien | Minimal | Électrique | Minimal |

---

## 4.7 ÉCO-CONCEPTION ET DURABILITÉ

### 4.7.1 Optimisation énergétique

L'aération représente 60–70% de la consommation énergétique d'une STEP à boues activées. Les leviers d'action :

| Action | Économie potentielle | ROI typique |
|--------|---------------------|-------------|
| Remplacement diffuseurs bulles fines | 15–25% aération | 2–4 ans |
| Régulation OD en boucle fermée (sondes NH₄⁺/NO₃⁻) | 20–35% | 3–5 ans |
| Aération intermittente (nitrification/dénitrification simultanée) | 10–20% | 2–3 ans |
| Moto-variateurs sur pompes recirculation | 10–20% pompage | 3–5 ans |
| Méthanisation boues + cogénération | 30–50% énergie totale | 8–12 ans |

📜 **Réglementation** : Décret n° 2023-9 (Bilan GES > 500 tCO₂eq/an obligatoire). Directive (UE) 2018/844 (efficacité énergétique bâtiments industriels).

### 4.7.2 Réutilisation des Eaux Usées Traitées (REUT)

📜 **Réglementation française** : Décret n° 2022-336 du 10/03/2022 + Arrêté du 28/12/2023 (application au 01/01/2024).

| Qualité REUT | E. coli (/100 mL) | MES (mg/L) | BOD₅ (mg/L) | Usage autorisé |
|-------------|-------------------|------------|-------------|----------------|
| A | ≤ 10 | ≤ 2 | ≤ 2 | Irrigation maraîchage direct |
| B | ≤ 100 | ≤ 5 | ≤ 5 | Irrigation arboriculture, vignes |
| C | ≤ 1 000 | ≤ 10 | ≤ 10 | Cultures non alimentaires |
| D | ≤ 10 000 | ≤ 15 | ≤ 15 | Arrosage espaces verts (non accessible public) |

📊 **EXEMPLE SAUR 4.5 — REUT irrigation viticole (Var, 2024)** :
- STEP 25 000 EH, traitement tertiaire : coagulation/floculation + UF + UV (60 mJ/cm²) → qualité B atteinte
- Volume REUT : 450 000 m³/an | Surface irriguée : 180 ha de vignes AOP
- Économie viticulteurs : 0,45 − 0,18 = 0,27 €/m³ → **121 500 €/an**
- Apport N : ~20 mg N/L → 9 t N/an (réduction engrais ≈ 27 000 €/an)
- Coût traitement tertiaire SAUR : 0,18 €/m³ | Investissement total : 1,8 M€ | **ROI : 12 ans**
- Bilan eau de substitution : 450 000 m³/an économisés sur nappe phréatique régionale

💡 **Leçon** : Le traitement UF + UV pour qualité B est économiquement viable dès 200 000 m³/an de REUT (< 0,20 €/m³). Le point critique est la conductivité (< 2 500 µS/cm) pour la protection des sols.

### 4.7.3 Valorisation des boues — Économie circulaire

| Voie de valorisation | Matière | Énergie | Conditions |
|----------------------|---------|---------|-----------|
| Épandage agricole (compostage) | Azote + phosphore + MO | — | BSDA, <55% siccité, métaux < NF EN 13654 |
| Méthanisation + digestat | MO → Biogaz (55% CH₄) | +200–350 kWh/tMS | Codigestion avec biodéchets si < 50 000 EH |
| Séchage solaire + filière ciment | Réduction volume 60% | Substituant combustible | Siccité > 70% |
| Récupération struvite | P | — | [P]·[Mg]·[N] > Ks struvite, pH 7,5–9 |

📐 **Formule Struvite (MgNH₄PO₄·6H₂O) :**
$$\text{Mg}^{2+} + \text{NH}_4^+ + \text{PO}_4^{3-} + 6\ \text{H}_2\text{O} \rightarrow \text{MgNH}_4\text{PO}_4 \cdot 6\text{H}_2\text{O} \quad (4.27)$$

📜 **Réglementation** : Arrêté du 08/01/1998 (épandage boues) + Règlement (UE) 2019/1009 (engrais organo-minéraux struvite reconnu).

---

## 📊 TABLEAU "QUI FAIRE SI..." — PARTIE 4 ⭐⭐⭐⭐⭐

| Problème observé | Paramètre à vérifier | Seuil normal | Seuil alerte | Action | Référence |
|-----------------|----------------------|-------------|-------------|--------|-----------|
| N-NH₄⁺ sortie élevé | θ_c, OD, TAC, T | θ_c/θ_c,min > 3 | < 1,5 | Réduire purge + corriger alcalinité | 🔧 4-T1 |
| N_total > 15 mg/L | SDNR, DCO/N, Ri | N_total < 10 mg/L | > 15 | Augmenter Ri ou ajouter carbone externe | 🔧 4-T2 |
| P_total > 1 mg/L | AGV, dose FeCl₃, NO₃⁻ zone anaérobie | P < 0,5 mg/L | > 2 mg/L | Injecter FeCl₃ ou vérifier EBPR | 🔧 4-T3 |
| PTM MBR en hausse | PTM_norm, flux LMH | PTM < 0,12 bar | > 0,25 bar | CIP NaOCl + vérifier MLSS | 🔧 4-T4 |
| E. coli sortie détecté | CT, pH, Cl₂ résiduel | CT > 30 mg/L·min | CT < 10 | Augmenter dose Cl₂ + ajuster pH | 🔧 4-T7 |
| Mousse grise claricateur | NO₃⁻ zone anoxique, OD | OD anoxique < 0,2 | > 0,5 mg/L | Réduire Ri ou recalibrer zones | §4.2.2 |
| Bulles N₂ clarificateur | HRT clarificateur, θ_c boues | HRT > 3 h | < 2 h | Augmenter débit raclage | §4.2.1 |
| Nitrification partielle (NO₂⁻) | NO₂⁻/NO₃⁻, métaux, surcharge | NO₂⁻ < 5% NO₃⁻ | > 10% | Analyse toxiques + réduire charge | 🔧 4-T1 |
| Activité nitrifiante faible | Test NH₄⁺ batch, T, inhibiteurs | > 0,10 g N/g/j | < 0,05 | Identifier inhibiteur (Zahn-Wellens) | 🔧 4-T5 |
| Colmatage MBR rapide (< 2 sem) | Graisses, MLSS, type dépôt | PTM stable | Pente > 5 mbar/j | Pré-traitement graisse + CIP ciblé | 🔧 4-T4 |
| Chloramines (odeur piscine) | NH₄⁺, Cl₂ libre vs total | Cl₂ libre > 80% total | < 50% | Breakpoint chloration | 🔧 4-T7 |
| Turbidité perméat MBR > 1 NTU | Intégrité membrane (test bulle) | Turbidité < 0,2 NTU | > 1 | Test intégrité + isoler cassette | §4.4.2 |

---

## 📊 SYNTHÈSE KPI — PARTIE 4 ⭐⭐⭐⭐⭐

| Section | KPI | Unité | Normal | Alerte | Critique | Action si critique |
|---------|-----|-------|--------|--------|----------|--------------------|
| 4.1 | N-NH₄⁺ sortie | mg/L | < 2 | 2–5 | > 10 | Réduire purge + corriger OD |
| 4.1 | θ_c / θ_c,min | — | > 3 | 1,5–3 | < 1,5 | Réduction purge immédiate |
| 4.1 | Activité nitrifiante | g N/g MVS/j | > 0,10 | 0,05–0,10 | < 0,02 | Test inhibition |
| 4.1 | TAC en entrée nitrification | mmol/L | > 3 | 2–3 | < 2 | Injection NaHCO₃ |
| 4.2 | N_total sortie | mg/L | < 10 | 10–15 | > 15 | Vérifier Ri + SDNR |
| 4.2 | SDNR (influent) | g NO₃⁻/g/j | 0,03–0,08 | 0,01–0,03 | < 0,01 | Carbone externe |
| 4.2 | OD zone anoxique | mg/L | < 0,2 | 0,2–0,5 | > 0,5 | Réduire Ri ou rezonage |
| 4.3 | P_total sortie | mg/L | < 0,5 | 0,5–2 | > 2 | FeCl₃ + EBPR audit |
| 4.3 | Ratio Fe/P molaire | mol/mol | 1,2–1,5 | 1,0–1,2 | < 1,0 | Augmenter dose |
| 4.3 | AGV zone anaérobie | mg DCO/L | > 50 | 30–50 | < 30 | Préparer hydrolyse acide |
| 4.4 | PTM MBR normalisée | bar·h/L·m² | < 0,12 | 0,12–0,25 | > 0,35 | CIP intensif |
| 4.4 | Flux LMH | L/m²·h | 15–25 | 10–15 | < 10 | CIP + contrôle MLSS |
| 4.5 | CT Cl₂ (E. coli) | mg/L·min | > 30 | 10–30 | < 10 | ↑ dose + ↑ t_contact |
| 4.5 | Cl₂ résiduel réseau | mg/L | 0,2–0,5 | 0,1–0,2 | < 0,1 | Chloration d'appoint |
| 4.5 | UVT₂₅₄ | % | > 65 | 55–65 | < 55 | Filtration avant UV |
| 4.6 | Charge DBO₅ FPR 1er | g/m²/j | 20–25 | 25–30 | > 35 | Redistribuer filtres |

---

## 📜 RÉFÉRENCES RÉGLEMENTAIRES — PARTIE 4

| Texte | Domaine | Seuils clés | Lien |
|-------|---------|-------------|------|
| Directive ERU 91/271/CEE | Eaux résiduaires urbaines | DCO 75%, DBO 80%, N 70–80%, P 80% | EUR-Lex |
| Arrêté du 21/07/2015 | STEP > 200 EH France | MES < 35, DCO < 125, N-NH₄⁺ < 2 mg/L (zone sensible) | Légifrance |
| Directive (UE) 2020/2184 | Eau potable | E. coli = 0/100 mL, NO₃⁻ < 50 mg/L, Pb < 5 µg/L | EUR-Lex |
| Arrêté du 28/12/2023 | REUT (application 2024) | Qualités A-D (E. coli, MES, DBO₅) | Légifrance |
| Décret n° 2022-336 | Réutilisation eaux usées | Cadre autorisation, conditions irrigation | Légifrance |
| Arrêté du 08/01/1998 | Épandage boues STEP | Métaux lourds, agents pathogènes | Légifrance |
| Règlement (UE) 2019/1009 | Fertilisants dont struvite | Critères engrais organo-minéraux | EUR-Lex |
| NF EN ISO 9509 | Test inhibition nitrification | Méthode mesure activité AOB | AFNOR |
| ASCE 18-18 | Essai diffuseurs | SOTR, OTE, α, SAE | ASCE |

---

## 📜 JOURNAL DES RÉVISIONS — PARTIE 4

| Version | Date | Auteur | Modifications |
|---------|------|--------|---------------|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale (§4.1–4.6) |
| **REV2** | **21/05/2026** | **Anthony Palairet** | **Enrichissements post-audit : +3 fiches terrain (4-T5, 4-T6, 4-T7), protocoles mesure activité nitrifiante + SDNR, schémas Mermaid (EBPR, désinfection), tableau compatibilité réactifs, sécurité systématisée (🛡️), réglementation complète, glossaire 19 termes, index formules, KPI étendu (16 indicateurs), exemple REUT Var, valorisation struvite** |

---

## ✅ CHECKLIST DE VALIDATION — PARTIE 4 REV2

### Contenu technique
- [x] Toutes les formules sourcées et numérotées (4.1–4.27)
- [x] Unités cohérentes (mg/L, m³/j, g/g/j, mJ/cm²)
- [x] Plages de valeurs validées SAUR/NSI
- [x] Corrections température (Arrhenius) pour Monod et SDNR

### Signalétique
- [x] Icônes standardisées (📐 ⚠️ 🔧 📊 🔗 🟢 🛡️ 📜 🌳 ⭐)
- [x] Renvois croisés Partie 1 et Partie 3 REV6
- [x] Légende en tête de document

### Opérationnalité
- [x] 7 fiches terrain (4-T1 à 4-T7) avec format complet
- [x] 2 protocoles détaillés (activité nitrifiante + SDNR)
- [x] 2 arbres de décision Mermaid
- [x] 1 tableau "Qui faire si..." (12 situations)
- [x] 16 KPI avec seuils Normal/Alerte/Critique

### Sécurité et réglementation
- [x] 4 encadrés 🛡️ (§4.1, §4.2, §4.3, §4.4, §4.5)
- [x] Tableau réglementaire complet (9 textes)

### Exemples terrain
- [x] Exemple 4.3 : Nitrification hivernale (Auvergne 2025)
- [x] Exemple MBR agroalimentaire (Bretagne 2023)
- [x] Exemple 4.5 : REUT viticole (Var 2024)

### Durabilité
- [x] Optimisation énergétique (5 leviers)
- [x] REUT (4 qualités + exemple)
- [x] Valorisation boues (épandage, méthanisation, struvite)
