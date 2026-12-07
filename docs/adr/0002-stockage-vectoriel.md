# ADR-0002 — ChromaDB avec fallback SQLiteVectorStore

Statut : accepté. Date : v0.6.

## Contexte
Le RAG a besoin d'un stockage vectoriel persistant ; ChromaDB est optionnel.

## Décision
ChromaDB (`PersistentClient`) si installé, sinon `SQLiteVectorStore` maison (fallback automatique). Les deux backends sont testés en parité (C15).

## Conséquences
Ne jamais supposer ChromaDB présent ; le fallback SQLite doit rester testé en CI même avec ChromaDB installé.
