"""Creates sample_resume.pdf for the demo (upload it on the Profile page to show the AI resume parser)."""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

LINES = [
    ("Helvetica-Bold", 20, "Neel Kothari"),
    ("Helvetica", 10, "neel.kothari@student.vnsgu.ac.in  |  +91 98251 44321  |  github.com/neelk"),
    ("Helvetica-Bold", 12, "Education"),
    ("Helvetica", 10, "TYBCA (Artificial Intelligence), VNSGU Surat, 2024-2027   CGPA: 8.4"),
    ("Helvetica-Bold", 12, "Skills"),
    ("Helvetica", 10, "Python, SQL, Django, REST API, Git, Docker, Pandas, Power BI, Communication"),
    ("Helvetica-Bold", 12, "Projects"),
    ("Helvetica", 10, "Campus Placement Portal - Django + PostgreSQL web app with resume matching."),
    ("Helvetica", 10, "Sales Dashboard - Power BI report on retail data with DAX measures."),
    ("Helvetica-Bold", 12, "Certifications"),
    ("Helvetica", 10, "Kaggle Learn: Intro to Machine Learning; Microsoft Learn: PL-300 path"),
]


def make(path):
    c = canvas.Canvas(str(path), pagesize=A4)
    y = 800
    for font, size, text in LINES:
        if size == 12:
            y -= 10
        c.setFont(font, size)
        c.drawString(56, y, text)
        y -= size + 8
    c.save()
    return path


if __name__ == "__main__":
    print(make(Path(__file__).with_name("sample_resume.pdf")))
