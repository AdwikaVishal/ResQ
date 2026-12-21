# RESQ Architecture

## Overview

RESQ is a voice-first disaster incident reporting and coordination platform. The system is a **monorepo** with two deployable services:

- `frontend/` — React 19 + TypeScript + Vite + Tailwind CSS client (browser, mobile-first)
- `backend/` — FastAPI + Python 3.12+ + SQLAlchemy 2 + Pydantic 2 API server

PostgreSQL + PostGIS is the canonical data store. Docker Compose is provided **only** for local development of the database; production deployment must provision PostgreSQL/PostGIS independently and must not depend on Docker.

## Architectural principles

1. **Separation of concerns** — Frontend talks to backend exclusively over HTTP/JSON via `/api/v1`. No direct database access from frontend.
2. **Shared contracts** — Incident fields, enums, request/response schemas, errors, identifiers, and timestamps are canonical and versioned under `/api/v1`.
3. **Role-based access control** — CITIZEN, DISPATCHER, RESPONDER. Every endpoint enforces authorization.
4. **Strict typing** — TypeScript `strict: true` on frontend; Pydantic 2 models on backend. No `any`.
5. **No circular imports** — Backend package layout enforces a strict dependency direction: `api -> services -> models/schemas -> db -> core`.
6. **No hardcoded credentials** — All secrets via environment variables (`backend/.env.example`, never committed with real values).
7. **Structured logging** — JSON logs to stdout; no PII in logs.
8. **Database migrations** — Alembic, versioned under `backend/alembic/versions`.
9. **API versioning** — All routes mounted under `/api/v1`.
10. **No fake successful integrations** — External services (maps, Voqalize, SMS) fail closed with explicit errors; never silently succeed.

## Layered backend design

```
backend/app/
  core/           # configuration, logging, security (auth/password hashing)
  db/             # session, base, alembic env, dependency get_db
  models/         # SQLAlchemy 2 declarative models
  schemas/        # Pydantic 2 request/response schemas
  services/       # business logic (incident, assignment, resource, voqalize)
  api/            # FastAPI routers mounted under /api/v1
```

Dependency direction: `api -> services -> schemas/models/db -> core`. Reverse dependencies are forbidden.

## Frontend design

```
frontend/src/
  components/     # reusable UI (atomic: atoms/molecules/organisms)
  pages/          # route-level views
  hooks/          # React hooks (api clients, auth, map)
  services/       # typed API client (fetch wrapper, endpoint constants)
  stores/         # Zustand-style state (auth, incident, map)
  types/          # shared TS types mirroring backend schemas
  utils/          # validation, formatting, geo helpers
  assets/         # images, icons, fonts
```

State is centralized; page components are thin consumers. API client is the single source of truth for backend communication.

## Geographic visualization

Incidents carry a PostGIS `GEOGRAPHY(Point, 4326)` location. The backend exposes location as GeoJSON (`{ type: "Point", coordinates: [lon, lat] }`). The frontend renders incidents on a map using that GeoJSON. Cluster markers at high density.

## Voqalize agent contract

The conversational Voqalize agent drives the UI through a typed action contract (`docs/AGENT_DESIGN.md`). Every agent action:

- has a `type` (string enum)
- carries a typed `payload`
- is validated against a JSON schema before dispatch
- maps to a deterministic frontend handler in `frontend/src/services/voqalize.ts`

The agent never mutates state directly; it emits actions handled by the frontend.

## Data flow

Citizen reports incident (voice or form) -> backend validates -> stored as REPORTED -> Dispatcher triages (VERIFIED/ASSIGNED) -> Responder assigned (IN_PROGRESS) -> RESOLVED -> CLOSED. Status transitions are enforced server-side.

## Security boundary

- Authentication: JWT (access + refresh) issued by backend, stored in HttpOnly cookies or memory (never localStorage for access tokens).
- Authorization: role-based middleware on every route.
- Input validation: Pydantic on backend; Zod-like runtime validation on frontend at API boundary.
- Secrets: environment variables only.

## Technology versions

- React 19, TypeScript 5.x, Vite, Tailwind CSS
- FastAPI, Python 3.12+, SQLAlchemy 2, Pydantic 2, Alembic
- PostgreSQL + PostGIS
- Vitest (unit), Playwright (e2e)
- Alembic (migrations)