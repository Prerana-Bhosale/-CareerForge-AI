# CAREERFORGE AI

### The Intelligence Engine Behind Every Student's Career

CareerForge AI is an evidence-led FastAPI application that turns a student's profile, resume, public GitHub activity and interview practice into transparent career insights and an actionable learning roadmap.

[![Deployment](https://img.shields.io/badge/deployment-Render-blue)](DEPLOYMENT_GUIDE.md)
[![Backend](https://img.shields.io/badge/backend-FastAPI-009688)](https://fastapi.tiangolo.com)
[![Database](https://img.shields.io/badge/database-SQLite-003B57)](https://sqlite.org)

## Problem statement

Students often choose career paths without an honest view of their present skills, project evidence and learning gaps. Career guidance is fragmented across resumes, repositories, courses and interview preparation, while opaque predictions can create false confidence.

CareerForge AI connects these signals into one explainable development loop:

`Profile → Evidence → Career Coverage → Roadmap → Practice → Reassessment`

## Features

- Persistent student profile and target career selection
- Weighted career-skill coverage across six technology roles
- PDF, DOCX and TXT resume keyword extraction
- Live public GitHub profile and repository analysis
- Gap-based learning roadmap with completion tracking
- Role-specific interview practice and heuristic answer feedback
- Career Digital Twin what-if simulator
- Shared SQLite persistence with deployment disk support
- Optional HTTP Basic authentication for controlled public demos
- Responsive, single-page web interface

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Document parsing | PyMuPDF, python-docx |
| External data | GitHub REST API |
| Containerization | Docker |
| Deployment | Render Blueprint |

## Architecture

```text
Browser
  │
  ▼
FastAPI application
  ├── Static SPA (HTML/CSS/JavaScript)
  ├── Profile, career and roadmap APIs
  ├── Resume and GitHub evidence APIs
  ├── Interview and Digital Twin APIs
  └── Optional shared Basic Auth middleware
            │
            ▼
      SQLite database
```

In production, `DB_PATH=/var/data/careerforge.db` keeps SQLite on a mounted Render persistent disk.

## Project structure

```text
CareerForge-AI/
├── app/
│   ├── main.py
│   └── static/
│       ├── index.html
│       ├── style.css
│       └── app.js
├── docs/
├── Dockerfile
├── render.yaml
├── requirements.txt
├── DEPLOYMENT_GUIDE.md
├── .env.example
├── .gitignore
└── .dockerignore
```

## Installation

### Windows local setup

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/`.

API documentation is available at `http://127.0.0.1:8000/docs`.

### Optional local authentication

Copy `.env.example` to `.env` and set:

```text
APP_ACCESS_USERNAME=demo
APP_ACCESS_PASSWORD=<a-long-unique-password>
GITHUB_TOKEN=<optional-public-read-token>
```

The username and password are shared demo credentials. This is not multi-user authentication.

## Docker

```powershell
docker build -t careerforge-ai .
docker run --rm -p 8000:8000 -e PORT=8000 careerforge-ai
```

For persistent local SQLite storage:

```powershell
docker run --rm -p 8000:8000 -e PORT=8000 -e DB_PATH=/var/data/careerforge.db -v careerforge-data:/var/data careerforge-ai
```

## Render deployment

A Render Blueprint is provided in `render.yaml`:

- Docker runtime
- Singapore region
- `/api/health` health check
- 1 GB persistent disk mounted at `/var/data`
- Production environment
- Secret `APP_ACCESS_PASSWORD`
- Optional secret `GITHUB_TOKEN`

Detailed instructions are in [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).

## Screenshots

Add final screenshots before your buildathon submission:

- `docs/screenshots/home.png`
- `docs/screenshots/profile.png`
- `docs/screenshots/careers.png`
- `docs/screenshots/evidence.png`
- `docs/screenshots/roadmap.png`
- `docs/screenshots/interview.png`
- `docs/screenshots/twin.png`

## Important limitations

CareerForge AI is a functional prototype, not a validated hiring or placement predictor.

- Career scores measure weighted coverage of a curated role-skill taxonomy.
- Resume extraction uses keywords, not semantic competence detection.
- GitHub analysis uses public repository metadata, not code-quality or proficiency validation.
- Interview feedback is a heuristic, not a validated psychometric assessment.
- The public demo uses shared Basic Auth and shared SQLite; it is not suitable for confidential student information or multi-user production use.

## Data privacy

`.env`, database files, virtual environments and cache files are excluded through `.gitignore` and `.dockerignore`. Resume contents are processed in memory and are not stored as uploaded files.

## Author

Built by **Prerana-Bhosale** for the national-level buildathon demonstration.
