import json

from ai_engine import coach, interviewer, llm
from ai_engine.resume_parser import parse_text


def test_parse_json_handles_fences():
    assert llm.parse_json('Sure!\n```json\n{"a": 1}\n```') == {"a": 1}
    assert llm.parse_json('[{"q": "x"}] thanks') == [{"q": "x"}]


def test_resume_text_parser():
    info = parse_text("Riya Shah | riya@mail.com | +91 98250 12345\nCGPA: 8.7\nSkills: Python, SQL, Tableau")
    assert info["email"] == "riya@mail.com"
    assert info["phone"].endswith("9825012345")
    assert info["cgpa"] == 8.7
    assert {"Python", "SQL", "Tableau"} <= set(info["skills"])


def test_roadmap_fallback_when_offline():
    plan, source = coach.roadmap(["Docker", "Git"], "Django Developer")
    assert source == "rules"
    assert plan[-1]["focus"] == "Proof of skill"


def test_roadmap_uses_llm_json():
    llm.set_fake(lambda p, s: json.dumps([{"week": "Week 1", "focus": "Docker", "tasks": ["a", "b"]}]))
    plan, source = coach.roadmap(["Docker"], "Dev")
    assert plan[0]["focus"] == "Docker" and source.startswith("fake")


def test_interview_fallback_questions_and_scoring():
    qs, src = interviewer.make_questions("Python Developer", ["Python", "SQL"])
    assert src == "question bank" and len(qs) == 5
    answers = ["A list is mutable but a tuple is immutable", "", "x", "", ""]
    items, overall, summary, _ = interviewer.evaluate(qs, answers, "Python Developer")
    assert items[0]["score"] > items[1]["score"]
    assert 0 <= overall <= 100 and summary


def test_interview_llm_cannot_score_blank_answers():
    qs = [{"q": "Q1", "skill": "Python", "keywords": []}, {"q": "Q2", "skill": "HR", "keywords": []}]
    llm.set_fake(lambda p, s: json.dumps({"items": [{"score": 9, "good": "g", "improve": "i", "ideal": "x"}] * 2,
                                          "summary": "ok"}))
    items, overall, _, _ = interviewer.evaluate(qs, ["A list is mutable and a tuple is immutable in Python", "  "], "Dev")
    assert items[1]["score"] == 0 and overall == 45


def test_jd_writer_fallback():
    text, src = coach.write_jd("Data Analyst", "SQL, Excel", "Acme")
    assert src == "template" and "SQL" in text


def test_real_pdf_resume_parsing(tmp_path):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "demo_resumes"))
    from make_sample import make

    from ai_engine.resume_parser import parse_resume
    text, info = parse_resume(make(tmp_path / "r.pdf"))
    assert "Neel Kothari" in text
    assert {"Python", "Django", "Docker", "Power BI"} <= set(info["skills"])
    assert info["cgpa"] == 8.4


def test_short_answer_capped_and_na_skill_becomes_hr():
    qs = [{"q": "Q1", "skill": "Python", "keywords": []}]
    llm.set_fake(lambda p, s: json.dumps({"items": [{"score": 6, "good": "g", "improve": "i", "ideal": "x"}], "summary": "ok"}))
    items, _, _, _ = interviewer.evaluate(qs, ["neural network has layers"], "Dev")
    assert items[0]["score"] == 3
    llm.set_fake(lambda p, s: json.dumps([{"q": f"Q{i}", "skill": "N/A", "keywords": []} for i in range(5)]))
    qs, _ = interviewer.make_questions("Dev", ["Python"])
    assert qs[0]["skill"] == "HR"
