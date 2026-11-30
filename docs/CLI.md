# Référence CLI — générée automatiquement

> Ne pas éditer à la main : régénérer avec `.venv/Scripts/python.exe scripts/gen_cli_doc.py`

## `hermes (racine)`

Hermes Local - CLI unifiée (IA locale, connaissance, tâches, chiffrement)

- `--version` : show program's version number and exit
- `--quiet, -q` : Logs en ERROR uniquement
- `--verbose, -v` : Logs en DEBUG (global)
- `--no-color` : Désactiver la couleur (équivalent NO_COLOR=1 ; la CLI n'émet de toute façon pas d'ANSI)

## `hermes doctor`

hermes doctor

- `--no-live` : Pas d'appels système externes

## `hermes lint-md`

hermes lint-md

- `--fichier` :

## `hermes status`

hermes status

- `--check` : Mode monitoring : exit code 1 si Ollama indisponible (ou cache absent), 0 sinon

## `hermes maintenance`

hermes maintenance

- `--purge-cache` : Supprimer les entrées de cache plus anciennes que --ttl-jours
- `--ttl-jours` : TTL de purge du cache en jours (défaut 30, env HERMES_CACHE_TTL_JOURS)
- `--vacuum` : VACUUM de la base de cache (après purge)
- `--rebuild-registre` : Normaliser le registre de tri (indexes.json, ancien format liste -> dict)
- `--json` :

## `hermes ressources`

hermes ressources

- `--json` :

## `hermes ressources modele`

hermes ressources modele

- `--json` :
- `--tache` : Routage par tâche (ex. resume, ner, classification) : modèle léger si machine modeste
- `--draft` : Affiche aussi le modèle draft (décodage spéculatif, Modelfile DRAFT) pour le modèle conseillé

## `hermes ressources bench`

hermes ressources bench

- `--json` :
- `--runs` : Nombre de runs par modèle (défaut : 3)
- `--si-perime` : N'exécute que si le cache a plus de 7.0 j (défaut) ou est absent

## `hermes ressources catalogue`

hermes ressources catalogue

- `--actualiser` :
- `--renouveler` :
- `--json` :

## `hermes ressources surveiller`

hermes ressources surveiller

- `--frequence` :
- `--db` :

## `hermes init`

hermes init

- `--dry-run` : Afficher sans rien créer

## `hermes espaces`

hermes espaces

- `--json` :

## `hermes classer`

hermes classer

