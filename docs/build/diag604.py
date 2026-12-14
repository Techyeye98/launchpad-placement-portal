import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch

ACC, INK, GREY, BLUE = "#d9481f", "#1a1a1a", "#6b6b6b", "#2b57d0"
OUT = "/tmp/rep604/"


def box(ax, x, y, w, h, title, sub="", color=INK, shape="box", fs=9.5):
    if shape == "ellipse":
        ax.add_patch(Ellipse((x + w / 2, y + h / 2), w, h, fc="white", ec=color, lw=1.6))
    elif shape == "store":
        ax.plot([x, x + w], [y + h, y + h], color=color, lw=1.6); ax.plot([x, x + w], [y, y], color=color, lw=1.6)
        ax.plot([x, x], [y, y + h], color=color, lw=1.6)
    else:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=color, lw=1.6))
    ax.text(x + w / 2, y + h / 2 + (0.13 if sub else 0), title, ha="center", va="center", fontsize=fs, weight="bold", color=INK, family="serif")
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.17, sub, ha="center", va="center", fontsize=7.4, color=GREY, family="serif")


def arrow(ax, p1, p2, label="", rad=0.0, lx=0, ly=0, both=False):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="<|-|>" if both else "-|>", mutation_scale=11, lw=1.1, color=INK,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))
    if label:
        ax.text((p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly, label, fontsize=7, color=GREY, ha="center", va="center",
                family="serif", bbox=dict(fc="white", ec="none", pad=0.5))


def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.text(w / 2, h - 0.25, title, ha="center", va="center", fontsize=11, weight="bold", family="serif", color=INK)
    return fig, ax


def save(fig, name):
    fig.savefig(OUT + name, bbox_inches="tight", facecolor="white"); plt.close(fig)


# 1. Architecture (3-tier)
fig, ax = canvas(10, 6.6, "Launchpad - System Architecture (3-tier, Django MVT)")
for i, (t, s) in enumerate([("Student", "browser / mobile"), ("Recruiter", "browser"), ("TPO", "placement cell")]):
    box(ax, 0.6 + i * 3.1, 5.2, 2.4, 0.75, t, s, ACC, "ellipse")
    arrow(ax, (1.8 + i * 3.1, 5.2), (1.8 + i * 3.1, 4.75))
ax.text(9.75, 5.55, "Presentation", rotation=90, fontsize=8, color=GREY, family="serif", va="center")
box(ax, 0.3, 3.75, 9.2, 1.0, "Django templates + CSS design system + Chart.js", "landing, login, role dashboards, forms, ranked lists, charts")
box(ax, 0.3, 2.15, 2.9, 1.2, "Django views + URLs", "role_required check,\nforms, CSRF, sessions")
box(ax, 3.5, 2.15, 2.9, 1.2, "Apps (business logic)", "accounts, students,\nrecruiters, jobs, tpo")
box(ax, 6.7, 2.15, 2.8, 1.2, "ai_engine", "parser, matcher, coach,\ninterviewer, llm switch", ACC)
ax.text(9.75, 2.75, "Application", rotation=90, fontsize=8, color=GREY, family="serif", va="center")
arrow(ax, (4.9, 3.75), (4.9, 3.35)); arrow(ax, (3.2, 2.75), (3.5, 2.75)); arrow(ax, (6.4, 2.75), (6.7, 2.75))
box(ax, 0.3, 0.3, 3.6, 1.0, "Database (Django ORM)", "SQLite on laptop / PostgreSQL online", INK, "store")
box(ax, 4.2, 0.3, 2.3, 1.0, "Media files", "resume PDFs", INK, "store")
box(ax, 6.8, 0.3, 2.7, 1.0, "LLM provider", "Ollama Qwen 2.5 7B /\nGemini / Groq", ACC)
ax.text(9.75, 0.8, "Data", rotation=90, fontsize=8, color=GREY, family="serif", va="center")
arrow(ax, (4.9, 2.15), (2.1, 1.3)); arrow(ax, (4.9, 2.15), (5.35, 1.3)); arrow(ax, (8.1, 2.15), (8.1, 1.3))
save(fig, "fig_architecture.png")

# 2. Use case diagram
fig, ax = canvas(11, 7.2, "Use Case Diagram")
ax.add_patch(FancyBboxPatch((2.4, 0.3), 6.2, 6.3, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#fafafa", ec=GREY, lw=1))
ax.text(5.5, 6.45, "Launchpad Placement Portal", ha="center", fontsize=9, color=GREY, family="serif")


def actor(x, y, name):
    ax.add_patch(plt.Circle((x, y + 0.55), 0.16, fc="white", ec=INK, lw=1.4))
    ax.plot([x, x], [y + 0.39, y - 0.05], color=INK, lw=1.4); ax.plot([x - 0.25, x + 0.25], [y + 0.25, y + 0.25], color=INK, lw=1.4)
    ax.plot([x, x - 0.2], [y - 0.05, y - 0.35], color=INK, lw=1.4); ax.plot([x, x + 0.2], [y - 0.05, y - 0.35], color=INK, lw=1.4)
    ax.text(x, y - 0.6, name, ha="center", fontsize=9, weight="bold", family="serif")


actor(1.1, 4.6, "Student"); actor(9.9, 4.9, "Recruiter"); actor(9.9, 1.6, "TPO"); actor(1.1, 1.3, "LLM")
uc = {"reg": (3.3, 5.75, "Register / Login"), "prof": (3.3, 5.05, "Profile + resume upload"), "jobs": (3.3, 4.35, "View jobs by match"),
      "apply": (3.3, 3.65, "Apply (eligibility check)"), "track": (3.3, 2.95, "Track application"),
      "road": (3.3, 2.25, "AI skill roadmap"), "mock": (3.3, 1.55, "AI mock interview"),
      "post": (6.3, 5.75, "Post job (AI JD)"), "rank": (6.3, 5.05, "View ranked applicants"),
      "short": (6.3, 4.35, "Shortlist / update status"), "csv": (6.3, 3.65, "Export CSV"),
      "appr": (6.3, 2.6, "Approve company / job"), "dash": (6.3, 1.9, "View insights dashboard"),
      "note": (6.3, 1.2, "Post notices + report")}
for k, (x, y, t) in uc.items():
    ax.add_patch(Ellipse((x + 0.95, y), 2.3, 0.52, fc="white", ec=ACC if k in ("road", "mock", "post", "rank") else INK, lw=1.3))
    ax.text(x + 0.95, y, t, ha="center", va="center", fontsize=7.6, family="serif")
for k in ("reg", "prof", "jobs", "apply", "track", "road", "mock"):
    ax.plot([1.4, uc[k][0] - 0.2], [4.8, uc[k][1]], color=GREY, lw=0.8)
for k in ("post", "rank", "short", "csv"):
    ax.plot([9.6, uc[k][0] + 2.1], [5.1, uc[k][1]], color=GREY, lw=0.8)
for k in ("appr", "dash", "note"):
    ax.plot([9.6, uc[k][0] + 2.1], [1.8, uc[k][1]], color=GREY, lw=0.8)
for k in ("road", "mock"):
    ax.plot([1.4, uc[k][0] - 0.2], [1.5, uc[k][1]], color=ACC, lw=0.8, ls="--")
ax.text(5.5, 0.5, "Orange use cases call the AI engine (dashed = LLM).", ha="center", fontsize=7.5, color=GREY, family="serif")
save(fig, "fig_usecase.png")

# 3. ER diagram
fig, ax = canvas(11.5, 7.0, "Entity Relationship Diagram")


def ent(x, y, name, cols, w=3.1):
    h = 0.3 * (len(cols) + 1)
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0.02,rounding_size=0.05", fc="white", ec=INK, lw=1.4))
    ax.add_patch(FancyBboxPatch((x, y - 0.3), w, 0.3, boxstyle="round,pad=0.02,rounding_size=0.05", fc=INK, ec=INK))
    ax.text(x + w / 2, y - 0.15, name, ha="center", va="center", color="white", weight="bold", family="serif", fontsize=9)
    for i, c in enumerate(cols):
        ax.text(x + 0.1, y - 0.3 * (i + 1.5), c, va="center", family="monospace", fontsize=6.7,
                color=ACC if ("PK" in c or "FK" in c) else INK)
    return (x, y - h, w, h)


ent(4.2, 6.5, "User", ["id PK", "username, password", "first_name, last_name", "email", "role (STUDENT/RECRUITER/TPO)"])
ent(0.2, 4.6, "StudentProfile", ["id PK", "user_id FK -> User (1:1)", "enrollment_no, course", "cgpa, backlogs, grad_year", "skills, bio, github", "resume (PDF), resume_text"])
ent(8.2, 4.6, "Company", ["id PK", "user_id FK -> User (1:1)", "name, industry", "website, location, about", "approved (bool)"])
ent(8.2, 2.3, "Job", ["id PK", "company_id FK -> Company", "title, description, skills", "job_type, ctc_lpa, location", "min_cgpa, max_backlogs, courses", "openings, deadline, status"])
ent(4.2, 2.6, "Application", ["id PK", "job_id FK -> Job", "student_id FK -> Student", "status, score", "matched, missing, note", "UNIQUE(job, student)"])
ent(0.2, 1.9, "MockInterview", ["id PK", "student_id FK -> Student", "job_id FK -> Job (null)", "questions, answers (JSON)", "feedback (JSON), overall"])
ent(0.2, 6.5, "Notice", ["id PK", "title, body, pinned"], w=2.4)
ent(8.6, 6.5, "Activity (audit log)", ["id PK", "user_id FK, action, created"], w=2.7)
arrow(ax, (7.3, 6.1), (8.6, 6.1), "1 : N", ly=0.15)
arrow(ax, (4.2, 5.4), (3.3, 4.6), "1 : 1", ly=0.15); arrow(ax, (7.3, 5.4), (8.2, 4.6), "1 : 1", ly=0.15)
arrow(ax, (9.75, 2.95), (9.75, 2.3), "1 : N", lx=0.35)
arrow(ax, (8.2, 1.6), (7.3, 1.9), "1 : N", ly=0.2); arrow(ax, (3.3, 2.6), (4.2, 2.0), "1 : N", ly=0.25)
arrow(ax, (1.75, 2.5), (1.75, 1.9), "1 : N", lx=0.35)
save(fig, "fig_er.png")

# 4. DFD level 0
fig, ax = canvas(10, 4.6, "Data Flow Diagram - Level 0 (Context)")
box(ax, 0.2, 2.8, 1.9, 0.8, "Student", "", ACC); box(ax, 7.9, 2.8, 1.9, 0.8, "Recruiter", "", ACC)
box(ax, 0.2, 0.6, 1.9, 0.8, "TPO", "", ACC); box(ax, 7.9, 0.6, 1.9, 0.8, "LLM", "Ollama / Gemini", ACC)
box(ax, 3.6, 1.4, 2.8, 1.6, "0.0", "Launchpad\nPlacement Portal", INK, "ellipse")
arrow(ax, (2.1, 3.3), (3.8, 2.6), "profile, resume, applications", ly=0.25, lx=-0.1)
arrow(ax, (3.9, 2.3), (2.1, 2.9), "jobs + match score, status, AI plan", ly=-0.35, lx=0.2)
arrow(ax, (7.9, 3.3), (6.2, 2.6), "jobs, status updates", ly=0.25)
arrow(ax, (6.1, 2.3), (7.9, 2.9), "ranked applicants, CSV", ly=-0.3)
arrow(ax, (2.1, 1.1), (3.8, 1.7), "approvals, notices", ly=-0.25, lx=-0.2)
arrow(ax, (3.9, 2.0), (2.1, 1.3), "analytics, report", ly=0.2, lx=0.3)
arrow(ax, (6.3, 1.9), (7.9, 1.2), "prompts", ly=0.2); arrow(ax, (7.9, 0.9), (6.1, 1.6), "text / JSON", ly=-0.3)
save(fig, "fig_dfd0.png")

# 5. DFD level 1
fig, ax = canvas(11.6, 7.0, "Data Flow Diagram - Level 1")
box(ax, 0.1, 4.1, 1.7, 0.8, "Student", "", ACC); box(ax, 9.85, 5.2, 1.6, 0.8, "Recruiter", "", ACC)
box(ax, 9.85, 3.0, 1.6, 0.8, "TPO", "", ACC)
for x, y, n, t in [(2.4, 5.1, "1.0", "Manage profile\n+ parse resume"), (5.0, 5.1, "2.0", "Match + check\neligibility"),
                   (7.6, 5.1, "3.0", "Post job\n(AI JD writer)"), (2.4, 2.9, "5.0", "AI roadmap +\nmock interview"),
                   (5.0, 2.9, "4.0", "Apply + rank\napplicants"), (7.6, 2.9, "6.0", "Approve +\nanalytics")]:
    box(ax, x, y, 2.0, 1.05, n, t, INK, "ellipse")
box(ax, 0.1, 6.0, 1.9, 0.5, "D1 Users / Profiles", "", INK, "store", fs=8)
for x, t in [(2.4, "D4 Interviews"), (5.0, "D3 Applications"), (7.6, "D2 Jobs")]:
    box(ax, x, 0.6, 2.0, 0.55, t, "", INK, "store", fs=8)
arrow(ax, (1.8, 4.75), (2.6, 5.3), "resume PDF", lx=-0.25, ly=0.15)
arrow(ax, (2.55, 5.95), (2.0, 6.25), "profile", ly=0.18)
arrow(ax, (1.8, 4.25), (2.65, 3.75), "answers / plan", both=True, lx=-0.3, ly=-0.15)
arrow(ax, (4.4, 5.62), (5.0, 5.62), "skills", ly=0.18)
arrow(ax, (9.85, 5.6), (9.6, 5.6))
arrow(ax, (8.6, 5.1), (8.6, 3.95), "new job", lx=-0.4, ly=0.2)
arrow(ax, (9.85, 3.4), (9.6, 3.4), both=True)
arrow(ax, (8.6, 2.9), (8.6, 1.15), "publish", lx=0.4)
arrow(ax, (7.75, 1.15), (6.75, 5.2), "open jobs", lx=0.55, ly=0.4)
arrow(ax, (6.0, 5.1), (6.0, 3.95), "score", lx=0.35)
arrow(ax, (6.0, 2.9), (6.0, 1.15), "application", lx=0.55)
arrow(ax, (7.0, 3.75), (9.85, 5.3), "ranked list", lx=0.95, ly=-0.05)
arrow(ax, (3.4, 2.9), (3.4, 1.15), "Q + feedback", lx=0.6)
arrow(ax, (7.0, 0.9), (7.85, 3.0), "stats", lx=-0.1, ly=-0.35)
save(fig, "fig_dfd1.png")

# 6. Match score flow
fig, ax = canvas(11, 3.4, "AI Match Score - How it is Calculated")
box(ax, 0.1, 1.5, 1.9, 1.0, "Student", "skills + bio +\nresume text", ACC)
box(ax, 0.1, 0.1, 1.9, 1.0, "Job", "title + skills +\ndescription", ACC)
box(ax, 2.6, 1.5, 2.3, 1.0, "Normalise skills", "aliases: js -> JavaScript")
box(ax, 2.6, 0.1, 2.3, 1.0, "TF-IDF vectors", "1-2 word n-grams")
box(ax, 5.5, 1.5, 2.2, 1.0, "Skill overlap", "matched / required x 100")
box(ax, 5.5, 0.1, 2.2, 1.0, "Cosine similarity", "x 2.5, max 100")
box(ax, 8.3, 0.75, 2.6, 1.2, "Score = 0.7 S + 0.3 T", "label: Strong / Good /\nFair / Low", ACC)
arrow(ax, (2.0, 2.0), (2.6, 2.0)); arrow(ax, (2.0, 0.6), (2.6, 0.6)); arrow(ax, (2.0, 1.8), (2.6, 0.9)); arrow(ax, (2.0, 0.8), (2.6, 1.7))
arrow(ax, (4.9, 2.0), (5.5, 2.0)); arrow(ax, (4.9, 0.6), (5.5, 0.6)); arrow(ax, (7.7, 2.0), (8.3, 1.6)); arrow(ax, (7.7, 0.6), (8.3, 1.1))
save(fig, "fig_match.png")
print("ok")
