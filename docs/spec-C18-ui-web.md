# Spécification technique — C18 : interface web locale unifiée

Chantier C18 du [plan de développement](plan-developpement.md) (Lot 5).

## 1. Mesures

`hermes_local/ui/app.py` (Streamlit, extra `ui` déjà déclaré) servie en loopback via le serveur existant : recherche unifiée, historique des sessions, visualisation des sources RAG (C14), gestion des tâches planifiées, gestion des skills, validations en attente (sas `tri/attente/validation/`).

Onboarding « 5 minutes » + documentation non technique (premiers pas, sécurité, sauvegarde, restauration, dépannage) dans `docs/`.

## 2. Garde-fous

Mêmes règles que `interfaces/server.py` : 127.0.0.1 uniquement, token obligatoire, pas de CORS, écritures désactivées par défaut.

## 3. Critères d'acceptation

Toutes les fonctions critiques accessibles sans CLI ; 0 régression des tests `test_ui_smoke.py` / `test_server.py`.
