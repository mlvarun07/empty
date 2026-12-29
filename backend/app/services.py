import re
from datetime import date
from .models import Profile, Internship

def tokens(value: str):
    return {x.strip().lower() for x in re.split(r"[,;\n|]", value or "") if x.strip()}

def readiness(profile: Profile):
    checks = {
        "Academic details": bool(profile.college and profile.branch and profile.graduation_year),
        "Skills": bool(profile.skills.strip()),
        "Projects": bool(profile.projects.strip()),
        "Experience": bool(profile.experience.strip()),
        "Resume reviewed": bool(profile.resume_text.strip()),
        "Professional links": bool(profile.linkedin or profile.github or profile.portfolio),
    }
    score = round(sum(checks.values()) / len(checks) * 100)
    return {"score": score, "checks": checks, "message": "Profile completeness and evidence checklist; not a prediction of hiring success."}

def match(profile: Profile, internship: Internship):
    student_skills = tokens(profile.skills + "\n" + profile.projects + "\n" + profile.resume_text)
    required = tokens(internship.skills)
    skill_score = len(student_skills & required) / max(len(required), 1)
    branch_list = tokens(internship.branches)
    branch_ok = not branch_list or "all" in branch_list or profile.branch.lower() in branch_list
    branch_score = 1.0 if branch_ok else 0.0
    year_ok = True
    # Explicit year restrictions can be added as structured source fields; free text is not guessed.
    location_score = 1.0 if not profile.location or profile.location.lower() in internship.location.lower() or internship.work_mode.lower() == "remote" else 0.5
    mode_score = 1.0 if profile.work_mode == "Any" or profile.work_mode.lower() == internship.work_mode.lower() else 0.0
    duration_score = 1.0 if profile.duration_months == internship.duration_months else 0.5
    stipend_score = 1.0 if profile.stipend_preference == "Any" or profile.stipend_preference.lower() in internship.stipend.lower() else (0.5 if internship.stipend == "Not disclosed" else 0.0)
    components = {"skills": skill_score, "branch": branch_score, "academic_eligibility": 1.0 if year_ok else 0.0,
                  "location": location_score, "work_mode": mode_score, "duration_stipend": (duration_score + stipend_score)/2}
    weights = {"skills": .30, "branch": .20, "academic_eligibility": .15, "location": .10, "work_mode": .10, "duration_stipend": .15}
    score = round(sum(components[k] * weights[k] for k in weights) * 100)
    missing = sorted(required - student_skills)
    return {"score": score, "components": {k: round(v*100) for k,v in components.items()},
            "matching_skills": sorted(required & student_skills), "missing_skills": missing,
            "eligibility": "Branch appears compatible" if branch_ok else "Branch mismatch — check official eligibility",
            "limitations": "Academic-year eligibility is unknown unless the source provides structured criteria. Verify with the official listing."}
