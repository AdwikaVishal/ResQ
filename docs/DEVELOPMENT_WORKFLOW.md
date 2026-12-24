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

## Voqalize Agent

### Backend (Python Brain)

1. Install the Voqalize SDK:
   ```bash
   cd backend
   source .venv/bin/activate
   pip install -r requirements.txt   # includes voqalize-agent-sdk==0.18.0
   ```

2. Configure Voqalize credentials in `backend/.env`:
   - `VOQALIZE_AGENT_ID` — agent id from Voqalize console / MCP server
   - `VOQALIZE_AGENT_SECRET` — `sk_` key from `create_agent_credentials`
   - `VOQALIZE_MODEL` — model name (default: `gpt-6.1-terra`)

3. Obtain agent credentials via the Voqalize MCP server:
   ```text
   create_agent_credentials(organization="your-org", agent_id="your-agent-id")
   ```
   This returns `agent_secret` (`sk_…`) and `cortex_url`.

4. Set the agent's `brain_url` to your WebSocket route:
   ```text
   update_agent(organization="your-org", agent_id="your-agent-id",
                brain_url="wss://your-backend/voice/voice")
   ```

5. The WebSocket route is at `WS /voice/voice` (mounted under `/voice` prefix).
   The session connect endpoint is `POST /api/v1/voice/session/connect`.

### Frontend (Browser Client)

1. Install Voqalize client packages (already done):
   ```bash
   cd frontend
   npm install @voqalize/client-transport@0.4.1 @pipecat-ai/client-js@^1.13.0
   ```

2. The Voqalize client is initialized via `useVoqalizeConnection()` hook in
   `frontend/src/features/agent/useVoqalizeConnection.ts`. It:
   - Calls `POST /api/v1/voice/session/connect` to get WebRTC connect params
   - Connects to Voqalize via `PipecatClient` + `createVoqalizeTransport`
   - Routes incoming `ui-command` actions to `AgentProvider.dispatchAction`

3. The existing `AgentProvider` (`frontend/src/features/agent/AgentProvider.tsx`)
   handles actions through `AgentActionHandler` and routes them to navigation,
   map highlighting, incident details, resource display, and assignment review.

### Running the Agent

1. Start the database: `docker compose up -d`
2. Start the backend: `cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000`
3. Start the frontend: `cd frontend && npm run dev`
4. Log in as a citizen or dispatcher
5. Click the voice agent button (🎙️) to launch the Voqalize session
6. Speak your emergency report in English or Hindi

### Testing

Backend agent tests:
```bash
cd backend
pytest tests/test_agents_tools.py tests/test_agents_voqalize.py tests/test_agents_integration.py -v
```

Full backend test suite:
```bash
cd backend
pytest
```