"""Reads an uploaded resume PDF and pulls out text, skills, email, phone and CGPA (rule based, no LLM needed)."""
import re

import pdfplumber

from .skills import find_skills


def pdf_text(file):
    with pdfplumber.open(file) as pdf:
        return "\n".join((page.extract_text() or "") for page in pdf.pages[:5])


def parse_text(text):
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    phone = re.search(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}", text)
    cgpa = re.search(r"(?:CGPA|GPA|SGPA)\s*[:\-]?\s*(\d{1,2}(?:\.\d{1,2})?)", text, re.I)
    cg = float(cgpa.group(1)) if cgpa else None
    return {
        "skills": find_skills(text),
        "email": email.group(0) if email else "",
        "phone": re.sub(r"[\s-]", "", phone.group(0)) if phone else "",
        "cgpa": cg if cg is not None and cg <= 10 else None,
        "words": len(text.split()),
    }


def parse_resume(file):
    """file = Django UploadedFile or path. Returns (text, info dict)."""
    text = pdf_text(file)
    return text, parse_text(text)
