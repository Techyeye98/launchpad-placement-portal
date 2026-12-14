@echo off
REM First time on a new laptop: installs libraries, creates the database, loads demo data, starts the site.
cd /d "%~dp0"
if not exist .env copy .env.example .env
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
echo.
echo Open http://127.0.0.1:8000  (demo password Demo@1234)
python manage.py runserver
pause
