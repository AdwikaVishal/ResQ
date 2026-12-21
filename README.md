# RESQ — Respond faster. Coordinate smarter. Save lives.

## Repository structure
- `frontend/` — React 19 + TypeScript + Vite + Tailwind CSS
- `backend/` — FastAPI + Python 3.12 + SQLAlchemy 2 + Pydantic 2
- `data/seed/` — seed data for local development
- `docs/` — architecture and shared contracts
- `scripts/` — development/ops scripts
- `tests/` — shared/e2e tests

## Docs
- `docs/ARCHITECTURE.md`
- `docs/API_CONTRACTS.md`
- `docs/DATA_MODEL.md`
- `docs/AGENT_DESIGN.md`
- `docs/SECURITY.md`
- `docs/DEVELOPMENT_WORKFLOW.md`

## Local development

### Backend
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit, never commit
DATABASE_URL=postgresql+psycopg://resq:resq@localhost:5432/resq alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```

### Database (local dev only)
```bash
docker compose up -d   # Postgres + PostGIS
```

## Testing
```bash
cd backend && pytest
cd frontend && npm run test   # Vitest
cd frontend && npm run test:e2e   # Playwright
```

## Typecheck / lint
```bash
cd frontend && npm run typecheck && npm run lint
cd backend && ruff check . && python -m mypy app
```

## Exact commands to run the application
1. `docker compose up -d` (Postgres/PostGIS, local dev only)
2. Backend: `cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000`
3. Frontend: `cd frontend && npm run dev`

See `docs/DEVELOPMENT_WORKFLOW.md` for full workflow.