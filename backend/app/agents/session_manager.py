from typing import Any

from .context import load_context_from_init
from .schemas import AgentContext

SESSIONS: dict[str, AgentContext] = {}


def create_session(
    session_id: str,
    init: dict[str, Any],
    agent_id: str | None = None,
) -> AgentContext:
    ctx = load_context_from_init(init, session_id=session_id, agent_id=agent_id)
    SESSIONS[session_id] = ctx
    return ctx


def get_session(session_id: str) -> AgentContext | None:
    return SESSIONS.get(session_id)


def update_session(session_id: str, ctx: AgentContext) -> None:
    SESSIONS[session_id] = ctx


def end_session(session_id: str) -> None:
    SESSIONS.pop(session_id, None)
