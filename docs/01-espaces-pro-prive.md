# 01 — Organisation des espaces pro / privé

Tout part de `Config.BASE_DIR` (`<smart-computer>/.hermes_local`, `hermes_local/core/config.py`) :

```
<smart-computer>/.hermes_local/
├── cache/ia_cache.db            # cache SQLite (réponses + embeddings, clés SHA-256)
├── kb/vector_db/                # base de connaissances vectorielle (ChromaDB ou SQLite)
├── espace_pro/
│   ├── documents/
│   ├── notes/
│   └── projets/
├── espace_prive/
│   ├── notes/
│   ├── taches/taches.json       # gestionnaire de tâches (taches.py)
│   └── idees/
├── .master_key                  # clé maître Fernet (chmod 600, jamais commitée)
└── logs/
```

Les chemins sont définis dans `hermes_local/core/config.py` (`Config.PRO_DIR`, `Config.PRO_DOCS_DIR`, `Config.PRIVE_DIR`, `Config.PRIVE_TACHES_DIR`, ...) et surchargeables via la variable `BASE_DIR`.

## Espace professionnel

Cas d'usage : traduction et analyse de documents (contrats, rapports, présentations), recherche dans la base de connaissances.

```bash
# Traduction 100 % locale (cache -> Ollama -> Argos, jamais d'API)
python cli.py translate --fichier contrat.pdf --lang fr-en --sortie contrat_en.txt --local-only

# Analyse de document
python cli.py analyse --fichier rapport.pdf --sortie analyse.md

# Base de connaissances (une collection par espace possible)
python cli.py kb add --collection kb_pro contrat.pdf rapport.docx
python cli.py kb ask --collection kb_pro "Quelles sont les échéances du contrat ?"
```

Exemples scriptés : `examples/professionnel/traduction_document.py`, `examples/professionnel/analyser_document.py`.

## Espace privé

Cas d'usage : tâches, notes personnelles, données sensibles chiffrées.

```bash
# Tâches (JSON local dans espace_prive/taches/)
python cli.py taches add "Préparer la réunion" --priorite haute --echeance 2025-01-15 --tag travail
python cli.py taches list --statut a_faire
python cli.py taches extract --fichier compte_rendu.txt   # extraction IA locale
python cli.py taches export --sortie taches.md

# Notes
python cli.py notes --dossier ~/Notes --recherche "idée de projet"

# Chiffrement local (Fernet/AES) : indispensable pour les fichiers sensibles
python cli.py encrypt --fichier notes_privees.txt        # clé maître <smart-computer>/.hermes_local/.master_key
python cli.py decrypt --fichier notes_privees.txt.enc
```

Exemples scriptés : `examples/prive/organisateur_notes.py`, `examples/prive/gestionnaire_taches.py`.

## Séparation pro / privé dans la base de connaissances

`hermes_local/knowledge/knowledge_base.py` accepte une collection par espace (`--collection` côté CLI, paramètre `collection` côté Python) : `kb_pro` pour les documents professionnels, `kb_prive` pour les documents personnels sensibles. Le backend est ChromaDB si installé, sinon un vector store SQLite maison (`SQLiteVectorStore`), persistant dans `Config.VECTOR_DB_DIR`.

## Ce qui protège l'espace privé

- `hermes_local/securite/crypto.py` (`LocalCrypto`) : chiffrement Fernet ; la clé maître est résolue dans l'ordre : argument → variable `HERMES_MASTER_KEY` → fichier `<smart-computer>/.hermes_local/.master_key` (créé automatiquement, chmod 600). Alternative par mot de passe (PBKDF2-HMAC-SHA256).
- `.gitignore` exclut `.hermes_local/`, `*.key`, `config_local.py`, `.env` : aucune donnée privée ni secret ne peut être commité par accident.
