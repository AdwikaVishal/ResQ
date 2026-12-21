# RESQ Data Model

## Canonical identifiers & timestamps

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID (string) | Primary key, generated server-side (uuid4) |
| `created_at` | ISO-8601 UTC datetime | Record creation timestamp |
| `updated_at` | ISO-8601 UTC datetime | Last modification timestamp |
| `deleted_at` | ISO-8601 UTC datetime \| null | Soft delete timestamp |

All timestamps are UTC and serialized as ISO-8601 with `Z` suffix. Client must not send `id`, `created_at`, or `updated_at` on create requests; server ignores them if present.

## Enums

### IncidentStatus
`REPORTED | UNDER_REVIEW | VERIFIED | ASSIGNED | IN_PROGRESS | RESOLVED | CLOSED`

### IncidentSeverity
`LOW | MEDIUM | HIGH | CRITICAL | UNKNOWN`

### IncidentCategory
`FLOOD | FIRE | EARTHQUAKE | LANDSLIDE | CYCLONE | MEDICAL | INFRASTRUCTURE | OTHER`

### UserRole
`CITIZEN | DISPATCHER | RESPONDER`

## Core tables

### users
| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| id | UUID | No | PK |
| email | String(255) | No | unique, indexed |
| password_hash | String(255) | No | bcrypt/argon2 |
| role | UserRole | No | default CITIZEN |
| full_name | String(255) | Yes | |
| phone | String(50) | Yes | |
| is_active | Boolean | No | default true |
| created_at | timestamptz | No | |
| updated_at | timestamptz | No | |

### incidents
| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| id | UUID | No | PK |
| reporter_id | UUID | No | FK -> users.id |
| title | String(255) | No | |
| description | Text | Yes | |
| category | IncidentCategory | No | |
| severity | IncidentSeverity | No | default UNKNOWN |
| status | IncidentStatus | No | default REPORTED |
| location | GEOGRAPHY(Point,4326) | No | indexed (GIST) |
| address | Text | Yes | human-readable |
| assigned_responder_id | UUID | Yes | FK -> users.id |
| resolved_at | timestamptz | Yes | |
| closed_at | timestamptz | Yes | |
| created_at | timestamptz | No | |
| updated_at | timestamptz | No | |

### resources
| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| id | UUID | No | PK |
| name | String(255) | No | |
| type | String(100) | No | e.g. ambulance, shelter, boat |
| location | GEOGRAPHY(Point,4326) | Yes | |
| status | String(50) | No | available/dispatched/unavailable |
| capacity | Integer | Yes | |
| created_at | timestamptz | No | |
| updated_at | timestamptz | No | |

### incident_assignments (audit)
| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| id | UUID | No | PK |
| incident_id | UUID | No | FK -> incidents.id |
| responder_id | UUID | No | FK -> users.id |
| assigned_by | UUID | No | FK -> users.id (dispatcher) |
| assigned_at | timestamptz | No | |

### incident_status_history (audit)
| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| id | UUID | No | PK |
| incident_id | UUID | No | FK -> incidents.id |
| from_status | IncidentStatus | Yes | |
| to_status | IncidentStatus | No | |
| changed_by | UUID | Yes | FK -> users.id |
| changed_at | timestamptz | No | |

## Location schema (GeoJSON)

```json
{
  "type": "Point",
  "coordinates": [longitude, latitude]
}
```

Longitude first, latitude second, per GeoJSON spec. SRID 4326.

## Status transition rules (server-enforced)

```
REPORTED      -> UNDER_REVIEW, VERIFIED, CLOSED
UNDER_REVIEW  -> VERIFIED, REPORTED, CLOSED
VERIFIED      -> ASSIGNED, CLOSED
ASSIGNED      -> IN_PROGRESS, CLOSED
IN_PROGRESS   -> RESOLVED, CLOSED
RESOLVED      -> CLOSED
CLOSED        -> (terminal)
```

Invalid transitions return `409 Conflict`.