- `fichiers` : Fichiers à classer (contenu extrait)
- `--regles` : Afficher les règles actives (défaut + ~/.hermes_local/regles_classement.json) et quitter
- `--no-ia` : Mots-clés uniquement (pas d'appel au modèle)
- `--json` :

## `hermes tri`

hermes tri

## `hermes tri stats`

hermes tri stats

- `--json` :
- `--depuis` : Ne compter que les entrées à partir de AAAA-MM-JJ
- `--par-semaine` : Ajouter la répartition par semaine ISO à la sortie
- `--export` : Exporter aussi le détail par jour en CSV (date;nb)

## `hermes tri analyser`

hermes tri analyser

- `fichiers` : Fichiers à analyser (contenu extrait)
- `--no-ia` : Mots-clés uniquement (pas d'appel au modèle)
- `--json` :

## `hermes tri traiter`

hermes tri traiter

- `--dossier` : Dossier à traiter (défaut: ~/.hermes_local/tri/input)
- `--dry-run` : Analyser et afficher sans rien déplacer
- `--no-index` : Ne pas indexer dans la KB
- `--no-ia` : Mots-clés uniquement
- `--delai-stabilite` : Délai de stabilité (s) avant hash d'un fichier — défaut HERMES_TRI_FICHIER_STABLE_S=1.0 ; 0 si le dossier est un drop terminé (économise 1 s de sommeil par fichier sur les gros lots)
- `--ocr-workers` : Workers OCR parallèles pour ce run (défaut: env HERMES_OCR_WORKERS=1)
- `--max` : Ne traiter que N fichiers ce run (arrêt propre, reprise au suivant)
- `--skip-ocr` : Classer sur le nom de fichier seul (aucune lecture de contenu/OCR)
- `--json` :

## `hermes tri attente`

hermes tri attente

- `--ttl-jours` : TTL du sas en jours (défaut: Config.TRI_ATTENTE_TTL_JOURS = 30) pour les alertes
- `--tri` : Trier la liste (score = meilleur score candidat, age/date = ancienneté)
- `--expire-dans` : Ne lister que les documents qui expirent dans moins de J jours
- `--json` :

## `hermes tri purger`

hermes tri purger

- `--ttl-jours` :
- `--dry-run` :
- `--json` :

## `hermes tri reclasser`

hermes tri reclasser

- `fichier` : Fichier(s) déjà classé(s) (chemin relatif sous ~/.hermes_local ou absolu)
- `--dans` : Dossier EXISTANT cible (chemin relatif sous ~/.hermes_local)
- `--regle-categorie` : Avec --regle-espace et --mot-cle : ajoute une règle perso à regles_classement.json
- `--regle-espace` :
- `--mot-cle` : Mot-clé de la règle perso (répétable)
- `--no-index` : Ne pas réindexer dans la KB
- `--json` :

## `hermes tri valider`

hermes tri valider

- `fichier` : Fichier du sas (nom dans tri/attente/validation/) — omis avec --auto-safe
- `--dans` : Classer dans le dossier EXISTANT X (chemin relatif sous ~/.hermes_local)
- `--categorie` : Créer la catégorie Y (validation explicite)
- `--attente` : Laisser en attente dans le sas
- `--auto-safe` : Valider automatiquement tous les documents du sas dont le meilleur candidat >= --seuil et non sensibles
- `--seuil` : Seuil de score pour --auto-safe (défaut 0.8)
- `--espace` :
- `--axe` :
- `--nom` : Nom du projet / de la personne pour la nouvelle catégorie
- `--no-index` : Ne pas indexer dans la KB
- `--json` :

## `hermes tri categorie`

hermes tri categorie

## `hermes tri categorie add`

hermes tri categorie add

- `nom` : Nom de la catégorie (ou de la personne, avec --axe personne)
- `--espace` :
- `--axe` :
- `--json` :

## `hermes tri categorie rename`

hermes tri categorie rename

- `ancien` :
- `nouveau` :
- `--espace` :
- `--json` :

## `hermes tri regles`

hermes tri regles

## `hermes tri regles list`

hermes tri regles list

- `--json` :

## `hermes tri regles export`

hermes tri regles export

- `--out` :

## `hermes tri regles import`

hermes tri regles import

- `fichier` :

## `hermes tri regles suggestion`

hermes tri regles suggestion

- `--min-score` :
- `--top` :
- `--json` :

## `hermes chat`

hermes chat

- `message` :
- `--system` : Prompt système
- `--model` : Modèle Ollama (ou 'auto' : choisi selon les ressources machine, voir `ressources`)
- `--temperature` :
- `--no-cache` :
- `--verbose, -v` :
- `--session` : ID de session existante à reprendre, ou 'last' pour la plus récente
- `--new-session` : Crée une session neuve (par défaut)
- `--memoire` : Injecte les mémoires pertinentes dans le contexte
- `--sensible` : Sujet sensible (fiscal/bancaire/médical) : local-only, sans cache, session non persistée

## `hermes translate`

hermes translate

- `--text` : Texte à traduire
- `--fichier` : Fichier à traduire
- `--lang` : Paire de langues (ex: en-fr)
- `--sortie` : Fichier de sortie
- `--local-only` : Jamais d'appel API externe
- `--sensible` : Sujet sensible (fiscal/bancaire/médical) : local-only, sans cache (rien d'écrit en clair)
- `--dry-run` : Affiche le plan sans aucun appel backend ni écriture
- `--simulate` : Traduction simulée : aucun backend, aucune écriture dans le cache
- `--no-cache` :
- `--verbose, -v` :

## `hermes analyse`

hermes analyse

- `--fichier` :
- `--lang` : Paire de langues pour traduction (ex: fr-en)
- `--traduire` :
- `--sortie` : Fichier rapport de sortie
- `--json` :

## `hermes kb`

hermes kb

## `hermes kb add`

hermes kb add

- `fichiers` :
- `--collection` :
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb search`

hermes kb search

- `requete` :
- `--top-k` :
- `--ext` : Filtrer par extension de fichier (ex: pdf)
- `--since` : Date ISO min du fichier (file_mtime, ex: 2026-01-01)
- `--until` : Date ISO max du fichier (file_mtime)
- `--hybride` : Recherche hybride vectorielle + BM25 (backend SQLite uniquement)
- `--alpha` : Poids du BM25 dans le score hybride (0..1, défaut 0.3)
- `--annee` : Filtrer par année (19xx/20xx) extraite du texte du document (ex: 2024)
- `--montant-min` : Montant min en EUR : ne garde que les documents dont le montant max >= cette valeur
- `--seuil` : Score de similarité min (ex: 0.5) : écarte les résultats trop faibles
- `--nb` : Nombre max de résultats (alias de --top-k)
- `--collection` :
- `--json` :
- `--out` : Exporter les résultats en CSV (score;source;chunk;texte)
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb ask`

hermes kb ask

- `question` :
- `--top-k` :
- `--collection` :
- `--sensible` : Sujet sensible : aucun fallback API externe pour cette question
- `--hybride` : Recherche hybride vectorielle + BM25 pour le contexte (backend SQLite)
- `--alpha` : Poids du BM25 dans le score hybride (0..1, défaut 0.3)
- `--citations` : Afficher les chunks sources utilisés (document, n° de chunk, score)
- `--out` : Exporter la Q/R (et les citations si --citations) en Markdown
- `--session` : Persister la question et la réponse dans une session (exportable via `sessions export`) ; sert aussi d'historique multi-tours
- `--dir` : Dossier des sessions (défaut: Config.SESSIONS_DIR)
- `--temperature` : Température du modèle (défaut 0.3)
- `--mode` : complet (défaut) ou resume (3 phrases max)
- `--langue` : Langue de la réponse (fr, en, es, de, it...)
- `--filtre-ext` : Ne chercher le contexte que dans les fichiers de cette extension (ex: pdf)
- `--filtre-annee` : Ne chercher le contexte que dans les documents contenant cette année
- `--seuil` : Score min des chunks de contexte (écarte le contexte peu pertinent)
- `--sans-rag` : Répondre sans interroger la base (pas de contexte KB)
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb stats`

hermes kb stats

- `--collection` :
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb health`

hermes kb health

- `--collection` :
- `--jours` : Âge max d'un doc avant qu'il soit compté 'vieux' (défaut 365)
- `--json` :
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb list`

hermes kb list

- `--collection` :
- `--json` :
- `--ext` : Filtrer par extension (ex: pdf)
- `--annee` : Filtrer par année extraite du texte (annees_json, ex: 2024)
- `--tri` : Trier la liste (défaut: source)
- `--cherche` : Ne garder que les sources contenant ce texte (insensible à la casse)
- `--taille-min` : Taille min du fichier en octets (file_size)
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb rm`

hermes kb rm

- `doc_id` :
- `--older-than` : Purge par date (file_mtime < DATE ISO). Nécessite --confirmer ; --dry-run pour compter sans toucher
- `--dry-run` : Avec --older-than : compter les documents concernés sans rien supprimer
- `--confirmer` : Confirme la purge --older-than (définitive)
- `--sensibles-only` : Avec --older-than : ne purge que les documents dont la source est marquée sensible dans tri/decisions.jsonl (TTL de rétention des sensibles)
- `--par-ext` : Purge par extension (file_ext, ex: pdf). Même garde-fou : --dry-run compte, --confirmer supprime
- `--collection` :
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb dedup`

hermes kb dedup

- `--threshold` :
- `--seuil` : Alias de --threshold
- `--dry-run` : Compter les doublons sans rien supprimer
- `--apply` : Appliquer la suppression (explicite)
- `--intra-doc` : Ne dédoublonner que DANS chaque document (pas entre documents)
- `--rapport` : Écrire un rapport JSON du run
- `--collection` :
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb clear`

hermes kb clear

- `--collection` :
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb backup`

hermes kb backup

- `--collection` :
- `--list` : Lister les sauvegardes kb_* existantes (avec manifeste)
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes kb export`

hermes kb export

- `--out` : Fichier JSON de sortie
- `--chunks` : Inclure aussi le texte des chunks
- `--filtre-ext` : N'exporter que cette extension (ex: pdf)
- `--filtre-annee` : N'exporter que les docs contenant cette année
- `--chiffrer` : Chiffrer le JSON en AES256 (gpg --symmetric) : produit <out>.gpg et supprime le JSON clair
- `--collection` :
- `--espace` : Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive

## `hermes taches`

hermes taches

## `hermes taches add`

hermes taches add

- `titre` :
- `--description` :
- `--priorite` :
- `--echeance` : AAAA-MM-JJ
- `--tag` :
- `--db` : Chemin du fichier de tâches (défaut: config)

## `hermes taches list`

hermes taches list

- `--statut` :
- `--priorite` :
- `--tag` :
- `--db` :
- `--json` :

## `hermes taches done`

hermes taches done

- `id` :
- `--db` :

## `hermes taches rm`

hermes taches rm

- `id` :
- `--db` :

## `hermes taches extract`

hermes taches extract

- `--texte` :
- `--fichier` :
- `--db` :

## `hermes taches export`

hermes taches export

- `--sortie` :
- `--db` :

## `hermes taches stats`

hermes taches stats

- `--db` :

## `hermes notes`

hermes notes

- `--dossier` :
- `--fichier` :
- `--tout, -a` :
- `--classifier` :
- `--recherche` :
- `--top-k` :
- `--rapport` :

## `hermes encrypt`

hermes encrypt

- `--fichier` :
- `--sortie` :
- `--password` : Chiffrer avec un mot de passe (PBKDF2) au lieu de la clé maître

## `hermes decrypt`

hermes decrypt

- `--fichier` :
- `--sortie` :
- `--stdout` : Écrire le clair sur stdout (aucun fichier créé ; texte uniquement)
- `--password` :

## `hermes grep-enc`

hermes grep-enc

- `requete` :
- `--dossier` : Dossier à scanner (défaut: espace privé ~/.hermes_local/espace_prive)
- `--password` :
- `--json` :

## `hermes decrypt-dir`

hermes decrypt-dir

- `--dossier` :
- `--sortie` : Répertoire de sortie (défaut: dossier temporaire 0700)
- `--force` : Autoriser une --sortie existante non vide
- `--password` :

## `hermes encrypt-dir`

hermes encrypt-dir

- `--dossier` :
- `--supprimer-clair` : Supprimer chaque fichier en clair après chiffrement réussi
- `--password` :

## `hermes serve`

hermes serve

- `--port` : Port (défaut: config, 11435)

## `hermes addin`

hermes addin

## `hermes addin manifest`

hermes addin manifest

- `--app` :
- `--sortie` : Fichier de sortie (défaut: hermes-<app>.xml)
- `--port` : Port du serveur local (défaut: config, 11435)

## `hermes addin test`

hermes addin test

- `consigne` :
- `--selection` : Texte sélectionné (ou --fichier)
- `--fichier` : Lire la sélection depuis un fichier texte
- `--json` :

## `hermes addin office-js`

hermes addin office-js

## `hermes search`

hermes search

- `requete` :
- `--top-k` :
- `--json` :

## `hermes memoire`

hermes memoire

## `hermes memoire add`

hermes memoire add

- `texte` :
- `--categorie` :
- `--importance` :
- `--tag` :
- `--no-index` : Ne pas indexer dans la KB
- `--db` :

## `hermes memoire recall`

hermes memoire recall

- `requete` :
- `--top-k` :
- `--json` :
- `--db` :

## `hermes memoire list`

hermes memoire list

- `--categorie` :
- `--db` :

## `hermes memoire forget`

hermes memoire forget

- `id` :
- `--db` :

## `hermes memoire stats`

hermes memoire stats

- `--db` :

## `hermes sessions`

hermes sessions

## `hermes sessions list`

hermes sessions list

- `--dir` :

## `hermes sessions show`

hermes sessions show

- `id` :
- `--dir` :

## `hermes sessions rm`

hermes sessions rm

- `id` :
- `--dir` :

## `hermes sessions stats`

hermes sessions stats

- `--dir` :
- `--json` :

## `hermes sessions export`

hermes sessions export

- `id` :
- `--format` :
- `--out` : Fichier de sortie (défaut: stdout)
- `--dir` :

## `hermes scheduler`

hermes scheduler

## `hermes scheduler add-rappel`

hermes scheduler add-rappel

- `quand` :
- `message` :
- `--db` :

## `hermes scheduler add-recurrent`

hermes scheduler add-recurrent

- `frequence` :
- `action` :
- `--params` : JSON, ex: {"dossier": "~/Documents"} ; ingest_dossier sans dossier + {"tri_strict": true} = tri strict (sas attente/validation/)
- `--db` :

## `hermes scheduler add-echeances`

hermes scheduler add-echeances

- `--horizon` : Horizon en heures
- `--db` :

## `hermes scheduler list`

hermes scheduler list

- `--db` :

## `hermes scheduler rm`

hermes scheduler rm

- `id` :
- `--db` :

## `hermes scheduler run`

hermes scheduler run

- `--db` :

## `hermes scheduler notifs`

hermes scheduler notifs

- `--limit` :
- `--db` :

## `hermes skills`

hermes skills

## `hermes skills list`

hermes skills list

- `--all` : Inclure les skills d'écriture
- `--json` :

## `hermes skills run`

hermes skills run

- `nom` :
- `--params` : JSON des paramètres
- `--no-write` : Refuser les skills d'écriture

## `hermes run-code`

hermes run-code

- `--code` :
- `--fichier` :
- `--timeout` :
- `--allow-network` : Autorise le réseau dans la sandbox
- `--json` :

## `hermes web`

hermes web

## `hermes web fetch`

hermes web fetch

- `--url` :
- `--sortie` :
- `--max` :
- `--local-only` : Refuse tout appel réseau

## `hermes web search`

hermes web search

- `--query` :
- `--max` :
- `--local-only` :

## `hermes web resume`

hermes web resume

- `--url` :
- `--local-only` :

## `hermes agenda`

hermes agenda

## `hermes agenda add`

hermes agenda add

- `titre` :
- `--debut` : AAAA-MM-JJ HH:MM
- `--fin` : AAAA-MM-JJ HH:MM
- `--description` :
- `--lieu` :
- `--tag` :
- `--rappel` : Rappel en minutes avant
- `--db` :

## `hermes agenda list`

hermes agenda list

- `--depuis` :
- `--jusqua` :
- `--db` :

## `hermes agenda next`

hermes agenda next

- `--jours` :
- `--db` :

## `hermes agenda rm`

hermes agenda rm

- `id` :
- `--db` :

## `hermes agenda ics-export`

hermes agenda ics-export

- `--sortie` :
- `--db` :

## `hermes agenda ics-import`

hermes agenda ics-import

- `--fichier` :
- `--db` :

## `hermes projets`

hermes projets

## `hermes projets add`

hermes projets add

- `nom` :
- `--description` :
- `--client` : ID de contact client
- `--tag` :
- `--budget` :
- `--db` :

## `hermes projets list`

hermes projets list

- `--statut` :
- `--db` :

## `hermes projets show`

hermes projets show

- `id` :
- `--db` :

## `hermes projets rm`

hermes projets rm

- `id` :
- `--db` :

## `hermes projets task`

hermes projets task

- `id` :
- `titre` :
- `--colonne` :
- `--db` :

## `hermes projets move`

hermes projets move

- `id` :
- `titre` :
- `--vers` :
- `--db` :

## `hermes projets jalon`

hermes projets jalon

- `id` :
- `titre` :
- `--echeance` :
- `--db` :

## `hermes projets budget`

hermes projets budget

- `id` :
- `--prevu` :
- `--depense` :
- `--db` :

## `hermes contacts`

hermes contacts

## `hermes contacts add`

hermes contacts add

- `nom` :
- `--prenom` :
- `--email` :
- `--tel` :
- `--societe` :
- `--fonction` :
- `--notes` :
- `--tag` :
- `--db` :

## `hermes contacts list`

hermes contacts list

- `--tag` :
- `--societe` :
- `--db` :

## `hermes contacts search`

hermes contacts search

- `query` :
- `--json` :
- `--db` :

## `hermes contacts rm`

hermes contacts rm

- `id` :
- `--db` :

## `hermes ner`

hermes ner

- `--texte` :
- `--fichier` :
- `--no-ia` : Regex uniquement, pas d'appel modèle

## `hermes vision`

hermes vision

- `--image` :
- `--prompt` :

## `hermes diff`

hermes diff

- `--fichier-a` :
- `--fichier-b` :
- `--texte-a` :
- `--texte-b` :
- `--no-ia` :
- `--diff` : Afficher le diff brut
- `--json` :

## `hermes gen`

hermes gen

## `hermes gen list`

hermes gen list

## `hermes gen template`

hermes gen template

- `--nom` :
- `--vars` : k=v,k2=v2
- `--sortie` :

## `hermes gen pdf`

hermes gen pdf

- `--fichier` :
- `--sortie` :

## `hermes mail`

hermes mail

## `hermes mail lire`

hermes mail lire

- `--fichier` :
- `--actions` : Extraire les actions en tâches
- `--json` :

## `hermes vault`

hermes vault

## `hermes vault add`

hermes vault add

- `nom` :
- `--login` :
- `--password` : Mot de passe (généré si absent)
- `--url` :
- `--notes` :
- `--tag` :
- `--db` :

## `hermes vault get`

hermes vault get

- `id` :
- `--db` :

## `hermes vault list`

hermes vault list

- `--db` :

## `hermes vault search`

hermes vault search

- `query` :
- `--db` :

## `hermes vault rm`

hermes vault rm

- `id` :
- `--db` :

## `hermes vault gen`

hermes vault gen

- `--longueur` :

## `hermes backup`

hermes backup

## `hermes backup run`

hermes backup run

- `--dest` : Dossier de destination (défaut: backups/<timestamp>)

## `hermes backup list`

hermes backup list

- `--dest` :

## `hermes backup restore`

hermes backup restore

- `dossier` :
- `--cible` : Destination (défaut: BASE_DIR)

## `hermes finances`

hermes finances

## `hermes finances add`

hermes finances add

- `montant` :
- `--date` : AAAA-MM-JJ (défaut: aujourd'hui)
- `--categorie` :
- `--description` :
- `--compte` :
- `--tag` :
- `--db` :

## `hermes finances list`

hermes finances list

- `--mois` : AAAA-MM
- `--categorie` :
- `--db` :

## `hermes finances import-csv`

hermes finances import-csv

- `--fichier` :
- `--compte` :
- `--db` :

## `hermes finances budget`

hermes finances budget

- `mois` : AAAA-MM
- `montant` :
- `--db` :

## `hermes finances stats`

hermes finances stats

- `--mois` : AAAA-MM (défaut: mois courant)
- `--db` :

## `hermes habitudes`

hermes habitudes

## `hermes habitudes add`

hermes habitudes add

- `nom` :
- `--frequence` :
- `--objectif` :
- `--db` :

## `hermes habitudes list`

hermes habitudes list

- `--db` :

## `hermes habitudes check`

hermes habitudes check

- `id` :
- `--date` : AAAA-MM-JJ (défaut: aujourd'hui)
- `--ko` : Marquer comme non fait
- `--db` :

## `hermes habitudes streak`

hermes habitudes streak

- `id` :
- `--db` :

## `hermes habitudes stats`

hermes habitudes stats

- `--db` :

## `hermes journal`

hermes journal

## `hermes journal ecrire`

hermes journal ecrire

- `--texte` :
- `--fichier` :
- `--date` : AAAA-MM-JJ (défaut: aujourd'hui)
- `--dir` :

## `hermes journal lire`

hermes journal lire

- `--fichier` :

## `hermes journal list`

hermes journal list

- `--dir` :

## `hermes veille`

hermes veille

## `hermes veille flux`

hermes veille flux

- `--url` :
- `--max` :
- `--db` :

## `hermes veille signet`

hermes veille signet

- `--url` :
- `--titre` :
- `--tag` :
- `--no-resume` :
- `--db` :

## `hermes veille list`

hermes veille list

- `--tag` :
- `--db` :

## `hermes veille rm`

hermes veille rm

- `id` :
- `--db` :

## `hermes veille kb`

hermes veille kb

- `--collection` :
- `--db` :

## `hermes veille sujet`

hermes veille sujet

## `hermes veille sujet add`

hermes veille sujet add

- `nom` :
- `--requete` : Requête de recherche (répétable)
- `--type` : Type de veille (répétable ; défaut : les trois)
- `--flux` : Flux RSS/Atom pour les actualités (répétable)
- `--source` : Source rattachée par id ou tag (répétable ; voir `veille source list`)
- `--tag` :
- `--db` :
- `--sujets` : Chemin du fichier des sujets (défaut: config)
- `--sources` : Chemin du fichier des sources (défaut: config)

## `hermes veille sujet list`

hermes veille sujet list

- `--json` :
- `--db` :
- `--sujets` :
- `--sources` :

## `hermes veille sujet rm`

hermes veille sujet rm

- `id` :
- `--db` :
- `--sujets` :
- `--sources` :

## `hermes veille source`

hermes veille source

## `hermes veille source add`

hermes veille source add

- `url` :
- `--nom` :
- `--tag` :
- `--db` :
- `--sujets` :
- `--sources` : Chemin du fichier des sources (défaut: config, éditable à la main)

## `hermes veille source list`

hermes veille source list

- `--tag` :
- `--json` :
- `--db` :
- `--sujets` :
- `--sources` :

## `hermes veille source rm`

hermes veille source rm

- `id` :
- `--db` :
- `--sujets` :
- `--sources` :

## `hermes veille source run`

hermes veille source run

- `--source` : ID/tag d'une source, ou 'all' (défaut)
- `--max` : Items max par flux (défaut: 10)
- `--resumer` : Résumer avec l'IA locale
- `--kb` : Ingérer les items dans la KB
- `--collection` :
- `--espace` :
- `--json` :
- `--db` :
- `--sujets` :
- `--sources` :

## `hermes veille run`

hermes veille run

- `sujet` : ID du sujet ou 'all'
- `--type` : Limiter à certains types (répétable)
- `--max` : Résultats max par requête et par type (défaut: 5)
- `--telecharger` : Télécharger les documents trouvés en local
- `--resumer` : Résumer les pages avec l'IA locale
- `--kb` : Ingérer les résultats dans la base de connaissances
- `--collection` :
- `--espace` : Raccourci collection KB : pro=hermes_kb_pro, prive=hermes_kb_prive
- `--json` :
- `--db` :
- `--sujets` :
- `--sources` :

## `hermes veille planifier`

hermes veille planifier

- `cible` : 'all', 'sources' ou id d'un sujet
- `--frequence` :
- `--type` :
- `--max` :
- `--telecharger` :
- `--resumer` :
- `--kb` :
- `--collection` :
- `--espace` :
- `--db` : Fichier des jobs du scheduler (défaut: config)

## `hermes veille chercher`

hermes veille chercher

- `requete` :
- `--type` : Limiter à certains types (répétable ; défaut : les trois)
- `--max` :
- `--telecharger` :
- `--resumer` :
- `--dossier` : Dossier de téléchargement (défaut: veille/telechargements/<requête>)
- `--json` :
- `--db` :
- `--sujets` :
- `--sources` :

## `hermes voix`

hermes voix

## `hermes voix transcrire`

hermes voix transcrire

- `--audio` :
- `--modele` :

## `hermes voix dire`

hermes voix dire

- `--texte` :
- `--sortie` : Fichier WAV de sortie

## `hermes voix dispo`

hermes voix dispo

## `hermes import`

hermes import

## `hermes import obsidian`

hermes import obsidian

- `--dossier` :
- `--dest` : Destination (défaut: notes privées)

## `hermes import todoist`

hermes import todoist

- `--fichier` :

## `hermes import csv`

hermes import csv

- `--fichier` :
- `--sep` :

## `hermes dashboard`

hermes dashboard

## `hermes dashboard now`

hermes dashboard now

## `hermes dashboard hebdo`

hermes dashboard hebdo

- `--sortie` :

## `hermes relecture`

hermes relecture

- `--texte` :
- `--fichier` :
- `--niveau` :
- `--diff` : Afficher le diff original/corrigé
- `--sortie` :

## `hermes ingest`

hermes ingest

- `--dossier` : Dossier à traiter (défaut: ~/.hermes_local/tri/input)
- `--dry-run` : Classer et afficher sans rien déplacer
- `--no-index` : Ne pas indexer dans la KB
- `--no-chiffrer` : Mode 'fichier' : ne pas chiffrer .enc les sensibles (les déplacer en clair)
- `--mode-sensible` : Protection des sensibles : 'dossier' (défaut) = dossier verrouillé 700, fichiers en clair indexés ; 'fichier' = .enc par fichier, non indexé
- `--no-ia` : Classement par mots-clés uniquement (pas d'appel modèle)
- `--collection` : Collection KB explicite (défaut: hermes_kb_pro / hermes_kb_prive selon l'espace)
- `--rapport` : Écrire un rapport JSON du run (total, par etat, sensibles, durée)
- `--taille-max` : Ignorer les fichiers plus gros que MO mégaoctets
- `--ext-blacklist` : Extensions à ignorer, séparées par des virgules (ex: .tmp,.log,.iso)
- `--depuis` : Ne traiter que les fichiers modifiés depuis cette date (mtime)
- `--json` :

## `hermes privacy`

hermes privacy

- `--fichier` : Fichier à analyser
- `--text` : Texte à analyser
- `--redact` : Afficher aussi le texte redacté
- `--json` :

## `hermes scan`

hermes scan

- `--dossier` : Racine à scanner (répétable, ex: --dossier ~/Documents ; défaut: dossier utilisateur)
- `--profondeur` : Profondeur max depuis chaque racine (défaut: 8)
- `--taille-max` : Taille max par fichier en Mo (défaut: 50)
- `--ext` : Restreindre aux extensions : --ext pdf --ext md, ou --ext pdf,md
- `--usage` : Ne garder que cet usage (défaut: tous)
- `--contenu` : Extraire le texte des fichiers pour classer aussi par le contenu (plus lent)
- `--nouveaux` : Uniquement les fichiers nouveaux/modifiés depuis le dernier scan catalogué
- `--hash-only` : Scan rapide : sha256 seul, sans classement ni extraction de contenu
- `--resume` : Reprendre là où le dernier scan --resume s'est arrêté (état persisté)
- `--no-kb` : Ne pas vérifier quels fichiers sont déjà indexés dans la KB
- `--no-sauvegarde` : Ne pas persister le catalogue du scan (~/.hermes_local/scan/scan.json)
- `--copier-inbox` : Copier (shutil.copy2, JAMAIS déplacer/supprimer la source) les fichiers trouvés vers l'entrée du tri (~/.hermes_local/tri/input)
- `--max` : Nombre max de fichiers affichés en mode texte (défaut: 100)
- `--json` :
- `--rapport` : Écrire aussi le rapport JSON complet dans ce fichier
