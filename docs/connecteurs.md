# Connecteurs locaux en lecture seule (C20 P3, ADR-0006)

Les connecteurs donnent accès à des sources **locales** de l'utilisateur
(fichiers, calendrier, e-mail, historique de navigation) **en lecture seule** :
aucune écriture, aucune suppression, aucun envoi, **aucun accès réseau**.

## Principes

- **Lecture seule** : les connecteurs ne modifient jamais leurs sources.
  Le connecteur navigateur n'ouvre que des **copies** de l'historique, via
  SQLite en mode URI `mode=ro&immutable=1` (aucun verrou, aucun journal,
  aucune écriture possible) — jamais le fichier live du navigateur.
- **Permissions granulaires** : chaque connecteur exige sa propre permission
  (`fichiers:lire`, `calendrier:lire`, `email:lire`, `navigateur:lire`).
  Sans le grant, l'appel lève `PermissionError`.
- **Audit systématique** : chaque accès, autorisé ou refusé, est journalisé
  dans `Config.LOGS_DIR/connecteurs.jsonl` (horodatage, connecteur, action,
  cible, profil).
- **Aucun réseau** : pas de bibliothèque réseau dans `hermes_local/connecteurs/`
  (testé : `requests`, `socket`, `smtplib`, `urllib`, `http` absents du code).

## Connecteurs disponibles

| Connecteur  | Permission         | Module                          | Lecture                                                          |
|-------------|--------------------|---------------------------------|------------------------------------------------------------------|
| `fichiers`  | `fichiers:lire`    | `connecteurs/__init__.py`       | `lire_fichiers(racine, permissions)` -> liste de chemins        |
| `calendrier`| `calendrier:lire`  | `connecteurs/__init__.py`       | `lire_calendrier(chemin_ics, permissions)` -> événements        |
| `email`     | `email:lire`       | `connecteurs/email.py`          | `lister(dossier, ...)` / `lire(dossier, message_id, ...)`        |
| `navigateur`| `navigateur:lire`  | `connecteurs/navigateur.py`     | `historique(chemin_sqlite, jours, ...)` -> entrées (url, titre, ts) |

La liste publique est exposée par `connecteurs_disponibles()` et les
permissions requises par `PERMISSIONS_REQUISES`.

## Usage API

```python
from hermes_local.connecteurs import (
    PERMISSIONS_REQUISES, connecteurs_disponibles,
    lister_emails, lire_email, historique_navigateur,
)

print(connecteurs_disponibles())
# ['fichiers', 'calendrier', 'email', 'navigateur']

perms = [PERMISSIONS_REQUISES["email"]]
for m in lister_emails("/chemin/vers/export/mails", permissions=perms):
    print(m["date"], m["expediteur"], m["sujet"])
    texte = lire_email("/chemin/vers/export/mails", m["id"], permissions=perms)

hist = historique_navigateur(
    "/chemin/vers/copie/History.sqlite", jours=30,
    permissions=[PERMISSIONS_REQUISES["navigateur"]])
# -> [{"url": ..., "titre": ..., "ts": <secondes Unix>}, ...]
```

### Connecteur e-mail (`connecteurs/email.py`)

- Sources : fichiers `.eml` et boîtes `.mbox` d'un export **local**.
- `lister(dossier, permissions, profil="default", limite=200)` -> métadonnées :
  `id`, `expediteur`, `sujet`, `date` (ISO), `source`, `taille`.
  L'`id` d'un `.eml` est son chemin relatif ; celui d'un message `.mbox` est
  `<fichier.mbox>#<index>`.
- `lire(dossier, message_id, permissions, profil="default")` -> texte brut
  du message (lève `FileNotFoundError` si l'id est inconnu).
- Aucune connexion à un serveur de messagerie, aucun envoi.

### Connecteur navigateur (`connecteurs/navigateur.py`)

- Source : une **copie** locale de la base SQLite de l'historique
  (schéma Chrome `urls` ou Firefox `moz_places`).
- `historique(chemin_sqlite, jours, permissions, profil="default", limite=1000)`
  -> entrées `{"url", "titre", "ts"}` des `jours` derniers jours, triées du
  plus récent au plus ancien. `ts` est en secondes Unix (conversion des
  microsecondes Chrome depuis 1601 / Firefox depuis l'époque Unix).
- La base est ouverte avec `sqlite3.connect("file:...?mode=ro&immutable=1",
  uri=True)` : lecture seule garantie, jamais le fichier live.

## Brancher la CLI plus tard

Les connecteurs sont volontairement **sans dépendance CLI** (Lot 8e). Pour les
exposer en ligne de commande :

1. ajouter un sous-commandombre dans `hermes_local/cli*.py` (lot CLI dédié) ;
2. résoudre les permissions du profil actif (registre des profils, ADR-0006)
   et passer la liste à chaque appel ;
3. en cas de `PermissionError`, afficher la permission manquante
   (`PERMISSIONS_REQUISES[connecteur]`) sans stack trace brute ;
4. ne jamais logger le contenu des mails/pages, seulement les métadonnées
   déjà auditées dans `connecteurs.jsonl`.

Exemple d'intention (à brancher côté CLI) :

```
hermes connecteurs liste                 # connecteurs_disponibles()
hermes email liste --dossier ./export    # lister_emails(...)
hermes email lire <id> --dossier ./export
hermes nav historique --copie ./History.sqlite --jours 30
```
