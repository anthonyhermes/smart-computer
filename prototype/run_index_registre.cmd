@echo off
rem attendre 5 min apres le logon (laisse le PC et Ollama demarrer)
timeout /t 300 /nobreak >nul
cd /d C:\Users\antho\AppData\Local\hermes-local\smart-computer
set HERMES_TRI_FICHIER_STABLE_S=0
set HERMES_EMBED_SUB_BATCH=16
set HERMES_OCR_WORKERS=2
set HERMES_TRI_RAM_GARDEFOU_GO=2.0
.venv\Scripts\python.exe prototype\index_registre.py >> prototype\index_registre.log 2>&1
echo RC=%ERRORLEVEL% >> prototype\index_registre.log
