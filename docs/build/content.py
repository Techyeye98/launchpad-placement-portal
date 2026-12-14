# Report content for AI-604 Launchpad: AI Campus Placement Portal.  Each chapter: (title, [items])
# item types: ("p", text) | ("h", text) | ("b", [bullets]) | ("t", header, rows, widths, caption, key)
#             ("img", file, caption, width, key) | ("shot", key, caption) | ("manual", None)
# Figures and tables are numbered by the builder. Write {fig:key} or {tab:key} in any text to get "Figure N" / "Table N".
# {tests} is replaced by the number of automated tests found in tests/.
TITLE = "LAUNCHPAD"
SUBTITLE = "(AI Campus Placement Portal)"
HEADER = "Launchpad: AI Campus Placement Portal"
SUBJECT = "(PROJECT, AI-604)"

ABSTRACT = [
    "Campus placement in most colleges is still run with spreadsheets, Google Forms and WhatsApp groups. Students do "
    "not know which jobs suit their profile or why they were not shortlisted, recruiters receive long unsorted lists "
    "of applicants, and the Training and Placement Officer (TPO) spends hours merging sheets to answer simple "
    "questions such as how many students are placed.",
    "Launchpad is a full-stack web application that runs the whole placement drive in one place for three roles: "
    "Student, Recruiter and TPO. It was built with Django (Python) following the complete Software Development Life "
    "Cycle: requirement analysis and SRS, design with use case, ER and data flow diagrams, implementation, testing and "
    "deployment. Students build a profile and upload a resume PDF, see every job with an AI match score and an "
    "eligibility check, apply, and track each application. Recruiters post jobs, get applicants ranked by the match "
    "score and shortlist the top candidates in one click. The TPO verifies companies and jobs and watches a live "
    "dashboard of placement rate, salary, application funnel and the skill gap between what companies ask for and "
    "what students know.",
    "Five AI features are built in: a resume parser (pdfplumber with a skill dictionary of aliases), an explainable "
    "match score (70% skill overlap and 30% TF-IDF text similarity), an AI skill-gap roadmap, an AI mock interview "
    "that writes questions from the job and scores each answer, and an AI job description writer. The language model "
    "runs locally with Qwen 2.5 7B through Ollama or online with Google Gemini, and every AI feature has a rule-based "
    "fallback so the portal never stops working. The system was verified with {tests} automated tests and manual tests "
    "on the laptop with the real model.",
]
KEYWORDS = ("Keywords: Web Application, Django, SDLC, Campus Placement, Resume Parsing, TF-IDF, Job Matching, Large "
            "Language Model, Ollama, Gemini, PostgreSQL, Role-Based Access.")

CH = []
CH.append(("Introduction", [
    ("h", "1.1 Background"),
    ("p", "Every year the placement cell of a college invites companies, collects student data, shares job details and "
          "follows each student through tests and interviews. The final placement record affects the college's "
          "reputation and NAAC/NIRF data, and for students it is the start of their career. Yet in most colleges the "
          "process is manual: student data is collected again for every company through a new Google Form, job "
          "details are forwarded on WhatsApp, and results are typed into Excel sheets."),
    ("p", "Modern web frameworks and Artificial Intelligence make it possible to automate most of this work. A single "
          "web portal can hold one verified profile per student, check eligibility automatically and keep every "
          "status in a database. AI can read resumes, compare them with job descriptions, explain the gap and help "
          "students prepare. This project applies both: a complete software engineering process and practical AI."),
    ("h", "1.2 Problem Statement"),
    ("p", "The current manual process has five problems. First, repeated data entry: students fill the same details for "
          "every drive, and mistakes in CGPA or backlogs are common. Second, no guidance: students apply blindly and do "
          "not know which skills they are missing. Third, unsorted applicants: recruiters receive hundreds of rows and "
          "shortlist by CGPA only, which ignores real skills. Fourth, no live tracking: students do not know the "
          "status of their application and the TPO cannot see the placement rate without manual counting. Fifth, no "
          "preparation support: students get few chances to practise interviews before the real one."),
    ("h", "1.3 Objectives"),
    ("b", ["Build a full-stack web application with a frontend, a backend and a relational database following the SDLC.",
           "Support three roles with role-based access: Student, Recruiter and Training & Placement Officer (TPO).",
           "Check eligibility (CGPA, backlogs, course, deadline) automatically before a student can apply.",
           "Read resume PDFs automatically and add the skills found to the student profile.",
           "Calculate an explainable AI match score between a student and a job, and rank applicants by it.",
           "Use a Large Language Model for a skill-gap roadmap, a mock interview with scoring and a job description writer.",
           "Give the TPO approvals, a live analytics dashboard, notices and a downloadable placement report.",
           "Test the system with automated and manual tests and prepare it for free online deployment."]),
    ("h", "1.4 Scope of the Project"),
    ("p", "The portal covers one college and one placement season (batch 2027). It handles student and company "
          "registration, profiles, job posting, approval, eligibility, applications, shortlisting, status tracking, "
          "notices, analytics and reports, plus the five AI features. Aptitude test conduction, video interviews, "
          "offer letter e-signing and payment of fees are outside the scope and listed as future work."),
]))

