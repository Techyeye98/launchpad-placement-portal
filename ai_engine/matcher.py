"""Resume to Job matching.
score = 70% skill overlap (after normalising aliases) + 30% TF-IDF cosine similarity of resume text vs job text.
Only skills and text are used (no name, gender, photo or college) to keep the score fair."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills import normalize

SKILL_WEIGHT = 0.7


def skill_match(resume_skills, job_skills):
    """Return (score 0-100, matched skills, missing skills). Case and alias insensitive."""
    have = {normalize(s).lower() for s in resume_skills if s.strip()}
    need = {normalize(s).lower(): normalize(s) for s in job_skills if s.strip()}
    if not need:
        return 0, [], []
    matched = sorted(need[k] for k in need if k in have)
    missing = sorted(need[k] for k in need if k not in have)
    return round(100 * len(matched) / len(need)), matched, missing


def text_similarity(a, b):
    """TF-IDF cosine similarity 0-100 between two texts."""
    if not (a or "").strip() or not (b or "").strip():
        return 0
    m = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([a, b])
    return round(100 * float(cosine_similarity(m[0], m[1])[0, 0]))


def match(profile, job):
    """Full match for one student and one job (used on job pages, applying and recruiter ranking)."""
    skill_score, matched, missing = skill_match(profile.skills_list, job.skills_list)
    resume = " ".join([profile.skills, profile.bio, profile.resume_text])
    jd = " ".join([job.title, job.skills, job.description])
    text_score = text_similarity(resume, jd)
    # TF-IDF on two short texts rarely goes above ~40, so scale it up (capped at 100)
    text_part = min(100, text_score * 2.5)
    score = round(SKILL_WEIGHT * skill_score + (1 - SKILL_WEIGHT) * text_part)
    label = "Strong" if score >= 75 else "Good" if score >= 55 else "Fair" if score >= 35 else "Low"
    return {"score": score, "skill_score": skill_score, "text_score": round(text_part),
            "matched": matched, "missing": missing, "label": label}
