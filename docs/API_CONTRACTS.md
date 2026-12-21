# RESQ API Contracts

## Base

All API routes are mounted under `/api/v1`. Content-Type: `application/json`. Errors use a single envelope.

## Error envelope

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "human-readable message",
    "details": [ { "field": "email", "issue": "required" } ],
    "request_id": "uuid"
  }
}
```

Standard HTTP status codes: `400`, `401`, `403`, `404`, `409`, `422`, `500`. Never `200` with an error body.

## Auth

### POST /api/v1/auth/register
Request: `{ email, password, role?, full_name?, phone? }`
Response: `{ user: { id, email, role, full_name, phone, is_active, created_at } }`

### POST /api/v1/auth/login
Request: `{ email, password }`
Response: `{ access_token, token_type: "bearer", user }`
Auth: sets HttpOnly cookie or returns token; client stores per security policy.

### POST /api/v1/auth/logout
Auth required. Response: `204 No Content`.

### GET /api/v1/auth/me
Auth required. Response: current user object.

## Incidents

### GET /api/v1/incidents
Query: `status?, severity?, category?, lat?, lon?, radius_km?, limit?, offset?`
Response: `{ items: [Incident], total, limit, offset }`
Auth: any authenticated role. CITIZEN sees own incidents; DISPATCHER/RESPONDER see all.

### GET /api/v1/incidents/{id}
Response: `Incident`
Auth: owner or DISPATCHER/RESPONDER.

### POST /api/v1/incidents
Auth: CITIZEN (or any).
Request:
```json
{
  "title": "string",
  "description": "string",
  "category": "FLOOD|FIRE|...",
  "severity": "LOW|MEDIUM|HIGH|CRITICAL|UNKNOWN",
  "location": { "type": "Point", "coordinates": [lon, lat] },
  "address": "string"
}
```
Response: `Incident` (status REPORTED).

### PATCH /api/v1/incidents/{id}
Auth: DISPATCHER/RESPONDER (or owner for limited fields).
Request: partial `IncidentUpdate` (status, severity, assigned_responder_id, ...)
Response: `Incident`
Server enforces status transitions.

### DELETE /api/v1/incidents/{id}
Auth: DISPATCHER only. Confirmation required via `X-Confirm-Delete: true` header. Soft delete.

## Resources

### GET /api/v1/resources
Response: `[Resource]`
Query: `type?, status?, lat?, lon?, radius_km?`

### POST /api/v1/resources
Auth: DISPATCHER only.
Request: `{ name, type, location?, capacity? }`

### PATCH /api/v1/resources/{id}
Auth: DISPATCHER only.

## Assignments

### POST /api/v1/incidents/{id}/assign
Auth: DISPATCHER only.
Request: `{ responder_id }`
Response: `IncidentAssignment`

### GET /api/v1/assignments?incident_id=&responder_id=
Response: `[IncidentAssignment]`

## Schema references

- `Incident` — see `docs/DATA_MODEL.md` incidents table + GeoJSON location.
- `User` — see users table (password_hash never returned).
- `Resource` — see resources table.
- `IncidentAssignment` — see incident_assignments table.

## Idempotency

POST /api/v1/incidents supports `Idempotency-Key` header to prevent duplicate reports on retry.

## Rate limiting

Auth endpoints: 5 requests/minute per IP. Incident create: 30/minute per user.