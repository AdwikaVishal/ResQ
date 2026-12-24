# RESQ — Voqalize Live Integration Setup

This document provides precise instructions for an authorised developer to
configure the RESQ Voqalize Custom Agent for live operation. It uses the
official Voqalize documentation and the installed `voqalize-agent-sdk==0.18.0`
interface. No tool arguments or SDK parameters are invented.

## Prerequisites

- Access to the Voqalize console / MCP service at `https://app.voqalize.com/mcp/`
  (OAuth sign-in required).
- Membership in the Voqalize organisation that owns the RESQ agent.
- An OpenAI API key (server-side only).
- The RESQ backend deployed and reachable over WSS at the voice route.

---

## Phase A — Authenticate to Voqalize MCP

1. Open `https://app.voqalize.com/mcp/` in a browser.
2. Sign in with your Voqalize account (OAuth).
3. Approve the MCP client connection when prompted.
4. Your approvals are listed and can be revoked on the console's Security page.

> **Do not** attempt to bypass OAuth or request credentials through insecure
> channels. The MCP server is Voqalize's own OAuth server; there is no API key,
> client ID, or secret to configure for the MCP connection itself.

---

## Phase B — Identify the Organisation

Call `whoami`, then `list_organisations` (via the MCP client / console):

| Tool | Signature | Purpose |
|------|-----------|---------|
| `whoami` | `() -> {id, email, name}` | Identify the signed-in developer. Call first. |
| `list_organisations` | `() -> {organisations: [{slug, organisation_id, name, role, created_at}]}` | Every organisation you belong to. `role` is `owner`, `admin`, or `member`. |

Choose the organisation that owns RESQ by its `name` and pass that row's
`slug` as `organisation` to every subsequent tool.

If you have no organisation yet, call `create_organisation(about="", display_name="")`.

---

## Phase C — Identify or Create the RESQ Agent

| Tool | Signature | Purpose |
|------|-----------|---------|
| `list_agents` | `(organisation, status=None, type=None, limit=20, cursor="") -> {agents, next_cursor}` | List agents of every type. |
| `get_agent` | `(organisation, agent_id, versions_cursor="") -> agent` | Inspect one agent. |
| `create_agent` | `(organisation, name, description="", brain_url="", recording=None, draft=False) -> {agent, session_key: {value, note}}` | Create a `self_hosted` agent. `session_key` is an `sk_` secret shown **once**. |

1. Call `list_agents(organisation="<slug>")` to check whether a RESQ agent
   already exists.
2. If it exists, note its `id` (agent_id) and `stage`. If `stage` is
   `unconfigured`, it needs a `brain_url` and credentials.
3. If it does not exist, call `create_agent(organisation="<slug>",
   name="RESQ Response Assistant", description="...")` to create it. The
   returned `session_key.value` is an `sk_` secret shown once — save it
   immediately as `VOQALIZE_AGENT_SECRET`.

> A draft agent (`draft=True`) has no `session_key` and refuses every session
> with `agent_not_configured`. Do not create a draft for production use.

---

## Phase D — Generate Agent Credentials

| Tool | Signature | Purpose |
|------|-----------|---------|
| `create_agent_credentials` | `(organisation, agent_id, label="") -> {agent_id, agent_secret, cortex_url, key_id, expires, instructions, usage}` | Mint credentials for a brain that dials out over Cortex. Switches the agent to `cortex` mode. `agent_secret` is an `sk_` shown once that never expires. |

1. Call `create_agent_credentials(organisation="<slug>", agent_id="<agent-id>",
   label="resq-brain-<date>")`.
2. Save the returned values:
   - `agent_secret` → `VOQALIZE_AGENT_SECRET` (server-side only, never in frontend)
   - `cortex_url` → `VOQALIZE_CORTEX_URL` (used by `serve()`)
   - `agent_id` → `VOQALIZE_AGENT_ID`
3. The `usage` field carries environment variables and the `serve` call to paste.

> `agent_secret` is shown only on the response that minted it. If lost, mint a
> new key and revoke the old one with `revoke_api_key`. Minting revokes nothing.

---

## Phase E — Configure the Agent Brain URL

| Tool | Signature | Purpose |
|------|-----------|---------|
| `update_agent` | `(organisation, agent_id, name="", description="", brain_url="", mode="", recording=None) -> agent` | Set the `brain_url`. A `brain_url` sets `mode="inbound"`. |

The brain URL must be the RESQ voice WebSocket route:

```
wss://<public-host>/api/v1/voice/voice
```

Requirements:
- Scheme must be `wss://` (`ws://` is accepted only for `localhost` and `127.0.0.1`).
- The path is `/api/v1/voice/voice` (mounted under the `/voice` router prefix).
- Voqalize dials `{brain_url}?session_id={session_id}` — one connection per session.
- The route must be publicly reachable over TLS with WebSocket upgrade support.

Call:

```
update_agent(organisation="<slug>", agent_id="<agent-id>",
             brain_url="wss://api.resq.example.com/api/v1/voice/voice")
```

