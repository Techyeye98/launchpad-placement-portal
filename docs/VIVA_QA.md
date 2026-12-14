# Launchpad (AI-604): Viva ki taiyari

Upar simple explanation hai, neeche likely viva questions. "Viva line" English mein bolne layak hai, samjhaya Hinglish mein hai.

---

## 1. Project ek line mein

**Launchpad ek AI campus placement portal hai.** Student profile + resume daalta hai, recruiter job post karta hai, TPO (Training & Placement Officer) sab approve aur track karta hai. AI har student ko har job ke liye 0-100 match score deta hai aur batata hai kaunsi skills match hui aur kaunsi missing hain.

> Viva line: "Launchpad is a full-stack placement portal built with Django. It has three roles, Student, Recruiter and TPO, checks eligibility automatically, and uses an explainable AI match score plus an LLM for skill roadmaps, mock interviews and job description drafting."

## 2. Problem kya solve karta hai
1. Placement data Excel/Google Forms/WhatsApp mein bikhra hota hai. Ek hi data baar baar bharna padta hai.
2. Eligibility (CGPA, backlogs, course) haath se check hoti hai, galti hoti hai.
3. Recruiter sirf CGPA se shortlist karta hai, skills ignore.
4. Student ko pata nahi kyun reject hua ya kya seekhna hai.
5. TPO ko live picture nahi milti (kitne placed, average CTC, skill gap).

## 3. Tech stack (har library kyun)
| Part | Kya use kiya | Kyun |
|---|---|---|
| Backend | **Django 5.2** (Python) | Login, ORM, admin, CSRF, forms sab built-in. MVT pattern. |
| Frontend | Django templates + apna CSS + thoda JS | Fast, koi React build nahi. Fonts aur Chart.js project ke andar, offline chalte hain. |
| Charts | **Chart.js** | TPO dashboard ke bar/doughnut charts. |
| Database | **SQLite** (laptop), **PostgreSQL / Neon** (online) | Same code, sirf `DATABASE_URL` badlo (`dj-database-url`). |
| Resume read | **pdfplumber** | PDF se text nikalta hai. |
| Match | **scikit-learn** (TfidfVectorizer + cosine similarity) | Text similarity. |
| LLM | **Qwen 2.5 7B via Ollama** (local), Gemini/Groq (online) | Roadmap, mock interview, JD writer. Plain `requests` se call. |
| Static files | **WhiteNoise** | Production mein CSS/JS serve. |
| Server | **Gunicorn** + Render | Free online hosting. |
| Testing | **pytest + pytest-django** | 35 automated tests. |

## 4. Model / training
- **Koi model train nahi kiya.** Match score ek formula hai (explainable), ML training nahi.
- LLM = **Qwen 2.5 7B** (Alibaba, open-source), pre-trained, Ollama se laptop GPU pe chalta hai. Hum sirf prompt dete hain aur JSON answer lete hain.
- LLM band ho ya galat JSON de, toh **rule-based fallback** chalta hai. Isliye app kabhi rukta nahi.

> Viva line: "We did not train any model. The match score is a transparent formula, and the LLM is a pre-trained Qwen 2.5 7B used through prompts, with a rule-based fallback for every feature."

## 5. Match score kaise banta hai (sabse important)
1. Student skills aur job required skills ko **normalise** karo (aliases: "reactjs" → React, "sklearn" → Scikit-learn).
2. **Skill overlap S** = matched skills / required skills × 100.
3. **TF-IDF similarity T** = student (skills + resume text) vs job (title + skills + description) ka cosine similarity, ×2.5, max 100 (short text ki similarity kam aati hai isliye scale).
4. **Score = 0.7 × S + 0.3 × T**.
5. Label: Strong 75+, Good 55+, Fair 35+, Low.
6. Screen pe green = matched, dashed red = missing skills.

Kyun 70/30? Skills recruiter ke liye seedha important hain (70%), text similarity extra context deti hai (projects, description) (30%).

**Fairness:** score mein sirf skills aur text. Naam, gender, photo, college, CGPA score mein nahi. CGPA sirf eligibility rule hai jo recruiter ne khud set kiya.

## 6. Paanch AI features
1. **Resume parser:** pdfplumber + regex + 88 skills + 34 aliases wali dictionary → skills, email, phone, CGPA nikalta hai, profile mein merge.
2. **AI match score:** upar wala formula. Jobs list score se sorted.
3. **Skill-gap roadmap:** missing skills LLM ko → 3-week plan + free resources. Fallback: fixed template.
4. **Mock interview:** LLM 5 questions banata hai (3 technical + 2 HR), har answer 0-10 score + feedback. Safety: khaali answer = 0, 8 words se chhota answer max 3.
5. **AI JD writer:** recruiter title + skills daale, LLM job description draft karta hai.

## 7. Roles aur workflow
- **Student:** register → profile + resume → jobs (match score) → eligibility check → apply → tracker (Applied → Shortlisted → Interview → Selected) → roadmap / mock interview.
- **Recruiter:** register (company ke saath) → TPO verify kare → job post (PENDING) → TPO approve → OPEN → applicants AI score se ranked → "shortlist top N" → status update → CSV export.
- **TPO:** company verify/block, job approve/reject, students filter, drives, notices, dashboard (placement rate, avg/max CTC, funnel, course-wise, skill gap), CSV report.

