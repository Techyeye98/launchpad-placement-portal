"""python manage.py seed_demo -> fills the portal with demo data for the viva (safe to run again: it resets demo rows).
Logins (password for all: Demo@1234): tpo, infosys_hr, tcs_hr, ..., aarav, diya, ..."""
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from ai_engine.matcher import match
from jobs.models import Application, Job
from recruiters.models import Company
from students.models import COURSES, StudentProfile
from tpo.models import Activity, Notice

PASSWORD = "Demo@1234"

COMPANIES = [
    ("infosys_hr", "Infosys", "IT Services", "Pune", True),
    ("tcs_hr", "TCS", "IT Services", "Mumbai", True),
    ("bluedart_hr", "Bluedart Analytics", "Logistics analytics", "Surat", True),
    ("craftbyte_hr", "CraftByte Labs", "Product startup", "Ahmedabad", True),
    ("zentrix_hr", "Zentrix AI", "AI startup", "Bengaluru", True),
    ("newco_hr", "Nimbus Softwares", "Web agency", "Surat", False),   # waits for TPO approval in the demo
]

JOBS = [  # company, title, type, ctc, min cgpa, skills, courses, status
    ("Infosys", "Systems Engineer", "FULL", 3.6, 6.0, "Python, SQL, DSA, OOP, Communication", "", "OPEN"),
    ("TCS", "Assistant System Engineer", "FULL", 3.4, 6.0, "Java, SQL, OOP, Communication, Problem Solving", "", "OPEN"),
    ("TCS", "Business Intelligence Trainee", "FULL", 4.2, 6.5, "Excel, SQL, Power BI, Statistics, Python", "", "CLOSED"),
    ("Bluedart Analytics", "Power BI Developer", "FULL", 4.8, 6.5, "Power BI, SQL, Excel, Data Visualization", "BCA-AI,BCA,MSCIT", "OPEN"),
    ("CraftByte Labs", "Django Developer", "PPO", 5.0, 6.5, "Python, Django, REST API, Git, PostgreSQL", "BCA,BCA-AI,MSCIT", "OPEN"),
    ("CraftByte Labs", "Frontend Developer Intern", "INTERN", 2.4, 6.0, "HTML, CSS, JavaScript, React, Git", "", "OPEN"),
    ("Zentrix AI", "ML Engineer (Fresher)", "FULL", 7.5, 7.5, "Python, Machine Learning, Scikit-learn, Pandas, Deep Learning, Git", "BCA-AI,MSCIT", "OPEN"),
    ("Zentrix AI", "GenAI Intern", "INTERN", 3.0, 7.0, "Python, LLM, LangChain, RAG, Generative AI", "BCA-AI", "OPEN"),
    ("Nimbus Softwares", "PHP Developer", "FULL", 3.0, 6.0, "PHP, Laravel, MySQL, HTML, CSS", "", "PENDING"),
]

STUDENTS = [  # username, first, last, course, cgpa, skills
    ("aarav", "Aarav", "Shah", "BCA-AI", 8.6, "Python, Machine Learning, Scikit-learn, Pandas, SQL, Git, Power BI"),
    ("diya", "Diya", "Patel", "BCA-AI", 9.1, "Python, Deep Learning, TensorFlow, Pandas, NumPy, LLM, LangChain, Git"),
    ("kabir", "Kabir", "Desai", "BCA", 7.4, "Python, Django, REST API, PostgreSQL, Git, HTML, CSS"),
    ("isha", "Isha", "Mehta", "BCA", 7.9, "HTML, CSS, JavaScript, React, Git, Figma"),
    ("rohan", "Rohan", "Joshi", "BCA", 6.4, "Java, SQL, OOP, DSA, Communication"),
    ("ananya", "Ananya", "Trivedi", "BCA-AI", 8.2, "Excel, SQL, Power BI, Statistics, Data Visualization, Python"),
    ("vivaan", "Vivaan", "Modi", "MSCIT", 8.0, "Python, SQL, DSA, OOP, Problem Solving, Communication, Linux"),
    ("sara", "Sara", "Kapadia", "BCA", 5.8, "PHP, MySQL, HTML, CSS"),
    ("yash", "Yash", "Rana", "BCA-AI", 7.1, "Python, Pandas, Matplotlib, SQL, Excel"),
    ("meera", "Meera", "Bhatt", "BBA", 7.6, "Excel, Communication, Leadership, Power BI"),
    ("dev", "Dev", "Chauhan", "BCA", 6.9, "Java, Python, SQL, Git, Android"),
    ("riya", "Riya", "Solanki", "BCA-AI", 8.8, "Python, Generative AI, RAG, LLM, Streamlit, SQL, Git"),
    ("arjun", "Arjun", "Naik", "BCA-AI", 7.8, "Python, Pandas, Scikit-learn, Machine Learning, SQL"),
    ("nisha", "Nisha", "Parmar", "BCA", 8.4, "Python, Django, HTML, CSS, JavaScript, Git, MySQL"),
    ("harsh", "Harsh", "Vyas", "MSCIT", 7.2, "Java, Spring Boot, SQL, Git, OOP"),
    ("pooja", "Pooja", "Rathod", "BCA-AI", 6.8, "Excel, Power BI, SQL, Communication"),
    ("karan", "Karan", "Gohil", "BCA", 7.0, "HTML, CSS, JavaScript, Bootstrap, PHP"),
    ("tanvi", "Tanvi", "Shah", "BCA-AI", 9.3, "Python, Machine Learning, Deep Learning, PyTorch, Git, Statistics, NLP"),
]

