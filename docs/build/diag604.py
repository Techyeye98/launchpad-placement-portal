"""Builds every diagram used in the report and the PPT into docs/figures/.
Run from the project root:  python docs/build/diag604.py
Each figure is checked by diagram_kit.check(): the build stops if any line crosses a shape or any label overlaps."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagram_kit import GOLD, INK, MUTED, TEAL, Diagram  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)


def architecture():
    d = Diagram(8.6, 6.3)
    c1, c2, c3 = 1.85, 4.6, 7.3
    d.band(5.0, 6.2, "CLIENT")
    d.band(3.75, 4.9, "PRESENTATION")
    d.band(1.75, 3.65, "APPLICATION")
    d.band(0.1, 1.65, "DATA")
    for k, x, t in (("stu", c1, "Student"), ("rec", c2, "Recruiter"), ("tpo", c3, "Placement cell")):
        d.box(k, x, 5.6, 2.2, 0.75, t, "web browser", "ext")
    d.box("ui", 4.58, 4.32, 7.7, 0.8, "Django templates + CSS design system + Chart.js",
          "landing, login, three role dashboards, forms, ranked lists, charts")
    d.box("url", c1, 2.85, 2.1, 1.05, "URLs + access", "urls.py, login,\nrole_required, CSRF")
    d.box("views", c2, 2.85, 2.5, 1.05, "Views + models", "accounts, students,\nrecruiters, jobs, tpo")
    d.box("ai", c3, 2.85, 2.1, 1.05, "ai_engine", "parser, matcher,\ncoach, interviewer, llm", "ai")
    d.box("media", c1, 0.85, 2.1, 1.05, "Media folder", "resume PDFs (private,\nserved by a view)", round_=False)
    d.box("db", c2, 0.85, 2.5, 1.05, "Database", "SQLite (laptop)\nPostgreSQL (online)", round_=False)
    d.box("llm", c3, 0.85, 2.1, 1.05, "LLM provider", "Ollama Qwen 2.5 7B /\nGemini / Groq", "ai")
    for k, x in (("stu", c1), ("rec", c2), ("tpo", c3)):
        d.edge(k, "ui", start=(x, 5.6), end=(x, 4.32), arrow="<->",
               label="request / page" if k == "stu" else "", off=(0.62, 0))
    d.edge("ui", "url", start=(c1, 4.32), end=(c1, 2.85), label="HTTP request", off=(0.58, 0))
    d.edge("url", "views", start=(c1, 2.85), end=(c2, 2.85))
    d.edge("views", "ai", start=(c2, 2.85), end=(c3, 2.85), label="calls", off=(0, 0.13))
    d.edge("views", "ui", start=(c2, 2.85), end=(c2, 4.32), label="HTML page", off=(0.5, 0))
    d.edge("views", "db", start=(c2, 2.85), end=(c2, 0.85), arrow="<->", label="Django ORM", off=(0.55, 0))
    d.edge("views", "media", start=(c2 - 0.9, 2.85), end=(c1, 0.85), via=[(c2 - 0.9, 1.98), (c1, 1.98)],
           arrow="->", label="save PDF", at=1, off=(0, 0.13))
    d.edge("ai", "llm", start=(c3, 2.85), end=(c3, 0.85), arrow="<->", label="prompt / reply", off=(0.6, 0))
    d.save(OUT / "fig_architecture.png", "architecture")


def usecase():
    d = Diagram(8.6, 7.6)
    d.frame(1.75, 1.0, 6.85, 7.5, "Launchpad Placement Portal")
    left = ["Register / log in", "Manage profile + resume", "View jobs ranked by match", "Apply (eligibility check)",
            "Track applications", "Get AI skill roadmap", "Take AI mock interview"]
    for i, t in enumerate(left):
        d.ellipse(f"s{i}", 3.15, 6.8 - i * 0.72, 2.1, 0.52, t, style="ai" if i >= 5 else "plain", fs=8.6)
    right = [("t0", "Approve company / job", 6.8), ("t1", "View placement insights", 6.08),
             ("t2", "Post notices + CSV report", 5.36), ("r0", "Register company / log in", 4.4),
             ("r1", "View ranked applicants", 3.68), ("r2", "Shortlist / update status", 2.96),
             ("r3", "Export applicants CSV", 2.24)]
    for k, t, y in right:
        d.ellipse(k, 5.65, y, 2.2, 0.52, t, fs=8.6)
    d.actor("student", 0.6, 4.65, "Student", TEAL)
    d.actor("tpo", 7.85, 6.1, "TPO", TEAL)
    d.actor("recruiter", 7.85, 3.3, "Recruiter", TEAL)
    d.actor("llm", 0.6, 1.75, "LLM", GOLD)
    d.ellipse("r4", 5.65, 1.52, 2.2, 0.52, "Post job with AI JD", style="ai", fs=8.6)
    for i in range(7):
        n = d.nodes[f"s{i}"]
        d.edge("student", f"s{i}", start=(0.75, 4.6), end=(n.cx - 1.0, n.cy), arrow="-", color=MUTED, lw=1.0)
    for k in ("t0", "t1", "t2"):
        n = d.nodes[k]
        d.edge("tpo", k, start=(7.7, 6.1), end=(n.cx + 1.0, n.cy), arrow="-", color=MUTED, lw=1.0)
    for k in ("r0", "r1", "r2", "r3", "r4"):
        n = d.nodes[k]
        d.edge("recruiter", k, start=(7.7, 3.25), end=(n.cx + 1.0, n.cy), arrow="-", color=MUTED, lw=1.0)
    for k in ("s5", "s6"):
        n = d.nodes[k]
        d.edge("llm", k, start=(0.75, 1.8), end=(n.cx - 1.0, n.cy), arrow="-", color=GOLD, ls="--", lw=1.1)
    n = d.nodes["r4"]
    d.edge("llm", "r4", start=(0.75, 1.45), end=(n.cx, n.cy), via=[(1.35, 1.45), (1.35, 0.6), (n.cx, 0.6)],
           arrow="-", color=GOLD, ls="--", lw=1.1)
    d.note(3.15, 1.3, "Gold = uses the AI engine", fs=8.2)
    d.save(OUT / "fig_usecase.png", "usecase")


def er():
    d = Diagram(8.6, 7.4)
    W, L, C, R = 2.5, 0.1, 3.05, 6.0   # entity width, left / centre / right column x
    lc, cc, rc = L + 1.3, C + 1.25, R + 1.3  # x where vertical links run
    d.entity("notice", L, 7.3, 2.2, "Notice", ["id PK", "title, body", "pinned, created"])
    d.entity("user", C, 7.3, W, "User", ["id PK", "username, password", "first_name, last_name", "email",
                                         "role (3 roles)"])
    d.entity("activity", R + 0.3, 7.3, 2.2, "Activity", ["id PK", "user_id FK", "action, created"])
    d.entity("student", L, 5.15, W, "StudentProfile", ["id PK", "user_id FK", "enrollment_no, course",
                                                       "cgpa, backlogs", "grad_year, skills", "bio, links",
                                                       "resume, resume_text"])
    d.entity("company", R, 5.15, W, "Company", ["id PK", "user_id FK", "name, industry", "website, location",
                                                "about, approved"])
    d.entity("app", C, 3.45, W, "Application", ["id PK", "job_id FK", "student_id FK", "status, score",
                                                "matched, missing", "note, applied_at"])
    d.entity("job", R, 2.95, W, "Job", ["id PK", "company_id FK", "title, description", "skills, job_type",
                                        "ctc_lpa, location", "min_cgpa, max_backlogs", "courses, deadline",
                                        "status"])
    d.entity("mock", L, 2.3, W, "MockInterview", ["id PK", "student_id FK", "job_id FK", "questions, answers",
                                                   "feedback, overall"])
    e = d.edge("user", "student", start=(C + 0.2, 5.95), end=(lc, 4.5), via=[(lc, 5.95)], arrow="-")
    d.end_label(e, "a", "1", -0.12, 0.15); d.end_label(e, "b", "1", 0.15, 0.13)
    e = d.edge("user", "company", start=(C + W - 0.2, 5.95), end=(rc, 4.5), via=[(rc, 5.95)], arrow="-")
    d.end_label(e, "a", "1", 0.12, 0.15); d.end_label(e, "b", "1", -0.15, 0.13)
    e = d.edge("user", "activity", start=(C + W - 0.2, 6.7), end=(R + 0.5, 6.7), arrow="-")
    d.end_label(e, "a", "1", 0.12, 0.15); d.end_label(e, "b", "N", -0.14, 0.15)
    e = d.edge("student", "app", start=(L + W - 0.2, 3.65), end=(cc, 3.0), via=[(cc, 3.65)], arrow="-")
    d.end_label(e, "a", "1", 0.12, 0.15); d.end_label(e, "b", "N", 0.15, 0.14)
    e = d.edge("company", "job", start=(rc, 4.0), end=(rc, 2.5), arrow="-")
    d.end_label(e, "a", "1", 0.15, -0.14); d.end_label(e, "b", "N", 0.15, 0.14)
    e = d.edge("job", "app", start=(R + 0.2, 2.2), end=(C + W - 0.2, 2.2), arrow="-")
    d.end_label(e, "a", "1", -0.12, 0.15); d.end_label(e, "b", "N", 0.14, 0.15)
    e = d.edge("student", "mock", start=(lc, 3.6), end=(lc, 2.0), arrow="-")
    d.end_label(e, "a", "1", 0.15, -0.14); d.end_label(e, "b", "N", 0.15, 0.14)
    e = d.edge("job", "mock", start=(rc, 0.8), end=(lc, 1.0), via=[(rc, 0.2), (lc, 0.2)], arrow="-", ls="--")
    d.end_label(e, "a", "1", 0.15, -0.14); d.end_label(e, "b", "N", 0.15, -0.14)
    d.note((lc + rc) / 2, 0.36, "dashed = optional link (a practice interview may have no job)", fs=8.2)
    d.save(OUT / "fig_er.png", "er")


def dfd0():
    d = Diagram(8.6, 5.6)
    cx, cy = 4.3, 2.8
    d.ellipse("p", cx, cy, 2.5, 1.6, "0.0", "Launchpad\nPlacement Portal", fs=11)
    d.box("stu", 0.9, cy, 1.6, 0.8, "Student", style="ext", round_=False)
    d.box("rec", 7.7, cy, 1.6, 0.8, "Recruiter", style="ext", round_=False)
    d.box("tpo", cx, 5.05, 1.9, 0.7, "TPO", style="ext", round_=False)
    d.box("llm", cx, 0.55, 2.3, 0.7, "LLM", "Ollama / Gemini / Groq", "ai", round_=False)
    d.edge("stu", "p", start=(0.9, cy + 0.18), end=(cx, cy + 0.18), label="profile, resume,\napplication",
           off=(0, 0.32))
    d.edge("p", "stu", start=(cx, cy - 0.18), end=(0.9, cy - 0.18), label="jobs + match score,\nstatus, AI plan",
           off=(0, -0.34))
    d.edge("rec", "p", start=(7.7, cy + 0.18), end=(cx, cy + 0.18), label="job posts,\nstatus updates",
           off=(0, 0.32))
    d.edge("p", "rec", start=(cx, cy - 0.18), end=(7.7, cy - 0.18), label="ranked applicants,\nCSV",
           off=(0, -0.34))
    d.edge("tpo", "p", start=(cx - 0.35, 5.05), end=(cx - 0.35, cy), label="approvals, notices", off=(-0.95, 0))
    d.edge("p", "tpo", start=(cx + 0.35, cy), end=(cx + 0.35, 5.05), label="insights, report", off=(0.88, 0))
    d.edge("p", "llm", start=(cx - 0.35, cy), end=(cx - 0.35, 0.55), label="prompt", off=(-0.5, 0))
    d.edge("llm", "p", start=(cx + 0.35, 0.55), end=(cx + 0.35, cy), label="text / JSON", off=(0.68, 0))
    d.save(OUT / "fig_dfd0.png", "dfd0")


def dfd1():
    d = Diagram(10.8, 8.0)
    r = 0.62
    xl, xs, xr, xe = 3.0, 5.6, 8.2, 9.9   # columns: student processes, stores, right processes, entities
    d.box("stu", 0.8, 4.6, 1.3, 0.7, "Student", style="ext", round_=False)
    d.box("tpo", xe, 6.3, 1.3, 0.7, "TPO", style="ext", round_=False)
    d.box("rec", xe, 2.5, 1.3, 0.7, "Recruiter", style="ext", round_=False)
    d.box("llm", xs, 0.45, 1.5, 0.6, "LLM", style="ai", round_=False)
    d.process("p1", xl, 7.2, r, "1.0", "Manage\nprofile")
    d.process("p2", xl, 4.6, r, "2.0", "Match +\napply")
    d.process("p3", xl, 2.0, r, "3.0", "AI roadmap +\ninterview", "ai", fs=9)
    d.process("p4", xr, 7.2, r, "4.0", "Approve +\npublish")
    d.process("p5", xr, 5.4, r, "5.0", "Insights +\nreport")
    d.process("p6", xr, 3.6, r, "6.0", "Rank +\nshortlist")
    d.process("p7", xr, 1.4, r, "7.0", "Post job\n(AI JD)", "ai", fs=9)
    d.store("d1", xs, 7.2, 1.75, 0.46, "D1", "Profiles")
    d.store("d2", xs, 5.0, 1.75, 0.46, "D2", "Jobs")
    d.store("d3", xs, 3.6, 1.75, 0.46, "D3", "Applications")
    d.store("d4", xs, 2.0, 1.75, 0.46, "D4", "Interviews")
    # student side
    d.edge("stu", "p1", start=(0.8, 4.6), end=(xl, 7.2), via=[(0.8, 7.2)], label="profile, resume PDF", at=1,
           off=(0, 0.15))
    d.edge("p1", "d1", start=(xl, 7.2), end=(xs, 7.2), label="skills", off=(0, 0.15))
    d.edge("stu", "p2", start=(0.8, 4.75), end=(xl, 4.75), label="apply", off=(0, 0.15))
    d.edge("p2", "stu", start=(xl, 4.45), end=(0.8, 4.45), label="score, status", off=(0, -0.16))
    d.edge("d1", "p2", start=(xs - 0.5, 7.2), end=(xl + 0.3, 4.6), via=[(xs - 0.5, 6.3), (xl + 0.3, 6.3)],
           label="profile", at=1, off=(0, 0.15))
    d.edge("d2", "p2", start=(xs, 5.0), end=(xl, 5.0), label="open jobs", off=(0.05, 0.15))
    d.edge("p2", "d3", start=(xl + 0.3, 4.6), end=(xs, 3.6), via=[(xl + 0.3, 3.6)], label="application", at=1,
           off=(0.05, 0.15))
    d.edge("stu", "p3", start=(0.6, 4.6), end=(xl, 2.15), via=[(0.6, 2.15)], label="answers", at=1,
           off=(0.15, 0.15))
    d.edge("p3", "stu", start=(xl, 1.85), end=(1.0, 4.6), via=[(1.0, 1.85)], label="plan, feedback", at=0,
           off=(0.1, -0.16))
    d.edge("p3", "d4", start=(xl, 2.0), end=(xs, 2.0), label="Q + scores", off=(0.05, 0.15))
    d.edge("p3", "llm", start=(xl, 2.0), end=(xs, 0.45), via=[(xl, 0.45)], arrow="<->", label="prompt / reply",
           at=1, off=(0.15, 0.15))
    # recruiter side
    d.edge("rec", "p7", start=(xe, 2.5), end=(xr, 1.4), via=[(xe, 1.4)], label="job details", at=1,
           off=(0, 0.15))
    d.edge("p7", "llm", start=(xr, 1.4), end=(xs, 0.45), via=[(xr, 0.45)], arrow="<->", label="prompt / JD draft",
           at=1, off=(-0.05, 0.15))
    d.edge("p7", "d2", start=(xr, 1.4), end=(xs, 4.85), via=[(6.8, 1.4), (6.8, 4.85)],
           label="new job\n(pending)", at=1, off=(-0.1, 1.17), ha="right")
    d.edge("p6", "rec", start=(xr, 3.6), end=(xe, 2.5), via=[(xe, 3.6)], label="ranked list", at=0,
           off=(0.02, 0.15))
    d.edge("rec", "p6", start=(9.55, 2.5), end=(xr, 3.25), via=[(9.55, 3.25)], label="status", at=1,
           off=(0.1, -0.16))
    d.edge("p6", "d3", start=(xr, 3.6), end=(xs, 3.6), arrow="<->", label="status", off=(0.24, -0.16))
    # TPO side
    d.edge("tpo", "p4", start=(xe, 6.3), end=(xr, 7.2), via=[(xe, 7.2)], label="decision", at=1, off=(0, 0.15))
    d.edge("p4", "d2", start=(xr, 7.2), end=(xs, 5.15), via=[(7.3, 7.2), (7.3, 5.15)], label="status\nOPEN",
           at=1, off=(-0.1, 0.35), ha="right")
    d.edge("p5", "tpo", start=(xr, 5.4), end=(xe, 6.3), via=[(xe, 5.4)], label="dashboard, CSV", at=0,
           off=(0.02, 0.15))
    d.edge("d3", "p5", start=(xs, 3.75), end=(xr, 5.4), via=[(6.95, 3.75), (6.95, 5.4)], label="counts", at=1, off=(0.27, -0.25))
    d.save(OUT / "fig_dfd1.png", "dfd1")


def match():
    d = Diagram(8.8, 3.3)
    d.box("in", 0.75, 1.6, 1.4, 2.7, "Inputs", "Student:\nskills, bio,\nresume text\n\nJob:\ntitle, skills,\ndescription",
          "ext")
    d.box("norm", 3.1, 2.45, 1.8, 0.9, "Normalise skills", "js -> JavaScript")
    d.box("tfidf", 3.1, 0.75, 1.8, 0.9, "TF-IDF vectors", "1-2 word n-grams")
    d.box("S", 5.2, 2.45, 1.7, 0.9, "Skill overlap S", "matched / required")
    d.box("T", 5.2, 0.75, 1.7, 0.9, "Text score T", "cosine x 2.5, max 100")
    d.box("out", 7.85, 1.6, 1.8, 1.5, "Score", "0.7 S + 0.3 T\nStrong / Good /\nFair / Low", "ai")
    d.edge("in", "norm", start=(0.75, 2.45), end=(3.1, 2.45), label="skills", off=(0, 0.15))
    d.edge("in", "tfidf", start=(0.75, 0.75), end=(3.1, 0.75), label="all text", off=(0, 0.15))
    d.edge("norm", "S", start=(3.1, 2.45), end=(5.2, 2.45))
    d.edge("tfidf", "T", start=(3.1, 0.75), end=(5.2, 0.75))
    d.edge("S", "out", start=(5.2, 2.45), end=(7.85, 2.0), via=[(6.55, 2.45), (6.55, 2.0)], label="70%", at=0,
           off=(0, 0.15))
    d.edge("T", "out", start=(5.2, 0.75), end=(7.85, 1.2), via=[(6.55, 0.75), (6.55, 1.2)], label="30%", at=0,
           off=(0, 0.15))
    d.save(OUT / "fig_match.png", "match")


def flow():
    """Flowchart of one application, from job post to result."""
    d = Diagram(8.6, 9.6)
    x, xr = 3.4, 6.9
    d.terminal("start", x, 9.2, 2.0, 0.5, "Start")
    d.box("post", x, 8.35, 3.0, 0.62, "Recruiter posts job", "status = PENDING")
    d.diamond("appr", x, 7.15, 2.7, 1.05, "TPO\napproves?")
    d.box("rej", xr, 7.15, 2.2, 0.62, "Job rejected", "not shown to students", style="soft")
    d.box("open", x, 5.95, 3.0, 0.62, "Job OPEN", "students see match score")
    d.diamond("elig", x, 4.75, 2.7, 1.05, "Student\neligible?")
    d.box("gap", xr, 4.75, 2.2, 0.78, "Show reasons", "+ AI skill roadmap", style="ai")
    d.box("apply", x, 3.55, 3.0, 0.62, "Apply", "score saved with application")
    d.box("rank", x, 2.6, 3.0, 0.62, "Recruiter ranks + shortlists", "")
    d.diamond("sel", x, 1.45, 2.7, 1.05, "Selected?")
    d.box("no", xr, 1.45, 2.2, 0.62, "Rejected", "tracker updated", style="soft")
    d.terminal("end", x, 0.35, 2.4, 0.5, "Placed: TPO stats update")
    d.edge("start", "post", start=(x, 9.2), end=(x, 8.35))
    d.edge("post", "appr", start=(x, 8.35), end=(x, 7.15))
    d.edge("appr", "rej", start=(x, 7.15), end=(xr, 7.15), label="No", off=(0, 0.14))
    d.edge("appr", "open", start=(x, 7.15), end=(x, 5.95), label="Yes", off=(0.28, 0))
    d.edge("open", "elig", start=(x, 5.95), end=(x, 4.75))
    d.edge("elig", "gap", start=(x, 4.75), end=(xr, 4.75), label="No", off=(0, 0.14))
    d.edge("elig", "apply", start=(x, 4.75), end=(x, 3.55), label="Yes", off=(0.28, 0))
    d.edge("apply", "rank", start=(x, 3.55), end=(x, 2.6))
    d.edge("rank", "sel", start=(x, 2.6), end=(x, 1.45))
    d.edge("sel", "no", start=(x, 1.45), end=(xr, 1.45), label="No", off=(0, 0.14))
    d.edge("sel", "end", start=(x, 1.45), end=(x, 0.35), label="Yes", off=(0.28, 0))
    d.save(OUT / "fig_flow.png", "flow")


if __name__ == "__main__":
    for f in sys.argv[1:] or ["architecture", "usecase", "er", "dfd0", "dfd1", "match", "flow"]:
        globals()[f]()
        print("ok", f)
