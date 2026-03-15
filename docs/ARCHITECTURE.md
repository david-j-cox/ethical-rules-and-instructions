# Architecture Overview

## Monorepo Structure

```
ethical-rules-and-instructions/
  frontend/       React + TypeScript + Vite
  backend/        FastAPI + SQLAlchemy + Alembic
  analysis/       Python analysis scripts
  docs/           Documentation
  docker-compose.yml
```

## Shared Platform vs Study Modules

The platform is split into **shared infrastructure** and **study modules**.

### Shared Infrastructure
- Consent flow
- Eligibility screening
- Session management and resumability
- Prolific ID handling (stored separately from behavioral data)
- Condition assignment engine
- Trial event logging
- Questionnaire capture
- Completion flow with Prolific codes
- CSV/JSON export
- Admin endpoints

### Study Modules
Each study defines a `StudyConfig` (in `backend/app/studies/`) that specifies:
- Consent text and version
- Instructions and comprehension questions
- Practice and main trial blocks
- Condition assignment rules
- Post-task questionnaires
- Completion message

The frontend renders content based on the study config returned by the API.

## Data Flow

```
Participant Browser
    |
    | (1) POST /api/sessions  -> Create participant + session
    | (2) POST /consent       -> Record consent
    | (3) POST /eligibility   -> Screen eligibility
    | (4) POST /prolific-id   -> Store Prolific ID (separate table)
    | (5) GET  /studies/config -> Fetch study config
    | (6) POST /assign-condition -> Server-side randomization
    | (7) POST /trials        -> Log trial events (batch or single)
    | (8) POST /questionnaire -> Submit questionnaire
    | (9) POST /complete      -> Finalize + get completion code
    |
FastAPI Backend
    |
    | SQLAlchemy ORM
    |
PostgreSQL Database
    |
    | Admin export endpoints (CSV)
    |
Analysis Scripts (pandas)
```

## Key Design Decisions

1. **Server-side condition assignment**: Assignments happen on the backend with deterministic seeded randomization. This prevents client-side tampering and ensures reproducibility.

2. **Prolific ID separation**: Prolific IDs are stored in a `prolific_links` table, never joined into behavioral data exports. This maintains analytical de-identification.

3. **Generic trial events**: The `trial_events` table uses a JSON `event_payload` column, allowing any study to store arbitrary trial data without schema changes.

4. **Session resumability**: Sessions track `current_step`. The frontend stores `sessionId` in `sessionStorage` and resumes from the correct step on page refresh.

5. **Study registry pattern**: Studies register configs in `backend/app/studies/__init__.py`. Adding a new study requires creating a config file and adding it to the registry.

## Adding a New Experiment

1. Create `backend/app/studies/my_study.py` with a `StudyConfig`
2. Register it in `backend/app/studies/__init__.py`
3. Optionally create custom frontend components in `frontend/src/studies/`
4. The shared flow pages handle everything else automatically
