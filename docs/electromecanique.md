# Électromécanique (C26 — lot 9)

Calculs déterministes 100 % local (bibliothèque standard uniquement, aucun appel LLM)
pour les machines tournantes : pompes et ventilateurs centrifuges, réducteurs,
moteurs asynchrone triphasés et accouplements.

- Module métier : `hermes_local/espaces/electromecanique.py`
- CLI : `hermes_local/cli_electromecanique.py` (commande `electromec`, câblée dans `cli.py` à l'intégration via `register(sub)`)
- Skills : `hermes_local/espaces/electromecanique_skills.py` (`SKILLS_ELECTROMECANIQUE`, enregistrés dans le registre global à l'intégration)
- Tests : `tests/test_electromecanique.py`

## Unités (explicites dans chaque signature)

| Grandeur | Unité |
|---|---|
| Débit pompe / ventilateur | m3/h |
| Hauteur manométrique, NPSH, pertes de charge | m (mCE) |
| Pression ventilateur | Pa |
| Puissance | kW |
| Couple | N.m |
| Vitesse de rotation | tr/min |
| Tension / courant | V / A |
| Section de câble | mm2 |
| Diamètre de roue / arbre | mm |

## Formules implémentées

- **Pompe** : `P_hyd = ρ·g·Q·H / 3600 / 1000` (kW, g = 9.81 m/s2) ;
  `P_arbre = P_hyd / η_pompe` ; moteur choisi dans la gamme normalisée IEC
  (0.75, 1.1, 1.5, 2.2, 3, 4, 5.5, 7.5, 11, 15, 18.5, 22, 30, 37, 45, 55, 75, 90, 110… kW)
  au-dessus de `max(P_arbre, P_hyd·(1 + marge/100))` (marge par défaut 15 %).
- **NPSH disponible** (aspiration) : `NPSH_d = patm − z_aspiration − pertes − pvapeur` (mCE) ;
  marge `NPSH_d − NPSH_r`, OK si ≥ marge de sécurité (0.5 m par défaut, anti-cavitation).
- **Point de fonctionnement** : intersection de la courbe pompe `H_p(Q)` (linéaire par
  morceaux sur les points fournis) et de la courbe réseau `H_r(Q) = H0 + k·Q²`, par
  balayage du signe puis dichotomie (déterministe).
- **Lois de similitude** (centrifuges) : à diamètre constant, `Q∝N`, `H∝N²`, `P∝N³` ;
  à vitesse constante, `Q∝D`, `H∝D²`, `P∝D³` (approximations usuelles).
- **Ventilateur** : `P_arbre = Q·Δp_totale / 3.6e6 / η` (kW, Q en m3/h, Δp en Pa).
- **Réducteur** : `i = N_in/N_out` ; `C_sortie = C_in · i · η` ; `P_sortie = C_sortie · ω_out`.
- **Moteur triphasé** : `I_n = P / (√3·U·η·cosφ)` ; démarrage direct `I_d ≈ 5 à 7 × I_n` ;
  étoile-triangle divise le courant de démarrage par 3 (mode retenu selon la limite
  réseau : direct si `7·I_n ≤ limite`, étoile-triangle si `7·I_n/3 ≤ limite`, sinon
  démarreur progressif). Section de câble indicative par chute de tension :
  `S = √3·ρ·L·I / ΔU` (cuivre ρ = 0.0225 Ω·mm²/m à 70 °C), section normalisée retenue.
- **Accouplement** : `C_transmissible = C_moteur × facteur_service` (1.5 par défaut) ;
  désalignement max indicatif (radial en mm / angulaire en mrad) selon le diamètre d'arbre.

## Usage CLI

```
hermes electromec pompe --debit 100 --hmt 50 --rendement 0.7 [--marge 15] [--json]
hermes electromec npsh --patm 10.33 --aspiration 2 --pertes 1 --pvapeur 0.24 --npsh-requis 3.5 [--json]
hermes electromec point-fonctionnement --courbe-pompe "0:40,100:30" --h0 10 --k 0.004 [--json]
hermes electromec similitude --q1 100 --h1 50 --p1 13.625 --n1 1450 --n2 2900 [--json]
hermes electromec similitude --q1 100 --h1 50 --p1 13.625 --d1 200 --d2 100 [--json]
hermes electromec ventilateur --debit 10000 --pression 1500 --rendement 0.65 [--json]
hermes electromec reducteur --n-in 1500 --n-out 75 --couple-in 50 --rendement 0.95 [--json]
hermes electromec moteur --puissance 15 --tension 400 --rendement 0.9 --cos-phi 0.85 \
    [--limite-demarrage 150] [--longueur 100] [--json]
hermes electromec accouplement --couple-moteur 50 [--facteur-service 1.5] \
    [--diametre-arbre 50 --type-desalignement radial] [--json]
```

Exemple de référence : 100 m3/h sous 50 m → P_hyd = 13.625 kW ; à η = 0.7,
P_arbre = 19.46 kW → moteur normalisé **22 kW**.

## Niveaux de confiance des skills

- **Niveau 1** (formules exactes) : `electromec_pompe_puissance`, `electromec_npsh`,
  `electromec_similitude`, `electromec_reducteur`, `electromec_ventilateur`.
- **Niveau 3** (choix à valider par l'utilisateur) : `electromec_point_fonctionnement`
  (courbe pompe simplifiée), `electromec_moteur` (marge/démarrage), `electromec_accouplement`.

## Limites

- Pompes et ventilateurs **centrifuges uniquement** ; courbes simplifiées (linéaire par
  morceaux côté pompe, quadratique côté réseau) — pas de rendement variable avec le débit.
- Lois de similitude : approximations usuelles (rendements supposés constants).
- Moteur : modèle à rendement et cos φ constants ; plage de démarrage 5–7 × I_n indicative.
- Section de câble : calcul indicatif par chute de tension uniquement (le dimensionnement
  complet — intensité admissible, mode de pose, protection — relève du domaine électricité).
- Désalignement d'accouplement : valeurs usuelles indicatives, à valider selon le
  constructeur et la taille d'accouplement.
- Aucun appel réseau ni LLM : tous les calculs sont reproductibles localement.