CH.append(("Literature Review and Existing System", [
    ("h", "2.1 Existing System in Colleges"),
    ("p", "In the existing system the TPO collects student details through Google Forms, keeps them in Excel, and "
          "shares job notices on WhatsApp groups and notice boards. Companies send job descriptions by email. "
          "Eligibility is checked by filtering the sheet by hand, and shortlists are sent back as new sheets. "
          "There is no single record of who applied where, and reports are prepared manually at the end of the year."),
    ("h", "2.2 Commercial Placement Platforms"),
    ("p", "Commercial platforms such as Superset, Naukri Campus and LinkedIn Jobs solve parts of the problem. They "
          "offer job listings and application tracking, but they are paid for colleges, are not customised to the "
          "local rules of a university, and their ranking algorithms are hidden. Students rarely get an explanation "
          "of why they fit or do not fit a job."),
    ("h", "2.3 Resume Parsing"),
    ("p", "Resume parsing means extracting structured data (name, contact, education, skills) from an unstructured "
          "document. Rule-based parsers use regular expressions and dictionaries; machine learning parsers use named "
          "entity recognition. For a college with mostly text-based PDF resumes, a dictionary of skills with aliases "
          "(for example js, JavaScript) gives good accuracy, is fast and is easy to explain in a viva."),
    ("h", "2.4 Text Similarity and Job Matching"),
    ("p", "TF-IDF (Term Frequency - Inverse Document Frequency) turns a text into a vector in which common words get a "
          "low weight and specific words get a high weight. Cosine similarity between the resume vector and the job "
          "vector measures how similar the two texts are, from 0 to 1. Research on job recommendation combines such "
          "content-based similarity with explicit skill matching, because skills are the strongest signal of fit."),
    ("h", "2.5 Large Language Models in Recruitment"),
    ("p", "Large Language Models (LLMs) such as Qwen, Llama and Gemini can write job descriptions, generate interview "
          "questions and give feedback on answers in natural language. Open models can run on a laptop with Ollama, "
          "which keeps student data private; cloud models such as Gemini give faster replies for an online demo. "
          "Studies also warn that AI hiring tools can be biased, so a fair system must explain its scores and keep the "
          "final decision with a human."),
    ("h", "2.6 Web Frameworks"),
    ("p", "Django is a high-level Python web framework that follows the Model-View-Template (MVT) pattern. It provides "
          "an Object Relational Mapper (ORM) for the database, a login and permission system, form validation, an "
          "automatic admin panel, and protection against common attacks such as SQL injection, cross-site scripting "
          "(XSS) and cross-site request forgery (CSRF). Because the AI code is also in Python, Django lets the whole "
          "project use one language."),
]))

FR = [
    ["FR1", "All", "Register, log in and log out; each user has exactly one role"],
    ["FR2", "Student", "Create and update profile: course, CGPA, backlogs, skills, links, resume PDF"],
    ["FR3", "Student", "Resume parser reads the PDF and adds found skills automatically"],
    ["FR4", "Student", "List open jobs with AI match score, search, filter by type and sort by match/CTC/deadline"],
    ["FR5", "Student", "See job details, eligibility result, matched and missing skills"],
    ["FR6", "Student", "Apply once per job only if eligible; withdraw while status is Applied"],
    ["FR7", "Student", "Track every application through Applied, Shortlisted, Interview, Selected/Rejected"],
    ["FR8", "Student", "Generate an AI skill-gap roadmap for a job"],
    ["FR9", "Student", "Take an AI mock interview and see score, feedback and model answers"],
    ["FR10", "Recruiter", "Create company profile; post, edit and close jobs with eligibility rules"],
    ["FR11", "Recruiter", "Draft a job description with AI"],
    ["FR12", "Recruiter", "View applicants ranked by match score, open profile and resume, update status"],
    ["FR13", "Recruiter", "Shortlist the top N applicants by score in one click; export applicants as CSV"],
    ["FR14", "TPO", "Verify or block companies; publish or reject job posts"],
    ["FR15", "TPO", "Dashboard: placement rate, CTC, recruiters, application funnel, course-wise and skill gap"],
    ["FR16", "TPO", "View and filter students; view drives; publish notices; download placement report CSV"],
    ["FR17", "System", "Log important actions (audit trail)"],
]

