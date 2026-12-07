# Évaluation de la qualité du RAG (lot 8b / C14)

Ce document décrit le **reranking local** appliqué au chemin `ask` et le **jeu
d'évaluation fixe** qui mesure la qualité de récupération (retrieval) de la base
de connaissances, de façon déterministe et hors-ligne (aucun appel LLM).

## 1. Reranking local (`rerank_local`)

`hermes_local/knowledge/recherche.py` expose :

```python
rerank_local(query, candidats, top_k=5, alpha=0.6, beta=0.4)
```

Pour chaque candidat (un chunk avec son `score` vectoriel et son `text`) :

```
score_rerank = alpha * (score / max(scores du pool)) + beta * score_mots_cles(query, texte)
```

- le score vectoriel est normalisé par le maximum du pool (scores négatifs ramenés à 0) ;
- le score lexical `score_mots_cles` (chevauchement de racines de 5 caractères) est déjà borné dans [0, 1] ;
- les poids sont renormalisés si `alpha + beta != 1` ; valeurs par défaut `RERANK_ALPHA = 0.6`, `RERANK_BETA = 0.4` ;
- tri **stable** par `score_rerank` décroissant (à égalité, l'ordre d'entrée est conservé), puis **troncature à `top_k`** ;
- aucun modèle externe : pas de cross-encoder, pas de réseau — 100 % local et déterministe ;
- les dictionnaires d'entrée ne sont pas modifiés ; les copies retournées ajoutent `score_rerank` (combiné) et `score_lexical`, `score` reste le score brut.

### Où il est appliqué

Le rerank est appliqué **avant la troncature au top-k final** sur les chemins
suivants (`hermes_local/knowledge/knowledge_base.py`) :

- `KnowledgeBase.search(query, top_k)` : le pool de candidats est d'abord élargi
  à `max(3 * top_k, 10)`, puis reranké, puis tronqué à `top_k`. C'est le chemin
  utilisé par `ask()` et `ask_avec_sources()`. `search(..., rerank=False)`
  restaure le comportement historique (pur vectoriel).
- `KnowledgeBase.search_hybride(query, top_k, alpha)` : fusion BM25 + vectoriel
  sur tous les chunks (clé par `chunk_id`), pool élargi, puis `rerank_local`
  avant la troncature finale.

Les résultats restent triés par `score_rerank` décroissant ; `ask_avec_sources`
expose désormais aussi `score_rerank` dans chaque source citée.

## 2. Jeu d'évaluation fixe

- **Corpus fixture** : `tests/fixtures/eval_rag.json` — 6 petits documents
  markdown (bail commercial, recette, sécurité, assurance auto, voyage,
  planning projet), 4 sections chacun. Ingéré avec `chunking="semantique"` et
  des `doc_id` explicites : 24 chunks au total, identifiés `doc_id:0..3`.
- **Questions** : 10 requêtes en français, chacune avec le `doc_id` / la
  `source` attendue et la liste des `chunks_attendus` (les 4 chunks du document
  concerné).
- **Déterminisme** : aucun LLM, aucune graine aléatoire. L'embedding de test
  est un sac de mots haché par sha256 (128 buckets + racines de 5 caractères,
  voir `_embed_eval` dans `tests/test_rag_eval.py`) — la construction par
  hachage tient lieu de seed fixe. Backend `sqlite` forcé, tri stable : le
  résultat est identique à chaque exécution, sur toute plateforme.

## 3. Métriques

Pour chaque question, sur les `chunk_id` retournés dans le top-k :

- **précision@k** = |top-k ∩ attendus| / k (moyenne sur les 10 questions) ;
- **rappel@k** = |top-k ∩ attendus| / |attendus| (moyenne sur les 10 questions).

k = 3 et k = 5, calculés sur le chemin `ask` (`search` reranké) et sur la
recherche hybride (`search_hybride`).

## 4. Seuils assertés (tests)

| Métrique | Seuil asserté | Référence mesurée (jeu fixe) |
|---|---|---|
| précision@3 (`search`) | >= 0.80 | **1.00** |
| rappel@3 (`search`) | >= 0.70 | **0.75** |
| précision@5 (`search`) | >= 0.60 | **0.74** |
| rappel@5 (`search`) | >= 0.80 | **0.925** |
| précision@5 (`search_hybride`) | >= 0.60 | **0.76** |
| rappel@5 (`search_hybride`) | >= 0.80 | **0.95** |

Le test assert aussi que chaque question retrouve au moins 2 chunks attendus
dans son top-5, et que le rerank ne dégrade pas le classement purement vectoriel
sur ce jeu (`rerank=False`) : précision@5 et rappel@5 rerankés >= non rerankés.

## 5. Comment rejouer

```bash
python -m pytest tests/test_rag_eval.py -q
```

Tests associés (unitaires du rerank, chemin ask, non-régression) : le même
fichier couvre `rerank_local` (déterminisme, non-mutation des entrées,
troncature, promotion lexicale, poids `alpha=1, beta=0`) et vérifie que
`KnowledgeBase.search` applique bien le rerank **avant** de tronquer au `top_k`.

## 6. Résultats de référence et limites

Résultats de référence (jeu fixe, embedding haché 128-dim, backend sqlite) :
`search` reranké P@3=1.00, R@3=0.75, P@5=0.74, R@5=0.925 ;
`search_hybride` P@5=0.76, R@5=0.95. Sans rerank (pur vectoriel) sur le même
jeu : P@5=0.72, R@5=0.90 — le rerank lexical améliore le haut du classement
(P@3) et le rappel.

Limites :

- le jeu fixe mesure la **récupération**, pas la qualité de la réponse générée
  (pas de LLM dans la boucle) ;
- l'embedding de test est un hachage de mots, plus bruyant qu'un vrai modèle
  (bge-m3) : les seuils sont calibrés sur ce biais, ce qui rend le test
  **plus sévère** qu'en production vectorielle réelle ;
- 10 questions sur 6 documents : un signal de régression, pas une mesure
  statistique absolue. Pour un corpus réel plus large, rejouer le même script
  de métriques sur un échantillon annoté.
