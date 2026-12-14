"""Retake the report/PPT screenshots from the running app.

    pip install playwright && playwright install chromium
    python docs/build/take_screenshots.py            # all normal pages
    python docs/build/take_screenshots.py --with-ai  # also roadmap + mock interview (needs Ollama/Gemini/Groq running)

It builds a throw-away SQLite database (your db.sqlite3 is not touched), runs seed_demo, starts the
dev server on port 8765 and saves 1440x900 PNGs into docs/screenshots/.
Set CHROME_PATH to use an already installed Chromium instead of `playwright install`."""
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "screenshots"
PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"
PASSWORD = "Demo@1234"
WITH_AI = "--with-ai" in sys.argv


def start_server(db):
    env = dict(os.environ, DATABASE_URL=f"sqlite:///{db}", DEBUG="True", PYTHONUNBUFFERED="1")
    manage = [sys.executable, str(ROOT / "manage.py")]
    for cmd in (["migrate", "--noinput"], ["seed_demo"]):
        subprocess.run(manage + cmd, env=env, cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    srv = subprocess.Popen(manage + ["runserver", f"127.0.0.1:{PORT}", "--noreload"], env=env, cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:
            socket.create_connection(("127.0.0.1", PORT), 1).close()
            return srv
        except OSError:
            time.sleep(0.5)
    srv.kill()
    raise SystemExit("Server did not start on port %d" % PORT)


def shot(page, name, full=False):
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=full)
    print("saved", name)


def login(page, user):
    page.context.clear_cookies()
    page.goto(BASE + "/login/")
    page.fill("[name=username]", user)
    page.fill("[name=password]", PASSWORD)
    page.click("button:has-text('Log in')")
    page.wait_for_load_state("networkidle")


def open_job(page, title):
    page.goto(BASE + "/s/jobs/")
    page.locator("a.job").filter(has=page.locator("h3", has_text=title)).first.click()
    page.wait_for_load_state("networkidle")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="lp_shots_")
    srv = start_server(Path(tmp) / "shots.sqlite3")
    try:
        with sync_playwright() as pw:
            exe = os.getenv("CHROME_PATH")
            browser = pw.chromium.launch(**({"executable_path": exe} if exe else {}))
            page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)

            page.goto(BASE + "/"); shot(page, "home")
            page.goto(BASE + "/login/"); shot(page, "login")

            # Student: upload the sample resume so the parser fills the profile
            login(page, "aarav")
            page.goto(BASE + "/s/profile/")
            page.set_input_files("input[name=resume]", str(ROOT / "demo_resumes" / "sample_resume.pdf"))
            page.click("button:has-text('Save profile')")
            page.goto(BASE + "/s/profile/"); shot(page, "profile")
            page.goto(BASE + "/s/"); shot(page, "stu_home")
            page.goto(BASE + "/s/jobs/"); shot(page, "jobs")
            open_job(page, "Systems Engineer"); shot(page, "job")
            page.goto(BASE + "/s/applications/"); shot(page, "tracker")

            if WITH_AI:
                login(page, "isha")
                open_job(page, "Django Developer")
                page.click("#roadmap button")
                page.wait_for_url("**#roadmap", timeout=180_000)
                page.locator("#roadmap").scroll_into_view_if_needed(); shot(page, "roadmap")
                login(page, "aarav")
                page.goto(BASE + "/s/interview/")
                page.click("button:has-text('Start')", timeout=10_000)
                page.wait_for_load_state("networkidle", timeout=180_000)
                answers = page.locator("textarea")
                for i in range(answers.count()):
                    answers.nth(i).fill("I would explain the idea, give a short example from my project "
                                        "and mention one common mistake to avoid.")
                page.click("button[type=submit]:visible >> nth=-1")
                page.wait_for_load_state("networkidle", timeout=180_000)
                shot(page, "interview", full=True)

            # Recruiter
            login(page, "zentrix_hr")
            page.goto(BASE + "/r/"); shot(page, "rec_home")
            page.goto(BASE + "/r/jobs/new/")
            page.fill("[name=title]", "Python Developer Intern")
            page.fill("[name=skills]", "Python, Django, SQL, Git")
            page.click("#draft")
            page.wait_for_function("document.querySelector('#id_description').value.length > 40", timeout=180_000)
            shot(page, "job_form")
            page.goto(BASE + "/r/")
            page.locator("tr").filter(has_text="ML Engineer").locator("a[href*='/applicants/']").first.click()
            shot(page, "applicants")

            # Placement cell
            login(page, "tpo")
            page.goto(BASE + "/t/"); shot(page, "tpo_home")
            page.goto(BASE + "/t/approvals/"); shot(page, "approvals")
            page.goto(BASE + "/t/students/"); shot(page, "students")
            browser.close()
    finally:
        srv.terminate()
        srv.wait(10)


if __name__ == "__main__":
    main()
