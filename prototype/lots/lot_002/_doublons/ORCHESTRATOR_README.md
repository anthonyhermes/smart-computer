# Orchestrateur de pipelines

## Principe
`C:/ia_runtime/00_lourd/inbox/` (dispatch) route les fichiers → chaque dossier d'arrivée est surveillé par `ia/orchestrator.py` qui lance le traitement local.

## Commandes
```bash
python C:/Users/antho/iCloudDrive/ia/orchestrator.py            # boucle 30 s (actif en permanence, PID Hermes + Startup Windows)
python C:/Users/antho/iCloudDrive/ia/orchestrator.py --once     # un seul passage (aussi : bureau > "Orchestrateur Pipelines.bat")
python C:/Users/antho/iCloudDrive/ia/orchestrator.py --status   # etat des 5 dossiers surveilles
python C:/Users/antho/iCloudDrive/ia/orchestrator.py --dry-run  # simule
```

## Ce qui tourne en AUTO vs DRY-RUN
| Dossier | Action | Auto ? |
|---|---|---|
| `finance/input/` | `cash_flow_import.py --dry-run` + CSV validation | DRY-RUN (--apply manuel, fichiers gardés) |
| `kb/raw_pdfs/` | `ingest_pdf.py <file> --scope pro` → ChromaDB | AUTO (déplacé vers `raw_pdfs_processed/`) |
| `kb/audio_inbox/` | transcription Whisper `process_inbox.py` | AUTO |
| `traduction/inputs/` | `bulk_translate.py --dry-run` | DRY-RUN (API Mistral = manuel) |
| `travail/inbox/` | déplacé vers `inbox_recu/` + log | AUTO (réception seule) |

## Fichiers
- Config éditable : `C:/ia_runtime/00_lourd/orchestrator_config.json`
- Log de chaque action : `C:/ia_runtime/00_lourd/orchestrator_log.jsonl`
- Locks anti-concurrence : `C:/ia_runtime/00_lourd/orchestrator_locks/`
- Startup Windows : `Startup/orchestrator_watch.bat` (pythonw, minimisé)

## Securite
- 0 appel réseau dans orchestrator.py (grep vérifié)
- Jamais d'écriture en base finance sans approbation humaine (--apply exclu)
- Jamais d'appel API payant auto (traduction en --dry-run)
- Subprocess isolés + timeouts : un crash d'un pipeline n'arrête pas la boucle
