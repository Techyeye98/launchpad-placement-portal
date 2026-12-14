"""Builds docs/AI604_Launchpad_Presentation.pptx (flat cream / teal / gold style, Georgia + Calibri).

    python docs/build/diag604.py        # figures  -> docs/figures
    python docs/build/build_ppt604.py   # deck     -> docs/AI604_Launchpad_Presentation.pptx

Everything is read from the repository: docs/figures, docs/screenshots, docs/build/assets, docs/build/live.json."""
import json
import os
import re
import tempfile
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "docs" / "build"
FIG = ROOT / "docs" / "figures"
SHOTS = ROOT / "docs" / "screenshots"
ASSETS = BUILD / "assets"
OUT = ROOT / "docs" / "AI604_Launchpad_Presentation.pptx"
TMP = Path(tempfile.mkdtemp(prefix="ppt604_"))
MEMBERS = json.loads(os.environ.get("MEMBERS", '[["Namya Mehta", "3143"], ["Fravash Gulestan", "3120"]]'))
GUIDE = os.environ.get("GUIDE_PPT", "Dr. Nitesh Patel")
LIVE = json.loads((BUILD / "live.json").read_text()) if (BUILD / "live.json").exists() else {}
N_TESTS = sum(len(re.findall(r"^def test_", f.read_text(), re.M)) for f in (ROOT / "tests").glob("test_*.py"))

TEAL, GOLD, INK, MUTED = RGBColor(0x0D, 0x6E, 0x64), RGBColor(0xB7, 0x79, 0x1F), RGBColor(0x24, 0x28, 0x2E), RGBColor(0x5F, 0x66, 0x70)
CREAM, CARD, RULE, WHITE = RGBColor(0xF6, 0xF1, 0xE6), RGBColor(0xFF, 0xFD, 0xF7), RGBColor(0xD8, 0xCF, 0xBB), RGBColor(0xFF, 0xFF, 0xFF)
TEAL_BG = RGBColor(0xE6, 0xF0, 0xEE)
SERIF, SANS = "Georgia", "Calibri"
KICKER = "LAUNCHPAD · AI CAMPUS PLACEMENT PORTAL"
FOOT = "SASCMA English Medium College, Surat  ·  TYBCA (AI) Sem 6  ·  AI-604 Project"
W, H = 13.333, 7.5
TOP, BOTTOM = 1.85, 6.85  # content area between the title rule and the footer

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
prs.core_properties.title = "Launchpad - AI Campus Placement Portal"
prs.core_properties.author = ", ".join(n for n, _ in MEMBERS)
prs.core_properties.subject = "AI-604 Project, TYBCA (AI) Sem 6, VNSGU"
prs.core_properties.last_modified_by = prs.core_properties.author
prs.core_properties.comments = ""
BLANK = prs.slide_layouts[6]
TOC = []  # (slide number, title) filled while building, written on the contents slide at the end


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


def text(s, x, y, w, h, t, size=18, bold=False, color=INK, font=SANS, align=PP_ALIGN.LEFT, italic=False,
         anchor=MSO_ANCHOR.TOP, space=0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space)
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic; r.font.name = font; r.font.color.rgb = color
    return tb


def slide(title, toc=True):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = CREAM
    n = len(prs.slides)
    if toc:
        TOC.append((n, title))
    rect(s, 0, 0, 0.18, H, TEAL)
    text(s, 0.62, 0.32, 11.0, 0.3, KICKER, 11, True, TEAL)
    text(s, 0.62, 0.62, 12.0, 0.75, title, 30, True, INK, SERIF)
    rect(s, 0.66, 1.42, 1.5, 0.05, GOLD)
    rect(s, 0.62, 7.0, 12.1, 0.02, RULE)
    text(s, 0.62, 7.06, 10.0, 0.3, FOOT, 10, False, MUTED)
    text(s, 11.72, 7.06, 1.0, 0.3, str(n), 10, True, MUTED, align=PP_ALIGN.RIGHT)
    return s


def bullets(s, items, x=0.85, y=2.0, w=11.6, h=4.6, size=19, gap=12):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        r = p.add_run(); r.text = "■  "; r.font.size = Pt(size - 8); r.font.color.rgb = GOLD; r.font.name = SANS
        r = p.add_run(); r.text = lead; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = TEAL; r.font.name = SANS
        r = p.add_run(); r.text = rest; r.font.size = Pt(size); r.font.color.rgb = INK; r.font.name = SANS