CH.append(("Planning and Requirement Analysis (SRS)", [
    ("h", "3.1 SDLC Model Used"),
    ("p", "The project followed the Iterative (incremental) model of the SDLC. After a short planning and requirement "
          "phase, the system was built in four increments, and each increment went through design, coding and "
          "testing before the next one started: (1) accounts, roles and database; (2) student and recruiter modules "
          "with eligibility; (3) AI engine: parser, matcher, roadmap, interview and JD writer; (4) TPO dashboard, user "
          "interface polish, testing and deployment. This model suited a small team, because a working version was "
          "always available to show and feedback from each increment improved the next."),
    ("h", "3.2 Project Plan"),
    ("p", "{tab:plan} shows how the twelve weeks of the semester were used."),
    ("t", ["Phase", "Work done", "Duration"], [
        ["Planning", "Topic selection, study of current process, feasibility, team roles", "Week 1"],
        ["Requirement analysis", "Interviews with students/TPO, SRS, use cases", "Week 2"],
        ["Design", "Architecture, ER diagram, DFD, data dictionary, UI wireframes", "Weeks 3-4"],
        ["Increment 1-2", "Accounts, roles, models, student and recruiter modules", "Weeks 5-7"],
        ["Increment 3", "AI engine: parser, match score, roadmap, interview, JD writer", "Weeks 8-9"],
        ["Increment 4", "TPO dashboard, UI design system, notices, reports", "Week 10"],
        ["Testing", "Automated tests, manual tests with the real LLM, bug fixing", "Week 11"],
        ["Deployment + docs", "Local setup scripts, online deployment guide, report, PPT", "Week 12"]], [3.6, 8.8, 2.6],
     "Project plan (12 weeks).", "plan"),
    ("h", "3.3 Feasibility Study"),
    ("t", ["Type", "Finding"], [
        ["Technical", "Python, Django, scikit-learn and Ollama are free and run on the team laptop (i5, 16 GB RAM, RTX 4050 6 GB). The team already knows Python."],
        ["Economic", "All software is open source. Online hosting uses free tiers (Render, Neon PostgreSQL, Gemini API free quota). Cost: zero."],
        ["Operational", "Students, recruiters and the TPO already use web forms; the portal uses the same browser and is simpler than spreadsheets."],
        ["Schedule", "The iterative plan fits in one semester (12 weeks) with two members."],
        ["Legal / ethical", "Only data the student enters is stored; resumes are visible only to the student and companies the student applied to; AI score is advisory."]], [3.0, 12.0],
     "Feasibility study.", "feas"),
    ("h", "3.4 SRS: Purpose, Scope and Definitions"),
    ("p", "This Software Requirements Specification follows the structure of IEEE Std 830. Its purpose is to state "
          "what Launchpad must do, for whom and under which limits, so that design, coding and testing can be checked "
          "against it. The product is a web portal for one college's placement season; its scope is given in 1.4. "
          "The terms used in this report are defined in {tab:terms}."),
    ("t", ["Term", "Meaning"], [
        ["TPO", "Training and Placement Officer; runs the placement cell and approves companies and jobs"],
        ["Drive", "One job opening posted by a company for the current batch"],
        ["Eligibility", "The job's rules on CGPA, backlogs, course and deadline"],
        ["Match score", "0-100 number that shows how well a student's skills and profile fit a job"],
        ["LLM", "Large Language Model, a model that reads and writes natural language (Qwen, Gemini)"],
        ["Fallback", "The rule-based answer used when no LLM is reachable"],
        ["CTC / LPA", "Cost to company, in lakh rupees per annum"]], [3.0, 12.0], "Definitions used in the SRS.", "terms"),
    ("h", "3.5 User Classes and Characteristics"),
    ("t", ["User class", "Characteristics", "Main needs"], [
        ["Student", "Final-year BCA, BCA (AI), BBA, B.Com or M.Sc IT student; uses a phone or laptop browser",
         "One profile, eligible jobs, why they fit, preparation, status"],
        ["Recruiter", "HR person of a visiting company; uses the portal for a few drives a year",
         "Post jobs quickly, ranked applicants, shortlist, export"],
        ["TPO", "College staff; one account; responsible for the placement record",
         "Approve companies and jobs, live numbers, notices, reports"],
        ["Administrator", "Developer or college IT; uses the Django admin panel",
         "Fix data, create accounts; a superuser is treated as TPO"]], [3.0, 6.8, 5.2], "User classes.", "users"),
    ("h", "3.6 Functional Requirements"),
    ("p", "{tab:fr} lists the functional requirements. Each one is covered by at least one test in Chapter 7."),
    ("t", ["ID", "Role", "Requirement"], FR, [1.5, 2.3, 11.2], "Functional requirements.", "fr"),
    ("h", "3.7 Non-Functional Requirements"),
    ("b", ["Security: hashed passwords, role-based access on every page, CSRF protection, private resume download, input validation.",
           "Performance: every normal page loads in under one second with the demo data; AI calls show a progress label.",
           "Reliability: if the LLM is offline, every AI feature falls back to rules, so no page breaks.",
           "Usability: one consistent design system, clear status colours, empty states and helpful error messages.",
           "Portability: runs on Windows with SQLite, and online on Linux with PostgreSQL, by changing only the .env file.",
           "Maintainability: one Django app per module, one file per AI feature, {tests} automated tests.",
           "Fairness: the match score uses only skills and text, never name, gender, photo or college."]),
    ("h", "3.8 Assumptions and Constraints"),
    ("b", ["Resumes are text-based PDFs (exported from Word or an online builder); scanned images are not read.",
           "Each student has one account and enters true academic data; the TPO can check it against college records.",
           "The laptop demo has Ollama with Qwen 2.5 7B; without it the AI features still work with their fallbacks.",
           "Free hosting tiers are used online, so the server may sleep and uploaded files are not permanent.",
           "The portal is in English and serves one college and one batch at a time."]),
    ("h", "3.9 Hardware and Software Requirements"),
    ("t", ["Item", "Minimum", "Used in this project"], [
        ["Processor", "Dual-core 2 GHz", "Intel Core i5-13450HX"],
        ["RAM", "4 GB (8 GB with Ollama)", "16 GB DDR5"],
        ["GPU (optional)", "Not required (cloud LLM)", "NVIDIA RTX 4050 6 GB for Ollama"],
        ["Operating system", "Windows 10 / Linux / macOS", "Windows 11"],
        ["Language", "Python 3.10+", "Python 3.14"],
        ["Framework", "Django 5.2", "Django 5.2 LTS"],
        ["Database", "SQLite / PostgreSQL", "SQLite (laptop), PostgreSQL (online)"],
        ["Browser", "Any modern browser", "Chrome / Edge"]], [3.6, 5.4, 6.0], "Hardware and software requirements.", "hw"),
    ("h", "3.10 Technology Stack"),
    ("t", ["Layer", "Technology", "Why"], [
        ["Frontend", "Django templates, custom CSS design system, vanilla JavaScript, Chart.js", "Server-rendered pages are fast and simple; no extra build step"],
        ["Backend", "Python 3, Django 5.2", "MVT, ORM, auth, admin and security built in"],
        ["Database", "SQLite / PostgreSQL via Django ORM", "Same code for laptop and cloud"],
        ["AI - parsing", "pdfplumber + regular expressions + skill dictionary", "Reads text PDFs reliably"],
        ["AI - matching", "scikit-learn TfidfVectorizer + cosine similarity", "Explainable, no training data needed"],
        ["AI - generation", "Qwen 2.5 7B via Ollama, Google Gemini, Groq (switch in .env)", "Local privacy or fast cloud"],
        ["Testing", "pytest, pytest-django", "Automated unit and integration tests"],
        ["Deployment", "Gunicorn, WhiteNoise, Render, Neon PostgreSQL", "Free tiers"]], [3.0, 6.6, 5.4],
     "Technology stack.", "stack"),
]))

