from pydantic import BaseModel, EmailStr, Field, ConfigDict

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class VerifyIn(BaseModel):
    email: EmailStr
    token: str

class ProfileIn(BaseModel):
    college: str = ""
    university: str = ""
    branch: str = ""
    year: int = Field(default=1, ge=1, le=5)
    semester: int = Field(default=1, ge=1, le=10)
    graduation_year: int = Field(default=2028, ge=2024, le=2040)
    location: str = ""
    work_mode: str = "Any"
    stipend_preference: str = "Any"
    duration_months: int = Field(default=3, ge=1, le=24)
    skills: str = ""
    projects: str = ""
    experience: str = ""
    linkedin: str = ""
    github: str = ""
    portfolio: str = ""

class ApplicationIn(BaseModel):
    internship_id: int
    notes: str = ""

class StatusIn(BaseModel):
    status: str
    notes: str = ""
