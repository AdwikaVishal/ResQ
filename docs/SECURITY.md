# RESQ Security

## Authentication

- JWT access tokens (short-lived, ~15 min) + refresh tokens (longer, ~7 days).
- Access token stored in memory (frontend) or HttpOnly cookie; never localStorage.
- Passwords hashed with bcrypt/argon2 server-side; never stored plaintext.
- `/api/v1/auth/me` validates the current session on every page load.

## Authorization

- Role-based middleware on every route: CITIZEN / DISPATCHER / RESPONDER.
- Incident ownership: CITIZEN can read own incidents; DISPATCHER/RESPONDER read all.
- Destructive actions (DELETE incident, PATCH status/assignment) require DISPATCHER or RESPONDER as appropriate.
- DELETE requires `X-Confirm-Delete: true` header + authorization; no silent deletes.

## Input validation

- Backend: Pydantic 2 models on every request; rejects unknown/extra fields.
- Frontend: runtime validation at API boundary before any fetch; rejects malformed input.
- No direct database access from frontend — all writes go through `/api/v1`.

## Secrets

- All secrets via environment variables (`DATABASE_URL`, `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, etc.).
- `backend/.env.example` committed with placeholder values; real `.env` is gitignored.
- No hardcoded credentials anywhere in the codebase.

## Logging

- Structured JSON logs to stdout.
- No PII (phone, email, address content, voice audio) in logs.
- Log request IDs for traceability; never log tokens/passwords.

## Data protection

- Soft deletes (`deleted_at`); no hard deletes without explicit authorization.
- HTTPS required in production; HSTS; secure cookie flags.
- CORS restricted to configured frontend origins.

## Rate limiting

- Auth endpoints: 5 req/min per IP.
- Incident create: 30 req/min per user.
- Resource mutation: 60 req/min per dispatcher.

## Prohibited

- No fake successful integrations (external services fail closed).
- No dead buttons (every action wired or explicitly disabled with reason).
- No circular imports.
- No direct DB access from frontend.