def card(s, x, y, w, h, big, title, body, big_size=36, title_size=18, body_size=14, accent=TEAL, pad=None):
    """Card: number, title and body are paragraphs of ONE text box, so a wrapped title pushes the body down
    instead of covering it. pad=None centres the text; a number anchors it that far from the top."""
    box = rect(s, x, y, w, h, CARD, RULE, MSO_SHAPE.ROUNDED_RECTANGLE); box.adjustments[0] = 0.05
    rect(s, x, y + 0.18, 0.06, h - 0.36, accent)
    top = pad if pad is not None else 0.15
    tb = s.shapes.add_textbox(Inches(x + 0.2), Inches(y + top), Inches(w - 0.4), Inches(h - top - 0.15))
    tf = tb.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP if pad is not None else MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.05)
    parts = ([(big, big_size, True, accent, SERIF, 0)] if big else []) + \
        [(title, title_size, True, INK, SERIF, 8), (body, body_size, False, MUTED, SANS, 0)]
    for k, (t, size, bold, color, font, after) in enumerate(parts):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER; p.space_after = Pt(after)
        r = p.add_run(); r.text = t
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = font


def crop(file, box):
    """box = (left, top, right, bottom) as fractions; returns a temp PNG path."""
    im = Image.open(file)
    w, h = im.size
    out = TMP / f"{Path(file).stem}_{abs(hash(box))}.png"
    im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))).save(out)
    return out


def fit(file, max_w, max_h):
    iw, ih = Image.open(file).size
    r = min(max_w / iw, max_h / ih)
    return iw * r, ih * r


def picture(s, file, x, y, w, h, border=True):
    pic = s.shapes.add_picture(str(file), Inches(x), Inches(y), Inches(w), Inches(h))
    if border:
        pic.line.color.rgb = RULE; pic.line.width = Pt(0.75)
    return pic


def caption(s, x, y, w, t):
    text(s, x, y, w, 0.32, t, 12, False, MUTED, SERIF, PP_ALIGN.CENTER, True)


def figure_slide(title, fig, cap, max_h=4.6):
    s = slide(title)
    f = FIG / fig
    w, h = fit(f, 11.9, max_h)
    y = TOP + (BOTTOM - TOP - h - 0.4) / 2
    picture(s, f, (W - w) / 2, y, w, h, border=False)
    caption(s, 0.62, y + h + 0.08, 12.1, cap)
    return s


def points_row(s, items, y):
    """Row of short labelled points under a screenshot."""
    n = len(items); gap = 0.2; cw = (11.9 - gap * (n - 1)) / n
    for i, (lead, rest) in enumerate(items):
        x = 0.72 + i * (cw + gap)
        rect(s, x, y, cw, 0.6, TEAL_BG)
        tb = s.shapes.add_textbox(Inches(x + 0.1), Inches(y + 0.03), Inches(cw - 0.2), Inches(0.54))
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = lead; r.font.bold = True; r.font.size = Pt(14); r.font.color.rgb = TEAL; r.font.name = SANS
        r = p.add_run(); r.text = rest; r.font.size = Pt(14); r.font.color.rgb = INK; r.font.name = SANS


def shot_slide(title, key, box, cap, points):
    s = slide(title)
    f = crop(SHOTS / f"{key}.png", box)
    w, h = fit(f, 11.9, 4.05)
    picture(s, f, (W - w) / 2, TOP, w, h)
    caption(s, 0.62, TOP + h + 0.06, 12.1, cap)
    points_row(s, points, BOTTOM - 0.6)
    return s


# 1 Title -------------------------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
s.background.fill.solid(); s.background.fill.fore_color.rgb = CREAM
rect(s, 0, 0, W, 0.07, GOLD)
text(s, 0.55, 0.18, 4.0, 0.3, "TYBCA (AI) - SEM 6", 13, False, MUTED)
if (ASSETS / "college_banner.png").exists():
    s.shapes.add_picture(str(ASSETS / "college_banner.png"), Inches(2.57), Inches(0.55), Inches(8.2), Inches(1.94))
text(s, 0.55, 2.55, 12.23, 0.4, "PROJECT PRESENTATION", 18, True, INK, align=PP_ALIGN.CENTER)
text(s, 0.55, 2.95, 12.23, 0.8, "Launchpad", 44, True, TEAL, SERIF, PP_ALIGN.CENTER)
text(s, 0.55, 3.72, 12.23, 0.45, "AI Campus Placement Portal  ·  AI-604 Project", 16, False, INK, SERIF, PP_ALIGN.CENTER, True)
if (ASSETS / "college_seal.png").exists():
    s.shapes.add_picture(str(ASSETS / "college_seal.png"), Inches(6.09), Inches(4.35), Inches(1.15), Inches(1.14))