DD = {
    "accounts_user": [["id", "BigInt (PK)", "Primary key"], ["username", "Varchar(150), unique", "Login name"],
                      ["password", "Varchar(128)", "PBKDF2 hash"], ["first_name, last_name, email", "Varchar", "Contact"],
                      ["role", "Varchar(10)", "STUDENT / RECRUITER / TPO"]],
    "students_studentprofile": [["id", "BigInt (PK)", "Primary key"], ["user_id", "FK -> user, unique", "One profile per user"],
                                ["enrollment_no, course, grad_year", "Varchar / Int", "Academic details"],
                                ["cgpa, backlogs", "Decimal(4,2) / Int", "Used by eligibility check"],
                                ["skills, bio, github, linkedin", "Text / URL", "Profile"],
                                ["resume, resume_text", "File / Text", "PDF path and parsed text"]],
    "jobs_job": [["id", "BigInt (PK)", "Primary key"], ["company_id", "FK -> company", "Who posted"],
                 ["title, description, skills", "Varchar / Text", "Job content"],
                 ["job_type, location, ctc_lpa, openings", "Varchar / Decimal / Int", "Offer details"],
                 ["min_cgpa, max_backlogs, courses", "Decimal / Int / Varchar", "Eligibility rules"],
                 ["deadline, status", "Date / Varchar", "PENDING / OPEN / CLOSED / REJECTED"]],
    "jobs_application": [["id", "BigInt (PK)", "Primary key"], ["job_id, student_id", "FK, unique together", "One application per job"],
                         ["status", "Varchar(12)", "APPLIED ... SELECTED / REJECTED"],
                         ["score, matched, missing", "Int / Text", "AI match saved when applying"],
                         ["note, applied_at, updated_at", "Text / DateTime", "Cover note and times"]],
}

CH.append(("System Design", [
    ("h", "4.1 System Architecture"),
    ("p", "Launchpad uses a three-tier architecture built on Django's Model-View-Template pattern. The presentation "
          "tier is made of HTML templates styled by one CSS design system, with Chart.js for charts. The application "
          "tier contains Django views (one Django app per module) and the separate ai_engine package. The data tier "
          "is a relational database reached only through the Django ORM, a media folder for resume PDFs, and the LLM "
          "provider. {fig:arch} shows the three tiers and how a request moves between them."),
    ("img", "fig_architecture.png", "System architecture.", 15.0, "arch"),
    ("h", "4.2 Use Case Diagram"),
    ("p", "The use case diagram in {fig:usecase} shows what each actor can do. The LLM is an external actor used by "
          "the AI roadmap, the mock interview and the JD writer; these AI use cases are drawn in gold."),
    ("img", "fig_usecase.png", "Use case diagram.", 14.0, "usecase"),
    ("h", "4.3 Entity Relationship Diagram"),
    ("p", "One User table holds every login, and the role field decides the dashboard. A student user has one "
          "StudentProfile and a recruiter user has one Company. A company posts many Jobs; a student makes many "
          "Applications, and the pair (job, student) is unique so nobody can apply twice. MockInterview stores "
          "questions, answers and feedback as JSON. Notice and Activity support the TPO. {fig:er} shows all eight "
          "tables with their primary keys (gold) and foreign keys (teal)."),
    ("img", "fig_er.png", "Entity relationship diagram.", 15.5, "er"),
    ("h", "4.4 Data Flow Diagrams"),
    ("p", "The context diagram (Level 0) in {fig:dfd0} shows the portal as one process with its four external "
          "entities: Student, Recruiter, TPO and the LLM. Level 1 in {fig:dfd1} breaks it into seven processes "
          "(manage profile, match and apply, approve and publish, insights and report, rank and decide, AI roadmap "
          "and interview, post job with AI) and four data stores (profiles, jobs, applications, interviews)."),
    ("img", "fig_dfd0.png", "DFD Level 0 (context diagram).", 14.0, "dfd0"),
    ("img", "fig_dfd1.png", "DFD Level 1.", 15.5, "dfd1"),
    ("h", "4.5 Flowchart of a Placement Drive"),
    ("p", "{fig:flow} follows one job from the recruiter's post to a placed student. The three decisions (TPO "
          "approval, eligibility and the recruiter's selection) are each enforced on the server."),
    ("img", "fig_flow.png", "Flowchart of a placement drive.", 11.0, "flow"),
    ("h", "4.6 Data Dictionary"),
    ("p", "The four main tables are described in {tab:dd_user} to {tab:dd_app} (Django adds the app name as a prefix "
          "to each table name)."),
    ("t", ["Field", "Type", "Description"], DD["accounts_user"], [5.0, 4.4, 5.6], "Data dictionary: accounts_user.", "dd_user"),
    ("t", ["Field", "Type", "Description"], DD["students_studentprofile"], [5.0, 4.4, 5.6], "Data dictionary: students_studentprofile.", "dd_prof"),
    ("t", ["Field", "Type", "Description"], DD["jobs_job"], [5.0, 4.4, 5.6], "Data dictionary: jobs_job.", "dd_job"),
    ("t", ["Field", "Type", "Description"], DD["jobs_application"], [5.0, 4.4, 5.6], "Data dictionary: jobs_application.", "dd_app"),
    ("h", "4.7 User Interface Design"),
    ("p", "The interface was designed as a product, not a template. A dark graphite icon rail on the left holds the "
          "menu for the user's role, and a white top bar shows the page title, the AI model in use and the user. Pages "
          "sit on a cool grey canvas in white cards with thin borders. One signal-orange accent marks primary actions "
          "and the active menu item; green, amber, blue and red are used only for statuses. Headings use Space "
          "Grotesk, text uses IBM Plex Sans and numbers and tags use IBM Plex Mono. The match score is shown as a "
          "circular gauge, skills as green (have) and dashed red (missing) tags, and applications as a four-step "
          "progress bar. Fonts and Chart.js are stored inside the project so the demo works without internet. "
          "Chapter 6 shows every main screen."),
]))

