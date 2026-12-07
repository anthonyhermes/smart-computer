# Guide utilisateur — Hermes Local en 5 minutes

Ce guide est écrit pour tout le monde, sans jargon technique. Hermes Local est un
assistant intelligent qui tourne **entièrement sur votre ordinateur** : vos documents,
vos conversations et vos données ne quittent jamais votre machine (sauf si vous
autorisez explicitement un envoi vers l'API Mistral, désactivé par défaut).

> Tout se fait avec une seule commande : `python cli.py <commande>`. Exemples :
> `python cli.py status`, `python cli.py chat "Bonjour"`.

---

## 1. Prise en main en 5 minutes

1. **Vérifiez que tout va bien** : `python cli.py status`
   → affiche l'état des services (modèle local Ollama, traduction, etc.) et les
   ressources de votre machine. Tout est OK si le statut ne signale pas d'erreur.
2. **Créez vos dossiers de travail** : `python cli.py init`
   → crée deux espaces : un **espace professionnel** et un **espace privé**
   (voir `python cli.py espaces` pour les visualiser). C'est là que seront classés
   vos documents.
3. **Posez votre première question** : `python cli.py chat "Explique-moi la photosynthèse"`
   → le modèle local répond, directement dans le terminal.
4. **Ajoutez une tâche** : `python cli.py taches add "Préparer la réunion de lundi" --priorite haute`
   → puis `python cli.py taches list` pour la revoir.
5. **Chiffrez un document sensible** : `python cli.py encrypt --fichier mon_fichier.txt`
   → crée `mon_fichier.txt.enc`, illisible sans votre clé.

Astuce : `python cli.py --help` liste toutes les commandes, et
`python cli.py <commande> --help` détaille une commande en particulier.

---

## 2. La sécurité, simplement

- **Chiffrement local** : vos fichiers sensibles peuvent être chiffrés
  (`encrypt` / `decrypt`) avec une **clé maître** qui reste sur votre machine
  (`<dossier Hermes>/.hermes_local/.master_key`, permissions 600). Personne ne peut
  lire un fichier `.enc` sans cette clé.
- **Recherche dans les fichiers chiffrés** : `python cli.py grep-enc "mot-clé"`
  déchiffre **en mémoire uniquement** — aucun texte en clair n'est écrit sur le disque.
- **Espace privé verrouillé** : les documents sensibles (fiscal, banque, médical…)
  triés automatiquement vont dans un dossier verrouillé (`espace_prive/verrouille/`).
- **Mode « sujet sensible »** pour le chat : `python cli.py chat --sensible "..."`
  → 100 % local, sans cache, et la conversation n'est **pas** enregistrée.
- **Rien ne sort de la machine par défaut** : le recours à l'API Mistral en ligne
  est **désactivé** (`HERMES_ALLOW_API_FALLBACK` non défini). La variable
  `HERMES_LOCAL_ONLY=1` interdit carrément tout appel externe.
- **Journal d'audit** : les décisions de tri et les accès sont journalisés localement.

### Plusieurs utilisateurs sur la même machine : les profils

Depuis la commande `profil`, chaque personne peut avoir **son propre espace isolé**
(données + clé de chiffrement dédiée) :

```bash
python cli.py profil add alice      # crée le profil "alice" (dossier 0700 + clé 0600)
python cli.py profil list           # liste les profils (* = actif)
python cli.py profil use alice      # active le profil "alice"
```

Une fois un profil actif, **toutes** les commandes Hermes utilisent son espace :
vos tâches, notes, base de connaissances et fichiers chiffrés sont alors séparés
de ceux des autres profils (un fichier chiffré par Alice est illisible pour Bob).
Pour changer de profil à la volée dans un terminal : `set HERMES_PROFIL=bob`
(sous Windows) ou `export HERMES_PROFIL=bob` (Linux/macOS).

---

## 3. Sauvegarder et restaurer vos données

Vos données sont précieuses : pensez aux sauvegardes chiffrées.

```bash
python cli.py backup run                          # sauvegarde chiffrée complète
python cli.py backup list                         # liste les sauvegardes existantes
python cli.py backup verify <dossier_sauvegarde>  # vérifie qu'une sauvegarde est restaurable
python cli.py backup restore <dossier_sauvegarde> # restaure une sauvegarde
```

- `backup run` chiffre tout votre espace Hermes avant de le copier : même volée,
  une sauvegarde est illisible sans votre clé maître.
- `backup verify` est le réflexe à prendre : il restaure la sauvegarde **à blanc**
  dans un dossier temporaire et vérifie qu'elle est intacte, sans toucher à vos
  données actuelles.
- Pour restaurer, indiquez le dossier de la sauvegarde (visible dans `backup list`).

> Bon réflexe : une sauvegarde par semaine, sur un disque externe ou un cloud
> **chiffré côté client** (la sauvegarde Hermes l'est déjà).

---

## 4. En cas de problème : le docteur

`python cli.py doctor` est la commande à lancer **en premier** quand quelque chose
ne va pas. Elle diagnostique :

- le modèle local (Ollama) : démarré ? quels modèles installés ?
- les clés et permissions (clé maître, token API locale en 600) ;
- l'espace disque, le cache, les sauvegardes ;
- la configuration réseau interdite (aucun appel externe non autorisé).

Le rapport se termine par un verdict global (`ok` ou la liste des problèmes) ;
`python cli.py doctor --json` donne la même chose en JSON pour un script.

### Les problèmes les plus fréquents

| Symptôme | Solution |
|---|---|
| `chat` répond « aucun service disponible » | Ollama n'est pas démarré : lancez `ollama serve`, vérifiez avec `python cli.py status` |
| Un modèle est introuvable | `python cli.py ressources modele` indique le modèle conseillé ; installez-le avec `ollama pull <modele>` |
| Un fichier `.enc` ne se déchiffre plus | mauvaise clé maître : vérifiez que vous utilisez le bon profil (`python cli.py profil list`) et la bonne machine |
| Le cache ralentit tout | `python cli.py cache purge` (le purge par ancienneté) |
| Permissions trop ouvertes signalées par `doctor` | `doctor` vous dit exactement quel fichier corriger (attendu : 600) |
| Plusieurs utilisateurs sur la même machine | créez un profil par personne (section 2) et activez-le avant de travailler |

---

## 5. Pour aller plus loin

- Recherche dans vos documents : `python cli.py kb add mon_document.pdf` puis
  `python cli.py kb search "ma question"` ou `python cli.py kb ask "..."`.
- Tri automatique de documents déposés dans `tri/input` : `python cli.py ingest`.
- Traduction hors-ligne : `python cli.py translate --text "Hello" --lang en-fr`.
- Serveur local pour Hermes (NOUS) : `python cli.py serve` (boucle locale
  `127.0.0.1` uniquement, token requis).
- Documentation technique complète : voir le dossier `docs/` (architecture,
  décisions ADR, sécurité) et `README.md`.
