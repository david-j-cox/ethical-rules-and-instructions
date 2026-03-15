# Experiment Platform

A production-quality web-based behavioral experiment platform for adult human participants. Hosts multiple IRB-consistent, minimal-risk experiments for Prolific participants.

## Tech Stack

- **Frontend**: React + TypeScript + Vite
- **Backend**: FastAPI + SQLAlchemy + Alembic
- **Database**: PostgreSQL
- **Dev Environment**: Docker Compose
- **Deployment**: Vercel (frontend) + Render (backend) + Managed Postgres

## Prerequisites

- Docker and Docker Compose
- Node.js 20+
- Python 3.12+

## Quick Start (Docker)

```bash
# Clone and enter the project
git clone https://github.com/david-j-cox/ethical-rules-and-instructions.git
cd ethical-rules-and-instructions

# Copy environment files
cp backend/.env.example backend/.env

# Start everything
docker compose up --build

# Frontend: http://localhost:5173
# Backend:  http://localhost:8000
# API docs: http://localhost:8000/docs
```

## Manual Local Setup

### Database

```bash
# Start just Postgres
docker compose up db -d
```

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Run migrations
alembic upgrade head

# Or auto-create tables on startup
uvicorn app.main:app --reload --port 8000

# Seed test data (optional)
python -m app.scripts.seed_fake_data --count 10
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Database Migrations

```bash
cd backend

# Generate a new migration
alembic revision --autogenerate -m "description of change"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

## Running Tests

```bash
cd backend
pytest -v
```

## Exporting Data

Use the admin API endpoints:

```bash
# Sessions
curl http://localhost:8000/api/admin/export/demo_study/sessions -o sessions.csv

# Trial events
curl http://localhost:8000/api/admin/export/demo_study/trials -o trials.csv

# Questionnaire responses
curl http://localhost:8000/api/admin/export/demo_study/questionnaires -o questionnaires.csv

# Condition assignments
curl http://localhost:8000/api/admin/export/demo_study/assignments -o assignments.csv

# Data dictionary
curl http://localhost:8000/api/admin/export/demo_study/data-dictionary
```

## Analysis

```bash
cd analysis
pip install -r requirements.txt

# Run starter analysis
python analyze_study.py --study-key demo_study --export-dir ../exports

# Print data dictionary
python generate_data_dictionary.py
```

## Adding a New Experiment

1. Create `backend/app/studies/my_new_study.py`:

```python
from app.studies.base import StudyConfig

MY_STUDY_CONFIG = StudyConfig(
    study_key="my_new_study",
    title="My New Study",
    version="1.0.0",
    # ... fill in all fields
)
```

2. Register in `backend/app/studies/__init__.py`:

```python
from app.studies.my_new_study import MY_STUDY_CONFIG

STUDY_REGISTRY["my_new_study"] = MY_STUDY_CONFIG
```

3. Access at `http://localhost:5173/study/my_new_study/welcome`

## Project Structure

```
ethical-rules-and-instructions/
├── frontend/
│   ├── src/
│   │   ├── api/client.ts           # API client + types
│   │   ├── app/App.tsx             # Routes + layout
│   │   ├── app/App.css             # Global styles
│   │   ├── components/             # ProgressBar, QuitButton, etc.
│   │   ├── hooks/                  # useSession, useStudyConfig
│   │   ├── pages/                  # All study flow pages
│   │   ├── studies/                # Study-specific components
│   │   └── utils/                  # flow, timing
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── vercel.json
├── backend/
│   ├── app/
│   │   ├── api/routers/            # sessions, studies, admin
│   │   ├── core/                   # config, security
│   │   ├── db/                     # engine, base
│   │   ├── models/                 # SQLAlchemy models
│   │   ├── schemas/                # Pydantic schemas
│   │   ├── services/               # Business logic
│   │   ├── studies/                # Study configs + registry
│   │   ├── scripts/                # seed_fake_data
│   │   └── main.py                 # FastAPI app
│   ├── alembic/                    # Migration config
│   ├── tests/                      # pytest suite
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── analysis/
│   ├── analyze_study.py
│   ├── generate_data_dictionary.py
│   └── requirements.txt
├── docs/
│   ├── ARCHITECTURE.md
│   └── DEPLOYMENT.md
├── docker-compose.yml
└── README.md
```

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full deployment instructions for Vercel + Render + managed Postgres.

## Environment Variables

### Backend
| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/experiment_platform` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:5173,http://localhost:3000` |
| `SECRET_KEY` | Secret key for security operations | `change-me-in-production` |
| `ENVIRONMENT` | `development` or `production` | `development` |

### Frontend
| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API URL | (empty, uses proxy in dev) |