CH.append(("Implementation", [
    ("h", "5.1 Project Structure"),
    ("p", "The project has one Django app per module: accounts (custom User with role, sign up, role check), "
          "students, recruiters, jobs (Job and Application models with the eligibility rule), tpo (approvals, "
          "analytics, notices, audit log, demo data command) and ai_engine (all AI code). Every view is protected by a "
          "role_required decorator that returns HTTP 403 when a user opens another role's page. The decorator also "
          "creates a missing student profile or company record, so a user made in the admin panel never sees an "
          "error page, and a Django superuser is treated as the TPO."),
    ("h", "5.2 Eligibility Check"),
    ("p", "Job.eligibility(profile) returns a list of reasons why a student cannot apply: CGPA below the minimum, more "
          "backlogs than allowed, course not in the allowed list, or applications closed (status not open or deadline "
          "passed). An empty list means the student is eligible. The same rule is used on the job page, in the jobs "
          "list and again on the server when the student submits, so it cannot be bypassed from the browser."),
    ("h", "5.3 Resume Parser"),
    ("p", "When a student uploads a PDF, pdfplumber extracts the text of the first five pages. A dictionary of 88 "
          "skills and 34 aliases is turned into regular expressions with safe word boundaries that also work "
          "for names like C++, C#, Node.js and .NET. Single-letter languages (C, R) are accepted only when they appear "
          "in a list, to avoid false matches. Email, Indian mobile number and CGPA are found with regular "
          "expressions. New skills are added to the profile and the student is told which ones were added."),
    ("h", "5.4 AI Match Score"),
    ("p", "The match score explains how well a student fits a job on a scale of 0 to 100. Skills are first normalised "
          "(for example reactjs becomes React, sklearn becomes Scikit-learn). The skill score S is the percentage of "
          "the job's required skills that the student has. The text score T is the TF-IDF cosine similarity between "
          "the student's skills, bio and resume text and the job's title, skills and description, multiplied by 2.5 "
          "and capped at 100 because two short texts rarely exceed 0.4 similarity. The final score is 0.7 x S + 0.3 x "
          "T, with a label: Strong (75+), Good (55+), Fair (35+) or Low. The matched and missing skills are always "
          "shown next to the number, so the score is explainable. {fig:match} shows the two paths of the calculation."),
    ("img", "fig_match.png", "How the match score is calculated.", 15.5, "match"),
    ("h", "5.5 LLM Layer"),
    ("p", "ai_engine/llm.py is the only file that talks to a language model. It sends plain HTTP requests with the "
          "requests library to Ollama (local), Gemini or Groq, chosen by LLM_PROVIDER in the .env file, so no code "
          "changes when moving from laptop to cloud. A parse_json helper extracts JSON from replies that contain extra "
          "words or code fences. Tests replace the model with a fake function, so they run in seconds without a GPU."),
    ("h", "5.6 AI Skill-Gap Roadmap"),
    ("p", "For a job, the missing skills and the job title are sent to the LLM with a system prompt that asks for a "
          "practical three-week plan with free resources and one small project, returned as JSON. If the model is "
          "offline or returns invalid JSON, a rule-based plan is built from a table of trusted free resources."),
    ("h", "5.7 AI Mock Interview"),
    ("p", "The interviewer asks the LLM for five questions: three technical questions from the job's skills and two HR "
          "questions, each with the keywords a good answer should mention. After the student submits, the LLM scores "
          "each answer from 0 to 10 and gives what was good, what to improve and a short model answer. Two safety "
          "rules are enforced in code, not only in the prompt: scores are clamped to 0-10 and a blank answer always "
          "scores 0, and an answer shorter than eight words is capped at 3 (this rule was added after live testing showed the model giving 6/10 to a four-word answer). Without a model, questions come from a question bank and answers are scored by keyword coverage "
          "and length."),
    ("h", "5.8 AI Job Description Writer"),
    ("p", "On the job form, the recruiter types a title and skills and presses Write with AI. JavaScript sends them to "
          "a protected endpoint; the LLM drafts a short description with responsibilities and requirements and is told "
          "not to invent salary or benefits. The draft fills the text box for the recruiter to edit. Every new or "
          "edited job still goes to the TPO for approval."),
    ("h", "5.9 TPO Analytics"),
    ("p", "The analytics function computes the placement rate (students with at least one Selected application divided "
          "by all students), average and highest CTC of selections, course-wise placed and total counts, the "
          "application funnel by status, and a skill gap table that compares how many jobs ask for each skill with how "
          "many students have it. Skills that fewer than 35% of students have are highlighted as training topics."),
    ("h", "5.10 Security"),
    ("b", ["Passwords are hashed by Django (PBKDF2 with salt) and checked by four password validators.",
           "Every page checks login and role; recruiters see only their own jobs and applicants (other IDs return 404).",
           "All forms use CSRF tokens; the ORM uses parameterised queries, so SQL injection is not possible.",
           "Templates escape all user text, which blocks cross-site scripting.",
           "Resumes are not public files: there is no /media/ URL; a PDF is sent only by a view that checks that the "
           "user is its owner or a recruiter of a company the student applied to.",
           "Uploads accept only PDF files under 3 MB; secrets live in .env, which is excluded from Git.",
           "In production (DEBUG off) the server refuses to start without a real SECRET_KEY, cookies are secure, "
           "HTTP is redirected to HTTPS and HSTS is sent."]),
    ("h", "5.11 Error Handling"),
    ("p", "Every number read from a URL or form (job id, shortlist count, filter values) goes through a small to_int "
          "helper or is checked against the allowed choices, so a wrong value shows a message instead of a crash. "
          "Objects that are missing or belong to someone else return 404. Every AI call is wrapped in try/except and "
          "falls back to rules. Unexpected errors are written to the console log and the user sees a simple error "
          "page (templates/500.html) instead of a stack trace."),
]))