## 8. Database (ER)
Tables: **User** (role), **StudentProfile** (1-1 User), **Company** (1-1 recruiter User), **Job** (FK Company), **Application** (FK Job + FK Student, unique together, score/matched/missing), **MockInterview**, **Notice**, **Activity** (audit log).
Ek student ek job pe sirf ek baar apply kar sakta hai: `unique_together (job, student)`.

## 9. SDLC
**Iterative / incremental model.** 4 increments: (1) accounts + roles, (2) jobs + eligibility + apply, (3) AI engine, (4) TPO dashboard + UI polish. Har increment ke baad test aur feedback.
Documents: SRS (ch. 3: purpose, definitions, user classes, FR, NFR, constraints), design (ch. 4: architecture, use case, ER, DFD 0/1, flowchart, data dictionary), testing (ch. 7), deployment (ch. 8), user manual (ch. 9).

## 10. Security
- Password hashed (Django PBKDF2), password validators.
- Har page pe `role_required`: student TPO page khole toh 403.
- CSRF token har form pe. ORM = parametrised queries, SQL injection nahi.
- Resume sirf PDF, max 3 MB. Koi public /media/ link nahi: resume sirf student khud ya woh company dekh sakti hai jahan student ne apply kiya (view check karta hai).
- Secrets `.env` mein, GitHub pe nahi. Production mein DEBUG off, SECRET_KEY zaroori, secure cookies, HTTPS redirect + HSTS.
- Galat input (jaise `?top=abc`) pe 500 error nahi, message ya 404 aata hai.

## 11. Testing
- **35 automated tests** (pytest): matcher, skills aliases, parser, eligibility, apply twice block, role 403, LLM fallback (fake LLM), CSV export, galat URL values pe crash nahi, private resume, admin-created users...
- **13 manual tests** real Qwen ke saath laptop pe, sab pass.
- Live test mein 4 bugs mile aur fix: (1) list ordering lost, (2) LLM ne 4-word answer ko 6/10 diya → code cap, (3) "N/A" skill chip, (4) 800px pe topbar wrap.

---

## Likely viva questions

**Q. Django hi kyun, Flask kyun nahi?**
Django mein login, admin panel, ORM, forms, CSRF sab built-in hai. 3 roles wale bade app ke liye kam code aur zyada security. Flask mein yeh sab alag libraries se jodna padta.

**Q. MVT kya hai?**
Model (database tables, `models.py`), View (logic, `views.py`), Template (HTML). URL → view → model se data → template render.

**Q. ORM kya hai?**
Object Relational Mapper. Python class = table, object = row. SQL likhna nahi padta: `Job.objects.filter(status="OPEN")`.

**Q. TF-IDF kya hai?**
Term Frequency × Inverse Document Frequency. Jo word ek document mein zyada aur baaki mein kam aaye uska weight zyada. Text ko number vector bana deta hai.

**Q. Cosine similarity?**
Do vectors ke beech angle ka cos. 1 = same direction (similar text), 0 = kuch common nahi.

**Q. LLM galat answer de toh?**
Output JSON mein maangte hain, `parse_json` check karta hai. Galat ho ya Ollama band ho toh fallback. Interview score pe code rules (khaali = 0, chhota answer max 3). Final decision hamesha recruiter ka.

**Q. AI biased toh nahi?**
Score mein sirf skills + text. Naam, gender, photo nahi. Har score ke saath matched/missing dikhta hai (explainable). AI sirf suggestion, status recruiter badalta hai.

**Q. Offline chalega?**
Haan. SQLite + Ollama + local fonts/Chart.js. Internet nahi chahiye.

**Q. Online kaise deploy karoge?**
GitHub → Render (Gunicorn + WhiteNoise), DB Neon PostgreSQL, LLM Gemini API. `.env` variables Render mein. Steps `docs/DEPLOY.md` mein.

**Q. Eligibility kaise check hoti hai?**
`Job.eligibility(profile)` reasons ki list deta hai: CGPA kam, backlogs zyada, course allowed nahi, job closed, deadline gayi, already applied. List khaali = eligible.

**Q. Ek recruiter fake company bana de toh?**
Company register hote hi unapproved. TPO verify kare tabhi job publish hoti hai. Har action Activity log mein.

**Q. Resume image (scanned) ho toh?**
pdfplumber text nahi nikal payega. Limitation hai; future scope mein OCR (Tesseract).

**Q. Kitne users handle karega?**
College level (hazaar students) ke liye kaafi. PostgreSQL + Gunicorn workers badha ke scale. Match score fast hai (LLM nahi lagta).

**Q. Qwen 7B kyun, bada model kyun nahi?**
6 GB VRAM GPU pe Q4 7B fit hota hai, 7-27 sec mein answer. Bada model laptop pe nahi chalega. Online Gemini use kar sakte hain.

**Q. Tests kaise chalate ho?**
`python -m pytest`. Tests mein LLM fake hota hai (set_fake), isliye Ollama ke bina bhi pass.

**Q. Tumhara contribution / kya naya hai?**
Explainable match score (sirf number nahi, kyun bhi), har AI feature ka fallback, eligibility auto-check, TPO ka live dashboard, sab ek portal mein.

**Q. Future scope?**
Email/WhatsApp alerts, online aptitude test, OCR, sentence-embeddings se better matching, mobile app (REST API).
