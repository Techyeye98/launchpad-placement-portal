"""Builds docs/AI604_Launchpad_Report.docx and .pdf from docs/build/content.py.

    python docs/build/diag604.py      # figures first
    python docs/build/build_report.py # needs LibreOffice (soffice) and poppler (pdfinfo, pdftotext) on PATH

The cover page, fonts, header and footer come from docs/build/assets/report_template.docx.
Figures and tables are numbered here; {fig:key} / {tab:key} / {tests} in content.py are filled in.
Two passes: build -> PDF -> read the page of every heading and caption -> rebuild with those page numbers."""
import copy
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parents[1]
sys.path.insert(0, str(BUILD))
import content as C  # noqa: E402

TEMPLATE = BUILD / "assets" / "report_template.docx"
FIG = ROOT / "docs" / "figures"
SHOTS = ROOT / "docs" / "screenshots"
OUT_DOCX = ROOT / "docs" / "AI604_Launchpad_Report.docx"
MEMBERS = json.loads(os.environ.get("MEMBERS", '[["NAMYA MEHTA", "3143"], ["FRAVASH GULESTAN", "3120"]]'))
GUIDE = os.environ.get("GUIDE", "(DR. NITESH PATEL)")
MANUAL = BUILD / "manual_tests.json"
N_TESTS = sum(len(re.findall(r"^def test_", f.read_text(), re.M)) for f in (ROOT / "tests").glob("test_*.py"))


def numbering():
    """Figure and table numbers in order of appearance: {key: n}."""
    figs, tabs = {}, {}
    for _, items in C.CH:
        for it in items:
            if it[0] == "img":
                figs[it[4]] = len(figs) + 1
            elif it[0] == "shot":
                figs[it[1]] = len(figs) + 1
            elif it[0] == "t" and len(it) > 4:
                tabs[it[5]] = len(tabs) + 1
            elif it[0] == "manual":
                tabs["manual"] = len(tabs) + 1
    tabs["files"] = len(tabs) + 1  # appendix
    return figs, tabs


FIGS, TABS = numbering()


def fill(text):
    """Replace {fig:key}, {tab:key} and {tests}; an unknown key stops the build."""
    def rep(m):
        kind, key = m.group(1), m.group(2)
        table = FIGS if kind == "fig" else TABS
        if key not in table:
            raise SystemExit(f"content.py refers to unknown {kind}: {key}")
        return f"{'Figure' if kind == 'fig' else 'Table'} {table[key]}"
    return re.sub(r"\{(fig|tab):(\w+)\}", rep, str(text)).replace("{tests}", str(N_TESTS))


def set_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""


def run_fmt(r, size=None, bold=None, italic=None):
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if size:
        r.font.size = Pt(size)
    if bold is not None:
        r.bold = bold
    if italic is not None:
        r.italic = italic


def fix_widths(t, widths):
    """Word/LibreOffice ignore cell widths unless the grid and a fixed layout are set too."""
    t.autofit = False
    for row in t.rows:   # never split a table row across two pages
        trPr = row._tr.get_or_add_trPr()
        trPr.append(trPr.makeelement(qn("w:cantSplit"), {}))
    tblPr = t._tbl.tblPr
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = tblPr.makeelement(qn("w:tblLayout"), {})
        tblPr.append(lay)
    lay.set(qn("w:type"), "fixed")
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)