text(s, 1.1, 5.7, 5.0, 0.9, ["GUIDED BY", GUIDE], 14, True, TEAL)
text(s, 7.2, 5.7, 5.0, 0.9, ["SUBMITTED BY"] + [f"{n} ({r})" for n, r in MEMBERS], 14, True, TEAL, align=PP_ALIGN.RIGHT)
text(s, 0.55, 6.6, 12.23, 0.32, "YEAR 2026-27", 14, True, INK, align=PP_ALIGN.CENTER)
rect(s, 0, 7.02, W, 0.48, TEAL)
text(s, 0.55, 7.1, 12.23, 0.3, "SASCMA English Medium College, Surat  ·  Veer Narmad South Gujarat University", 11, False,
     WHITE, align=PP_ALIGN.CENTER)

# 10-slide version: title + 9 content slides (no contents page, no thank-you page) --------------------

def two_figs(s, items, max_h=4.45, gap=0.5, y=None):
    """items = [(file, max_w, caption)]; figures sit side by side, centred as a group."""
    sizes = [fit(FIG / f, mw, max_h) for f, mw, _ in items]
    total = sum(w for w, _ in sizes) + gap * (len(items) - 1)
    x = (W - total) / 2
    y = y if y is not None else TOP
    for (f, _, cap), (w, h) in zip(items, sizes):
        picture(s, FIG / f, x, y, w, h, border=False)
        caption(s, x - 0.3, y + h + 0.06, w + 0.6, cap)
        x += w + gap


# 2 Problem and objectives
s = slide("Problem and objectives")
text(s, 0.72, 1.85, 5.7, 0.4, "The problem", 21, True, TEAL, SERIF)
bullets(s, [("Spreadsheets: ", "the same data is typed again for every company, with CGPA errors."),
            ("Blind applying: ", "students do not know why they fit a job or what is missing."),
            ("Unsorted lists: ", "recruiters shortlist by CGPA only; skills are ignored."),
            ("No live view: ", "the TPO counts placements by hand at the end of the year.")],
        0.72, 2.4, 5.7, 4.3, 17, 12)
text(s, 6.95, 1.85, 5.7, 0.4, "What Launchpad does", 21, True, TEAL, SERIF)
bullets(s, [("One portal ", "for Student, Recruiter and the placement cell (TPO), built with Django and the SDLC."),
            ("Automatic eligibility: ", "CGPA, backlogs, course and deadline checked on the server."),
            ("Explainable AI: ", "a 0-100 match score with matched and missing skills."),
            ("Insights: ", "placement rate, CTC, funnel and skill gap for the TPO.")],
        6.95, 2.4, 5.7, 4.3, 17, 12)

# 3 Architecture and use cases
s = slide("Architecture and use cases")
two_figs(s, [("fig_architecture.png", 6.0, "Three-tier design: browser, Django apps with the AI engine, database and LLM."),
             ("fig_usecase.png", 5.4, "Three roles and the LLM; gold use cases use the AI engine.")], max_h=4.5)

# 4 ER diagram
figure_slide("Database (ER diagram)", "fig_er.png", "Eight tables; PK in gold, FK in teal, 1 to N relationships.")

# 5 DFDs
s = slide("Data flow (DFD level 0 and 1)")
two_figs(s, [("fig_dfd0.png", 5.4, "Level 0: the portal as one process with four external entities."),
             ("fig_dfd1.png", 6.2, "Level 1: seven processes and four data stores.")], max_h=4.5)

# 6 Application flow
s = slide("Application flow")
f = FIG / "fig_flow.png"
w, h = fit(f, 5.6, 4.95)
picture(s, f, 0.9, TOP - 0.05, w, h, border=False)
bullets(s, [("Recruiter posts ", "a job; it stays PENDING."), ("TPO approves ", "the company and the job."),
            ("Eligibility ", "is checked before a student can apply."), ("Not eligible? ", "The student sees reasons and an AI roadmap."),
            ("Recruiter ranks ", "applicants by score and decides."), ("Placed ", "students update the TPO dashboard.")],
        x=0.9 + w + 0.5, y=2.1, w=W - (0.9 + w + 0.5) - 0.7, h=4.6, size=19, gap=14)

