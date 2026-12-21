# Voqalize Agent Design

## Overview

Voqalize is the conversational agent for RESQ. Citizens report incidents via voice; Voqalize transcribes, extracts structured fields, and drives the UI through a **typed action contract**. The agent never mutates application state directly — it emits actions that the frontend handles deterministically.

## Action contract

Every agent action is an object:

```ts
interface VoqalizeAction {
  type: VoqalizeActionType;
  payload: VoqalizeActionPayload[type];
  ts: ISO-8601 UTC string;
  request_id: UUID;
}
```

## Action types & payloads

| type | payload shape | frontend handler |
|------|---------------|------------------|
| `VOQALIZE_ACK` | `{ message: string }` | show toast / TTS reply |
| `VOQALIZE_REQUEST_FIELD` | `{ field: "title"\|"description"\|"category"\|"severity"\|"location", prompt: string }` | prompt user for missing required field |
| `VOQALIZE_CONFIRM_INCIDENT` | `{ incident: Partial<Incident> } | show confirmation modal with extracted fields |
| `VOQALIZE_SUBMIT_INCIDENT` | `{ incident: IncidentCreateInput }` | call POST /api/v1/incidents, navigate to incident detail |
| `VOQALIZE_SET_SEVERITY` | `{ severity: IncidentSeverity }` | update severity in draft |
| `VOQALIZE_SET_CATEGORY` | `{ category: IncidentCategory }` | update category in draft |
| `VOQALIZE_SET_LOCATION` | `{ location: GeoJSON Point }` | center map, set draft location |
| `VOQALIZE_ERROR` | `{ code: string, message: string, retryable: boolean }` | show error, offer retry |
| `VOQALIZE_HELP` | `{ topics: string[] }` | show help sheet |

## Validation

Each action payload is validated against a JSON schema (in `frontend/src/services/voqalize/schemas.ts`) before dispatch. Invalid actions are converted to `VOQALIZE_ERROR` and not handled.

## Deterministic handlers

Handlers live in `frontend/src/services/voqalize/handlers.ts`. Each handler:
- receives `payload` and current draft state
- returns next draft state + side effects (toast, navigate, map action)
- is pure where possible; side effects declared explicitly

No handler may silently swallow errors. Every handler maps to exactly one UI outcome.

## Voice flow

1. Citizen speaks -> backend STT -> Voqalize extracts fields -> returns `VOQLALIZE_REQUEST_FIELD` / `VOQALIZE_CONFIRM_INCIDENT`
2. User confirms -> `VOQALIZE_SUBMIT_INCIDENT` -> POST /api/v1/incidents
3. Backend stores as REPORTED -> frontend navigates to detail page

If extraction is ambiguous, Voqalize asks for clarification (`VOQALIZE_REQUEST_FIELD`) rather than guessing.

## Security

- Agent actions are client-side only; no action reaches the backend except via the normal authenticated API.
- Voice audio is never logged to server logs.