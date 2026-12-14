#!/usr/bin/env bash
# Render build command: ./build.sh
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# Load demo data only the first time (set SEED_DEMO=1 in Render env, then remove it)
if [ "$SEED_DEMO" = "1" ]; then python manage.py seed_demo; fi
