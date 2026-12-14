"""LLM features: skill-gap roadmap (student), job description writer (recruiter).
Every function has a rule-based fallback so the demo still works when the model is offline."""
from . import llm

SYSTEM = "You are a placement mentor for Indian BCA students. Be practical, short and specific. Never invent facts about the company."

FREE_RESOURCES = {
    "Python": "Python docs tutorial + 30 HackerRank problems", "SQL": "SQLBolt + LeetCode SQL 50",
    "Django": "Official Django 'polls' tutorial, then build a CRUD app", "React": "react.dev Learn section + a todo app",
    "Power BI": "Microsoft Learn PL-300 path, build 1 dashboard", "Machine Learning": "Kaggle Learn Intro to ML",
    "Git": "Learn Git Branching (interactive) + push 2 projects", "Docker": "Docker 'Get started' guide, containerise your project",
    "DSA": "Striver A2Z sheet, 2 problems a day", "Excel": "Excel pivot tables + XLOOKUP practice file",
}


def roadmap(missing, job_title, days=21):
    """Return a list of {week, focus, tasks} to close the skill gap for a job."""
    if not missing:
        return [{"week": "Now", "focus": "You already have every listed skill",
                 "tasks": ["Polish 2 projects that use these skills", "Practise a mock interview for this role"]}], "rules"
    prompt = (f"Role: {job_title}. Missing skills: {', '.join(missing)}. Make a {days}-day plan in 3 weeks. "
              'JSON: [{"week": "Week 1", "focus": "...", "tasks": ["...", "..."]}] with 2-3 tasks each, '
              "free resources only, one small project in week 3.")
    try:
        plan = llm.ask_json(prompt, SYSTEM)
        if isinstance(plan, list) and plan and all("tasks" in w for w in plan):
            return plan[:4], llm.model_name()
    except Exception:  # noqa: BLE001 - offline / bad JSON -> fallback
        pass
    weeks, chunk = [], max(1, -(-len(missing) // 3))
    for i in range(0, len(missing), chunk):
        part = missing[i:i + chunk]
        weeks.append({"week": f"Week {len(weeks) + 1}", "focus": ", ".join(part),
                      "tasks": [FREE_RESOURCES.get(s, f"Learn {s} basics (official docs / YouTube) and make notes") for s in part]})
    weeks.append({"week": f"Week {len(weeks) + 1}", "focus": "Proof of skill",
                  "tasks": [f"Build one mini project for '{job_title}' using {', '.join(missing[:3])}", "Add it to GitHub and your resume"]})
    return weeks, "rules"


def write_jd(title, skills, company, job_type="Full-time"):
    """Draft a job description for the recruiter (they edit it before posting)."""
    prompt = (f"Write a job description for '{title}' ({job_type}) at {company} for fresh BCA graduates. "
              f"Required skills: {skills}. Sections: About the role (2 lines), Responsibilities (4 bullets), "
              "What we look for (4 bullets). Plain text with '-' bullets, under 160 words. No salary, no fake benefits.")
    try:
        return llm.ask(prompt, SYSTEM), llm.model_name()
    except Exception:  # noqa: BLE001
        bullets = "\n".join(f"- Hands-on work with {s.strip()}" for s in skills.split(",")[:4] if s.strip())
        return (f"About the role\n{company} is hiring a {title} ({job_type}) to join the team after graduation.\n\n"
                f"Responsibilities\n{bullets}\n- Work with seniors on real client projects\n\n"
                "What we look for\n- Strong basics and willingness to learn\n- Good communication\n"
                "- At least one project on GitHub"), "template"
