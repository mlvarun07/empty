from types import SimpleNamespace
from app.services import readiness, match

def test_readiness_empty_profile():
    p=SimpleNamespace(college="", branch="", graduation_year=2028, skills="", projects="", experience="", resume_text="", linkedin="", github="", portfolio="")
    assert readiness(p)["score"] == 0

def test_matching_returns_explanation():
    p=SimpleNamespace(skills="Python, SQL", projects="", resume_text="", branch="CSE", location="", work_mode="Any", duration_months=3, stipend_preference="Any")
    i=SimpleNamespace(skills="Python, SQL, Git", branches="CSE,IT", location="Remote", work_mode="Remote", duration_months=3, stipend="Not disclosed")
    result=match(p,i)
    assert 0 <= result["score"] <= 100
    assert "Git" in result["missing_skills"] or "git" in result["missing_skills"]