After this call, the agent's `stage` becomes `configured`. When a session
reaches the URL and ends without failing, `stage` becomes `verified`.

---

## Phase F — Configure Server-Side OpenAI Credentials

The `RESQBrain` subclasses `OpenAIBrain` from `voqalize-sdk`, which requires an
OpenAI API key for model inference.

1. Obtain an OpenAI API key from the OpenAI platform (separate from Voqalize).
2. Set `OPENAI_API_KEY` as a server-side environment variable (never in the
   frontend bundle).
3. The backend `Settings` class reads `OPENAI_API_KEY` from the environment
   and passes it to `AsyncOpenAI(api_key=...)`.

---

## Phase G — Configure RESQ Environment Variables

Copy `backend/.env.example` to `backend/.env` and fill in real values:

| Variable | Source | Example |
|----------|--------|---------|
| `VOQALIZE_AGENT_ID` | MCP `create_agent_credentials` → `agent_id` | `resq-agent-01` |
| `VOQALIZE_AGENT_SECRET` | MCP `create_agent_credentials` → `agent_secret` | `sk_live_...` |
| `VOQALIZE_CORTEX_URL` | MCP `create_agent_credentials` → `cortex_url` | `wss://cortex.prod.voqalize.com/agent` |
| `VOQALIZE_BRAIN_URL` | Public WSS URL of voice route | `wss://api.resq.example.com/api/v1/voice/voice` |
| `VOQALIZE_MODEL` | Model name | `gpt-6.1-terra` |
| `OPENAI_API_KEY` | OpenAI platform | `sk-proj-...` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+psycopg://...` |
| `SECRET_KEY` | JWT signing key (32+ chars) | `change-me-in-production` |
| `CORS_ORIGINS` | Comma-separated frontend origins | `https://app.resq.example.com` |

> `backend/.env` is gitignored. Never commit real values.

---

## Phase H — Start the Brain

Two deployment modes are supported:

### Mode 1 — Cortex (recommended for development / egress-only networks)

The brain dials out to Voqalize's relay. No inbound route or public WSS URL is
needed for the brain itself, but `sessions.connect` still requires Voqalize
credentials.

```bash
cd /Users/admin/resq/backend
source .venv/bin/activate
export VOQALIZE_CORTEX_URL=wss://cortex.prod.voqalize.com/agent
export VOQALIZE_AGENT_SECRET=sk_live_...
python -c "
from voqalize.sdk import serve
from app.agents.brain import RESQBrain
import asyncio
asyncio.run(
    serve(
        RESQBrain,
        version='1.0.0',
        cortex_url=os.environ['VOQALIZE_CORTEX_URL'],
        api_key=os.environ['VOQALIZE_AGENT_SECRET'],
    )
)
```

### Mode 2 — Inbound (production, reverse proxy)

Voqalize dials the `brain_url` directly. The backend must expose a WSS route.

```bash
cd /Users/admin/resq/backend
source .venv/bin/activate
export DATABASE_URL=postgresql+psycopg://resq:resq@localhost:5432/resq
export VOQALIZE_AGENT_ID=resq-agent-01
export VOQALIZE_AGENT_SECRET=sk_live_...
uvicorn app.main:app --reload --port 8000
```

The voice WebSocket route is at `WS /api/v1/voice/voice` (mounted under
`/voice`). Voqalize dials `{brain_url}?session_id={session_id}`.

In production, place a TLS-terminating reverse proxy (NGINX, Cloudflare, AWS
ALB, etc.) in front of port 8000 with WebSocket upgrade support.

---

## Phase I — Verify Connectivity

1. Start the backend (and brain, if using Cortex mode).
2. Log in as a citizen or dispatcher through the frontend.
3. Call `POST /api/v1/voice/session/connect` with a valid bearer token:
   ```bash
   curl -X POST http://localhost:8000/api/v1/voice/session/connect \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer <access_token>" \
     -d '{"language":"en"}'
   ```
   Expected: HTTP 200 with `webrtc_request_params` and `session_id`.
   If Voqalize is not configured: HTTP 503 (fail-closed).
4. Open the frontend, log in, and click the voice agent button (🎙️).
5. The frontend calls `sessions.connect`, then `client.connect(params)` to
   establish the WebRTC session.
6. Verify `RTVIEvent.BotReady` fires and the agent greets the user.

---

## Security Notes

- `VOQALIZE_AGENT_SECRET` is an `sk_` key. Store it only in `backend/.env`
  (server-side). Never place it in frontend variables or bundles.
- `OPENAI_API_KEY` is server-side only. Never place it in frontend variables.
- The browser session token returned by `sessions.connect` is short-lived and
  scoped to one session. It is the only Voqalize credential the browser holds.
- No bearer tokens, passwords, or secrets are logged or included in transcripts.
- The WebSocket route verifies the brain-connection token via `run_session`
  and `expect_agent`. Invalid tokens are rejected with close code 4000.
