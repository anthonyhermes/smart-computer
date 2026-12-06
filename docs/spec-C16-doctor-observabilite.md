# Spécification technique — C16 : `hermes doctor` et observabilité

Chantier C16 du [plan de développement](plan-developpement.md) (Lot 2).

## 1. `hermes doctor`

Commande de diagnostic complète, deux sorties : lisible et `--json`.

Vérifications : Ollama disponible + modèles requis (`Config.OLLAMA_MODELS_REQUIRED`) ; ChromaDB/Argos/OCR optionnels ; lisibilité et permissions de `.master_key` (chmod 600) et `.api_token` ; port 11435 libre ; espace disque ; intégrité du dernier backup (`backup --verify` en lecture) ; cohérence de la politique de cache (`HERMES_CACHE_POLICY`) ; compteur d'appels API externes du jour (alerte si > 0 en mode local-only).

Fichiers : nouveau `hermes_local/systeme/doctor.py` + sous-commande `cli.py doctor [--json]`.

## 2. Journaux structurés

Champs par événement : commande, espace, source du modèle (cache/ollama/mistral), durée, taille du contexte, décision de tri, erreur, version du modèle, `session_id`, `trace_id` propagé CLI → cache → Ollama → serveur loopback. Format JSONL dans `logs/`.

## 3. Dashboard de santé

`espaces/dashboard.py` : état Ollama, modèles, tailles cache/KB, échecs d'ingestion, tâches planifiées, disque, alertes saturation, **taux de hit du cache**, latences par source, appels API externes du jour (déjà amorcé en C2).

## 4. Métriques et audit

- `GET /metrics` (format Prometheus) sur le serveur loopback, token Bearer obligatoire comme `/api/*`.
- Journal d'audit résistant : chaînage de hachages (hash chaîné des entrées) pour tri, accès vault, restauration, exécution sandbox, bascule API Mistral. Protection des clés + **copie d'audit séparée** (répertoire distinct du stockage principal) — la détection ne remplace pas la prévention.

## 5. Traçabilité RAG

Chaque réponse `ask` peut produire la liste des chunks utilisés : document, chemin, page, passage, date d'ingestion, score (fond pour C14).

## 6. Scénarios de tests

- doctor sur environnement sain → tout OK ; avec clé en 644 → alerte ; Ollama absent → avertissement non bloquant.
- /metrics refuse sans token ; répond avec token.
- journal d'audit : modification d'une entrée ancienne détectée par rupture de chaîne.

## 7. Critères d'acceptation

`doctor --json` exploitable par script ; 0 secret dans les logs ; /metrics 401 sans token ; tests doctor/server existants non régressés.
