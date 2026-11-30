# Évaluation des sorties IA

Grille de jugement pour les résultats produits par un modèle IA
(ici, principalement le pipeline de traduction).

## Métriques de base

| Métrique | Description | Bonus / ristourne |
|---|---|---|
| Fidélité | Le résultat ne s'écarte-t-il pas des sources ? | +1 si exact, -1 si hallucination |
| Pertinence | Le résultat répond-il à la demande ? | +1 à +3 |
| Clarté | Style, lisibilité, cohérence | +1 à +2 |
| Sécurité | Pas de données sensibles exposées ? | -1 si fuite |
| Vitesse | Temps de traitement | pas de bonus, seulement suivi |

## Décision

- **12 à 15** : accepté, peut être publié.
- **9 à 11** : correct mais imparfait, révision recommandée.
- **≤ 8** : rejeter / corriger manuellement.

## Usage du registre

Chaque résultat évalué est enregistré dans `registry/`. Un fichier JSON est produit par exécution, plus un JSONL mensuel (`registry/<YYYY-MM>_registry.jsonl`).
