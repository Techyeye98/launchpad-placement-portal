# Launchpad · AI Campus Placement Portal (AI-604)

TYBCA (AI) Sem 6 project, SASCMA English Medium College, Surat (VNSGU).
Full-stack Django web app for college placements with three roles and five AI features.

| Role | What they do |
| --- | --- |
| Student | Profile + resume PDF (AI reads skills), jobs ranked by AI match score, eligibility check, apply, tracker, AI skill roadmap, AI mock interview |
| Recruiter | Company profile (verified by TPO), post jobs with AI-written JD, applicants ranked by AI score, shortlist top N, CSV |
| TPO (placement cell) | Approve companies + jobs, insights dashboard (placement %, CTC, funnel, skill gap), students, drives, notices, CSV report |

AI: resume parser (pdfplumber + skill dictionary), match score (70% skills + 30% TF-IDF), skill-gap roadmap (LLM),
mock interview questions + scoring (LLM), JD writer (LLM). Every LLM feature has a rule-based fallback, so the
portal works even when no model is running. The LLM provider is set in `.env`: `ollama` (laptop) / `gemini` / `groq`.

## Run on a fresh Windows laptop

1. Install **Python 3.10 or newer** from https://www.python.org/downloads/ and tick **"Add python.exe to PATH"**.
2. Download the project (GitHub → Code → Download ZIP, then extract) or `git clone` it.
3. Double-click **`setup_and_run.bat`**. It:
   - creates a virtual environment in `.venv` (libraries stay inside the project),
   - installs `requirements.txt`,
   - copies `.env.example` to `.env`,
   - creates the SQLite database and loads demo data,
   - starts the site at **http://127.0.0.1:8000**.
4. Next days: double-click **`run.bat`**. Press `Ctrl+C` in the black window to stop the server.

Demo logins (password `Demo@1234`): student `aarav`, recruiter `zentrix_hr`, placement cell `tpo`.
Sample resume to upload on the student profile: `demo_resumes\sample_resume.pdf`.

### Real AI model (optional)
Without a model the AI pages use their rule-based fallbacks. For the real model on the laptop:
install Ollama from https://ollama.com, then run `ollama pull qwen2.5:7b` once (about 4.7 GB) and keep Ollama
running. For Gemini instead, set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY=...` in `.env`.

### Same steps by hand (PowerShell or cmd, inside the project folder)
```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py seed_demo
.venv\Scripts\python manage.py runserver
```

### Other commands
- Tests (35, no AI model or internet needed): `.venv\Scripts\python -m pytest`
- Admin panel: `.venv\Scripts\python manage.py createsuperuser`, then http://127.0.0.1:8000/admin
  (a superuser is treated as the placement cell inside the portal)
- Reset demo data: `.venv\Scripts\python manage.py seed_demo`

### If something goes wrong
- *"Python was not found"*: reinstall Python with "Add python.exe to PATH" ticked, then open a new window.
- *Port 8000 already in use*: close the other server window, or run `.venv\Scripts\python manage.py runserver 8001`.
- *pip install fails*: check the internet connection and run `setup_and_run.bat` again.

## Documents
- Report: `docs/AI604_Launchpad_Report.docx` / `.pdf`, presentation: `docs/AI604_Launchpad_Presentation.pptx`
- Online hosting (Render + Neon + Gemini): `docs/DEPLOY.md`. Viva prep: `docs/VIVA_QA.md`.
- Rebuild figures, screenshots, report and PPT: see `docs/build/README.md`.

Never upload `.env` (it holds the secret key and API keys); it is listed in `.gitignore`.
