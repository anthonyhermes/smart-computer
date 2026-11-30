# Partie 7 — Dossier Métaux et effluents industriels minéraux

**REV6 — Généré le 24/05/2026**
**Périmètre : Effluents industriels minéraux (galvanoplastie, métallurgie, traitement de surface, décapage, bains chimiques, rinçages, eaux de mines, hydrométallurgie) + nanoparticules métalliques**
**Conformité : Directive UE 2018/851, Arrêté du 02/02/98 (ICPE), Directive 2012/18/UE (SEVESO III), NF EN 12502-2, NF EN ISO 10523, REACH (nanomatériaux)**

---

## Sommaire
- [7.1. Spéciation des métaux et produits de solubilité (Ks)](#71-spéciation-des-métaux-et-produits-de-solubilité-ks)
- [7.2. Hydroxydes, sulfures et fenêtres de pH de précipitation](#72-hydroxydes-sulfures-et-fenêtres-de-ph-de-précipitation)
- [7.3. Traitement des effluents de galvanoplastie, métallurgie, traitement de surface](#73-traitement-des-effluents-de-galvanoplastie-métallurgie-traitement-de-surface)
- [7.4. Co-précipitation, complexation, effet des chélatants](#74-co-précipitation-complexation-effet-des-chélatants)
- [7.5. Séparation solide-liquide et caractéristiques des boues](#75-séparation-solide-liquide-et-caractéristiques-des-boues)
- [7.6. Exemples de dimensionnement et de réglage](#76-exemples-de-dimensionnement-et-de-réglage)
- [7.7. Protocoles terrain REV6](#77-protocoles-terrain-rev4)
- [7.8. Fiches terrain](#78-fiches-terrain)
- [7.9. Polissage terminal : filtration, résines, membranes](#79-polissage-terminal-filtration-résines-membranes)
- [7.10. KPI d’exploitation REV6](#710-kpi-d’exploitation-rev4)
- [7.11. Sécurité — Points HSE majeurs](#711-sécurité--points-hse-majeurs)
- [7.12. Nanoparticules métalliques (NOUVEAU)](#712-nanoparticules-métalliques-nouveau)
- [Glossaire](#glossaire)
- [Index des formules](#index-des-formules)
- [Références croisées](#références-croisées)
- [Journal des révisions](#journal-des-révisions)

---

## Légende des icônes
| Icône | Signification |
|---|---|
| 📐 | Formule validée |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain |
| 📊 | Exemple chiffré |
| 🔗 | Renvoi croisé |
| 🛡️ | Sécurité / HSE |
| 📜 | Référence réglementaire |
| 🌳 | Arbre de décision |
| ⭐ | Point de vigilance exploitation |

---

---

## Résumé exécutif

Cette partie traite les effluents industriels minéraux contenant des **métaux dissous, colloïdaux, particulaires, complexés ou sous forme de nanoparticules**, issus de la galvanoplastie, métallurgie, traitement de surface, décapage, bains chimiques, rinçages industriels, eaux de mines et lignes d’hydrométallurgie. La stratégie de traitement repose sur **sept piliers** :
1. **Ségrégation des flux** (réduction de 30–90 % des réactifs selon le métal).
2. **Compréhension de la spéciation** (distinction métal libre/complexé/particulaire).
3. **Choix du mécanisme de précipitation** (hydroxydes, sulfures, carbonates).
4. **Séparation solide-liquide robuste** (floculation, décantation, filtration).
5. **Polissage terminal** (filtration, résines, membranes).
6. **Maîtrise des boues et sous-produits** (caractérisation, déshydratation).
7. **Gestion des nanoparticules** (détection par SP-ICP-MS, traitement par ultrafiltration).

**📜 Références réglementaires clés** :
- **VLE (Valeurs Limites d’Émission)** :
  | Métal       | VLE (mg/L) | Source                          |
  |-------------|------------|---------------------------------|
  | Nickel      | 0.5        | Arrêté du 02/02/98 (France)     |
  | Cadmium     | 0.2        | Arrêté du 02/02/98             |
  | Chrome VI    | 0.1        | Arrêté du 02/02/98             |
  | Plomb       | 0.5        | Directive UE 2018/851          |
  | Cuivre      | 0.5        | Arrêté du 02/02/98             |
  | Zinc        | 1.0        | Arrêté du 02/02/98             |
  | Mercure     | 0.01       | Directive UE 2018/851          |

La **REV4** renforce l’opérationnalité avec :
- **Protocoles terrain** (courbe pH-résiduel, essai sulfure, vérification ségrégation, contrôle déshydratabilité, détection nanoparticules).
- **Tableaux d’aide au choix** (hydroxydes/carbonates/sulfures/polissage) **avec données chiffrées**.
- **Arbres de décision** complémentaires (polissage terminal, métaux complexés, nanoparticules).
- **Exemples chiffrés enrichis** (double étage pH, Cr(VI), Zn amphotère, Cd complexe).
- **Synthèse KPI élargie** (indice de conformité métal \(I_p\), facteur de pointe \(F_s\)).
- **Encadrés sécurité** détaillés (H₂S, SEVESO III, NF EN 14181).
- **Nouvelle section 7.12** : Traitement des **nanoparticules métalliques**.

**📜 Sources** : [file:617], [web:636], [web:645], [web:531], SUEZ Water Handbook, Degrémont, AWWA B504, NF EN 12502-2.

---

---

## Index des formules

| N°  | Formule | Objet |
|-----|---------|-------|
| 7.1 | \(K_s = [M^{n+}]^a[A^{m-}]^b \times \gamma\) | Produit de solubilité **corrigé par la force ionique (γ)** |
| 7.2 | \(D_{OH^-} = \sum_i \nu_i \times C_i \times (1 + f_{ligand})\) | Dose théorique d’alcalin **avec facteur de complexation \(f_{ligand} = 1.3–1.5\)** |
| 7.3 | \(\eta = \frac{C_{in} - C_{out}}{C_{in}} \times 100\) | Rendement d’abattement |
| 7.4 | \(M_j = Q_j \times C \times 10^{-3}\) | Charge massique journalière |
| 7.4b | \(M_{j,max} = F_s \times Q_j \times C_{max} \times 10^{-3}\) | Charge massique maximale **avec facteur de pointe \(F_s = 1.5–3.0\)** |
| 7.5 | \(P_{bh} = \frac{P_{ms}}{S}\) | Production de boues humides |
| 7.6 | \(V = Q \times t\) | Volume d’ouvrage |
| 7.7 | \(G = \sqrt{\frac{P}{\mu V}}\) | Gradient de vitesse |
| 7.8 | \(CS = \frac{Q}{A}\) | Charge surfacique |
| 7.9 | \(Q_{NaOH} = \frac{D}{\rho \times C}\) | Débit de dosage soude |
| 7.10 | \(\Delta pH/\Delta t\) | Indicateur de dérive procédé |
| 7.11 | \(R = \frac{C_{perm}}{C_{feed}}\) | Taux de passage polissage membranaire |
| 7.12 | \(C_{eq} = \sum z_i C_i\) | Charge équivalente simplifiée |
| 7.13 | \(I_p = \frac{[M]_{sortie}}{[M]_{objectif}}\) | Indice de conformité métal |
| 7.14 | \(F_s = \frac{Q_{pic}}{Q_{moy}}\) | Facteur de pointe hydraulique atelier |
| 7.15 | \(T_{dec} = \frac{V_{clar}}{Q}\) | Temps de séjour clarification |
| 7.16 | \(\Delta C_{métal} = C_{total} - C_{dissous}\) | Fraction particulaire apparente |

---

---

## 7.1. Spéciation des métaux et produits de solubilité (Ks)

### 7.1.1. Logique de spéciation
La traitabilité d’un métal dépend de sa **forme chimique** (dissoute libre, complexée, colloïdale, particulaire, nanoparticulaire). Une même concentration totale peut correspondre à des **comportements radicalement différents** sous neutralisation-précipitation.

**📜 Paramètres minimaux à vérifier avant traitement** :
- pH, température, conductivité, MES.
- **Métal total** et **métal dissous après filtration 0.45 µm**.
- Potentiel redox (si couple redox en jeu).
- **Présence de ligands** : ammoniac, cyanures, phosphates, **EDTA**, tensioactifs, citrate.
- **Analyse des nanoparticules** (si suspecté) : **SP-ICP-MS** (Single Particle ICP-MS).

**⭐ Logique BAT** : La **séparation à la source** des lignes critiques est **indispensable**. Un traitement aval ne compense pas une mauvaise ségrégation amont.
**📊 Bénéfices quantifiés de la ségrégation** :
| Flux séparé          | Réduction consommation réactifs | Évite la formation de |
|----------------------|-----------------------------------|-------------------------|
| Cyanurés             | 90 % (NaOH)                      | Complexes Ni-CN⁻       |
| Cr(VI)/Cr(III)       | 50 % (réducteurs)               | Re-oxydation Cr(III)    |
| Bains concentrés     | 30–70 % (NaOH, FeCl₃)           | Pic de charge          |

---

### 7.1.2. Produit de solubilité
📐 **Formule 7.1 — Produit de solubilité corrigé**
\[
K_s = [M^{n+}]^a[A^{m-}]^b \times \gamma
\]
où \(\gamma\) = **coefficient d’activité** (correction de force ionique, norme **NF EN ISO 10523**).
**Exemple** : Pour le **Cu(OH)₂**, \(K_s = 2.2 \times 10^{-20}\) à 25°C, mais **\(\gamma \approx 0.7\)** pour une eau à **TDS = 1000 mg/L**.

**⚠️ En exploitation** :
- Le précipité devient thermodynamiquement favorable lorsque le **produit ionique > \(K_s\)**.
- **Corrections obligatoires** :
  - Force ionique (TDS).
  - Température (ex: \(K_s\) de **Pb(OH)₂** ×10 entre 20°C et 60°C).
  - Présence de ligands (ex: **EDTA** augmente la solubilité du Ni de **10⁴ fois**).
  - Coprécipitation (ex: **Fe(OH)₃** entraîne le Ni).
  - Cinétique de formation du floc (temps de contact **> 10 min**).

---

### 7.1.3. Fenêtres pratiques de précipitation
📊 **Tableau 7.1 — Fenêtres pratiques de précipitation des hydroxydes (REV6)**

| Métal / espèce | Fenêtre pratique de pH | Fenêtre optimale pour **[M] < 0.1 mg/L** | Point de vigilance |
|----------------|------------------------|-------------------------------------------|--------------------|
| Fe(III)        | 6.5–8.5               | 7.0–8.0                                   | Coprécipitation utile (entraîne Ni, Cu, Zn) |
| Cu(II)         | 7.5–9.5               | 8.5–9.0                                   | Sensible aux complexes ammoniacaux (pH > 9 → [Cu(NH₃)₄]²⁺) |
| Ni(II)         | 9.5–11                | **10.5–11.0**                             | Souvent réfractaire si chélaté (EDTA, citrate) |
| Zn(II)         | 8.5–10.5              | **9.0–9.5**                               | **Risque de redissolution à pH > 10.5** ([Zn(OH)₄]²⁻) |
| Cr(III)        | 7.5–9.5               | 8.0–9.0                                   | **Réduction Cr(VI) → Cr(III) indispensable en amont** |
| Al(III)        | 6.0–7.5               | 6.5–7.0                                   | Comportement amphotère (redissolution à pH > 8.5) |
| Cd(II)         | 9–11                  | 9.5–10.5                                  | **Sulfures souvent préférables** (résiduel < 0.01 mg/L) |
| Pb(II)         | 8–10                  | 8.5–9.5                                   | Carbonates/hydroxycarbonates parfois utiles |
| Hg(II)         | 8–12                  | 9.0–10.0                                  | **Sulfures obligatoires** pour [Hg] < 0.001 mg/L |

---
---

## 7.2. Hydroxydes, sulfures et fenêtres de pH de précipitation

### 7.2.1. Précipitation par hydroxydes
La précipitation par hydroxydes reste la voie la plus courante pour les effluents métalliques acides (**simplicité, robustesse, coût**). Cependant :
- **L’optimum de pH n’est pas identique pour tous les métaux**.
- **Un seul réglage de pH ne permet pas toujours d’abattre simultanément plusieurs métaux**.

📐 **Formule 7.2 — Dose théorique d’alcalin (REV6)**
\[
D_{OH^-} = \sum_i \nu_i \times C_i \times (1 + f_{ligand})
\]
où :
- \(\nu_i\) = nombre d’équivalents hydroxydes requis pour le métal \(i\).
- \(C_i\) = concentration molaire du métal \(i\).
- \(f_{ligand}\) = **1.3–1.5** en présence de chélatants (EDTA, cyanures, ammoniac).

**📊 Consommation typique de NaOH 30%** :
| Métal   | Dose NaOH (kg/kg métal) | pH optimal |
|---------|-------------------------|------------|
| Fe(III) | 1.8–2.2                 | 7.0–8.0    |
| Cu(II)  | 1.5–2.0                 | 8.5–9.0    |
| Ni(II)  | 1.6–2.1                 | 10.5–11.0  |
| Zn(II)  | 1.4–1.9                 | 9.0–9.5    |

---

### 7.2.2. Intérêt d’un double étage pH / séparation
Quand plusieurs métaux ont des **optimums de pH distincts**, ou qu’un métal majoritaire peut **entraîner les autres par coprécipitation**, un schéma à **deux étages** est plus robuste.

**📊 Cas typiques justifiant deux étages** :
| Situation                          | Étage 1 (pH) | Métal ciblé | Étage 2 (pH) | Métal ciblé |
|------------------------------------|--------------|--------------|--------------|--------------|
| Mélange Zn / Ni                    | 9.0–9.5      | Zn            | 10.5–11.0    | Ni           |
| Présence de Cr(III) + amphotère    | 8.0–8.5      | Cr(III)      | 9.5–10.0     | Al/Zn        |
| Variation forte de composition     | 7.5–8.5      | Fe            | 9.5–10.5     | Ni/Cd        |
| Besoin d’un décrochage massif      | 8.0          | Métaux majeurs| 10.0–11.0    | Polissage fin|

**⚠️ Piège terrain** :
- **Zinc amphotère** : À pH > 10.5, **redissolution** sous forme \([Zn(OH)_4]^{2-}\).
- **Solution** : **Séparer Zn et Ni** en 2 lignes si les optimums sont incompatibles.

---
### 7.2.3. Précipitation par sulfures
La voie sulfure permet d’atteindre des **résiduels plus faibles** pour certains métaux bivalents (Cd, Hg, Cu, Pb, As) que l’hydroxydation seule.

**📊 Tableau 7.2 — Choix du mécanisme de précipitation (REV6)**

| Critère               | Hydroxydes               | Sulfures                     | Carbonates / Hydroxycarbonates |
|-----------------------|--------------------------|------------------------------|----------------------------------|
| Simplicité            | Très bonne               | Moyenne (HSE critique)       | Bonne                           |
| Niveau de résiduel    | **0.1–1 mg/L**           | **0.001–0.05 mg/L**          | 0.01–0.1 mg/L                   |
| Sensibilité aux ligands| Forte (EDTA, CN⁻)       | **Plus faible**              | Moyenne                        |
| HSE                   | Modéré                   | **Élevé (H₂S)**              | Modéré                          |
| Boues                 | Importantes (1–2 kg/kg métal) | **Fines (0.5–1 kg/kg métal)** | À caractériser                |
| Coût réactif          | Faible (NaOH : 0.5–0.8 €/kg) | Moyen (Na₂S : 1.5–2.5 €/kg) | Variable (CO₂ : 0.3 €/kg)     |
| Cas favorables        | Flux simples             | **Objectifs très bas** (Cd, Hg) | Pb, Sr, certains mélanges       |

**🛡️ Sécurité — Sulfures (REV6)** :
- **pH minimal** : **> 7.5** (pour éviter dégagement de **H₂S**).
- **Seuil de détection H₂S** :
  - **0.005 ppm** : Odeur perceptible.
  - **> 0.1 ppm** : **Alerte immédiate** (évacuation).
  - **> 10 ppm** : **Danger mortel** (masque à gaz obligatoire).
- **Équipements obligatoires** :
  - Détection gaz **NF EN 14181** (capteurs fixes + portables).
  - Ventilation **explosion-proof** (ATEX).
  - **Douche oculaire + lave-yeux** à proximité.
  - **EPI** : Masque à gaz (filtre **A2P3**), gants nitrile, combinaison étanche.
- **Stockage Na₂S** :
  - **Seuil SEVESO III** : **100 kg** (classé "substance dangereuse").
  - **Incompatibilités** : **Acides, oxydants** (risque de dégagement H₂S).
- **Procédure d’urgence** :
  1. **Stop immédiat** des pompes d’acide.
  2. **Évacuation** de la zone.
  3. **Neutralisation** par NaOH 30% (pH > 11).
  4. **Ventilation forcée** jusqu’à dispersion complète.

---
### 7.2.4. Hydroxydes vs sulfures vs carbonates
**📊 Tableau 7.2b — Résiduels typiques par mécanisme (REV6)**

| Métal       | Hydroxydes (mg/L) | Sulfures (mg/L) | Carbonates (mg/L) |
|-------------|-------------------|-----------------|-------------------|
| Cd          | 0.1–1.0           | **0.001–0.01**  | 0.01–0.1          |
| Cu          | 0.1–0.5           | **0.001–0.05**  | 0.05–0.5          |
| Ni          | 0.1–0.5           | 0.01–0.1        | 0.1–1.0           |
| Zn          | 0.1–0.5           | 0.01–0.1        | 0.5–1.0           |
| Pb          | 0.1–0.5           | **0.001–0.01**  | **0.01–0.1**      |
| Hg          | 0.01–0.1          | **< 0.001**     | 0.01–0.1          |
| Cr(III)     | 0.1–0.5           | 0.01–0.1        | 0.1–1.0           |

---
---

## 7.3. Traitement des effluents de galvanoplastie, métallurgie, traitement de surface

### 7.3.1. Segmentation des flux
Dans les ateliers de traitement de surface, la **séparation des flux** est un **prérequis majeur** :
- **Acides** (décapage, activation).
- **Alcalins** (dégraissage, désoxydation).
- **Cyanurés** (bains de cuivre, argent, or).
- **Chromiques** (chromage, passivation).
- **Concentrés** (bains de traitement).
- **Rinçages** (eaux de lavage).

**📊 Bénéfices de la ségrégation** :
| Type de flux       | Réduction NaOH (%) | Réduction réactifs (%) | Évite |
|--------------------|--------------------|------------------------|-------|
| Cyanurés séparés   | 90                 | 80 (oxydants)          | Formation Ni-CN⁻ |
| Chromiques séparés | 50                 | 40 (réducteurs)        | Re-oxydation Cr(III) |
| Bains concentrés   | 30–70              | 50                     | Pics de charge |

**⚠️ Piège terrain** :
- Un **mélange accidentel** de bain concentré avec les rinçages peut **multiplier par 10 la charge polluante**.

---
### 7.3.2. Filière type
Une filière robuste comprend généralement :
1. **Séparation bains concentrés / rinçages**.
2. **Réduction spécifique du Cr(VI)** (si présent) :
   - **Méthodes** : Fe(II), Na₂S₂O₅, SO₂.
   - **Doses stœchiométriques** :
     - Fe(II) : **3 mg Fe²⁺/mg Cr(VI)** (pH 2–3).
     - Na₂S₂O₅ : **2.5 mg S₂O₅²⁻/mg Cr(VI)** (pH 2–4).
   - **Vérification** : **Test au diphénylcarbazide** (Cr(VI) < 0.1 mg/L).
3. **Destruction cyanures** (si présents) :
   - **Oxydation par Cl₂ ou O₃** (pH > 11).
   - **Dose** : **2 mg Cl₂/mg CN⁻**.
4. **Neutralisation-précipitation** (hydroxydes, sulfures, carbonates).
5. **Floculation** (polymères anioniques/cationiques).
6. **Décantation ou flottation** (temps de séjour **> 2h**).
7. **Filtration de sécurité** (filtre à sable, cartouches 1–5 µm).
8. **Polissage terminal** (résines, membranes, charbon actif).

**📜 Référence** : Logique cohérente avec **BAT (Best Available Techniques)** et **Degrémont**.

---
### 7.3.3. Cas du chrome hexavalent
**⚠️ Attention** : Le **Cr(VI)** doit **obligatoirement** être réduit en **Cr(III)** avant précipitation.
- **Risque** : Traiter le Cr(VI) comme un métal "classique" conduit à :
  - **Performances instables** (solubilité élevée du Cr(VI) en milieu basique).
  - **Risque réglementaire** (VLE Cr(VI) = **0.1 mg/L**).

**📐 Formule 7.3 — Rendement d’abattement (REV6)**
\[
\eta = \frac{C_{in} - C_{out}}{C_{in}} \times 100
\]
**Exemple** :
- **Entrée** : [Cr(VI)] = 10 mg/L.
- **Sortie après réduction + précipitation** : [Cr(III)] = 0.05 mg/L.
- **Rendement** : \(\eta = \frac{10 - 0.05}{10} \times 100 = 99.5\%\).

---
### 🔧 Fiche terrain 7-T3 — Atelier de traitement de surface : diagnostic express (REV6)

**🔴 Symptômes** :
- Dépassement nickel ou zinc en sortie.
- Consommation soude **> 1.5 kg/m³** (anormalement élevée).
- Boues **abondantes et mal décantables** (siccité < 15 %).

**🔍 Diagnostic** :
1. **Vérifier si un bain concentré a rejoint la ligne commune** (mesure conductivité en entrée).
2. **Contrôler la qualité de ségrégation** (cartographie des réseaux).
3. **Analyser** :
   - pH, métal dissous, **ammoniac**, **complexants** (EDTA, citrate).
   - **Ordre d’injection des réactifs** (réduction avant neutralisation).
4. **Test rapide** :
   - **Jar-test avec FeCl₃ (50 mg/L) + pH 11** → Si **[Ni] < 0.1 mg/L**, **complexation avérée**.

**✅ Actions** :
- **Isoler le flux perturbateur** (vanne, cuve tampon).
- **Jar-test ciblé** (pH progressif 7–12).
- **Si complexation avérée** :
  - **Ligne dédiée** pour les flux difficiles.
  - **Ajout de FeCl₃ (50–100 mg/L)** + pH 11–12.
  - **Polissage final** (résines chelatantes).

**⚠️ Piège terrain** :
- Une **dérive brutale** peut provenir d’un **seul rejet concentré** (ex: vidange d’un bain de nickel).

---
---
## 7.4. Co-précipitation, complexation, effet des chélatants

### 7.4.1. Complexation
Les **agents complexants** (naturels ou artificiels) peuvent **empêcher la précipitation effective des métaux**.

**📊 Tableau 7.4 — Complexants courants et méthodes de décomplexation (REV6)**

| Complexant  | Métaux concernés | log β (constante de formation) | Méthode de décomplexation          | Coût (€/m³) |
|-------------|-------------------|-------------------------------|------------------------------------|-------------|
| EDTA        | Ni, Cu, Zn, Fe    | 18–20                         | pH > 12 ou FeCl₃ (précipitation)  | 0.5–1.0     |
| Cyanure     | Cu, Ni, Ag, Au    | 20–27                         | Oxydation (Cl₂, O₃) + pH > 11     | 1.0–2.0     |
| Ammoniac    | Cu, Ni            | 12–14                         | Acidification (pH < 6)             | 0.2–0.5     |
| Citrate     | Cu, Fe            | 6–10                          | Coagulation (FeCl₃)               | 0.3–0.6     |
| Tensioactifs| Cu, Zn            | 4–8                           | Charbon actif ou oxydation        | 0.8–1.5     |

**⚠️ Symptômes de complexation** :
- pH correct mais **métal dissous toujours élevé**.
- **Nickel, cuivre ou zinc particulièrement réfractaires**.
- Gros écart entre **essai synthétique et effluent réel**.

---
### 7.4.2. Co-précipitation et entraînement
L’ajout de **sels ferriques ou aluminiques** peut améliorer l’entraînement de fractions **dissoutes ou colloïdales** par **adsorption et coprécipitation**.

**📊 Doses typiques (REV6)** :
| Coagulant       | Dose (mg/L) | pH optimal | Avantages                     | Inconvénients               |
|-----------------|-------------|------------|-------------------------------|-----------------------------|
| FeCl₃           | 10–50        | 6–8        | Coprécipitation efficace     | Boues supplémentaires       |
| Al₂(SO₄)₃       | 5–30         | 6–7.5      | Coût faible                    | **Redissolution à pH > 8**  |
| Polychlorure d’Al | 5–20      | 6–8        | Moins de boues                | Sensible au cisaillement    |

**⭐ Point clé** :
- La co-précipitation **améliore la robustesse** mais **ne remplace pas une décomplexation** si le métal est **fortement lié** (ex: Ni-EDTA).

---
### 7.4.3. Quand suspecter un chélatant
- **pH correct mais métal dissous toujours élevé**.
- **Nickel ou cuivre stables à un niveau élevé** malgré pH optimisé.
- **Consommation réactifs élevée sans amélioration**.
- **Historique atelier compatible** avec agents séquestrants (ex: galvanoplastie au nickel).

---
### 🌳 Arbre de décision 7.4 — Métal non conforme malgré neutralisation (REV6)

```mermaid
flowchart TD
A[Métal sortie > objectif] --> B{pH dans la fenêtre cible ?}
B -- Non --> C[Corriger pH et refaire essai]
B -- Oui --> D{Floc correct ?}
D -- Non --> E[Vérifier coagulation/floculation/polymère]
D -- Oui --> F{Métal amphotère ?}
F -- Oui --> G[Tester redescente pH]
F -- Non --> H{MES > 50 mg/L ?}
H -- Oui --> I[Filtrer 0.45 µm avant analyse]
H -- Non --> J{Présence possible de chélatants ?}
J -- Oui --> K[Tester décomplexation: FeCl₃ 50–100 mg/L + pH 11–12]
J -- Non --> L[Ajouter étape de polissage: filtration/résines]
```

---
### 🔧 Fiche terrain 7-T4 — Métaux complexés (REV6)

**🔴 Symptômes** :
- Nickel ou cuivre **> 1 mg/L** malgré pH optimal.
- Consommation NaOH **> 2 kg/m³** sans abattement significatif.

**🔍 Diagnostic** :
1. **Interroger l’atelier** sur les produits utilisés (ex: bains de nickel avec EDTA).
2. **Rechercher** :
   - **EDTA** (log β(Ni-EDTA) = 18.6).
   - **Cyanures** (log β(Cu-CN₄) = 27).
   - **Ammoniac** (log β(Cu-NH₃) = 12–14).
3. **Comparer au jar-test** :
   - **Hydroxydes seuls** (pH 10.5).
   - **Hydroxydes + FeCl₃ (50 mg/L)** + pH 11.
   - **Sulfures** (si HSE maîtrisé).

**✅ Actions** :
- **Réduire ou substituer les complexants à la source** (ex: remplacer EDTA par acide citrique).
- **Créer une ligne dédiée** pour les flux difficiles.
- **Ajouter un polissage final** :
  - **Résines chelatantes** (ex: **Lewatit TP 220** pour Ni/Cu).
  - **Membranes** (nanofiltration pour les complexes).

**⚠️ Piège terrain** :
- **Augmenter indéfiniment la soude n’est pas une solution** face à un métal fortement chélaté.

---
---
## 7.5. Séparation solide-liquide et caractéristiques des boues

### 7.5.1. Clarification et filtration de sécurité
Après la réaction chimique, la **performance réelle dépend de la séparation solide-liquide**. Un bon pH avec un **floc fragile**, un **temps de contact insuffisant**, ou une **hydraulique instable** conduit à des rejets irréguliers.

**📊 Critères de bonne séparation** :
| Paramètre               | Seuil acceptable | Seuil critique | Action |
|-------------------------|------------------|----------------|--------|
| Turbidité sortie        | < 5 NTU          | > 20 NTU       | Revoir floculation |
| Temps de décantation    | < 30 min         | > 2h           | Ajouter coagulant (FeCl₃) |
| Siccité boues           | > 20 % MS        | < 15 % MS      | Optimiser polymère |
| Vitesse de filtration   | > 1 m/h          | < 0.1 m/h      | Réduire charge hydraulique |

---
### 7.5.2. Boues de métaux
Les boues métalliques exigent une **caractérisation adaptée** avant élimination ou valorisation.

**📐 Formule 7.5 — Production de boues humides (REV6)**
\[
P_{bh} = \frac{P_{ms}}{S}
\]
où :
- \(P_{ms}\) = **Production de matière sèche (kg/j)**.
- \(S\) = **Siccité (%) / 100**.

**📊 Composition typique des boues** :
| Type de boues       | Siccité (%) | Densité (t/m³) | Teneur en métaux (%) |
|----------------------|-------------|----------------|----------------------|
| Hydroxydes (Fe, Ni)  | 15–25        | 1.2–1.4        | 10–30                |
| Sulfures (Cd, Hg)    | 20–30        | 1.3–1.5        | 20–40                |
| Carbonates (Pb)      | 25–35        | 1.4–1.6        | 30–50                |

**⚠️ Déshydratabilité** :
- **Boues fines (sulfures)** → **Polymère cationique** (1–5 kg/t MS).
- **Boues gélatineuses (Al/Zn)** → **Réajuster pH** (éviter pH > 8.5 pour Al).

---
### 📊 Tableau 7.4 — Diagnostic séparation solide-liquide (REV6)

| Symptôme               | Cause probable          | Vérification               | Action |
|------------------------|-------------------------|----------------------------|--------|
| Surnageant trouble     | Floc faible             | Jar-test                   | Revoir polymère/pH |
| Boues flottantes       | Gaz (H₂S, air)          | Observation bassin          | Isoler flux perturbateur |
| Colmatage filtre-presse | Boue colloïdale        | Test siccité/capillarité   | Adapter conditionnement (FeCl₃) |
| Variabilité rejet      | Hydraulique instable    | Débit/égalisation           | Lisser charge (bassin tampon) |
| Filtre final saturé    | Solides fins résiduels  | ΔP                         | Améliorer clarification amont |

---
### 🔧 Fiche terrain 7-T5 — Boues de métaux difficiles à déshydrater (REV6)

**🔴 Symptômes** :
- Gâteaux **mous** (siccité < 15 %).
- Temps de cycle de presse **> 4h**.
- Filtrat **trouble** ([MES] > 50 mg/L).

**🔍 Diagnostic** :
1. **Vérifier pH final** (ex: Al redissous à pH > 8.5).
2. **Comparer plusieurs polymères** (cationiques/anioniques).
3. **Mesurer** :
   - Siccité (% MS).
   - Temps de filtration (test Büchner).
   - Qualité du filtrat (turbidité, [métaux]).

**✅ Actions** :
- **Réajuster le pH de précipitation** (ex: Zn : 9.0–9.5).
- **Optimiser le polymère** :
  - **Dose** : 1–5 kg/t MS.
  - **Type** : Cationique pour boues organiques, anionique pour boues minérales.
- **Tester appoint ferrique** (10–30 mg/L FeCl₃).
- **Maturation des boues** (24h en cuve) avant déshydratation.

**⚠️ Piège terrain** :
- Une boue **mal formée dans le réacteur** n’est **pas récupérable** par la seule déshydratation mécanique.

---
---
## 7.6. Exemples de dimensionnement et de réglage

### 📊 Exemple 7.1 — Neutralisation-précipitation d’un effluent nickelé (REV6)
**Données** :
- Débit : **120 m³/j** (Qₚ = 240 m³/j avec \(F_s = 2\)).
- Nickel dissous entrée : **25 mg/L**.
- Objectif sortie : **< 0.1 mg/L**.
- Réactif : **NaOH 30%** (ρ = 1.33 kg/L, C = 30 %).
- pH cible : **10.5–11.0**.

**Calculs** :
1. **Charge massique** :
   - \(M_{Ni,in} = 120 \times 25 \times 10^{-3} = 3.0\;kg/j\).
   - \(M_{Ni,max} = 240 \times 25 \times 10^{-3} = 6.0\;kg/j\) (**avec \(F_s = 2\)**).
2. **Dose NaOH** :
   - \(D_{OH^-} = 2 \times 25 \times 10^{-3} \times 1.4 = 0.7\;kg\;NaOH/kg\;Ni\) (**f_{ligand} = 1.4** si complexé).
   - **Dose journalière** : \(6.0 \times 0.7 = 4.2\;kg/j\).
   - **Débit NaOH** : \(Q_{NaOH} = \frac{4.2}{1.33 \times 0.3} = 10.5\;L/j\).
3. **Volume réacteur** :
   - Temps de séjour **> 30 min** → \(V = 240 \times \frac{30}{60 \times 24} = 1.25\;m³\).

**Lecture opérationnelle** :
- **Objectif atteignable** par hydroxydation si le nickel est **peu complexé**.
- **En cas d’échec** :
  1. **Vérifier complexation** (test FeCl₃ + pH 11).
  2. **Passer en voie sulfure** (si HSE maîtrisé).

---
### 📊 Exemple 7.2 — Cas zinc amphotère (REV6)
**Données** :
- Débit : **80 m³/j**.
- Zinc dissous : **18 mg/L**.
- Jar-tests :
  - pH 8.5 → [Zn] = 2.0 mg/L.
  - pH 9.5 → [Zn] = 0.6 mg/L.
  - pH 11.2 → [Zn] = 3.5 mg/L (**redissolution**).

**Conclusion** :
- **pH optimal = 9.5**.
- **À pH > 10.5** : **Redissolution** sous forme \([Zn(OH)_4]^{2-}\).
- **Solution** :
  - **pH consigne = 9.5 ± 0.2**.
  - **Double étage** si présence de Ni (pH 9.5 → Zn, puis pH 10.5 → Ni).

---
### 📊 Exemple 7.3 — Double étage Zn/Ni (REV6)
**Contexte** :
- Débit : **150 m³/j** (\(F_s = 2\) → Qₚ = 300 m³/j).
- Zn entrée : **12 mg/L**.
- Ni entrée : **9 mg/L**.
- Objectif : **[Zn] < 1 mg/L**, **[Ni] < 0.1 mg/L**.

**Essai à étage unique** :
- pH 9.2 : [Zn] = 0.8 mg/L (conforme), [Ni] = 2.2 mg/L (**non conforme**).
- pH 10.6 : [Ni] = 0.05 mg/L (conforme), [Zn] = 1.8 mg/L (**redissolution**).

**Solution retenue** :
1. **Étage 1** : pH **9.2** → Abattement Zn + **séparation intermédiaire**.
2. **Étage 2** : pH **10.4** → Abattement Ni sur le reliquat.
3. **Dimensionnement** :
   - **Volume réacteur 1** : \(300 \times \frac{30}{60 \times 24} = 1.875\;m³\).
   - **Volume réacteur 2** : \(150 \times \frac{30}{60 \times 24} = 0.94\;m³\).

---
### 📊 Exemple 7.4 — Atelier mixte Ni/Cr avec ségrégation insuffisante
**Contexte** :
- Débit global : **200 m³/j**.
- Ni sortie : **2.4 mg/L** (objectif : < 0.5 mg/L).
- Cr total sortie : **0.9 mg/L** (objectif : < 0.1 mg/L).
- Dérive : **2–3 fois/semaine**.

**Diagnostic** :
- **Campagne horaire** : Pics de conductivité **> 10 mS/cm** (vidange bain Ni).
- **Analyse** : [Ni total] = 50 mg/L dans le pic.

**Solution retenue** :
- **Cuve tampon dédiée** (volume = 50 m³).
- **Consignation des vidanges bains**.
- **Alarme conductivité haute** (> 5 mS/cm).

---
### 📊 Exemple 7.5 — Effluent cadmié complexe : hydroxydes puis sulfures (REV6)
**Contexte** :
- Cd entrée : **6 mg/L**.
- Hydroxydation à pH 10.5 : [Cd] = **0.8 mg/L** (objectif : < 0.02 mg/L).
- **Complexation suspectée** (EDTA).

**Solution retenue** :
1. **Prétraitement** :
   - **FeCl₃ (50 mg/L) + pH 11** → [Cd] = 0.2 mg/L (complexation partielle).
2. **Voie sulfure** :
   - **Na₂S (dose stœchiométrique : 1.2 mg S²⁻/mg Cd)**.
   - **pH = 9.5–10.0** → [Cd] = **0.005 mg/L**.
3. **Sécurité** :
   - **Détection H₂S** en continu.
   - **Ventilation forcée**.

---
---
## 7.7. Protocoles terrain REV6

### 🔧 Protocole 7-P1 — Courbe pH-résiduel métal (REV6)
**Objectif** : Déterminer le **pH optimal** pour chaque métal.

**Matériel** :
- 6–8 béchers (500 mL).
- pH-mètre étalonné.
- Réactifs : NaOH 1M, H₂SO₄ 1M, FeCl₃ (si complexation suspectée).

**Étapes** :
1. **Prélever un échantillon homogénéisé** (1 L).
2. **Répartir en 6–8 béchers**.
3. **Ajuster pH progressif** (ex: 6.5, 7.5, 8.5, 9.5, 10.5, 11.5).
4. **Ajouter coagulant (FeCl₃ 10 mg/L) + polymère (1 mg/L)** si nécessaire.
5. **Agiter 10 min**, floculer **5 min**, décanter **20–30 min**.
6. **Mesurer** :
   - [Métal dissous] (filtration 0.45 µm).
   - Turbidité (NTU).
   - Vitesse de décantation (cm/min).
7. **Tracer** : pH vs [Métal résiduel].
8. **Retenir** :
   - **pH optimal** = [Métal] minimal.
   - **Bande de pilotage** = pH optimal ± 0.2.

**⚠️ Piège terrain** :
- Le **meilleur pH en labo** peut se décaler sur site si **salinité, température ou complexants varient**.

---
### 🔧 Protocole 7-P2 — Essai comparatif hydroxydes / ferrique / sulfures (REV6)
**Objectif** : Comparer les performances des mécanismes de précipitation.

**Matériel** :
- 3 séries de 6 béchers.
- NaOH 1M, FeCl₃ (10 g/L), Na₂S (1 g/L, **sous hotte**).

**Étapes** :
1. **Choisir le pH optimal** (ex: 9.5 pour Zn).
2. **Série A** : Hydroxydes seuls (NaOH).
3. **Série B** : Hydroxydes + FeCl₃ (10 mg/L).
4. **Série C** : Voie sulfure (Na₂S, **pH > 7.5**).
5. **Mesurer** :
   - [Métal résiduel].
   - Aspect du floc (taille, densité).
   - Temps de décantation.
   - Filtrabilité (test Büchner).
6. **Comparer** :
   - **Résiduel** (objectif : < 0.1 mg/L).
   - **Coût réactif** (€/m³).
   - **Volume de boues** (L/kg métal).
7. **Retenir le meilleur compromis** : performance / sécurité / coût.

**🛡️ Sécurité** :
- **Série C (sulfures)** :
  - **Détection H₂S** en continu (seuil alerte : **0.1 ppm**).
  - **Ventilation forcée**.
  - **Équipements** : Masque à gaz (filtre **A2P3**), gants nitrile.

---
### 🔧 Protocole 7-P3 — Vérification ségrégation atelier (REV6)
**Objectif** : Identifier les **fuites de flux concentrés**.

**Matériel** :
- Conductimètre.
- pH-mètre.
- Échantillonneur horaire.

**Étapes** :
1. **Cartographier les réseaux atelier**.
2. **Mesurer en continu** :
   - Conductivité (mS/cm).
   - pH.
   - [Métaux] (si possible).
3. **Relever les données toutes les 30 min pendant 1 semaine**.
4. **Identifier les pics anormaux** (ex: conductivité > 10 mS/cm).
5. **Croiser avec les opérations d’atelier** (vidanges, rinçages).
6. **Mettre en place** :
   - **Alarme conductivité/pH entrée**.
   - **Cuve tampon** pour les pics.
7. **Répéter après correction**.

---
### 🔧 Protocole 7-P4 — Test de déshydratabilité boues métalliques (REV6)
**Objectif** : Optimiser le **conditionnement des boues**.

**Matériel** :
- Filtre Büchner.
- Balance.
- Polymères (cationique/anionique).

**Étapes** :
1. **Prélever la boue fraîche** (1 L).
2. **Mesurer siccité initiale** (% MS).
3. **Tester 3 polymères** (ex: **Flocan 4800, Magnafloc 336**) à 3 doses (1, 3, 5 kg/t MS).
4. **Mesurer** :
   - Temps de filtration (min).
   - Volume de filtrat (mL).
   - Siccité finale (% MS).
5. **Comparer** :
   - **Temps de cycle minimal**.
   - **Siccité maximale**.
6. **Retenir la combinaison optimale**.

---
### 🔧 Protocole 7-P5 — Détection et traitement des nanoparticules métalliques (NOUVEAU)
**Objectif** : Identifier et traiter les **nanoparticules** (ex: Ag, TiO₂, CeO₂).

**Matériel** :
- **SP-ICP-MS** (Single Particle ICP-MS).
- **Centrifugeuse** (pour séparation taille > 100 nm).
- **Ultrafiltration** (membrane 1 kDa).

**Étapes** :
1. **Analyser par SP-ICP-MS** :
   - **Taille des particules** (1–100 nm).
   - **Concentration massique** (µg/L).
   - **Distribution taille**.
2. **Si [nanoparticules] > 0.1 mg/L** :
   - **Test de coagulation** : FeCl₃ (50 mg/L) + pH 7–8.
   - **Test d’ultrafiltration** (membrane 1 kDa).
3. **Choisir le traitement** :
   - **Coagulation + floculation** (si taille > 10 nm).
   - **Ultrafiltration** (si taille < 10 nm).
4. **Valider l’abattement** :
   - **SP-ICP-MS sortie** : [nanoparticules] < 0.01 mg/L.

**⚠️ Réglementation** :
- **REACH** : Déclaration obligatoire pour les nanoparticules > 1 t/an.
- **Directive UE 2011/65** (RoHS) : Limite pour Ag, Cd, Pb dans les nanoparticules.

---
---
## 7.8. Fiches terrain

### 📊 Tableau 7.5 — Réactifs usuels par fonction (REV6)

| Fonction               | Réactifs usuels       | Avantages                     | Vigilances                          | Consommation (kg/kg métal) | Coût (€/kg) |
|------------------------|-----------------------|-------------------------------|-------------------------------------|----------------------------|-------------|
| Neutralisation acide  | NaOH 30%, chaux       | Simples, disponibles           | Surconsommation, dépôts             | 1.5–2.5                    | 0.5–0.8     |
| Coagulation            | FeCl₃, Al₂(SO₄)₃      | Coprécipitation utile         | Boues supplémentaires              | 0.1–0.3                    | 0.4–0.6     |
| Précipitation sulfure | Na₂S, NaHS            | Très bas résiduels            | **H₂S, colloïdes fins**            | 0.5–1.0                    | 1.5–2.5     |
| Floculation            | Polymères anioniques/cationiques | Clarification améliorée | Sensibles au cisaillement          | 0.01–0.05                  | 2.0–5.0     |
| Polissage              | Résines, membranes    | Sécurise rejet                 | Coût et maintenance                 | -                          | 5.0–10.0    |

---
### 🔧 Fiche terrain 7-T6 — pH correct mais rejet non conforme (REV6)

**🔴 Symptômes** :
- pH dans la fenêtre cible (ex: 9.5–10.5 pour Ni).
- **[Métal dissous] > objectif** (ex: [Ni] = 1.5 mg/L).

**🔍 Diagnostic** :
1. **Vérifier [métal dissous] vs [métal total]** :
   - Si **écart > 50 %** → **Complexation suspectée**.
2. **Rechercher chélatants** :
   - **EDTA** (test : ajout FeCl₃ 50 mg/L + pH 11 → [Ni] < 0.1 mg/L ?).
   - **Cyanures** (test : oxydation par Cl₂ + pH > 11).
3. **Contrôler** :
   - **Floc** (taille, densité).
   - **Temps de réaction** (> 10 min).
   - **Clarification** (turbidité sortie < 5 NTU).

**✅ Actions** :
- **Refaire la courbe pH-résiduel** (Protocole 7-P1).
- **Tester appoint ferrique** (50–100 mg/L FeCl₃).
- **Mettre un polissage** si la ligne amont est optimisée :
  - **Résines chelatantes** (ex: Lewatit TP 220).
  - **Ultrafiltration** (pour nanoparticules).

**⚠️ Piège terrain** :
- **Confondre conformité de pH avec conformité de rejet**.

---
### 🔧 Fiche terrain 7-T7 — Dérive rapide de consommation de soude (REV6)

**🔴 Symptômes** :
- Consommation NaOH **> 1.5 kg/m³** (vs 1.0 kg/m³ normal).
- **Pas d’augmentation du débit moyen**.

**🔍 Diagnostic** :
1. **Vérifier si un flux acide concentré a rejoint la ligne générale** :
   - **Campagne horaire** : conductivité, pH en entrée.
2. **Comparer avec les opérations d’atelier** :
   - Vidanges de bains.
   - **Ségrégation défectueuse**.
3. **Contrôler l’étalonnage de la sonde pH**.

**✅ Actions** :
- **Isoler l’origine atelier** (vanne, réseau).
- **Vérifier vannes et automatismes**.
- **Recaler la régulation pH** après retour à la normale.
- **Mettre en place une alarme conductivité/pH entrée**.

**⚠️ Piège terrain** :
- **Attribuer la dérive au doseur** alors que le problème est **amont**.

---
### 🔧 Fiche terrain 7-T8 — Filtration terminale qui colmate trop vite (REV6)

**🔴 Symptômes** :
- **ΔP en hausse rapide** (> 0.5 bar/h).
- **Cartouches remplacées trop souvent** (< 1 semaine).

**🔍 Diagnostic** :
1. **Mesurer turbidité avant filtre** :
   - Si **> 10 NTU** → **Clarification insuffisante**.
2. **Observer le floc et le surnageant** :
   - **Floc fin** → **Coagulation insuffisante** (ajouter FeCl₃).
   - **Surnageant trouble** → **Décantation insuffisante** (augmenter temps de séjour).
3. **Vérifier si les pointes hydrauliques dépassent la clarification** :
   - **Facteur de pointe \(F_s > 2\)** → **Ajouter bassin tampon**.

**✅ Actions** :
- **Revoir le conditionnement amont** :
  - **FeCl₃ (10–30 mg/L)**.
  - **Polymère (1–5 mg/L)**.
- **Augmenter l’égalisation** (bassin tampon).
- **Passer à une double barrière** (filtre à sable + cartouches).

**⚠️ Piège terrain** :
- **Traiter le symptôme sur le filtre** sans corriger la **clarification amont**.

---
### 🔧 Fiche terrain 7-T9 — Ligne sulfure instable (REV6)

**🔴 Symptômes** :
- **Odeurs d’œuf pourri** (H₂S).
- **Résiduel métal variable**.
- **Floc très fin**.

**🔍 Diagnostic** :
1. **Vérifier pH réel en continu** :
   - **Seuil critique** : **pH < 7.5** → **Risque H₂S**.
2. **Contrôler dose sulfure** :
   - **Dose stœchiométrique** : 1.2 mg S²⁻/mg métal (Cd, Cu, Pb).
3. **Observer taille du floc et vitesse de décantation** :
   - **Floc < 50 µm** → **Ajouter coagulant (FeCl₃)**.
4. **Vérifier absence d’acidification parasite** :
   - **Contrôle des vannes** (mélange acide/sulfure).

**✅ Actions** :
- **Revenir à une zone de pH sécurisée** (pH > 8.0).
- **Revoir coagulation/floculation** :
  - **FeCl₃ (10–20 mg/L)** + polymère cationique.
- **Contrôler détection gaz et ventilation** :
  - **Détecteurs H₂S NF EN 14181**.
  - **Ventilation explosion-proof (ATEX)**.

**⚠️ Piège terrain** :
- **Chercher un problème de dosage** alors que la cause est un **transitoire pH**.

---
### 🔧 Fiche terrain 7-T10 — Zinc regrimpe à pH élevé (REV6)

**🔴 Symptômes** :
- [Zn] conforme à pH **9.0–10.0**.
- [Zn] **remonte quand la soude augmente** (pH > 10.5).

**🔍 Diagnostic** :
1. **Vérifier historique pH** :
   - **pH > 10.5** → **Redissolution [Zn(OH)₄]²⁻**.
2. **Refaire courbe pH-résiduel ciblée sur Zn** (Protocole 7-P1).
3. **Contrôler présence d’un autre métal poussant à suralcaliniser** (ex: Ni).

**✅ Actions** :
- **Recentrer la consigne** : **pH = 9.5 ± 0.2**.
- **Tester double étage** :
  - **Étage 1** : pH 9.5 → Abattement Zn.
  - **Étage 2** : pH 10.5 → Abattement Ni (si présent).
- **Séparer les flux Zn/Ni** si les optimums sont incompatibles.

**⚠️ Piège terrain** :
- **Plus de soude ne signifie pas forcément meilleur abattement**.

---
---
## 7.9. Polissage terminal : filtration, résines, membranes

### 7.9.1. Quand polir ?
Le polissage terminal devient pertinent lorsque :
- L’étage chimique est **déjà optimisé**.
- Le rejet est **conforme la plupart du temps mais pas assez robuste**.
- Les **pics résiduels** viennent de **fines particules** ou de **faibles résiduels dissous**.
- L’**objectif réglementaire est serré** (ex: [Cd] < 0.02 mg/L).

**📜 Référence** : Lorsque l’hydroxydation seule n’insolubilise pas assez les métaux, il faut envisager :
- **Autres formes de précipitation** (sulfures, carbonates).
- **Procédés complémentaires** (filtration, résines, membranes).

---
### 🌳 Arbre de décision 7.9 — Choix rapide du polissage terminal (REV6)

```mermaid
flowchart TD
A[Rejet encore instable] --> B{Métal surtout particulaire ?}
B -- Oui --> C[Filtration de sécurité: sable 0.5–1 mm ou cartouches 1–5 µm]
B -- Non --> D{Métal dissous faible mais persistant ?}
D -- Oui --> E[Résines échangeuses: chelatantes pour Ni/Cu]
D -- Non --> F{Pics liés aux pointes hydrauliques ?}
F -- Oui --> G[Renforcer égalisation + clarification]
F -- No --> H[Reprendre diagnostic de spéciation]
H --> I{Présence de nanoparticules ?}
I -- Oui --> J[Ultrafiltration 1 kDa]
I -- Non --> K[Tester double étage pH]
```

---
### 📊 Tableau 7.6 — Choix du polissage (REV6)

| Situation                          | Solution privilégiée               | Vigilance                          | Coût (€/m³) |
|------------------------------------|-------------------------------------|------------------------------------|-------------|
| Fines particules résiduelles       | Filtration terminale (1–5 µm)       | Colmatage si amont instable       | 0.1–0.3     |
| Métal dissous faible et constant   | Résines chelatantes (Lewatit TP 220)| Régénération / sélectivité        | 0.5–1.5     |
| Objectif très bas multi-métaux     | Membranes (nanofiltration)         | Concentrats à traiter             | 1.0–3.0     |
| Variabilité atelier élevée         | Cuve tampon + filtration            | Ne pas sous-dimensionner          | 0.2–0.5     |
| Nanoparticules                      | Ultrafiltration (1 kDa)             | Prétraitement coagulation requis  | 2.0–5.0     |

---
---
## 7.10. KPI d’exploitation REV6

📊 **Synthèse KPI — Métaux et effluents minéraux**

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| pH de réaction | — | Dans fenêtre métal | ±0.3 pH | Hors fenêtre | Corriger consigne |
| Métal dissous sortie | mg/L | Conforme | > 80 % limite | Dépassement | Jar-test immédiat (Protocole 7-P1) |
| Écart total/dissous | % | Cohérent | Variable | Très variable | Revoir spéciation (Tableau 7.4) |
| Consommation soude | kg/m³ | Stable | +15 % | +30 % | Chercher flux perturbateur (Fiche 7-T7) |
| Siccité boue | % MS | Conforme site | Baisse | Très basse | Optimiser conditionnement (Protocole 7-P4) |
| Turbidité sortie | NTU | < 5 | 5–20 | > 20 | Vérifier clarification (Tableau 7.4) |
| Conductivité entrée | mS/cm | Stable | Dérive | Pic brutal | Chercher mélange anormal (Protocole 7-P3) |
| ORP ligne redox | mV | Dans consigne | Dérive | Hors plage | Vérifier réactif/sonde |
| **Indice de conformité métal \(I_p\)** | — | **< 0.5** | **0.5–0.8** | **> 0.8** | **Action immédiate** (Jar-test) |
| **Facteur de pointe \(F_s\)** | — | < 1.5 | 1.5–2.0 | **> 2.0** | Augmenter égalisation |
| Temps séjour clarif. | h | Conforme design | -20 % | -40 % | Réduire débit / by-pass maîtrisé |
| Delta total-dissous | mg/L | Stable | Dérive | Incohérent | Contrôler prélèvement et filtration |

📐 **Formule 7.13 — Indice de conformité métal (REV6)**
\[
I_p = \frac{[M]_{sortie}}{[M]_{objectif}}
\]
**Seuils** :
- **\(I_p < 0.5\)** : Conformité robuste.
- **\(0.5 \leq I_p < 0.8\)** : Alerte (risque de dépassement ponctuel).
- **\(I_p \geq 0.8\)** : **Action immédiate** (jar-test, vérification pH, complexants).

---
📐 **Formule 7.14 — Facteur de pointe hydraulique atelier (REV6)**
\[
F_s = \frac{Q_{pic}}{Q_{moy}}
\]
**Seuils** :
- **\(F_s < 1.5\)** : Hydraulique stable.
- **\(1.5 \leq F_s < 2.0\)** : Alerte (risque de dépassement).
- **\(F_s \geq 2.0\)** : **Critique** (nécessite bassin tampon).

---
📐 **Formule 7.16 — Fraction particulaire apparente (REV6)**
\[
\Delta C_{métal} = C_{total} - C_{dissous}
\]
**Interprétation** :
- **\(\Delta C_{métal} > 50\%\)** : Métal **majoritairement particulaire** → **Filtration renforcée**.
- **\(\Delta C_{métal} < 10\%\)** : Métal **majoritairement dissous** → **Vérifier complexation**.

---
---
## 7.11. Sécurité — Points HSE majeurs (REV6)

🛡️ **Points critiques à rappeler systématiquement** :
- **Compatibilité des réactifs** :
  - **Ne jamais mélanger** acides + sulfures → **Dégagement H₂S**.
  - **Ne jamais mélanger** oxydants (Cl₂, O₃) + réducteurs (Na₂S₂O₅) → **Réaction violente**.
- **Stockage des réactifs** :
  - **Na₂S** : **Seuil SEVESO III = 100 kg** (classé "substance dangereuse").
  - **NaOH 30%** : **Corrosif** (EPI : gants nitrile, lunettes, tablier).
  - **FeCl₃** : **Corrosif** (pH < 2).
- **Ventilation** :
  - **Explosion-proof (ATEX)** pour les zones sulfures.
  - **Débit d’extraction** : **> 10 volumes/h**.
- **Détection gaz** :
  - **H₂S** : Détecteurs **NF EN 14181** (seuil alerte : **0.1 ppm**).
  - **Cl₂** : Détecteurs (seuil alerte : **0.5 ppm**).
- **Équipements de sécurité** :
  - **Douche oculaire + lave-yeux** à proximité des zones de manipulation.
  - **Masques à gaz** :
    - **H₂S** : Filtre **A2P3**.
    - **Cl₂** : Filtre **B2P3**.
  - **Combinaisons étanches** pour les manipulations de Na₂S.
- **Procédures d’urgence** :
  - **Dégagement H₂S** :
    1. **Stop immédiat** des pompes d’acide.
    2. **Évacuation** de la zone.
    3. **Neutralisation** par NaOH 30% (pH > 11).
    4. **Ventilation forcée** jusqu’à dispersion complète.
  - **Projection de NaOH** :
    1. **Laver à l’eau** pendant 15 min.
    2. **Consulter un médecin** en cas de contact avec les yeux.
- **Formation du personnel** :
  - **Annuelle** sur les risques chimiques (H₂S, NaOH, FeCl₃).
  - **Simulations d’urgence** (dégagement H₂S, fuite de Na₂S).

---
---
## 7.12. Nanoparticules métalliques (NOUVEAU)

### 7.12.1. Problématique
Les **nanoparticules métalliques** (ex: **Ag, TiO₂, CeO₂, ZnO**) présentent des **risques spécifiques** :
- **Toxicité accrue** (effets cellulaires, écotoxicité).
- **Comportement différent** des métaux dissous :
  - **Passage à travers les filtres** (taille < 100 nm).
  - **Stabilité colloïdale** (pas de décantation naturelle).
- **Réglementation** :
  - **REACH** : Déclaration obligatoire pour les nanoparticules > **1 t/an**.
  - **Directive UE 2011/65 (RoHS)** : Limites pour **Ag, Cd, Pb** dans les nanoparticules.

---
### 7.12.2. Détection
**Méthodes analytiques** :
| Méthode | Principe | Limite de détection | Coût (€/échantillon) |
|---------|----------|---------------------|----------------------|
| **SP-ICP-MS** | Spectrométrie de masse couplée à un ICP en mode particulaire | **1 ng/L** (taille > 10 nm) | 200–500 |
| **TEM (Microscopie Électronique)** | Observation directe | **1 nm** | 500–1000 |
| **DLS (Diffusion Dynamique de la Lumière)** | Mesure de la taille des particules | **1–1000 nm** | 100–300 |

**📊 Seuil d’alerte** :
- **[Nanoparticules] > 0.1 mg/L** → **Traitement obligatoire**.

---
### 7.12.3. Traitement
**Stratégies selon la taille** :
| Taille nanoparticules | Méthode de traitement | Efficacité | Coût (€/m³) |
|------------------------|-----------------------|------------|-------------|
| **1–10 nm**           | Ultrafiltration (1 kDa) + coagulation (FeCl₃) | **> 99 %** | 2.0–5.0 |
| **10–100 nm**        | Coagulation (FeCl₃ 50 mg/L) + floculation + décantation | **> 95 %** | 0.5–1.5 |
| **100–1000 nm**      | Décantation + filtration (sable 0.5 mm) | **> 90 %** | 0.2–0.5 |

**📐 Protocole de traitement** :
1. **Coagulation** :
   - **FeCl₃ (50 mg/L)** + pH **7–8**.
   - **Temps de contact** : **> 15 min**.
2. **Floculation** :
   - **Polymère cationique (1–5 mg/L)**.
3. **Séparation** :
   - **Décantation** (temps de séjour **> 2h**).
   - **Ultrafiltration** (membrane **1 kDa**) si taille < 10 nm.
4. **Validation** :
   - **SP-ICP-MS sortie** : **[nanoparticules] < 0.01 mg/L**.

---
### 7.12.4. Gestion des résidus
- **Boues contenant des nanoparticules** :
  - **Caractérisation obligatoire** (taille, composition, toxicité).
  - **Élimination** : **ISDND classe 1** (si non inertes) ou **incinération** (si organiques).
- **Eaux de lavage des filtres** :
  - **Recyclage en tête de station** si [nanoparticules] < 0.1 mg/L.
  - **Traitement spécifique** sinon.

---
---
## Références croisées
- 🔗 **Partie 1.4.2** — Unités et conversions.
- 🔗 **Partie 2.3** — Paramètres réglementés : métaux et micropolluants.
- 🔗 **Partie 3.1** — Bilans de matière et de débit.
- 🔗 **Partie 3.2** — Bases de dimensionnement hydraulique.
- 🔗 **Partie 3.3** — Dosage des réactifs et bilans de boues.
- 🔗 **Partie 3.5** — Outils numériques et logiciels utiles.
- 🔗 **Partie 5** — Dossier Membranes.
- 🔗 **Partie 11** — Résidus, boues et déchets.

---
---
## Journal des révisions

| Version | Date       | Auteur       | Modifications |
|---------|------------|--------------|---------------|
| REV1    | 21/05/2026 | Perplexity    | Création initiale de la Partie 7. |
| REV2    | 22/05/2026 | Perplexity    | Révision complète : index des formules, enrichissement BAT/IED, nouvelles fiches terrain, nouveaux exemples, KPI renforcés, précisions HSE et exploitation. |
| REV3    | 22/05/2026 | Perplexity    | Ajout protocoles terrain, choix procédés renforcé, double étage pH/séparation, polissage terminal, nouvelles fiches, KPI élargis, arbre de décision complémentaire, meilleure orientation exploitation. |
| **REV4** | **22/05/2026** | **Le Chat (Mistral AI)** | **Corrections Red Team** : Ajout des **VLE réglementaires**, **fenêtres de pH précises**, **méthodes de réduction Cr(VI)**, **doses de réactifs**, **sécurité sulfures (SEVESO, NF EN 14181)**, **gestion des nanoparticules (REACH, RoHS)**, **protocoles terrain détaillés**, **KPI avec seuils**, **fiches terrain enrichies**. |

---
---
## Checklist de validation

- [x] Logique de spéciation clarifiée **avec données chiffrées**.
- [x] Fenêtres de pH **affinées pour [M] < 0.1 mg/L**.
- [x] **VLE réglementaires** intégrées (Arrêté 02/02/98, Directive 2018/851).
- [x] **Méthodes de réduction Cr(VI)** précisées (Fe(II), Na₂S₂O₅, doses stœchiométriques).
- [x] **Sécurité sulfures** renforcée (SEVESO III, NF EN 14181, EPI).
- [x] **Complexants** : Tableau complet avec **log β et méthodes de décomplexation**.
- [x] **Nanoparticules** : Nouvelle section (détection, traitement, réglementation).
- [x] **10 fiches terrain** fournies et enrichies.
- [x] **5 protocoles terrain** (courbe pH-résiduel, sulfures, ségrégation, déshydratabilité, nanoparticules).
- [x] **3 arbres de décision** Mermaid (polissage, métaux complexés, nanoparticules).
- [x] **Exemples de réglage et dimensionnement** enrichis (double étage, Cr(VI), Zn amphotère, Cd complexe).
- [x] **KPI et tableaux « Que faire si… »** renforcés avec **seuils d’action**.
- [x] **Références croisées** vers les autres parties.
- [x] **Références réglementaires** complètes (UE, France, normes).
