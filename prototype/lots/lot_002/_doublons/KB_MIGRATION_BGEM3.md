# Migration bge-m3 — état et décision

**Date** : 2026-11-11
**Statut** : **EN PAUSE** — en attente de validation de la structure cible

---

## Pourquoi cette migration

Benchmark mesuré sur 138 questions **françaises** visant un corpus **anglais**
(`kb_golden_dataset.json`, généré le 11/11) :

| Configuration | Hit Rate @5 | MRR | Temps/requête |
|---|---|---|---|
| Embedding ChromaDB par défaut (384d) | **10,9 %** | 0,082 | ~15 ms |
| `paraphrase-multilingual-MiniLM-L12-v2` (384d) | **5,0 %** | 0,050 | ~1,5 s |
| MiniLM + cross-encoder `bge-reranker-base` | **5,0 %** | 0,050 | ~20 s |
| **bge-m3 (1024d, Ollama)** | **77,5 %** | **0,652** | ~0,3 s |

**Conclusions :**

1. bge-m3 est **15× plus précis** que l'existant sur le cross-lingue.
2. Le **cross-encoder ne sert à rien** ici : il ne peut réordonner que ce que
   le retrieval lui donne. Si le bon chunk n'est pas dans le top 20, il reste
   absent. Coût : +20 s par requête pour un gain nul.
3. Après migration, `query_kb.py` peut désactiver le re-ranking.

---

## Structure cible (à valider)

Depuis l'introduction de `kb_router.py`, le pipeline route chaque document :

```
scope == 'pro' ET category hors {confidentiel, interne, client, rh, finance, test}
    -> kb_public
tout le reste (défaut prudent)
    -> kb_prive
```

Collections actuelles dans `kb/vector_db/` :

| Collection | Chunks | Documents | Rôle |
|---|---|---|---|
| `kb_public` | **124 836** | 90 | Corpus pro (manuels, guides, normes) |
| `kb_prive` | **201** | 2 | Documents client (Excel BAE, Refresco) |
| `kb_technique` | 123 390 | 90 | **Ancienne collection — obsolète, à archiver** |
| `kb_public_bgem3` | 0 | — | Cible migration public |
| `kb_prive_bgem3` | 0 | — | Cible migration privé |

Sauvegarde : `kb/vector_db.bak_20261111` (153 193 chunks, état avant routage).

---

## Ce qui a été fait

### Scripts créés

| Script | Rôle |
|---|---|
| `eval_embed_compare.py` | Benchmark comparatif de deux embeddings (golden dataset, Hit Rate, MRR) |
| `kb_migrate_bgem3.py` | Migration bge-m3 avec checkpoint, reprise, pause CPU |
| `kb_clean_chunks.py` | Nettoyage des titres parasites dans les JSON parsés |
| `kb_rebuild_index.py` | Reconstruction complète depuis les JSON |
| `kb_gros_ingest.py` | Ingestion des gros PDF par tranches de pages |
| `kb_worker.py` | Worker d'ingestion avec verrou anti-concurrence |

### Datasets et rapports

| Fichier | Contenu |
|---|---|
| `kb_golden_dataset.json` | 168 questions (138 générées FR←EN + 30 métier) |
| `kb_eval_compare_report.json` | Résultats du benchmark comparatif |
| `kb_migrate_state.json` | Checkpoint de migration (5 035 chunks faits) |
| `kb_migrate_log.jsonl` | Journal de migration |

### Nettoyage des JSON

Deux passes appliquées sur `kb/parsed_json/` :

1. **Passe 1** — préfixes `[Section: ...]` avec titres parasites
   (`∗ ∫ ( ) 1 0 (9-26)`, `A`, `W`, `∑`…) → 34 122 chunks nettoyés
2. **Passe 2** (`--corps`) — lignes de bruit en tête du corps → 6 052 chunks

Résultat : bruit en première ligne passé de **4,5 % à 0,56 %**.
Sauvegarde d'avant nettoyage : `10_archive/kb_parsed_json_avant_nettoyage_20261110/`.

---

## Pourquoi c'est en pause

**Débit réel mesuré** : 38 chunks/min sur du contenu varié (test sur 25 chunks
réels de 747 caractères en moyenne). Les tests plus rapides (128 chunks/min)
étaient faussés par la déduplication d'Ollama sur des textes identiques.

| Périmètre | Chunks | Durée |
|---|---|---|
| `kb_public` seul | 124 836 | **~55 h** |
| `kb_public` + `kb_prive` | 125 037 | **~55 h** |
| Migration partielle (6 manuels) | 87 472 | ~38 h |

Lancer 55–120 h de calcul avant d'avoir figé la structure cible serait un
gaspillage : si le découpage des collections change, tout est à refaire.

---

## Ce qu'il reste à trancher

1. **`kb_technique`** : obsolète, doublon de `kb_public`. À archiver une fois
   `kb_public` validée en production.
2. **Périmètre de migration** : tout `kb_public` + `kb_prive`, ou seulement les
   6 manuels de référence d'abord ?
3. **Re-ranking** : le désactiver après migration (gain de 20 s/requête).
4. **Chunking** : `max_chars` actuel à 800. À réévaluer ? Des chunks plus gros
   réduiraient le nombre total et donc la durée de migration.
5. **Ollama quantifié** : `bge-m3` en F16 pèse 1,2 Go. Un modèle Q8 serait
   ~2× plus rapide, avec une perte de qualité à mesurer.

---

## Reprise

```bash
# vérifier l'état
python C:/Users/antho/iCloudDrive/ia/kb_migrate_bgem3.py --status

# reprendre (le checkpoint évite de refaire le travail)
python C:/Users/antho/iCloudDrive/ia/kb_migrate_bgem3.py

# contrôler le résultat
python C:/Users/antho/iCloudDrive/ia/kb_migrate_bgem3.py --verify
```

Le script est idempotent : relancer ne refait jamais un chunk déjà encodé.