FLOW = {  # student -> [(job title, final status)]
    "aarav": [("ML Engineer (Fresher)", "INTERVIEW"), ("Power BI Developer", "SHORTLISTED")],
    "diya": [("ML Engineer (Fresher)", "SELECTED"), ("GenAI Intern", "SHORTLISTED")],
    "kabir": [("Django Developer", "SELECTED"), ("Systems Engineer", "APPLIED")],
    "isha": [("Frontend Developer Intern", "SHORTLISTED")],
    "rohan": [("Assistant System Engineer", "SELECTED"), ("Systems Engineer", "REJECTED")],
    "ananya": [("Business Intelligence Trainee", "SELECTED"), ("Power BI Developer", "SHORTLISTED")],
    "vivaan": [("Systems Engineer", "SELECTED"), ("Assistant System Engineer", "APPLIED")],
    "yash": [("Business Intelligence Trainee", "REJECTED"), ("Power BI Developer", "APPLIED")],
    "dev": [("Assistant System Engineer", "APPLIED")],
    "riya": [("GenAI Intern", "INTERVIEW")],
    "arjun": [("ML Engineer (Fresher)", "APPLIED"), ("Systems Engineer", "APPLIED")],
    "nisha": [("Django Developer", "INTERVIEW"), ("Frontend Developer Intern", "APPLIED")],
    "harsh": [("Assistant System Engineer", "SHORTLISTED")],
    "pooja": [("Power BI Developer", "SELECTED"), ("Business Intelligence Trainee", "REJECTED")],
    "karan": [("Frontend Developer Intern", "APPLIED")],
    "tanvi": [("ML Engineer (Fresher)", "APPLIED"), ("GenAI Intern", "APPLIED")],
    "meera": [("Business Intelligence Trainee", "REJECTED")],
}


class Command(BaseCommand):
    help = "Load demo companies, jobs, students and applications"

    def handle(self, *args, **opts):
        random.seed(7)
        demo = [c[0] for c in COMPANIES] + [s[0] for s in STUDENTS] + ["tpo"]
        User.objects.filter(username__in=demo).delete()
        Notice.objects.all().delete()
        Activity.objects.all().delete()
        today = timezone.localdate()

        tpo = User.objects.create_user("tpo", "tpo@college.edu", PASSWORD, first_name="Placement", last_name="Cell",
                                       role="TPO", is_staff=True)
        companies = {}
        for uname, name, ind, loc, ok in COMPANIES:
            u = User.objects.create_user(uname, f"{uname}@example.com", PASSWORD, first_name=name, last_name="HR",
                                         role="RECRUITER")
            companies[name] = Company.objects.create(user=u, name=name, industry=ind, location=loc, approved=ok,
                                                     website=f"https://{name.split()[0].lower()}.example.com",
                                                     about=f"{name} hires freshers every year for {ind.lower()} roles.")
        jobs = {}
        for cname, title, jtype, ctc, cg, skills, courses, status in JOBS:
            jobs[title] = Job.objects.create(
                company=companies[cname], title=title, job_type=jtype, ctc_lpa=ctc, min_cgpa=cg, skills=skills,
                courses=courses, status=status, openings=random.randint(2, 10), location=companies[cname].location,
                deadline=today + timedelta(days=-3 if status == "CLOSED" else random.randint(7, 30)),
                description=f"About the role\n{cname} is hiring a {title} from the 2027 batch.\n\nResponsibilities\n"
                            + "\n".join(f"- Work with {s.strip()} on live projects" for s in skills.split(",")[:4])
                            + "\n\nWhat we look for\n- Clear basics and good communication\n- One project on GitHub")
        profiles = {}
        for i, (uname, first, last, course, cg, skills) in enumerate(STUDENTS, 1):
            u = User.objects.create_user(uname, f"{uname}@student.vnsgu.ac.in", PASSWORD, first_name=first, last_name=last)
            profiles[uname] = StudentProfile.objects.create(
                user=u, enrollment_no=f"23BCA{3100 + i}", course=course, cgpa=cg, skills=skills, grad_year=2027,
                phone=f"98250{10000 + i * 37}", bio=f"Final year {dict(COURSES)[course]} student interested in {skills.split(',')[0]}.",
                backlogs=1 if uname == "sara" else 0, github=f"https://github.com/{uname}-demo")
        for uname, pairs in FLOW.items():
            p = profiles[uname]
            for title, status in pairs:
                m = match(p, jobs[title])
                Application.objects.create(job=jobs[title], student=p, status=status, score=m["score"],
                                           matched=", ".join(m["matched"]), missing=", ".join(m["missing"]))
        Notice.objects.create(title="Zentrix AI pre-placement talk on Monday, 10 AM, Seminar Hall", pinned=True,
                              body="All BCA (AI) and M.Sc IT students must attend. Bring an updated resume.")
        Notice.objects.create(title="Resume review week",
                              body="Upload your resume PDF on the portal. The AI parser fills your skills automatically.")
        Activity.objects.create(user=tpo, action="Loaded demo data")
        self.stdout.write(self.style.SUCCESS(
            f"Demo ready: {len(companies)} companies, {len(jobs)} jobs, {len(profiles)} students. Password: {PASSWORD}"))
