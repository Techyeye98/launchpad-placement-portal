from ai_engine.matcher import skill_match, text_similarity
from ai_engine.skills import find_skills, normalize


def test_skill_match():
    score, matched, missing = skill_match(["Python", "SQL", "Excel"], ["python", "sql", "docker", "git"])
    assert score == 50
    assert [m.lower() for m in matched] == ["python", "sql"]
    assert [m.lower() for m in missing] == ["docker", "git"]


def test_aliases_count_as_same_skill():
    score, matched, _ = skill_match(["reactjs", "sklearn", "js"], ["React", "Scikit-learn", "JavaScript"])
    assert score == 100 and len(matched) == 3


def test_no_job_skills_gives_zero():
    assert skill_match(["Python"], []) == (0, [], [])


def test_normalize():
    assert normalize(" powerbi ") == "Power BI"
    assert normalize("postgres") == "PostgreSQL"
    assert normalize("my custom tool") == "My Custom Tool"


def test_find_skills_in_free_text():
    text = "Built a Django REST API with PostgreSQL. Comfortable in C++, Node.js and Power BI. Languages: C, Java"
    found = find_skills(text)
    for s in ["Django", "PostgreSQL", "C++", "Node.js", "Power BI", "C", "Java"]:
        assert s in found, s
    assert "R" not in found  # no false single-letter match


def test_text_similarity_range():
    assert text_similarity("", "python") == 0
    same = text_similarity("python django developer", "python django developer")
    other = text_similarity("python django developer", "chef cooking pasta")
    assert same > 90 and other == 0
