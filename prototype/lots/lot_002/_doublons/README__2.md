# Sauvegardes

## Convention

```
C:/ia_runtime/09_backup/kb/kb_YYYYMMDD_HHMMSS_<mode>/
    chroma.sqlite3
    parsed_json/          (mode --full seulement)
    MANIFEST.txt          SHA-256 de chaque fichier
```

Les sauvegardes de la base de connaissance vivent **hors iCloud**, sur le disque
local. Copier 3,5 Go de base vectorielle dans un dossier synchronisé fait
verrouiller les `.db` par le démon iCloud et gonfle inutilement le quota.

## Scripts

| Script | Rôle |
|---|---|
| `09_backup/backup_kb.py --light` | `chroma.sqlite3` seule (~3,2 Go, ~5 min) |
| `09_backup/backup_kb.py --full` | base + `parsed_json/` (~3,5 Go) |
| `09_backup/backup_kb.py --list` | liste les sauvegardes existantes |
| `09_backup/backup_heavy.py` | copie **tout** `00_lourd` vers iCloud — à éviter pour la KB |

Rotation par défaut : 3 sauvegardes conservées.

`backup_kb.py` utilise l'API `sqlite3.Connection.backup()` et non `shutil.copy2` :
la migration bge-m3 tient `chroma.sqlite3` ouvert, et une copie brute échoue en
`WinError 32`. L'API SQLite lit un instantané cohérent sans verrou exclusif. Le
SHA-256 de la copie diffère alors de la source (la base continue d'écrire) — ce
n'est pas une corruption, le manifeste fait foi pour la copie.

## État réel au 2026-11-11

| Sauvegarde | Date | Taille |
|---|---|---|
| `kb_20261111_163001_light` | 2026-11-11 16:30 UTC | 3,24 Go |
| `00_lourd_20261106_162236` | 2026-11-06 | 8,5 Mo (structure seule, avant la KB) |
| `00_lourd_20261106_162604` | 2026-11-06 | 8,5 Mo (structure seule, avant la KB) |

Les deux archives du 6 novembre ne contiennent pas la base de connaissance :
elles datent d'avant son remplissage. La première sauvegarde réelle de la KB est
celle du 11 novembre.

## Règles

- Copie puis vérification d'empreinte **avant** toute suppression de la source.
- `shutil.move` n'est pas fiable ici : la synchronisation iCloud restaure les
  fichiers déplacés. Utiliser copie + vérification + suppression.
- Un dossier n'est jamais supprimé sans que chaque fichier ait été retrouvé à
  l'identique ailleurs.
