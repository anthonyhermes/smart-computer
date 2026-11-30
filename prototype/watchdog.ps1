# Watchdog Hermes-local : supervision automatique et persistante.
# - Au demarrage du PC (via Startup, delai 300 s) puis en boucle :
#   * si tri/input contient des fichiers -> `cli.py tri traiter`
#   * sinon -> `prototype/index_registre.py`
# - Le lock mono-runner (tri/.run.lock) protege contre tout doublon de run :
#   si un autre process tient le lock, la commande leve RuntimeError et le
#   watchdog reessaie au tour suivant.
# - Chaque run est resumable (garde-fou RAM -> arret propre RC=0) : le
#   watchdog relance automatiquement au tour suivant.
$ErrorActionPreference = 'Continue'
$proj = 'C:\Users\antho\AppData\Local\hermes-local\smart-computer'
$log = "$proj\prototype\watchdog.log"
function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Out-File -Append -FilePath $log -Encoding utf8 }

Start-Sleep -Seconds 300   # 5 min apres le demarrage, comme convenu

while ($true) {
    try {
        $env:HERMES_TRI_FICHIER_STABLE_S = '0'
        $env:HERMES_EMBED_SUB_BATCH = '16'
        $env:HERMES_OCR_WORKERS = '1'
        $env:HERMES_OCR_IMAGES = '0'
        $env:HERMES_TRI_SKIP_IMAGES = '1'
        $env:HERMES_KB_INDEX_MAX_CHARS = '200000'
        $env:HERMES_TRI_RAM_GARDEFOU_GO = '1.0'
        $py = "$proj\.venv\Scripts\python.exe"
        # Ollama : relancer si le service est arrete (l'updater Ollama le tue parfois)
        try {
            $null = Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 3 -UseBasicParsing -ErrorAction Stop
        } catch {
            Log "watchdog: Ollama down -> relance ollama serve"
            Start-Process -FilePath "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" -ArgumentList 'serve' -WindowStyle Hidden
        }
        $ramLibreGo = [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 1)
        Log "watchdog: RAM libre ${ramLibreGo} Go"

        # Health check (RAM/disque/Ollama, lecture seule) + bench auto si périmé > 7 j
        & $py "$proj\scripts\health_check.py" --log "$proj\rapports\health.log" >> "$proj\prototype\health_auto.log" 2>&1
        Log "watchdog: health_check RC=$LASTEXITCODE"
        & $py "$proj\scripts\bench_auto.py" --max-jours 7 >> "$proj\prototype\bench_auto_run.log" 2>&1
        Log "watchdog: bench_auto RC=$LASTEXITCODE"
        # Maintenance quotidienne du cache (purge TTL 30 j + VACUUM), 1x/jour
        $maintFlag = "$proj\prototype\maintenance_last.txt"
        $aujourdhui = (Get-Date -Format 'yyyy-MM-dd')
        if (-not ((Test-Path $maintFlag) -and ((Get-Content $maintFlag -TotalCount 1) -eq $aujourdhui))) {
            Log "watchdog: maintenance cache (purge TTL 30j + vacuum)"
            & $py "$proj\cli.py" maintenance --purge-cache --ttl-jours 30 --vacuum --rebuild-registre >> "$proj\prototype\maintenance_auto.log" 2>&1
            Log "watchdog: maintenance RC=$LASTEXITCODE"
            $aujourdhui | Out-File -FilePath $maintFlag -Encoding utf8
        }
        $inbox = "$env:USERPROFILE\.hermes_local\tri\input"
        $nb = 0
        if (Test-Path $inbox) {
            $nb = (Get-ChildItem $inbox -File -ErrorAction SilentlyContinue | Where-Object { -not $_.Name.StartsWith('.') } | Measure-Object).Count
        }
        if ($nb -gt 0) {
            Log "watchdog: $nb fichier(s) dans l'inbox -> tri traiter"
            & $py "$proj\cli.py" tri traiter --delai-stabilite 0 --no-ia >> "$proj\prototype\chantier_tri_auto.log" 2>&1
            Log "watchdog: tri traiter RC=$LASTEXITCODE"
            Start-Sleep -Seconds 60
        } else {
            Log "watchdog: inbox vide -> index_registre"
            & $py "$proj\prototype\index_registre.py" >> "$proj\prototype\index_registre_auto.log" 2>&1
            Log "watchdog: index_registre RC=$LASTEXITCODE"
            Start-Sleep -Seconds 300
        }
    } catch {
        Log "watchdog: erreur $_"
        Start-Sleep -Seconds 60
    }
}
