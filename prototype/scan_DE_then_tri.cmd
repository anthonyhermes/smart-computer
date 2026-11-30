@echo off
cd /d C:\Users\antho\AppData\Local\hermes-local\smart-computer
.venv\Scripts\python.exe cli.py scan --dossier /d/ --dossier /e/Users --dossier /e/Saxo --dossier "/e/Image Scan Tool" --dossier /e/UserGuidePDF --ext pdf,doc,docx,dotx,xls,xlsx,xlsm,xlsb,ppt,pptx,pps,txt,md,rtf,csv,tsv,msg,eml,html,htm,pages,numbers,key,odt,ods,odp,epub,djvu --taille-max 2000 --profondeur 12 --no-kb --copier-inbox --rapport C:\tools\hfsexplorer\scan_DE.json > prototype\scan_DE.log 2>&1
echo RC_SCAN=%ERRORLEVEL% >> prototype\scan_DE.log
HERMES_TRI_FICHIER_STABLE_S=0 HERMES_EMBED_SUB_BATCH=16 HERMES_OCR_WORKERS=1 HERMES_OCR_IMAGES=0 HERMES_TRI_SKIP_IMAGES=1 HERMES_KB_INDEX_MAX_CHARS=200000 HERMES_TRI_RAM_GARDEFOU_GO=2.0 .venv\Scripts\python.exe cli.py tri traiter --delai-stabilite 0 --no-ia >> prototype\chantier_tri_DE.log 2>&1
echo RC_TRI=%ERRORLEVEL% >> prototype\chantier_tri_DE.log
echo TERMINE_ALL > prototype\scan_DE_done.flag
