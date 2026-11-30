@echo off
setlocal
set HERMES_BATCH_DBG=1
set "PYTHON=%~dp0..\..\.venv\Scripts\python.exe"
set "WORK=%~dp0..\.."
echo [batcher] starting lot %1 %2 >> "%WORK%\prototype\batches\runner_boot.log"
"%PYTHON%" -u "%WORK%\prototype\lots\batch_runner.py" %1 %2 >> "%WORK%\prototype\batches\%2_%1.run" 2>&1
echo [batcher] exit %ERRORLEVEL% >> "%WORK%\prototype\batches\runner_boot.log"
