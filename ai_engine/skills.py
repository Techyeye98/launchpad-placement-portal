"""Skill dictionary used by the resume parser and the matcher.
ALIASES maps short/other spellings to one standard name so 'js' and 'JavaScript' count as the same skill."""
import re

SKILLS = [
    "Python", "Java", "C", "C++", "C#", "JavaScript", "TypeScript", "PHP", "Go", "Kotlin", "Swift", "R", "Dart",
    "HTML", "CSS", "Bootstrap", "Tailwind", "React", "Angular", "Vue", "Node.js", "Express", "Next.js",
    "Django", "Flask", "FastAPI", "Spring Boot", "Laravel", ".NET", "REST API", "GraphQL",
    "SQL", "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Firebase", "Redis",
    "Pandas", "NumPy", "Matplotlib", "Seaborn", "Scikit-learn", "TensorFlow", "PyTorch", "Keras", "OpenCV",
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision", "Generative AI", "LLM", "LangChain", "RAG",
    "Statistics", "Data Analysis", "Data Visualization", "Power BI", "Tableau", "Excel", "Streamlit",
    "Git", "GitHub", "Docker", "Kubernetes", "Linux", "AWS", "Azure", "GCP", "CI/CD",
    "Flutter", "Android", "React Native", "Figma", "UI/UX", "Testing", "Selenium", "Agile", "Jira",
    "Communication", "Teamwork", "Problem Solving", "Leadership", "DSA", "OOP", "Networking", "Cyber Security",
]

ALIASES = {
    "js": "JavaScript", "javascript": "JavaScript", "ts": "TypeScript", "node": "Node.js", "nodejs": "Node.js",
    "reactjs": "React", "react.js": "React", "postgres": "PostgreSQL", "mongo": "MongoDB", "sklearn": "Scikit-learn",
    "scikit learn": "Scikit-learn", "ml": "Machine Learning", "dl": "Deep Learning", "ai": "Machine Learning",
    "genai": "Generative AI", "gen ai": "Generative AI", "llms": "LLM", "powerbi": "Power BI", "ms excel": "Excel",
    "data structures": "DSA", "algorithms": "DSA", "oops": "OOP", "rest": "REST API", "restful": "REST API",
    "api": "REST API", "k8s": "Kubernetes", "cicd": "CI/CD", "ux": "UI/UX", "ui": "UI/UX", "dotnet": ".NET",
    "golang": "Go", "tf": "TensorFlow", "cv": "Computer Vision", "viz": "Data Visualization",
}

_CANON = {s.lower(): s for s in SKILLS}


def normalize(skill):
    """'reactjs ' -> 'React'. Unknown skills keep their own spelling (title-cased if all lower)."""
    k = skill.strip().lower()
    if not k:
        return ""
    if k in ALIASES:
        return ALIASES[k]
    return _CANON.get(k, skill.strip() if not skill.islower() else skill.strip().title())


def _pattern(name):
    # word boundaries that also work for C++, C#, .NET, Node.js
    return re.compile(r"(?<![A-Za-z0-9+#.])" + re.escape(name) + r"(?![A-Za-z0-9+#])", re.I)


_PATTERNS = [(s, _pattern(s)) for s in SKILLS if s not in ("C", "R", "Go")] + \
            [(v, _pattern(k)) for k, v in ALIASES.items() if len(k) > 2 and k not in ("rest", "api", "viz")]
# single letters are too risky in free text; only accept them when written as a list item like "C," or "R,"
_SHORT = {"C": re.compile(r"(?<![A-Za-z+#])C(?=\s*[,/|]|\s+programming)"),
          "R": re.compile(r"(?<![A-Za-z])R(?=\s*[,/|]|\s+programming)"),
          "Go": re.compile(r"(?<![A-Za-z])(Go|Golang)(?=\s*[,/|]|\s+lang)")}


def find_skills(text):
    """All known skills mentioned in a block of text, in dictionary order, no duplicates."""
    found = {name for name, pat in _PATTERNS if pat.search(text or "")}
    found |= {name for name, pat in _SHORT.items() if pat.search(text or "")}
    return [s for s in SKILLS if s in found]
