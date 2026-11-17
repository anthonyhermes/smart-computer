# prototype/ — miroir versionné du dossier `ia/` du PC

Ce dossier accueille les scripts du prototype opérationnel qui vit sur le PC à
`C:\Users\antho\iCloudDrive\ia\` (51 fichiers `.py` + `ia.sh`, voir
[docs/05-prototype-fonctionnement-detail.md](../docs/05-prototype-fonctionnement-detail.md)).
L'arborescence relative du PC est conservée telle quelle.

## Procédure de synchro (iCloud-safe, obligatoire)

iCloud restaure silencieusement les fichiers déplacés hors de `iCloudDrive` :
**jamais de `move`/`shutil.move` sur iCloudDrive**. Toujours :

1. **copier** le fichier du PC vers ce dossier (arborescence conservée) ;
2. **vérifier le SHA-256** des deux côtés (`sha256sum` / `certutil -hashfile ... SHA256`) ;
3. **supprimer la source du PC** uniquement après vérification ;
4. `git add prototype/` puis commit.

## Lanceur

```bash
prototype/07_tools/ia.sh <script.py> [args...]     # venv Python 3.12, conversion /c/... -> C:/...
```

## Ce qui n'est PAS versionné ici

Voir `.gitignore` de ce dossier : `ia_runtime/`, `parsed_json/`, `*.jsonl`,
`*_state.json`, `*.db`, `__pycache__/` — ce sont des données d'exécution, pas du code.

## Arborescence attendue (miroir de `ia/`)

```
prototype/
├── 07_tools/ia.sh                  # lanceur (présent)
├── orchestrator.py, dispatch.py, mcp_server.py, ...   # scripts racine du PC
├── cas_usages/
│   ├── traduction/code/ (+ core/router.py, core/privacy.py, tests/)
│   ├── knowledge_base/code/ (+ tests/)
│   ├── knowledge_assistant/code/ (+ tests/)
│   ├── finance/  vision/  voice/
├── METHODOLOGIE/  06_outputs/  08_env/  09_backup/  10_archive/
```
