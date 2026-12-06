# Spécifications techniques — C10 skills formalisés, C11 ADR

Chantiers du [plan de développement](plan-developpement.md) (Lots 3-4).

## C10 — Formalisation des skills (Lot 4, signature en Lot 6)

Interface stable par skill : manifeste YAML (nom, version, entrypoint, permissions déclarées, entrées/sorties typées), tests obligatoires, versionnage, registre à écriture contrôlée (`espaces/skills.py` + `registry.py`), commandes `hermes skill pack` / `hermes skill verify`. Phase ultérieure (Lot 6) : signature Ed25519, clé publique dans le dépôt, privée chez le mainteneur, dépôt `hermes-skills` séparé. Le fonctionnement 100 % local est conservé.

## C11 — ADR (Lot 3)

`docs/adr/` : décisions structurantes documentées (ChromaDB vs SQLiteVectorStore, Fernet vs libsodium, architecture 4 couches, containment total, mécanismes de cache, fournisseurs IA, C1 vs SQLCipher). Objectif : éviter les régressions et faciliter les contributions tierces.