class Builder:
    def __init__(self, pages=None):
        self.d = docx.Document(TEMPLATE)
        self.pages = pages or {}
        body = self.d.element.body
        els = list(body)
        for el in els[17:]:
            if el.tag.endswith("sectPr"):
                continue
            body.remove(el)
        self.cover()
        hdr = self.d.sections[0].header
        for p in hdr.paragraphs:
            if p.text.strip():
                set_text(p, C.HEADER)
        self.heads = []   # (level, text)
        self.caps = []    # ("fig" | "tab", caption text) in order
        cp = self.d.core_properties
        cp.title = "Launchpad: AI Campus Placement Portal"
        cp.subject = "AI-604 Project Report, TYBCA (AI) Sem 6, VNSGU"
        cp.author = ", ".join(n.title() for n, _ in MEMBERS)
        cp.last_modified_by = cp.author
        cp.comments = ""
        cp.keywords = "Django, placement portal, AI, SDLC"

    # ---------- cover ----------
    def cover(self):
        P = self.d.paragraphs
        set_text(P[0], "TYBCA [AI] - SEM 6")
        set_text(P[5], C.TITLE)
        set_text(P[6], C.SUBTITLE)
        set_text(P[9], C.SUBJECT)
        set_text(P[10], "(SEMESTER VI)")
        t = self.d.tables[0]
        set_text(t.rows[1].cells[0].paragraphs[0], GUIDE)
        cell = t.rows[1].cells[1]
        paras = cell.paragraphs
        lines = [f"{n} :- {r}" for n, r in MEMBERS]
        if len(paras) == 1 and "\n" in paras[0].text:
            p = paras[0]
            proto = copy.deepcopy(p.runs[0]._element)
            for r in list(p.runs):
                r._element.getparent().remove(r._element)
            for i, line in enumerate(lines):
                rel = copy.deepcopy(proto)
                p._p.append(rel)
                run = p.runs[-1]
                run.text = line
                if i < len(lines) - 1:
                    run.add_break()
        else:
            for p, line in zip(paras, lines):
                set_text(p, line)

    # ---------- primitives ----------
    def page_break(self):
        p = self.d.add_paragraph()
        p.add_run().add_break(WD_BREAK.PAGE)

    def h1(self, text, center=False):
        p = self.d.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_fmt(p.add_run(text), 18, True)
        return p

    def h2(self, text):
        p = self.d.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(6)
        run_fmt(p.add_run(text), 16, True)
        self.heads.append((2, text))

    def para(self, text, italic=False):
        p = self.d.add_paragraph(fill(text))
        if italic:
            for r in p.runs:
                r.italic = True
        return p

    def bullets(self, items):
        for it in items:
            self.d.add_paragraph(fill(it), style="List Bullet")

    def caption(self, text, before=False):
        c = self.d.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.first_line_indent = Cm(0)
        c.paragraph_format.keep_with_next = before
        c.paragraph_format.space_after = Pt(6)
        run_fmt(c.add_run(text), 12, None, True)

    def table(self, header, rows, widths, size=12, caption=None, key=None):
        if caption:
            text = f"Table {TABS[key]}: {caption}"
            self.caps.append(("tab", text))
            self.caption(text, before=True)
        t = self.d.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]
            c.paragraphs[0].paragraph_format.first_line_indent = Cm(0)
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
            run_fmt(c.paragraphs[0].add_run(h), size, True)
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].paragraphs[0].paragraph_format.first_line_indent = Cm(0)
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                run_fmt(cells[i].paragraphs[0].add_run(fill(v)), size)
        fix_widths(t, widths)
        self.d.add_paragraph()
        return t

    def image(self, path, caption, width_cm, key):
        if not Path(path).exists():
            raise SystemExit(f"missing image {path}: run diag604.py / take_screenshots.py first")
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        text = f"Figure {FIGS[key]}: {fill(caption)}"
        self.caps.append(("fig", text))
        self.caption(text)

    # ---------- document ----------
    def build(self):
        d = self.d
        self.h1("Abstract").paragraph_format.page_break_before = True
        d.add_paragraph()
        for t in C.ABSTRACT:
            self.para(t)
        kp = self.para(C.KEYWORDS)
        for r in kp.runs:
            r.italic = True
        kp.add_run().add_break(WD_BREAK.PAGE)   # break inside the paragraph: no blank page when the abstract is full
        self.index()
        self.lists()
        # every chapter starts on a new page through page_break_before (no empty paragraphs, so no blank pages)
        for n, (title, items) in enumerate(C.CH, 1):
            self.h1(f"{n}. {title}").paragraph_format.page_break_before = True
            self.heads.append((1, f"{n}. {title}"))
            for it in items:
                kind = it[0]
                if kind == "h":
                    self.h2(it[1])
                elif kind == "p":
                    self.para(it[1])
                elif kind == "b":
                    self.bullets(it[1])
                elif kind == "t":
                    self.table(it[1], it[2], it[3], caption=it[4] if len(it) > 4 else None,
                               key=it[5] if len(it) > 5 else None)
                elif kind == "img":
                    self.image(FIG / it[1], it[2], it[3], it[4])
                elif kind == "shot":
                    self.image(SHOTS / f"{it[1]}.png", it[2], 15.5, it[1])
                elif kind == "manual":
                    rows = json.loads(MANUAL.read_text()) if MANUAL.exists() else []
                    if rows:
                        self.para("Each test was done in the browser on the laptop (Windows 11) with Qwen 2.5 7B through Ollama, and the result was "
                                  "checked in the browser and in the database.")
                        self.table(["ID", "Question / action", "Checked against", "Result"], rows, [1.4, 7.0, 5.0, 1.8],
                                   caption="Manual system tests with the real LLM.", key="manual")
                    else:
                        self.para("[Manual test results pending]", italic=True)
        n = len(C.CH) + 1
        self.h1(f"{n}. References").paragraph_format.page_break_before = True
        self.heads.append((1, f"{n}. References"))
        d.add_paragraph()
        for i, r in enumerate(C.REFS, 1):
            p = self.para(f"[{i}] {r}")
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        self.h1(f"{n + 1}. Appendix").paragraph_format.page_break_before = True
        self.heads.append((1, f"{n + 1}. Appendix"))
        self.h2("A.1 Project Files")
        self.table(["File", "Role"], C.FILES, [7.0, 8.0], caption="Project files.", key="files")
        self.h2("A.2 Running the Application")
        self.bullets(C.RUN)
        d.save(OUT_DOCX)

    def lists(self):
        """List of Figures and List of Tables with page numbers from the previous pass."""
        for title, kind in (("LIST OF FIGURES", "fig"), ("LIST OF TABLES", "tab")):
            self.h1(title, center=True).paragraph_format.page_break_before = True
            entries = self.pages.get("_caps", [])
            entries = [(c, pg) for k, c, pg in entries if k == kind]
            t = self.d.add_table(rows=1, cols=2)
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, h in enumerate(["CAPTION", "PAGE NO."]):
                c = t.rows[0].cells[i]
                c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                c.paragraphs[0].paragraph_format.first_line_indent = Cm(0)
                run_fmt(c.paragraphs[0].add_run(h), 12, True)
            for cap, pg in entries:
                cells = t.add_row().cells
                for i, v in enumerate([cap, str(pg)]):
                    cp = cells[i].paragraphs[0]
                    cp.paragraph_format.first_line_indent = Cm(0)
                    cp.paragraph_format.space_after = Pt(1)
                    cp.paragraph_format.space_before = Pt(1)
                    cp.paragraph_format.line_spacing = 1.0
                    cp.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
                    run_fmt(cp.add_run(v), 11)
            fix_widths(t, [13.0, 2.6])

    def index(self):
        self.h1("INDEX", center=True)
        rows = []
        for n, (title, items) in enumerate(C.CH, 1):
            rows.append((str(n), title, True))
            rows += [("", it[1], False) for it in items if it[0] == "h"]
        n = len(C.CH) + 1
        rows += [(str(n), "References", True), (str(n + 1), "Appendix", True), ("", "A.1 Project Files", False),
                 ("", "A.2 Running the Application", False)]
        t = self.d.add_table(rows=1, cols=3)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(["SR. NO.", "CONTENT", "PAGE NO."]):
            c = t.rows[0].cells[i]
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            c.paragraphs[0].paragraph_format.first_line_indent = Cm(0)
            run_fmt(c.paragraphs[0].add_run(h), 13, True)
        for sr, text, bold in rows:
            cells = t.add_row().cells
            key = text if not sr else f"{sr}. {text}"
            pg = self.pages.get(key, "")
            for i, v in enumerate([sr, text, str(pg)]):
                cp = cells[i].paragraphs[0]
                cp.paragraph_format.first_line_indent = Cm(0)
                cp.paragraph_format.space_after = Pt(1)
                cp.paragraph_format.space_before = Pt(1)
                cp.paragraph_format.line_spacing = 1.0
                cp.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 1 else WD_ALIGN_PARAGRAPH.CENTER
                run_fmt(cp.add_run(v), 12, bold)
        fix_widths(t, [2.0, 10.4, 2.6])


