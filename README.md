# InternPilot AI — runnable local MVP

A full-stack starter implementing the student journey: registration/email verification (development token), profile editing, PDF resume upload and extraction review, readiness scoring, internship discovery, explainable matching, cover-letter drafting, and application tracking.

## Stack
- Frontend: React + TypeScript + Vite
- Backend: FastAPI + SQLAlchemy + SQLite for zero-config local development
- Authentication: Argon2 password hashing, short-lived JWT access tokens
- Resume parsing: PyMuPDF
- Background-ready architecture: service modules; Redis/Celery and cloud integrations are extension points

> This is a functional MVP, not a production deployment. Email delivery, malware scanning, managed PostgreSQL, S3, Redis workers, external AI-provider calls, and live internship-source connectors require credentials/configuration and are deliberately not faked. Demo internships are explicitly labelled `DEMO — replace with verified source data`. The app never auto-submits applications.

## Requirements
- Python 3.10+
- Node.js 18+
- VS Code

## Run on Windows
1. Extract ZIP and open `InternPilot-AI` in VS Code.
2. Backend terminal:
   ```powershell
   cd backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   uvicorn app.main:app --reload
   ```
   API: http://localhost:8000/docs
3. Frontend terminal:
   ```powershell
   cd frontend
   npm install
   Copy-Item .env.example .env
   npm run dev
   ```
   App: http://localhost:5173

macOS/Linux: activate with `source .venv/bin/activate`; copy env files with `cp .env.example .env`.

## First use
- Register with an email you can identify (email delivery is not configured in local mode).
- The backend prints a development verification token in its terminal. Paste it into the verification form.
- Complete profile, upload a PDF, review/edit extracted text and skills, then explore matches.
- Demo internships are clearly labelled and are not real vacancies. Add real opportunities only through approved official sources and verify their details.

## Security notes before deployment
1. Replace `SECRET_KEY` with a strong random secret; use a managed secret store.
2. Configure real email delivery and enforce verification.
3. Replace SQLite with PostgreSQL; add migrations (Alembic).
4. Add refresh-token rotation/revocation, HTTPS, rate limiting at gateway, CORS allowlist, audit logging, malware scanning, private S3 storage and signed URLs.
5. Add provider-specific privacy controls before sending resume content to an LLM.
6. Implement authorized source connectors and scheduled verification. Never scrape against source terms or invent eligibility/deadlines.
7. Run tests and security review. Do not expose this development server publicly.

## Project layout
- `backend/app`: API, models, schemas, services
- `frontend/src`: React pages and API client
- `backend/uploads`: local private uploads (gitignored)
