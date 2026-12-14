"""AI mock interview: the LLM writes questions from the job + student skills, then scores each answer 0-10
with feedback. Fallback = question bank + keyword-based scoring, so it works without a model."""
import re

from . import llm

SYSTEM = ("You are a fair technical interviewer for campus placements of BCA freshers in India. "
          "Ask clear questions. Score honestly. Never comment on gender, religion, caste or appearance.")

BANK = {
    "Python": ("What is the difference between a list and a tuple in Python?", ["mutable", "immutable", "tuple", "list"]),
    "SQL": ("Explain INNER JOIN vs LEFT JOIN with an example.", ["matching", "all rows", "left", "null"]),
    "Django": ("How does Django's MVT pattern work?", ["model", "view", "template", "url"]),
    "Machine Learning": ("What is overfitting and how do you reduce it?", ["training", "test", "regularization", "data"]),
    "JavaScript": ("What is the difference between let, const and var?", ["scope", "block", "reassign", "hoisting"]),
    "React": ("What are props and state in React?", ["props", "state", "component", "re-render"]),
    "Power BI": ("What is the difference between a measure and a calculated column in Power BI?", ["dax", "row", "aggregate", "context"]),
    "Git": ("What is the difference between git merge and git rebase?", ["history", "commit", "branch", "linear"]),
    "DSA": ("When would you use a hash map instead of a list?", ["lookup", "key", "o(1)", "search"]),
    "Excel": ("How does VLOOKUP/XLOOKUP work?", ["lookup", "value", "column", "range"]),
}
GENERAL = [
    ("Tell me about a project you are proud of. What was your role?", ["project", "built", "used", "learned"]),
    ("Why do you want to join this company as a fresher?", ["learn", "company", "role", "grow"]),
    ("Describe a time you solved a difficult problem in a team.", ["team", "problem", "solved", "result"]),
]


def make_questions(role, skills, n=5):
    """Returns (list of {q, skill, keywords}, source)."""
    prompt = (f"Role: {role}. Candidate skills: {', '.join(skills) or 'not given'}. Write {n} interview questions: "
              f"{n - 2} technical (one per skill, fresher level) and 2 HR/behavioural. "
              'JSON: [{"q": "...", "skill": "...", "keywords": ["3-4 words a good answer mentions"]}]')
    try:
        qs = llm.ask_json(prompt, SYSTEM)
        qs = [q for q in qs if isinstance(q, dict) and q.get("q")]
        if len(qs) >= 3:
            def skill(q):
                s = str(q.get("skill") or "").strip()
                return "HR" if s.upper() in ("", "N/A", "NA", "NONE", "GENERAL", "BEHAVIOURAL", "BEHAVIORAL") else s
            return [{"q": q["q"], "skill": skill(q), "keywords": q.get("keywords", [])} for q in qs[:n]], llm.model_name()
    except Exception:  # noqa: BLE001
        pass
    tech = [(s, *BANK[s]) for s in skills if s in BANK][: n - 2]
    out = [{"q": q, "skill": s, "keywords": k} for s, q, k in tech]
    out += [{"q": q, "skill": "HR", "keywords": k} for q, k in GENERAL][: n - len(out)]
    return out, "question bank"


def _keyword_score(answer, keywords):
    words = len(answer.split())
    hits = sum(1 for k in keywords if k.lower() in answer.lower())
    score = min(10, round(hits / max(1, len(keywords)) * 6 + min(words, 60) / 60 * 4))
    tip = "Good coverage." if score >= 7 else f"Try to mention: {', '.join(keywords[:4])}." if keywords else "Add an example."
    return {"score": score, "good": "Answered the question" if words > 8 else "Too short",
            "improve": tip, "ideal": ""}


def evaluate(questions, answers, role):
    """Returns (feedback list, overall 0-100, summary, source)."""
    blocks = "\n".join(f"Q{i + 1}: {q['q']}\nA{i + 1}: {a or '(no answer)'}" for i, (q, a) in enumerate(zip(questions, answers)))
    prompt = (f"Role: {role}. Score each answer 0-10.\n{blocks}\n"
              'JSON: {"items": [{"score": 0-10, "good": "one line", "improve": "one line", "ideal": "2-line model answer"}], '
              '"summary": "3 lines overall feedback"}')
    try:
        data = llm.ask_json(prompt, SYSTEM)
        items = data["items"][: len(questions)]
        if len(items) == len(questions):
            for it, a in zip(items, answers):
                it["score"] = max(0, min(10, int(it.get("score", 0))))
                words = len(a.split())
                if words == 0:
                    it["score"] = 0  # never give marks for an empty answer
                elif words < 8:
                    it["score"] = min(it["score"], 3)  # a one-line answer cannot be 'good' (LLMs are too generous)
                    it["improve"] = "Answer is too short. " + str(it.get("improve", ""))
            overall = round(10 * sum(i["score"] for i in items) / len(items))
            return items, overall, data.get("summary", ""), llm.model_name()
    except Exception:  # noqa: BLE001
        pass
    items = [_keyword_score(a, q.get("keywords", [])) for q, a in zip(questions, answers)]
    overall = round(10 * sum(i["score"] for i in items) / max(1, len(items)))
    weak = [q["skill"] for q, i in zip(questions, items) if i["score"] < 6]
    summary = "Solid attempt." if not weak else f"Revise {', '.join(sorted(set(weak)))} and answer with examples (STAR method)."
    return items, overall, re.sub(r"\s+", " ", summary), "keyword rules"
