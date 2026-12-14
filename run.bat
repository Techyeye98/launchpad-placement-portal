@echo off
REM Daily use: start the website, then open http://127.0.0.1:8000  (Ctrl+C stops it)
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo First run setup_and_run.bat once to install everything.
    pause
    exit /b 1
)
.venv\Scripts\python.exe manage.py runserver
pause
