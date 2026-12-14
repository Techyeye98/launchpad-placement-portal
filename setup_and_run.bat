@echo off
REM First time on a new laptop: creates a virtual environment, installs libraries,
REM creates the database, loads demo data and starts the site at http://127.0.0.1:8000
cd /d "%~dp0"

REM 1. Find Python 3.10+ (the "py" launcher is installed by the python.org installer)
set PY=
where py >nul 2>nul && set PY=py -3
if not defined PY (
    where python >nul 2>nul && set PY=python
)
if not defined PY (
    echo Python was not found. Install Python 3.10 or newer from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during setup. Then run this file again.
    pause
    exit /b 1
)
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo Python 3.10 or newer is needed. Install it from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 2. Virtual environment so the project libraries do not mix with other projects
if not exist .venv\Scripts\python.exe (
    echo Creating virtual environment .venv ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo Could not create the virtual environment.
        pause
        exit /b 1
    )
)
set VPY=.venv\Scripts\python.exe

REM 3. Settings file (never upload .env to GitHub)
if not exist .env copy .env.example .env >nul

REM 4. Libraries, database, demo data
%VPY% -m pip install --upgrade pip
%VPY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo Installing libraries failed. Check the internet connection and run this file again.
    pause
    exit /b 1
)
%VPY% manage.py migrate
if errorlevel 1 (
    echo Database setup failed.
    pause
    exit /b 1
)
%VPY% manage.py seed_demo

echo.
echo Setup done. Open http://127.0.0.1:8000  (demo password Demo@1234)
echo Press Ctrl+C in this window to stop the server.
%VPY% manage.py runserver
pause
