# Spécification technique — C12 : orchestrateur central

Chantier C12 du [plan de développement](plan-developpement.md) (Lot 5, dépend de C7/C8/C13/C14).

## 1. Architecture

`hermes_local/core/orchestrateur.py`, hybride : l'IA comprend et organise, le Python calcule et exécute. Cinq composants : **planificateur** (décompose la demande), **routeur** (sélectionne les compétences), **exécuteur** (lance les fonctions autorisées — C3 s'applique ici), **vérificateur** (contrôle les résultats), **superviseur** (erreurs + validations humaines).

## 2. Trois niveaux d'autonomie

1. **Autonome** : recherche dans les documents autorisés, calculs, analyse, synthèses.
2. **Supervisé** : création/modification de documents, classement, mise à jour de projets — avec contrôle.
3. **Validation obligatoire** : suppression, envoi externe, API externe, modification de config sécurité, code non approuvé.

Chaque action : historique, résultat vérifiable, fonction d'annulation quand c'est possible.

## 3. Critères d'acceptation

≥ 90 % de tâches complètes réussies sur un jeu de missions fixes ; **0 action sensible sans validation** ; annulation testée.