CH.append(("Screenshots", [
    ("h", "6.1 Landing Page"),
    ("p", "The screenshots in this chapter were taken from the running portal with the demo data (python manage.py "
          "seed_demo) using docs/build/take_screenshots.py."),
    ("shot", "home", "Public landing page with live statistics."),
    ("h", "6.2 Login"),
    ("shot", "login", "Login page with demo accounts."),
    ("h", "6.3 Student Home"),
    ("shot", "stu_home", "Student home with pipeline, AI recommendations and notices."),
    ("h", "6.4 Student Profile and Resume Parser"),
    ("shot", "profile", "Profile page after uploading a resume PDF; the parser added the new skills."),
    ("h", "6.5 Jobs Ranked by Match"),
    ("shot", "jobs", "Open jobs ranked by the student's match score."),
    ("h", "6.6 Job Details, Match and Eligibility"),
    ("shot", "job", "Job page with match breakdown and eligibility."),
    ("h", "6.7 AI Skill-Gap Roadmap"),
    ("p", "{fig:roadmap} and {fig:interview} were captured during the live tests with the local model. In "
          "{fig:interview} the four-word answer to Q3 received 6/10; this result led to the cap described in 5.7."),
    ("shot", "roadmap", "Three-week roadmap written by Qwen 2.5 7B (live test M3)."),
    ("h", "6.8 Application Tracker"),
    ("shot", "tracker", "Application tracker with progress steps."),
    ("h", "6.9 AI Mock Interview"),
    ("shot", "interview", "Mock interview scored by Qwen 2.5 7B (live test M5, before the short-answer cap)."),
    ("h", "6.10 Recruiter Dashboard"),
    ("shot", "rec_home", "Recruiter dashboard with job posts and latest applicants."),
    ("h", "6.11 Post a Job with AI"),
    ("shot", "job_form", "Job form after Write with AI; with no model running the draft comes from the template."),
    ("h", "6.12 Ranked Applicants"),
    ("shot", "applicants", "Applicants ranked by AI match with one-click shortlist."),
    ("h", "6.13 TPO Insights Dashboard"),
    ("shot", "tpo_home", "Placement insights dashboard."),
    ("h", "6.14 TPO Approvals"),
    ("shot", "approvals", "Approval queue for companies and job posts."),
    ("h", "6.15 TPO Students List"),
    ("shot", "students", "Students list with course, CGPA, skills and placement status."),
]))

TESTS = [
    ["T1", "Skill match: 2 of 4 required skills", "Score 50, correct lists", "Pass"],
    ["T2", "Aliases (reactjs, sklearn, js) count as React, Scikit-learn, JavaScript", "Score 100", "Pass"],
    ["T3", "Job with no skills", "Score 0", "Pass"],
    ["T4", "Skill name normalisation", "Power BI, PostgreSQL", "Pass"],
    ["T5", "Skills in free text incl. C++, Node.js; no false 'R'", "Found, no false match", "Pass"],
    ["T6", "TF-IDF similarity of same / unrelated text", "> 90 / 0", "Pass"],
    ["T7", "JSON extraction from model reply with fences", "Parsed", "Pass"],
    ["T8", "Resume text: email, phone, CGPA, skills", "All extracted", "Pass"],
    ["T9", "Roadmap when model offline", "Rule plan", "Pass"],
    ["T10", "Roadmap uses model JSON", "Model plan", "Pass"],
    ["T11", "Interview fallback questions + keyword scoring", "5 questions, better answer scores higher", "Pass"],
    ["T12", "LLM gives 9/10 to a blank answer", "Forced to 0", "Pass"],
    ["T13", "JD writer offline", "Template with skills", "Pass"],
    ["T14", "Real PDF resume parsing", "Name, 4 skills, CGPA 8.4", "Pass"],
    ["T15", "Student sign up", "User + profile created", "Pass"],
    ["T16", "Recruiter sign up without company / with company", "Error / unapproved company", "Pass"],
    ["T17", "Role protection (login, 403, dashboard redirect)", "Correct codes", "Pass"],
    ["T18", "Every main page of all three roles", "HTTP 200", "Pass"],
    ["T19", "Apply twice to the same job", "One application, score saved", "Pass"],
    ["T20", "Ineligible student (low CGPA, backlog) applies", "Blocked", "Pass"],
    ["T21", "Pending job visible to students?", "Hidden", "Pass"],
    ["T22", "Recruiter opens another company's applicants", "404", "Pass"],
    ["T23", "Shortlist top 1 by score", "Highest score shortlisted", "Pass"],
    ["T24", "New job -> PENDING -> TPO publishes -> OPEN", "Correct status flow", "Pass"],
    ["T25", "TPO publishes job of unverified company", "Refused", "Pass"],
    ["T26", "AI JD endpoint and applicants CSV", "Text returned, CSV header", "Pass"],
    ["T27", "Mock interview start, answer, score", "5 questions, score 0-100", "Pass"],
    ["T28", "Analytics: totals, placed, rate, gap order", "Correct numbers", "Pass"],
    ["T29", "Resume upload through profile form", "Skills merged, text saved", "Pass"],
    ["T30", "LLM gives 6/10 to a 4-word answer; model labels HR question 'N/A'", "Capped to 3; shown as HR", "Pass"],
    ["T31", "Wrong values in URLs and forms (top=abc, app=abc, job=abc, pk empty, bad filters)", "Message or 404, never HTTP 500", "Pass"],
    ["T32", "User made in the admin panel; Django superuser", "Profile / company created; superuser gets TPO pages", "Pass"],
    ["T33", "Resume through /media/ URL, by its owner, by the applied company, by another company", "404, 200, 200, 404", "Pass"],
    ["T34", "Student opens a pending job or its roadmap by URL", "404", "Pass"],
    ["T35", "TPO blocks a company that has pending jobs", "Company blocked, pending jobs rejected", "Pass"],
]