def to_pdf():
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(OUT_DOCX.parent), str(OUT_DOCX)],
                   check=True, capture_output=True, timeout=240)
    return OUT_DOCX.with_suffix(".pdf")


def find_pages(pdf, heads, caps):
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout).group(1))
    texts = []
    for i in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", str(pdf), "-"], capture_output=True,
                           text=True).stdout
        texts.append(re.sub(r"\s+", " ", t))
    # chapters start after the cover, abstract, index and lists: the first page with "1. <first chapter>"
    first = re.sub(r"\s+", " ", heads[0][1])
    body = next(i for i in range(n) if first in texts[i])
    pages, start = {}, body
    for level, h in heads:
        key = re.sub(r"\s+", " ", h)
        for i in range(start, n):
            if key in texts[i]:
                pages[h] = i + 1
                start = i
                break
    found, start = [], body
    for kind, cap in caps:
        key = re.sub(r"\s+", " ", cap)[:60]
        for i in range(start, n):
            if key in texts[i]:
                found.append((kind, cap, i + 1))
                start = i
                break
        else:
            found.append((kind, cap, ""))
    pages["_caps"] = found
    return pages, n


if __name__ == "__main__":
    pages = {"_caps": []}
    b = Builder()
    b.build()
    pages, n = find_pages(to_pdf(), b.heads, b.caps)
    for attempt in range(3):  # the lists have a different length once filled, so repeat until stable
        b = Builder(pages)
        b.build()
        new, n = find_pages(to_pdf(), b.heads, b.caps)
        if new == pages:
            break
        pages = new
    print("pages", n, "| index stable:", new == pages, "|", len(FIGS), "figures,", len(TABS), "tables,", N_TESTS, "tests")
    missing = [h for _, h in b.heads if h not in new] + [c for _, c, pg in new["_caps"] if not pg]
    print("missing:", missing or "none")