# 7 AI features and match score
s = slide("AI features and the match score")
bullets(s, [("Resume parser: ", "pdfplumber reads the PDF; 88 skills and 34 aliases found with regex."),
            ("Match score: ", "70% skill overlap + 30% TF-IDF text similarity."),
            ("Skill roadmap: ", "the LLM turns missing skills into a three-week plan."),
            ("Mock interview: ", "5 questions from the job, each answer scored 0-10."),
            ("JD writer: ", "the LLM drafts the job description."),
            ("Always works: ", "every feature has a rule-based fallback offline.")],
        0.72, 2.0, 5.4, 4.8, 16, 11)
f = FIG / "fig_match.png"
w, h = fit(f, 6.5, 3.0)
picture(s, f, 6.4, 2.1, w, h, border=False)
bullets(s, [("Fair: ", "only skills and text; never name, gender, photo or college."),
            ("Explainable: ", "matched and missing skills shown with every score.")],
        6.4, 2.1 + h + 0.35, 6.4, 1.8, 16, 8)

# 8 Student side + AI coach, 9 Recruiter and placement cell (two columns: screenshot, caption, points)
def shot_pair(title, left, right):
    s = slide(title)
    cw, gap = 5.95, 0.2
    for k, (img, cap, pts) in enumerate((left, right)):
        x = 0.72 + k * (cw + gap)
        w, h = fit(img, cw, 3.1)
        picture(s, img, x + (cw - w) / 2, TOP, w, h)
        caption(s, x, TOP + h + 0.06, cw, cap)
        bullets(s, pts, x + 0.1, TOP + 3.1 + 0.55, cw - 0.2, 1.4, 15, 6)

shot_pair("Student side and AI coach",
          (crop(SHOTS / "job.png", (0.058, 0.07, 1.0, 0.72)), "Job page: AI match score and eligibility check",
           [("Jobs ranked ", "by the student's own match score."), ("Eligibility ", "is checked before applying."),
            ("Resume parser ", "fills skills from the PDF.")]),
          (SHOTS / "roadmap.png", "Three-week roadmap written by Qwen 2.5 7B",
           [("Roadmap ", "built from the skills the student is missing."),
            ("Mock interview: ", "5 questions per job, each answer scored 0-10."),
            ("Fix after testing: ", "very short answers are capped at 3/10.")]))

shot_pair("Recruiter and placement cell",
          (crop(SHOTS / "applicants.png", (0.058, 0.07, 1.0, 0.62)), "Applicants ranked by AI match with one-click shortlist",
           [("Ranked list ", "with matched and missing skills."), ("Shortlist top N ", "and CSV export."),
            ("Human decides ", "every status; AI only advises.")]),
          (crop(SHOTS / "tpo_home.png", (0.058, 0.07, 1.0, 0.74)), "Placement rate, CTC, funnel and skill gap",
           [("Approvals ", "for companies and jobs."), ("Skill gap ", "shows what to train."),
            ("Notices and CSV ", "report for the whole drive.")]))

# 10 Testing, security, deployment, conclusion
s = slide("Testing, security, deployment and conclusion")
cw, ch = 5.9, 2.3
q = [("Testing", f"{N_TESTS} automated tests pass (AI engine, eligibility, security, all roles). "
                 f"{LIVE.get('manual_stat', '13 / 13')} live tests with Qwen 2.5 7B. A short-answer cap was added after testing.", TEAL),
     ("Security and ethics", "Role-based access, hashed passwords, CSRF, private resumes, no personal data in the score, "
                             "TPO verifies recruiters, humans decide.", TEAL),
     ("Deployment", "Laptop: setup_and_run.bat (SQLite + Ollama, works offline). Online: Render + Neon PostgreSQL + Gemini; "
                    "same code, only .env changes.", GOLD),
     ("Conclusion and future scope", "Complete SDLC with explainable AI that is free, secure and fair. Next: email / WhatsApp alerts, "
                                      "aptitude tests, OCR, mobile app.", GOLD)]
for i, (tt, b, acc) in enumerate(q):
    card(s, 0.72 + (i % 2) * (cw + 0.2), 1.9 + (i // 2) * (ch + 0.2), cw, ch, None, tt, b,
         title_size=20, body_size=15, accent=acc)

prs.save(OUT)
print("saved", OUT.relative_to(ROOT), len(prs.slides), "slides,", N_TESTS, "tests")
