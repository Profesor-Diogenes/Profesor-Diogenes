@echo off
rem Arranca el bot y, si se cae, lo vuelve a arrancar a los 10 segundos (Windows).
rem Lo que escribe el bot va a bot.log, para saber si esta vivo.
cd /d "%~dp0"
:otra
.venv\Scripts\python.exe -u bot.py >> bot.log 2>&1
timeout /t 10 /nobreak >nul
goto otra
