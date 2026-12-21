# RESQ Development Workflow

## Repository layout

```
frontend/   # React 19 + TS + Vite + Tailwind
backend/    # FastAPI + Python 3.12 + SQLAlchemy 2 + Pydantic 2
data/seed/  # seed SQL/JSON for local dev
docs/       # architecture & contracts
scripts/    # dev/ops scripts
tests/      # shared/e2e tests
```

## Prerequisites

- Node.js (via nvm), npm
- Python 3.12+ (venv)
- PostgreSQL + PostGIS (Docker Compose for local dev only)

## Local setup

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit values, never commit .env
alembic upgrade head   # apply migrations
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev   # Vite dev server, http://localhost:5173
```

### Database (local dev only)
```bash
docker compose up -d   # Postgres + PostGIS
# app connects via DATABASE_URL from backend/.env
```

## Testing

Backend:
```bash
cd backend
pytest
```

Frontend:
```bash
cd frontend
npm run test        # Vitest
npm run test:e2e    # Playwright
```

## Lint / typecheck

Backend:
```bash
cd backend
ruff check .        # if ruff installed
python -m mypy app  # if mypy installed
```

Frontend:
```bash
cd frontend
npm run typecheck   # tsc --noEmit
npm run lint        # eslint
```

## Commit guidelines

- Conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`
- One logical change per commit.
- Never commit `.env`, `.venv/`, `node_modules/`, or secrets.

## CI

`.github/workflows/ci.yml` runs on push/PR:
- backend: install deps, run pytest
- frontend: install deps, typecheck, vitest, playwright (where available)