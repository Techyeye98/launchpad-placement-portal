@echo off
REM Daily use: just start the website. Open http://127.0.0.1:8000
cd /d "%~dp0"
python manage.py runserver
pause
