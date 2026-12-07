# ADR-0001 — Architecture en quatre couches

Statut : accepté. Date : v0.6.

## Contexte
Hermes Local superpose points d'entrée (CLI, API loopback, complément Office), espaces pro/privé, moteur IA à fallback et stockage/sécurité.

## Décision
Architecture figée en quatre couches : **points d'entrée → espaces → moteur IA (cache → Ollama → API opt-in) → stockage & sécurité**, avec containment total dans `<smart-computer>` (v0.6.1).

## Conséquences
Toute évolution respecte la séparation ; aucun composant ne traverse les couches sans interface explicite.
