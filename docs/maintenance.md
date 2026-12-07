# Maintenance industrielle (C25, GMAO) — lot 9

Calculs déterministes **100 % local** (stdlib uniquement, aucun appel LLM dans les
calculs métier) pour la maintenance industrielle et la GMAO :

- `hermes_local/espaces/maintenance.py` — moteur de calculs ;
- `hermes_local/cli_maintenance.py` — commandes CLI `maintenance ...` (câblage dans
  `cli.py` fait à l'intégration) ;
- `hermes_local/espaces/maintenance_skills.py` — définitions `SKILLS_MAINTENANCE`
  (niveaux de confiance 1-3, enregistrées dans le registre global à l'intégration) ;
- `tests/test_maintenance.py` — tests (valeurs connues).

Compatibilité : Python 3.12+. Toutes les unités sont explicites dans les signatures.

## Fonctions du moteur

| Fonction | Rôle | Unités en entrée |
|---|---|---|
| `mtbf_mttr(temps_fonctionnement_h, nb_pannes, temps_reparation_total_h)` | MTBF (h), MTTR (h), disponibilité (%) = MTBF/(MTBF+MTTR)×100 | h, entier, h |
| `weibull(beta, eta_h, t_h)` | f(t) (1/h), F(t) = 1−e^(−(t/η)^β), R(t) = e^(−(t/η)^β), MTTF = η·Γ(1+1/β) (h) | sans unité, h, h |
| `remplacement_preventif_optimal(cout_panne_eur, cout_preventif_eur, beta, eta_h, horizon_h)` | âge optimal de remplacement préventif (h) et coût moyen (EUR/h) | EUR, EUR, -, h, h |
| `vibration(classe_machine, vitesse_mm_s_rms)` | zone A/B/C/D + conduite à tenir (ISO 10816-1, classes I-IV) | str, mm/s RMS |
| `lubrification_roulement(diametre_alésage_mm, largeur_mm, vitesse_tr_min, graisse="lgmt2")` | quantité Q (g) = D×B×0.005, intervalle de relubrification (h) | mm, mm, tr/min |
| `plan_preventif(equipement, composants)` | échéances triées (h) + prochaine échéance | str, liste de dicts |
| `structure_gmao(equipement_id)` | champs d'un ordre de travail (OT) | str |

### Remplacement préventif optimal

Modèle de renouvellement : coût moyen par heure
`C(T) = [C_preventif·R(T) + C_panne·F(T)] / M(T)` avec `M(T) = ∫₀ᵀ R(t) dt`.
Recherche déterministe : grille de 4000 points sur (0, horizon] (intégrale cumulée
par Simpson) puis raffinement local de 400 points. Si `cout_preventif ≥ cout_panne`
ou si β = 1 (taux de panne constant), l'optimum vaut `horizon_h` : le préventif
n'apporte aucun gain.

### Vibrations (ISO 10816-1)

Seuils de vitesse efficace (mm/s RMS) : classe I 0.71/1.8/4.5, II 1.12/2.8/7.1,
III 1.8/4.5/11.2, IV 2.8/7.1/18.0 (limites A/B, B/C, C/D). Zone A : v < A/B ;
B : A/B ≤ v < B/C ; C : B/C ≤ v < C/D ; D : v ≥ C/D. Conduite à tenir : A = rien,
B = surveillance, C = intervention planifiée à court terme, D = arrêt immédiat.

### Relubrification

Q (g) = D (mm) × B (mm) × 0.005 — ex. roulement 6208 (D = 80 mm, B = 18 mm) :
**7.2 g**. Intervalle indicatif selon la vitesse : < 500 tr/min → 16000 h,
< 1000 → 12000 h, < 1500 → 10000 h, < 2000 → 8000 h, < 3000 → 6000 h,
< 4000 → 4000 h, < 5000 → 3000 h, ≥ 5000 → 2000 h.

## Usage CLI

Le module s'importe sans erreur sans être câblé dans `cli.py`
(`python -c "import hermes_local.cli_maintenance"`) ; à l'intégration,
`cli.py` appelle `cli_maintenance.register(sub)`.

```
hermes maintenance mtbf --fonctionnement 1000 --pannes 5 --reparation 20 [--json]
hermes maintenance weibull --beta 2 --eta 1000 --t 1000 [--json]
hermes maintenance preventif --cout-panne 10000 --cout-preventif 1000 --beta 2.5 --eta 2000 --horizon 5000 [--json]
hermes maintenance vibration --classe II --vitesse 4.5 [--json]
hermes maintenance lubrification --diametre 80 --largeur 18 --vitesse 3000 [--graisse lgmt2] [--json]
hermes maintenance plan --equipement P-01 --composants '[{"nom":"roulement","duree_vie_h":8000,"intervalle_h":2000,"action":"remplacer"}]' [--json]
hermes maintenance gmao --equipement-id MOT-42 [--json]
```

Exemples de résultats : `mtbf` → MTBF 200 h, MTTR 4 h, dispo 98.0392 % ;
`weibull --beta 2 --eta 1000 --t 1000` → F(1000) = 1−e⁻¹ ≈ 0.632 ;
`vibration --classe II --vitesse 4.5` → zone C ; `lubrification` 6208 → 7.2 g.

## Niveaux de confiance des skills

- **Niveau 1** (formules exactes / bilans) : `maintenance_mtbf`,
  `maintenance_lubrification`, `maintenance_plan_preventif`, `maintenance_structure_gmao` ;
- **Niveau 2** (seuils ISO et modèle statistique à paramètres estimés) :
  `maintenance_vibration`, `maintenance_weibull` ;
- **Niveau 3** (modèle de décision préliminaire, non calé sur site) :
  `maintenance_preventif_optimal`.

## Limites

- **Weibull simplifié** à 2 paramètres (β, η supposés connus/estimés hors module) ;
  pas d'estimation de paramètres à partir de données, pas d'intervalle de confiance.
- **Seuils ISO 10816-1 indicatifs** : la norme distingue aussi les groupes de
  machines (ISO 10816-3) et les directions de mesure ; les seuils réels dépendent
  du palier (rigide/souple), de la direction et du point de mesure.
- **Remplacement préventif** : suppose un renouvellement parfait (as-good-as-new),
  des coûts constants et un horizon infini tronqué à `horizon_h` ; le coût moyen
  est une moyenne de renouvellement, pas une prévision de trésorerie.
- **Intervalles de relubrification indicatifs** (table par paliers de vitesse) ;
  les abaques constructeurs (facteur vitesse × diamètre moyen) peuvent différer.
- **Plan préventif** : échéances en heures de fonctionnement (compteur horaire
  requis côté GMAO) ; ne gère pas les dépendances entre composants ni les ressources.
- La **structure GMAO** est un schéma de champs, pas un stockage : la persistance
  des OT relève de la GMAO hôte.