CH.append(("Testing", [
    ("h", "7.1 Test Strategy"),
    ("p", "Testing was done at three levels. Unit tests check the AI engine functions (parser, matcher, roadmap, "
          "interview, JSON parsing). Integration tests use Django's test client and the demo data to check complete "
          "flows through views, forms and the database for all three roles, including security rules. The LLM is "
          "replaced by a fake that is offline by default, so the fallbacks are tested too. Finally, manual system "
          "tests were done in the browser on the laptop with the real local model (Qwen 2.5 7B through Ollama)."),
    ("h", "7.2 Automated Test Cases"),
    ("p", "{tab:tests} lists the automated test cases. They are in tests/test_matcher.py, tests/test_ai.py and "
          "tests/test_portal.py."),
    ("t", ["ID", "Test case", "Expected", "Result"], TESTS, [1.3, 8.2, 4.2, 1.3], "Automated test cases.", "tests"),
    ("p", "All {tests} automated tests passed (python -m pytest). They run without a GPU or internet in about one "
          "minute because the LLM is replaced by a fake function."),
    ("h", "7.3 Manual System Tests with the Real LLM"),
    ("manual", None),
    ("h", "7.4 Robustness Review"),
    ("p", "Before submission every page was also opened with wrong and missing values in the address bar and forms, "
          "and with accounts created in the admin panel. Six cases that ended in an HTTP 500 error were found and "
          "fixed; tests T31 to T35 now keep them fixed."),
]))

CH.append(("Deployment", [
    ("h", "8.1 Local Deployment (Laptop)"),
    ("p", "For the demo the portal runs on the laptop with SQLite and Ollama. The script setup_and_run.bat checks that "
          "Python 3.10 or newer is installed, creates a virtual environment (.venv), installs the libraries, copies "
          ".env.example to .env, creates the database (python manage.py migrate), loads demo data (python manage.py "
          "seed_demo) and starts the development server at http://127.0.0.1:8000. run.bat starts it again on later "
          "days. The demo data has 6 companies, 9 jobs, 18 students and 28 applications so every screen has "
          "realistic content."),
    ("h", "8.2 Online Deployment"),
    ("p", "The same code runs online without changes; only the .env values change. The project is pushed to GitHub "
          "and deployed as a free Web Service on Render. build.sh installs the requirements, collects static files and "
          "runs migrations; Gunicorn serves the app and WhiteNoise serves CSS, fonts and JavaScript. The database is a "
          "free PostgreSQL instance on Neon, connected with the DATABASE_URL variable. The AI uses Google Gemini with "
          "LLM_PROVIDER=gemini and an API key from Google AI Studio, because Ollama cannot run on a free server. "
          "DEBUG is set to False, and ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS are set to the Render address. "
          "{tab:env} compares the two set-ups."),
    ("t", ["Setting (.env)", "Laptop", "Online (Render)"], [
        ["DEBUG", "True", "False"], ["DATABASE_URL", "empty (SQLite file)", "Neon PostgreSQL URL"],
        ["LLM_PROVIDER", "ollama", "gemini"], ["ALLOWED_HOSTS", "localhost,127.0.0.1", "app-name.onrender.com"],
        ["SECRET_KEY", "empty (dev key used)", "long random string (required)"]], [4.2, 5.0, 5.8],
     "Settings that change between laptop and online deployment.", "env"),
    ("p", "Limitation of the free tier: the Render server sleeps after inactivity (the first visit takes some seconds) "
          "and its disk is temporary, so uploaded resume PDFs are lost on restart; the parsed resume text and skills "
          "stay safe in PostgreSQL."),
]))

CH.append(("User Manual", [
    ("h", "9.1 Student"),
    ("b", ["Open the portal and choose I'm a student, or log in (demo: aarav / Demo@1234).",
           "Profile: fill course, CGPA, backlogs, skills and links; upload your resume PDF and save. Skills found in the resume are added. Click the file name to open your resume.",
           "Jobs: jobs are sorted by your match score; green tags are skills you have, dashed red tags are missing.",
           "Open a job to see the match breakdown and eligibility. If eligible, add a short note and apply.",
           "Press Make my plan for a three-week AI roadmap for the missing skills.",
           "Tracker shows each application's stage. Interview lets you practise five AI questions and get a score."]),
    ("h", "9.2 Recruiter"),
    ("b", ["Sign up with your company name (demo: zentrix_hr / Demo@1234). The TPO verifies the company once.",
           "Post job: fill title, CTC, skills, eligibility and deadline. Press Write with AI for a draft description, edit it, and send for approval.",
           "Home lists your jobs. Applicants opens the ranked list; use the status box to move a candidate, or Shortlist top N.",
           "Open a candidate for the full profile, match breakdown and resume. CSV downloads the list."]),
    ("h", "9.3 Training and Placement Officer"),
    ("b", ["Log in as TPO (demo: tpo / Demo@1234).",
           "Approvals: verify new companies, then publish or reject job posts.",
           "Insights: placement rate, CTC, funnel, course-wise chart, skill gap, top recruiters and activity log.",
           "Students and Drives: search and filter; Notices: publish messages for all students.",
           "Placement report CSV downloads every application with student, company, CTC and status."]),
]))

