from sqlalchemy import String, Integer, Boolean, ForeignKey, Text, Float, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from .database import Base

def now():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    verification_token: Mapped[str | None] = mapped_column(String(100), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default="student")
    profile: Mapped["Profile"] = relationship(back_populates="user", uselist=False)
    applications: Mapped[list["Application"]] = relationship(back_populates="user")

class Profile(Base):
    __tablename__ = "profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    college: Mapped[str] = mapped_column(String(200), default="")
    university: Mapped[str] = mapped_column(String(200), default="")
    branch: Mapped[str] = mapped_column(String(100), default="")
    year: Mapped[int] = mapped_column(Integer, default=1)
    semester: Mapped[int] = mapped_column(Integer, default=1)
    graduation_year: Mapped[int] = mapped_column(Integer, default=2028)
    location: Mapped[str] = mapped_column(String(150), default="")
    work_mode: Mapped[str] = mapped_column(String(30), default="Any")
    stipend_preference: Mapped[str] = mapped_column(String(30), default="Any")
    duration_months: Mapped[int] = mapped_column(Integer, default=3)
    skills: Mapped[str] = mapped_column(Text, default="")
    projects: Mapped[str] = mapped_column(Text, default="")
    experience: Mapped[str] = mapped_column(Text, default="")
    linkedin: Mapped[str] = mapped_column(String(500), default="")
    github: Mapped[str] = mapped_column(String(500), default="")
    portfolio: Mapped[str] = mapped_column(String(500), default="")
    resume_text: Mapped[str] = mapped_column(Text, default="")
    user: Mapped[User] = relationship(back_populates="profile")

class Internship(Base):
    __tablename__ = "internships"
    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str] = mapped_column(String(200))
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    branches: Mapped[str] = mapped_column(String(500), default="All")
    skills: Mapped[str] = mapped_column(String(500), default="")
    location: Mapped[str] = mapped_column(String(150), default="India")
    work_mode: Mapped[str] = mapped_column(String(30), default="Remote")
    stipend: Mapped[str] = mapped_column(String(100), default="Not disclosed")
    duration_months: Mapped[int] = mapped_column(Integer, default=3)
    deadline: Mapped[str] = mapped_column(String(30), default="Not specified")
    eligibility: Mapped[str] = mapped_column(Text, default="Check official source")
    source_url: Mapped[str] = mapped_column(String(1000), default="")
    source_name: Mapped[str] = mapped_column(String(200), default="Demo seed")
    verified_at: Mapped[str] = mapped_column(String(50), default="Not verified")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (UniqueConstraint("user_id", "internship_id", name="uq_user_internship"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    internship_id: Mapped[int] = mapped_column(ForeignKey("internships.id"))
    status: Mapped[str] = mapped_column(String(40), default="Preparing")
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    user: Mapped[User] = relationship(back_populates="applications")
    internship: Mapped[Internship] = relationship()
