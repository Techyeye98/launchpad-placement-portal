# Launchpad · AI Campus Placement Portal (AI-604)

Full-stack Django web app for college placements with three roles and five AI features.

| Role | What they do |
| --- | --- |
| Student | Profile + resume PDF (AI reads skills), jobs ranked by AI match score, eligibility check, apply, tracker, AI skill roadmap, AI mock interview |
| Recruiter | Company profile (verified by TPO), post jobs with AI-written JD, applicants ranked by AI score, shortlist top N, CSV |
| TPO (placement cell) | Approve companies + jobs, insights dashboard (placement %, CTC, funnel, skill gap), students, drives, notices, CSV report |

AI: resume parser (pdfplumber + skill dictionary), match score (70% skills + 30% TF-IDF), skill-gap roadmap (LLM),
mock interview questions + scoring (LLM), JD writer (LLM). Every LLM feature has a rule-based fallback.
LLM provider is set in `.env`: `ollama` (laptop) / `gemini` (free API, live site) / `groq`.

## Run on Windows
- First time: double-click `setup_and_run.bat` (installs, creates DB, loads demo data, starts server)
- Next times: double-click `run.bat`, open http://127.0.0.1:8000
- Demo logins (password `Demo@1234`): student `aarav`, recruiter `zentrix_hr`, placement cell `tpo`
- Admin panel: `python manage.py createsuperuser` then http://127.0.0.1:8000/admin
- Tests: `python -m pytest` (30 tests, no AI model needed)
- Sample resume for the demo: `demo_resumes/sample_resume.pdf`

Online hosting: see `docs/DEPLOY.md`. Viva prep: `docs/VIVA_QA.md`.