CH.append(("Results, Ethics and Limitations", [
    ("h", "10.1 Results"),
    ("p", "The portal replaced the spreadsheet process end to end in the demo. Thirteen manual tests with the real model passed after three small bugs found during testing were fixed (see 7.3). A student sees, before applying, that "
          "they match a job at 72% with one missing skill and gets a plan to learn it; a recruiter opens a job and the "
          "best-fitting applicant is already at the top; the TPO sees the placement rate and the skills to train "
          "students in without any manual counting. All {tests} automated tests and all manual tests passed."),
    ("h", "10.2 Ethics and Responsible AI"),
    ("p", "{tab:ethics} lists the risks of using AI in hiring and how the portal controls each one."),
    ("t", ["Risk", "Control in this project"], [
        ["Biased ranking", "Score uses only skills and text; never name, gender, photo, religion, caste or college"],
        ["Black-box decisions", "Matched and missing skills and both sub-scores shown with every score"],
        ["Over-reliance on AI", "Score is advisory; the recruiter changes every status by hand; 'final decision is yours' shown"],
        ["Unfair interview scoring", "System prompt forbids personal remarks; scores clamped; blank answers get 0"],
        ["Invented job facts", "JD writer told not to invent salary or benefits; recruiter must review; TPO approves every job"],
        ["Privacy of resumes", "Resume visible only to companies the student applied to; local LLM option keeps data on the laptop"],
        ["Fake companies", "TPO verifies each company before its jobs go live; blocked companies cannot log in"],
        ["Accountability", "Activity log records approvals, status changes and AI calls with user and time"]], [4.2, 10.8],
     "AI risks and the controls used.", "ethics"),
    ("h", "10.3 Limitations"),
    ("b", ["Scanned (image) resumes cannot be read because no OCR is used.",
           "The skill dictionary must be extended for new technologies; unknown skills are still kept as typed.",
           "TF-IDF measures shared words, not meaning; two resumes that use different words for the same idea score lower.",
           "A 7B local model takes some seconds per AI request on the laptop; Gemini is faster online.",
           "The free hosting tier sleeps and does not keep uploaded files."]),
]))

CH.append(("Conclusion and Future Scope", [
    ("h", "11.1 Conclusion"),
    ("p", "Launchpad shows how a complete software engineering process and practical AI together can solve a real "
          "college problem. Following the SDLC with an iterative model produced a clear SRS, a normalised database "
          "design, a secure role-based web application, a tested AI engine and a deployment path that costs nothing. "
          "The AI is used where it helps people most, reading resumes, explaining fit, guiding preparation and "
          "saving recruiters time, while the important decisions stay with humans and every score can be explained."),
    ("h", "11.2 Future Scope"),
    ("b", ["Email and WhatsApp notifications when a status changes or a new matching job is posted.",
           "Online aptitude tests with timer and automatic marking inside the portal.",
           "OCR for scanned resumes and semantic embeddings (sentence-transformers) for meaning-based matching.",
           "Voice-based mock interview with speech-to-text.",
           "Alumni module and multi-year placement trend analysis.",
           "Mobile app (Flutter or a Progressive Web App) using a REST API from the same Django backend."]),
]))

REFS = [
    "Django Software Foundation, \"Django 5.2 documentation,\" https://docs.djangoproject.com/en/5.2/, accessed 2026.",
    "I. Sommerville, Software Engineering, 10th ed., Pearson, 2016.",
    "R. S. Pressman and B. R. Maxim, Software Engineering: A Practitioner's Approach, 9th ed., McGraw-Hill, 2019.",
    "IEEE, \"IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications,\" 1998.",
    "G. Salton and C. Buckley, \"Term-weighting approaches in automatic text retrieval,\" Information Processing & Management, 24(5), 1988.",
    "F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" Journal of Machine Learning Research, 12, 2011.",
    "pdfplumber, \"pdfplumber documentation,\" https://github.com/jsvine/pdfplumber, accessed 2026.",
    "Qwen Team, \"Qwen2.5 Technical Report,\" arXiv:2412.15115, 2024.",
    "Ollama, \"Ollama documentation,\" https://ollama.com, accessed 2026.",
    "Google, \"Gemini API documentation,\" https://ai.google.dev, accessed 2026.",
    "M. Raghavan, S. Barocas, J. Kleinberg and K. Levy, \"Mitigating Bias in Algorithmic Hiring: Evaluating Claims and Practices,\" ACM FAccT, 2020.",
    "Render, \"Deploy a Django app on Render,\" https://render.com/docs/deploy-django, accessed 2026.",
    "OWASP Foundation, \"OWASP Top Ten,\" https://owasp.org/www-project-top-ten/, accessed 2026.",
]

FILES = [
    ["placement/settings.py, urls.py, context.py", "Settings, all URLs, menu per role"],
    ["accounts/", "Custom User with role, sign up, role_required"],
    ["students/", "Profile, jobs, apply, tracker, interview views"],
    ["recruiters/", "Company, job form, AI JD, ranked applicants, CSV"],
    ["jobs/models.py", "Job (eligibility) and Application"],
    ["tpo/", "Approvals, analytics, notices, audit log, seed_demo"],
    ["ai_engine/llm.py", "LLM switch: Ollama / Gemini / Groq"],
    ["ai_engine/resume_parser.py, skills.py", "PDF text, skills, email, phone, CGPA"],
    ["ai_engine/matcher.py", "70% skills + 30% TF-IDF match score"],
    ["ai_engine/coach.py, interviewer.py", "Roadmap, JD writer, mock interview"],
    ["templates/, static/", "HTML pages, CSS design system, fonts, Chart.js"],
    ["tests/", "{tests} automated tests (pytest)"],
    ["docs/build/", "Scripts that draw the figures and build this report and the PPT"],
]
RUN = [
    "Install Python 3.10 or newer from python.org (tick Add python.exe to PATH).",
    "Optional, for the AI features with a real model: install Ollama, then run: ollama pull qwen2.5:7b",
    "First time: double-click setup_and_run.bat (virtual environment, libraries, database, demo data, server).",
    "Next times: double-click run.bat and open http://127.0.0.1:8000",
    "Demo logins (password Demo@1234): aarav (student), zentrix_hr (recruiter), tpo (placement cell).",
    "Run the tests: .venv\\Scripts\\python -m pytest",
]
