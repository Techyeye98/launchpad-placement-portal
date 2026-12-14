"""AI-604 presentation in the same style as the Sem 5 Career Compass deck (cream, teal, gold, Georgia + Calibri)."""
import json
import os
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path("/tmp/rep604")
SHOTS = HERE / "shots"
MEDIA = Path("/tmp/ppt5/x/ppt/media")
OUT = HERE / "AI604_Launchpad_Presentation.pptx"
MEMBERS = json.loads(os.environ.get("MEMBERS", '[["Namya Mehta", "3143"], ["Fravash Gulestan", "3120"]]'))
GUIDE = os.environ.get("GUIDE_PPT", "Dr. Nitesh Patel")

TEAL, GOLD, INK, MUTED = RGBColor(0x0D, 0x6E, 0x64), RGBColor(0xC9, 0x8F, 0x2C), RGBColor(0x2B, 0x26, 0x20), RGBColor(0x6B, 0x65, 0x5C)
CREAM, CARD, RULE, WHITE = RGBColor(0xF6, 0xF1, 0xE6), RGBColor(0xFF, 0xFD, 0xF7), RGBColor(0xD8, 0xCF, 0xBB), RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xA8, 0x3A, 0x2E)
KICKER = "LAUNCHPAD · AI CAMPUS PLACEMENT PORTAL"
FOOT = "SASCMA English Medium College, Surat  ·  AI-604 Project"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def rect(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    r = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        r.fill.background()
    else:
        r.fill.solid(); r.fill.fore_color.rgb = fill
    if line is None:
        r.line.fill.background()
    else:
        r.line.color.rgb = line; r.line.width = Pt(1)
    r.shadow.inherit = False
    return r


def text(s, x, y, w, h, t, size=18, bold=False, color=INK, font="Calibri", align=PP_ALIGN.LEFT, italic=False,
         anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    lines = t if isinstance(t, list) else [t]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic; r.font.name = font; r.font.color.rgb = color
    return tb


def bg(s):
    f = s.background.fill; f.solid(); f.fore_color.rgb = CREAM


n_slide = [0]


def slide(title):
    s = prs.slides.add_slide(BLANK); bg(s)
    n_slide[0] += 1; n = n_slide[0]
    rect(s, 0, 0, 0.22, 7.5, TEAL)
    text(s, 0.62, 0.28, 11.3, 0.35, KICKER, 12, True, TEAL)
    text(s, 0.62, 0.58, 11.3, 0.95, title, 32, True, INK, "Georgia")
    rect(s, 0.64, 1.56, 1.7, 0.06, GOLD)
    b = rect(s, 12.35, 0.32, 0.58, 0.58, GOLD)
    tf = b.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run(); r.text = str(n); r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = "Calibri"
    rect(s, 0.62, 7.02, 11.5, 0.03, RULE)
    text(s, 0.62, 7.08, 9.0, 0.35, FOOT, 10, False, MUTED)
    text(s, 11.9, 7.08, 0.8, 0.35, str(n), 10, False, MUTED, align=PP_ALIGN.RIGHT)
    return s


def bullets(s, items, x=0.85, y=2.0, w=11.6, h=4.8, size=19):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        r = p.add_run(); r.text = "◆  "; r.font.size = Pt(size - 6); r.font.color.rgb = GOLD
        r = p.add_run(); r.text = lead; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = TEAL; r.font.name = "Calibri"
        r = p.add_run(); r.text = rest; r.font.size = Pt(size); r.font.color.rgb = INK; r.font.name = "Calibri"


def card(s, x, y, w, h, big, title, body, big_size=40, title_size=17, body_size=13):
    rect(s, x, y, w, h, CARD, RULE, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
    if big:
        text(s, x, y + 0.15, w, 0.8, big, big_size, True, TEAL, "Georgia", PP_ALIGN.CENTER)
    ty = y + (1.0 if big else 0.2)
    text(s, x + 0.1, ty, w - 0.2, 0.45, title, title_size, True, TEAL, "Georgia", PP_ALIGN.CENTER)
    text(s, x + 0.12, ty + 0.5, w - 0.24, h - (ty - y) - 0.55, body, body_size, False, INK, align=PP_ALIGN.CENTER)


def shot(key):
    p = SHOTS / f"{key}.png"
    return p if p.exists() else SHOTS / f"{key}.jpg"


def picture(s, file, x, y, w=None, h=None, caption=None):
    f = Path(file)
    if not f.exists():
        rect(s, x, y, w or 8, h or 4, CARD, RULE)
        text(s, x, y + (h or 4) / 2 - 0.3, w or 8, 0.6, f"[screenshot: {f.stem}]", 16, False, MUTED, align=PP_ALIGN.CENTER)
        pic_h = h or 4
    else:
        kw = {}
        if w: kw["width"] = Inches(w)
        if h: kw["height"] = Inches(h)
        pic = s.shapes.add_picture(str(f), Inches(x), Inches(y), **kw)
        pic.line.color.rgb = RULE; pic.line.width = Pt(0.75)
        pic_h = pic.height / 914400
        if w is None:
            x = x  # keep
    if caption:
        text(s, 0.62, y + pic_h + 0.08, 12.1, 0.4, caption, 13, False, MUTED, "Georgia", PP_ALIGN.CENTER, True)


def fit(file, max_w, max_h):
    """Return (w, h) inches that keep the image ratio inside the box."""
    from PIL import Image
    f = Path(file)
    if not f.exists():
        return max_w, max_h
    iw, ih = Image.open(f).size
    r = min(max_w / iw, max_h / ih)
    return iw * r, ih * r


def shot_slide(title, key, caption, extra=None):
    s = slide(title)
    f = shot(key)
    w, h = fit(f, 11.6 if not extra else 7.6, 4.85)
    x = (13.333 - w) / 2 if not extra else 0.75
    picture(s, f, x, 1.85, w, h, caption if not extra else None)
    if extra:
        bullets(s, extra, 8.65, 1.95, 4.2, 4.9, 15)
        text(s, 0.75, 1.85 + h + 0.08, w, 0.4, caption, 12, False, MUTED, "Georgia", PP_ALIGN.CENTER, True)
    return s

LIVE = json.loads((HERE / "live.json").read_text()) if (HERE / "live.json").exists() else {}

# 1 title
s = prs.slides.add_slide(BLANK); bg(s); n_slide[0] += 1
rect(s, 0, 0, 13.333, 0.07, GOLD)
text(s, 0.55, 0.18, 4.0, 0.35, "TYBCA [AI] - SEM 6", 14, False, MUTED)
if (MEDIA / "image1.png").exists():
    s.shapes.add_picture(str(MEDIA / "image1.png"), Inches(2.57), Inches(0.55), Inches(8.2), Inches(1.94))
text(s, 0.55, 2.5, 12.23, 0.45, "A PROJECT REPORT ON", 20, True, INK, align=PP_ALIGN.CENTER)
text(s, 0.55, 2.95, 12.23, 0.8, "Launchpad", 44, True, TEAL, "Georgia", PP_ALIGN.CENTER)
text(s, 0.55, 3.72, 12.23, 0.5, "(AI Campus Placement Portal  ·  AI-604 Project)", 16, False, INK, "Georgia", PP_ALIGN.CENTER, True)
if (MEDIA / "image2.png").exists():
    s.shapes.add_picture(str(MEDIA / "image2.png"), Inches(6.09), Inches(4.4), Inches(1.15), Inches(1.14))
text(s, 1.1, 5.7, 5.0, 1.05, ["GUIDED BY", GUIDE], 13, True, TEAL)
text(s, 7.2, 5.7, 5.0, 1.05, ["SUBMITTED BY"] + [f"{n} – {r}" for n, r in MEMBERS], 13, True, TEAL, align=PP_ALIGN.RIGHT)
text(s, 0.55, 6.66, 12.23, 0.32, "YEAR 2026-27", 14, True, INK, align=PP_ALIGN.CENTER)
rect(s, 0, 7.02, 13.333, 0.48, TEAL)
text(s, 0.55, 7.06, 12.23, 0.4, "SASCMA English Medium College, Surat", 11, False, WHITE, align=PP_ALIGN.CENTER)

TOPICS = ["What is Launchpad?", "The problem", "Objectives", "SDLC and planning", "Architecture",
          "Database (ER diagram)", "Data flow", "Five AI features", "How the match score works", "Student side",
          "Recruiter side", "Placement cell insights", "Testing and results", "Security and ethics", "Deployment",
          "Conclusion and future scope"]
s = slide("Contents")
for i, t in enumerate(TOPICS):
    col, row = divmod(i, 8)
    x, y = 0.75 + col * 6.1, 2.0 + row * 0.6
    b = rect(s, x, y, 0.42, 0.42, GOLD)
    tf = b.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run(); r.text = str(i + 3); r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, x + 0.6, y + 0.02, 5.2, 0.4, t, 15, False, INK)

s = slide("What is Launchpad?")
bullets(s, [("One portal for the whole placement drive. ", "Students, recruiters and the placement cell (TPO)."),
            ("Full-stack web app. ", "Django (Python) backend, HTML/CSS/JS frontend, SQLite / PostgreSQL database."),
            ("Explainable AI match. ", "Every student sees a 0-100 fit score with matched and missing skills."),
            ("AI that helps people prepare. ", "Resume parser, skill roadmap, mock interview, JD writer."),
            ("Free to run. ", "Qwen 2.5 7B on the laptop with Ollama, or Gemini online.")])

s = slide("The problem")
for i, (big, t, b) in enumerate([("01", "Spreadsheets", "Same data typed again for every company; errors in CGPA."),
                                  ("02", "Blind applying", "Students do not know why they fit or what is missing."),
                                  ("03", "Unsorted lists", "Recruiters shortlist by CGPA only, skills ignored."),
                                  ("04", "No live view", "TPO counts placements by hand at year end.")]):
    card(s, 0.75 + i * 3.0, 2.1, 2.8, 3.6, big, t, b, 44, 19, 15)

s = slide("Objectives")
bullets(s, [("SDLC: ", "SRS, design (use case, ER, DFD), build, test, deploy."),
            ("Three roles: ", "role-based access for Student, Recruiter and TPO."),
            ("Automatic eligibility: ", "CGPA, backlogs, course and deadline checked on the server."),
            ("AI: ", "parse resumes, score fit, plan learning, practise interviews, draft job posts."),
            ("Insights: ", "placement rate, CTC, funnel and skill gap for the placement cell.")], size=18)

s = slide("SDLC and planning")
for i, (n, t, b) in enumerate([("1", "Plan + SRS", "Feasibility, 17 functional requirements, use cases"),
                               ("2", "Design", "3-tier architecture, ER diagram, DFD 0/1, data dictionary"),
                               ("3", "Build in 4 increments", "Accounts → Student/Recruiter → AI engine → TPO + UI"),
                               ("4", "Test + deploy", "30 automated + live tests; local .bat, Render + Neon")]):
    card(s, 0.75 + i * 3.0, 2.0, 2.8, 3.3, n, t, b, 44, 18, 14)
text(s, 0.75, 5.6, 11.8, 1.0, "Iterative model: a working version after every increment, feedback used in the next.",
     17, False, TEAL, "Georgia", PP_ALIGN.CENTER, True)

for title, fig, mw, mh in [("Architecture", "fig_architecture.png", 11.6, 5.0), ("Database (ER diagram)", "fig_er.png", 11.6, 5.0),
                           ("Data flow (DFD Level 1)", "fig_dfd1.png", 11.6, 5.0)]:
    s = slide(title)
    w, h = fit(HERE / fig, mw, mh)
    picture(s, HERE / fig, (13.333 - w) / 2, 1.8, w, h)

s = slide("Five AI features")
feats = [("Resume parser", "pdfplumber reads the PDF; 100+ skills and aliases found with regex."),
         ("Match score", "70% skill overlap + 30% TF-IDF similarity, fully explained."),
         ("Skill roadmap", "LLM turns missing skills into a 3-week plan with free resources."),
         ("Mock interview", "LLM writes 5 questions from the job and scores each answer 0-10."),
         ("JD writer", "Recruiter types title + skills; LLM drafts the description."),
         ("Always works", "Every AI feature has a rule-based fallback if the model is offline.")]
for i, (t, b) in enumerate(feats):
    col, row = i % 3, i // 3
    card(s, 0.75 + col * 4.0, 1.95 + row * 2.5, 3.8, 2.3, None, t, b, title_size=20, body_size=14)

s = slide("How the match score works")
w, h = fit(HERE / "fig_match.png", 11.8, 3.3)
picture(s, HERE / "fig_match.png", (13.333 - w) / 2, 1.85, w, h)
bullets(s, [("Fair: ", "only skills and text; never name, gender, photo or college."),
            ("Explainable: ", "matched (green) and missing (dashed red) skills shown with every score.")], 0.85, 1.95 + h + 0.2, 11.6, 1.6, 17)

shot_slide("Student side", "job", "Job page: match breakdown, eligibility and AI roadmap",
           [("Jobs ranked ", "by the student's own score."), ("Eligibility ", "checked before applying."),
            ("Tracker ", "shows every stage."), ("Mock interview ", "with AI feedback.")])
shot_slide("Recruiter side", "applicants", "Applicants ranked by AI match, one-click shortlist",
           [("AI JD writer ", "for faster posts."), ("Ranked list ", "with skills at a glance."),
            ("Shortlist top N, ", "CSV export."), ("Final decision ", "always by the recruiter.")])
shot_slide("Placement cell insights", "tpo_home", "Live dashboard: placement rate, CTC, funnel, skill gap",
           [("Approvals ", "for companies and jobs."), ("Skill gap ", "shows what to train."),
            ("Notices ", "for all students."), ("CSV report ", "in one click.")])

s = slide("Testing and results")
stats = [("30 / 30", "automated tests passed", "AI engine, eligibility, security, all roles (pytest)"),
         (LIVE.get("manual_stat", "-"), "live tests passed", "on the laptop with Qwen 2.5 7B"),
         (LIVE.get("pages_stat", "22"), "pages", "for three roles, one design system"),
         (LIVE.get("ai_stat", "5"), "AI features", "each with an offline fallback")]
for i, (big, t, b) in enumerate(stats):
    card(s, 0.75 + i * 3.0, 2.0, 2.8, 2.9, big, t, b, 34, 16, 13)
text(s, 0.75, 5.2, 11.8, 1.5, LIVE.get("finding", ""), 15, False, INK, "Georgia", PP_ALIGN.CENTER, True)

s = slide("Security and ethics")
rules = [("Role-based access", "Every page checks the role; other roles get 403."),
         ("Safe by default", "Hashed passwords, CSRF tokens, ORM queries, escaped HTML."),
         ("Private resumes", "Only companies the student applied to can open them."),
         ("Fair AI", "No personal attributes in the score; reasons always shown."),
         ("Human decides", "AI score is advice; recruiters change every status."),
         ("Verified recruiters", "TPO approves each company and job; actions logged.")]
for i, (t, b) in enumerate(rules):
    col, row = i % 3, i // 3
    card(s, 0.75 + col * 4.0, 1.95 + row * 2.5, 3.8, 2.3, None, t, b, title_size=19, body_size=14)

s = slide("Deployment")
card(s, 0.75, 2.0, 5.7, 3.8, None, "On the laptop (demo)", "setup_and_run.bat: install, migrate, demo data, start. "
     "SQLite database + Ollama (Qwen 2.5 7B). Works without internet: fonts and charts are inside the project.",
     title_size=20, body_size=15)
card(s, 6.85, 2.0, 5.7, 3.8, None, "Online (free)", "GitHub → Render web service (Gunicorn + WhiteNoise). "
     "Neon PostgreSQL via DATABASE_URL. Gemini API key with LLM_PROVIDER=gemini. Same code, only .env changes.",
     title_size=20, body_size=15)

s = slide("Conclusion and future scope")
text(s, 0.75, 1.95, 5.8, 0.5, "Conclusion", 20, True, TEAL, "Georgia")
bullets(s, [("", "Complete SDLC: SRS → design → build → test → deploy."),
            ("", "One portal replaces forms, sheets and WhatsApp."),
            ("", "Explainable AI helps students, recruiters and TPO."),
            ("", "Free, secure and fair by design.")], 0.75, 2.55, 5.8, 4.2, 16)
text(s, 6.95, 1.95, 5.6, 0.5, "What comes next", 20, True, TEAL, "Georgia")
bullets(s, [("", "Email / WhatsApp alerts on status change."), ("", "Online aptitude tests."),
            ("", "OCR + embeddings for smarter matching."), ("", "Mobile app on a REST API.")], 6.95, 2.55, 5.8, 4.2, 16)

s = prs.slides.add_slide(BLANK); bg(s); n_slide[0] += 1
text(s, 0.5, 2.4, 12.33, 1.2, "Thank You", 60, True, INK, "Georgia", PP_ALIGN.CENTER)
text(s, 0.5, 3.6, 12.33, 0.5, "Launchpad — AI Campus Placement Portal", 16, False, TEAL, "Georgia", PP_ALIGN.CENTER, True)
text(s, 0.5, 4.5, 12.33, 0.5, "        ".join(f"{n} - {r}" for n, r in MEMBERS), 16, True, INK, align=PP_ALIGN.CENTER)
text(s, 0.5, 5.0, 12.33, 0.4, f"Guided by: {GUIDE}", 14, False, MUTED, "Georgia", PP_ALIGN.CENTER, True)
text(s, 0.5, 5.45, 12.33, 0.4, "SASCMA English Medium College, Surat  ·  TYBCA [AI] - SEM 6  ·  2026-27", 11, False, MUTED,
     align=PP_ALIGN.CENTER)
prs.save(OUT)
print("saved", OUT, n_slide[0], "slides")
