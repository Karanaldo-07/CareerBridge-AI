@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto setup
if not exist "frontend\dist\index.html" goto setup
echo Open http://127.0.0.1:8000 after startup. Ctrl+C stops the server.
".venv\Scripts\python.exe" -m uvicorn backend.api:app --host 127.0.0.1 --port 8000 --no-access-log
exit /b %errorlevel%
:setup
echo Follow Local setup in README.md before starting.
exit /b 1
