# Spécification technique — C14 : qualité et évaluation du RAG

Chantier C14 du [plan de développement](plan-developpement.md) (Lot 4).

## 1. Mesures

1. **Chunking sémantique** : découpage par titres/sections en complément des chunks fixes de 800 car. (`knowledge/knowledge_base.py::chunk_text`).
2. **Recherche hybride** : BM25 + vectorielle + reranking local.
3. **Citations** : chaque réponse `ask` peut lister document, chemin, page, passage, date d'ingestion, score de récupération.
4. **Évaluation continue** : jeu fixe de questions/réponses attendues (`tests/golden_*`) ; benchmarks de régression sur chunking, modèles, paramètres de récupération, reranking, précision et rappel.

## 2. Critères d'acceptation

Rappel/précision mesurés sur le jeu fixe et non régressés ; 100 % des réponses `ask` citables.
