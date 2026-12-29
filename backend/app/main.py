import os, secrets, re
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
import fitz
from .config import settings
from .database import Base, engine, get_db, SessionLocal
from .models import User, Profile, Internship, Application
from .schemas import RegisterIn, LoginIn, VerifyIn, ProfileIn, ApplicationIn, StatusIn
from .security import hash_password, verify_password, create_token, current_user, admin_user
from .services import readiness, match

app = FastAPI(title=settings.APP_NAME, version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.FRONTEND_ORIGIN], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
Base.metadata.create_all(bind=engine)
UPLOAD = Path(__file__).resolve().parent.parent / settings.UPLOAD_DIR
UPLOAD.mkdir(parents=True, exist_ok=True)

def seed():
    db = SessionLocal()
    try:
        if db.scalar(select(Internship.id).limit(1)) is None:
            rows = [
                Internship(company="Example Robotics Lab", title="Embedded Systems Intern (DEMO)", description="Demonstration record for testing the discovery and matching workflow. Not a real vacancy.", branches="ECE,EEE,Robotics", skills="C,Embedded C,Microcontrollers,UART,Arduino", location="India", work_mode="Hybrid", stipend="Not disclosed", duration_months=3, deadline="Not specified", eligibility="Demo only. Replace with verified official eligibility.", source_url="", source_name="DEMO — no application link", verified_at="Not verified", is_demo=True),
                Internship(company="Example Data Studio", title="Python Intern (DEMO)", description="Demonstration record for testing the application. Not a real vacancy.", branches="CSE,IT,AI & ML,Data Science", skills="Python,SQL,Git,Data Analysis", location="Remote", work_mode="Remote", stipend="Unpaid / demo", duration_months=2, deadline="Not specified", eligibility="Demo only. Replace with verified official eligibility.", source_url="", source_name="DEMO — no application link", verified_at="Not verified", is_demo=True),
            ]
            db.add_all(rows); db.commit()
    finally: db.close()
seed()

@app.get("/")
def root(): return {"name": settings.APP_NAME, "status": "running", "docs": "/docs"}

