@echo off
rem Double-click this file to start the AI.
cd /d "%~dp0"

rem 1. Is Ollama running? If not, start it in a minimized window and wait.
curl -s -o nul http://localhost:11434/api/version && goto ready
echo Starting Ollama...
start "Ollama" /min ollama serve
set tries=0
:wait
ping -n 2 127.0.0.1 >nul
curl -s -o nul http://localhost:11434/api/version && goto ready
set /a tries+=1
if %tries% lss 30 goto wait
echo Ollama did not start. Open it from the Start menu, then try again.
goto end

rem 2. Run chat.py with this project's own Python, which has the ollama package.
:ready
".venv\Scripts\python.exe" chat.py

rem 3. Keep the window open so you can read any error.
:end
pause
