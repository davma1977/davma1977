@echo off
setlocal

REM --- Edita esto ---
set CHANNEL=@nombre_del_canal
set LANGUAGES=es,en

REM --- No hace falta tocar lo de abajo ---
set SCRIPT_DIR=%~dp0
set OUTPUT_DIR=%SCRIPT_DIR%transcripts
set LOGFILE=%SCRIPT_DIR%run_log.txt

cd /d "%SCRIPT_DIR%"

echo [%date% %time%] Iniciando scraping de %CHANNEL% >> "%LOGFILE%"
python extract_transcripts.py "%CHANNEL%" -o "%OUTPUT_DIR%" -l %LANGUAGES% >> "%LOGFILE%" 2>&1
echo [%date% %time%] Terminado (codigo de salida %ERRORLEVEL%) >> "%LOGFILE%"

endlocal
