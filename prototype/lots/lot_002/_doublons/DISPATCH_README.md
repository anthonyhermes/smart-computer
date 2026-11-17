# Dispatch central — mode d'emploi

## Principe
Tu poses N'IMPORTE QUEL fichier dans :

```
C:/ia_runtime/00_lourd/inbox/
```

Le dispatcher le route automatiquement vers le bon pipeline selon son **nom de fichier** et son **contenu** (aperçu texte extrait localement via PyMuPDF/python-docx).

## Commandes

```bash
# Voir ce qui serait routé sans rien déplacer
python C:/Users/antho/iCloudDrive/ia/dispatch.py --dry-run

# Traiter l'inbox maintenant
python C:/Users/antho/iCloudDrive/ia/dispatch.py

# Voir l'état de l'inbox + des destinations + l'historique
python C:/Users/antho/iCloudDrive/ia/dispatch.py --status

# Surveillance continue (traite automatiquement toutes les 30 s)
python C:/Users/antho/iCloudDrive/ia/dispatch.py --watch
python C:/Users/antho/iCloudDrive/ia/dispatch.py --watch --interval 10
```

## Destinations

| Route | Destination | Exemples de fichiers |
|-------|-------------|---------------------|
| `finance/` | `C:/ia_runtime/00_lourd/finance/input/` | bulletin de paie, relevé CIC/Wise, avis d'impôt, facture EDF, attestation Axa, prêt... |
| `travail/` | `ia/cas_usages/travail/inbox/` | CV, contrat CDI/CDD, avenant, solde de tout compte, entretien annuel... |
| `kb/` | `C:/ia_runtime/00_lourd/kb/raw_pdfs/` | mémoire technique, cahier des charges, norme, procédure, rapport pro... |
| `traduction/` | `ia/cas_usages/traduction/inputs/` | fichiers `_EN`, `-en`, `to_translate`... |
| `voix/` | `C:/ia_runtime/00_lourd/kb/audio_inbox/` | .mp3, .wav, .m4a... (transcription Whisper ensuite) |
| `archive/` | `C:/ia_runtime/00_lourd/inbox_archive/` | aucun mot-clé reconnu → à trier manuellement |

## Personnaliser les règles
Édite simplement :

```
C:/ia_runtime/00_lourd/routes.json
```

Chaque route a :
- `dest` : dossier cible
- `filename_keywords` : mots-clés dans le nom du fichier
- `content_keywords` : mots-clés dans le texte extrait (3 premières pages PDF)
- `priority` : ordre de test (plus petit = testé d'abord)

Exemple — ajouter une route "property" :
```json
"property": {
    "dest": "C:/ia_runtime/01_private/property_inbox",
    "filename_keywords": ["devis", "facture travaux", "diagnostic", "dpe", "taxe fonciere"],
    "content_keywords": ["diagnostic de performance énergétique", "taxe foncière"],
    "priority": 15
}
```

## Sécurité
- **100 % local** — 0 appel réseau (vérifié par grep)
- Déplacement par **copie + vérification SHA-256 + suppression de la source** (compatible iCloud : jamais de `move` direct)
- Historique de chaque dispatch dans `C:/ia_runtime/00_lourd/dispatch_log.jsonl`
- Fichier déjà existant dans la destination → renommé avec suffixe `_1`, `_2`...
- Données sensibles restent sur `C:` (hors iCloud) pour finance/kb/voix

## Chaînage avec les pipelines existants
Une fois dispatché, chaque pipeline reprend la main :
- `finance/input/` → `cash_flow_import.py --dry-run` → validation → `--apply`
- `kb/raw_pdfs/` → `ingest_pdf.py` (ChromaDB local)
- `traduction/inputs/` → `bulk_translate.py`
- `kb/audio_inbox/` → `process_inbox.py` (faster-whisper)
