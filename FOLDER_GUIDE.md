# AI-604 Launchpad (AI Campus Placement Portal): Folder Guide

Django project. Each "app" folder is one module. Start: double-click `setup_and_run.bat` (first time) or `run.bat`.

| Folder / File | What it is |
| --- | --- |
| `manage.py` | Django commands (runserver, migrate, seed_demo, createsuperuser) |
| `placement/` | Settings (`settings.py`), all URLs (`urls.py`), `context.py` (left menu per role + AI chip) |
| `accounts/` | Custom User with role (Student / Recruiter / TPO), sign up, login, role check (`utils.py`) |
| `students/` | StudentProfile model, profile + resume upload, jobs list, job page, apply, tracker, mock interview pages |
| `recruiters/` | Company model, post/edit job, AI JD writer, ranked applicants, shortlist top N, resume view, CSV |
| `jobs/` | Job and Application models (eligibility rules live in `Job.eligibility`) |
| `tpo/` | Notice + Activity log models, approvals, insights dashboard, students, drives, CSV report, `seed_demo` command |
| `ai_engine/llm.py` | One place to call the LLM (Ollama / Gemini / Groq from `.env`) |
| `ai_engine/skills.py` | Skill dictionary + aliases (js = JavaScript), finds skills in text |
| `ai_engine/resume_parser.py` | Reads resume PDF (pdfplumber): skills, email, phone, CGPA |
| `ai_engine/matcher.py` | Match score = 70% skill overlap + 30% TF-IDF similarity |
| `ai_engine/coach.py` | AI skill-gap roadmap + AI job description writer (with fallbacks) |
| `ai_engine/interviewer.py` | AI mock interview: questions + answer scoring (with question bank fallback) |
| `ai_engine/templatetags/ui.py` | Icons, match-score ring, status colours for templates |
| `templates/` | All HTML pages (base layout, landing, login, student/recruiter/tpo pages, 500 error page) |
| `static/` | `css/app.css` (design system), bundled fonts + Chart.js (works offline), logo |
| `demo_resumes/` | `sample_resume.pdf` to show the resume parser in the demo |
| `tests/` | 35 pytest tests (`.venv\Scripts\python -m pytest`) |
| `docs/` | Report, PPT, VIVA_QA, DEPLOY, CHECK_BEFORE_SUBMIT, figures, screenshots |
| `docs/build/` | Scripts that draw the diagrams, take screenshots and build the report and PPT (see its README) |
| `.env.example` | Copy to `.env`: secret key, database URL, AI provider + keys |
| `build.sh` | Build command for Render (online hosting) |