@app.post("/api/v1/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email.lower())):
        raise HTTPException(409, "Email already registered")
    token = secrets.token_urlsafe(24)
    user = User(name=data.name, email=data.email.lower(), password_hash=hash_password(data.password), verification_token=token)
    db.add(user); db.flush(); db.add(Profile(user_id=user.id)); db.commit()
    # Development only. Production must send this through a real email provider.
    print(f"\n[DEV EMAIL VERIFICATION] {user.email}: token={token}\n")
    return {"message": "Account created. Check backend terminal for development verification token.", "development_only": True}

@app.post("/api/v1/auth/verify")
def verify(data: VerifyIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not user.verification_token or not secrets.compare_digest(user.verification_token, data.token):
        raise HTTPException(400, "Invalid verification token")
    user.verified = True; user.verification_token = None; db.commit()
    return {"message": "Email verified. You can now sign in."}

@app.post("/api/v1/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    if not user.verified: raise HTTPException(403, "Verify your email first")
    return {"access_token": create_token(user.id), "token_type": "bearer", "name": user.name}

@app.get("/api/v1/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}

@app.get("/api/v1/profile")
def get_profile(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return profile_dict(db.query(Profile).filter_by(user_id=user.id).first())

def profile_dict(p):
    return {k: getattr(p,k) for k in ["college","university","branch","year","semester","graduation_year","location","work_mode","stipend_preference","duration_months","skills","projects","experience","linkedin","github","portfolio","resume_text"]}

@app.put("/api/v1/profile")
def save_profile(data: ProfileIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.query(Profile).filter_by(user_id=user.id).first()
    for k,v in data.model_dump().items(): setattr(p,k,v)
    db.commit()
    return {"message":"Profile saved", **profile_dict(p)}

@app.get("/api/v1/readiness")
def get_readiness(user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.query(Profile).filter_by(user_id=user.id).first()
    return readiness(p)

@app.post("/api/v1/resume")
async def upload_resume(file: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    if file.content_type != "application/pdf" or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF resumes are accepted")
    data = await file.read()
    if len(data) > settings.MAX_UPLOAD_MB * 1024 * 1024: raise HTTPException(413, "PDF exceeds upload limit")
    if not data.startswith(b"%PDF"): raise HTTPException(400, "Invalid PDF file")
    try:
        doc = fitz.open(stream=data, filetype="pdf")
        extracted = "\n".join(page.get_text() for page in doc)[:50000]
        doc.close()
    except Exception: raise HTTPException(400, "Could not parse PDF")
    safe_name = f"user_{user.id}_resume.pdf"
    path = UPLOAD / safe_name
    path.write_bytes(data)
    p = db.query(Profile).filter_by(user_id=user.id).first()
    p.resume_text = extracted
    db.commit()
    # Extraction is deliberately review-first. No unverified AI inference is auto-saved.
    candidates = sorted(set(re.findall(r"\b(?:Python|Java|C\+\+|C|SQL|MATLAB|Arduino|ESP32|React|HTML|CSS|JavaScript|Linux|Verilog|VHDL|AutoCAD|SolidWorks|TensorFlow|PyTorch|AWS|Git)\b", extracted, re.I)))
    return {"filename": file.filename, "extracted_text": extracted, "suggested_skills": candidates, "review_required": True}

@app.get("/api/v1/internships")
def internships(q: str = "", branch: str = "", work_mode: str = "", db: Session = Depends(get_db)):
    rows = db.query(Internship).filter(Internship.active == True).all()
    out=[]
    for x in rows:
        if q and q.lower() not in (x.title+" "+x.company+" "+x.skills+" "+x.description).lower(): continue
        if work_mode and work_mode.lower() != "any" and x.work_mode.lower() != work_mode.lower(): continue
        if branch and "all" not in x.branches.lower() and branch.lower() not in x.branches.lower(): continue
        out.append(internship_dict(x))
    return out

def internship_dict(x):
    return {k:getattr(x,k) for k in ["id","company","title","description","branches","skills","location","work_mode","stipend","duration_months","deadline","eligibility","source_url","source_name","verified_at","is_demo"]}

@app.get("/api/v1/matches")
def matches(user: User = Depends(current_user), db: Session = Depends(get_db)):
    p=db.query(Profile).filter_by(user_id=user.id).first()
    return [{**internship_dict(i), "match":match(p,i)} for i in db.query(Internship).filter_by(active=True).all()]

@app.post("/api/v1/ai/cover-letter")
def cover_letter(internship_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p=db.query(Profile).filter_by(user_id=user.id).first()
    i=db.get(Internship, internship_id)
    if not i: raise HTTPException(404,"Internship not found")
    # Safe deterministic draft; connect an LLM provider only after adding privacy controls.
    skills=", ".join(list(filter(None,p.skills.split(",")))[:8]) or "[add relevant skills]"
    draft=f"Dear Hiring Team,\n\nI am interested in the {i.title} opportunity at {i.company}. My academic background in {p.branch or '[branch]'} and experience with {skills} have motivated me to apply.\n\nThrough my projects and coursework, I have developed practical problem-solving skills and a strong interest in this area. I would welcome the opportunity to contribute while learning from your team.\n\nSincerely,\n{user.name}"
    return {"draft":draft, "ai_status":"Template draft, not generated by an external AI model. Review and personalize before use."}

@app.post("/api/v1/applications")
def apply(data: ApplicationIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    internship=db.get(Internship,data.internship_id)
    if not internship or not internship.active: raise HTTPException(404,"Internship unavailable")
    if internship.is_demo: raise HTTPException(400,"Demo listing cannot be applied to. Add a verified official listing first.")
    if not internship.source_url.startswith("https://"): raise HTTPException(400,"A verified HTTPS official application URL is required")
    row=Application(user_id=user.id, internship_id=internship.id, notes=data.notes)
    db.add(row)
    try: db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409,"You already track an application for this internship")
    return {"message":"Application tracking record created. Submit on the official company site yourself.", "application_id":row.id, "official_url":internship.source_url}

@app.get("/api/v1/applications")
def my_applications(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows=db.query(Application).filter_by(user_id=user.id).all()
    return [{"id":a.id,"status":a.status,"notes":a.notes,"created_at":a.created_at.isoformat(),"internship":internship_dict(a.internship)} for a in rows]

@app.patch("/api/v1/applications/{application_id}")
def update_application(application_id: int, data: StatusIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    allowed={"Preparing","Applied","Assessment","Interview","Rejected","Offer","Withdrawn"}
    if data.status not in allowed: raise HTTPException(400,"Invalid application status")
    row=db.query(Application).filter_by(id=application_id,user_id=user.id).first()
    if not row: raise HTTPException(404,"Application not found")
    row.status=data.status; row.notes=data.notes; db.commit()
    return {"message":"Application tracker updated"}

@app.get("/api/v1/admin/internships")
def admin_list(user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return [internship_dict(i) for i in db.query(Internship).all()]

@app.post("/api/v1/admin/internships")
def admin_create(data: dict, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    required={"company","title","description","branches","skills","source_url","source_name"}
    if not required.issubset(data): raise HTTPException(400,"Missing required listing fields")
    if not str(data["source_url"]).startswith("https://"): raise HTTPException(400,"HTTPS source URL required")
    row=Internship(**{k:v for k,v in data.items() if k in Internship.__table__.columns.keys()})
    row.is_demo=False; row.verified_at="Admin-reviewed — record date in production"
    db.add(row); db.commit()
    return internship_dict(row)
