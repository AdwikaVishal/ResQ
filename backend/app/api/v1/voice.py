import contextlib
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, status
from voqalize.sdk import SessionRejected, run_session

from app.agents.config_validation import check_full_readiness
from app.api.v1.deps import get_current_user
from app.core.config import settings
from app.models import User

router = APIRouter(tags=["voice"])

VOQALIZE_SIGNAL_URL = "https://signal.voqalize.com/api/v1/sessions.connect"


class _WsChannel:
    """Adapts a FastAPI WebSocket to the SDK's send/recv channel protocol."""

    def __init__(self, ws: WebSocket) -> None:
        self._ws = ws

    async def send(self, data: bytes) -> None:
        await self._ws.send_bytes(data)

    async def recv(self) -> bytes:
        return await self._ws.receive_bytes()


@router.post("/session/connect")
async def voice_session_connect(
    current_user: Annotated[User, Depends(get_current_user)],
    language: str | None = None,
) -> dict[str, Any]:
    """Start a Voqalize session for the authenticated user.

    Calls sessions.connect with the agent's sk_ key and returns the connect
    params unchanged to the page.
    """
    if not settings.voqalize_agent_secret or not settings.voqalize_agent_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Voqalize agent not configured",
        )

    init: dict[str, Any] = {
        "user_id": str(current_user.id),
        "user_role": current_user.role,
    }
    if language:
        init["language"] = language

    resolved_lang = language or "en"
    config: dict[str, Any] = {
        "redial": {"enabled": True},
        "late": {"after_ms": 15000},
        "record": False,
        "tts": {"language": resolved_lang},
        "stt": {"language": resolved_lang},
    }

    async with httpx.AsyncClient(timeout=15.0) as http:
        try:
            r = await http.post(
                VOQALIZE_SIGNAL_URL,
                headers={
                    "Authorization": f"Bearer {settings.voqalize_agent_secret}",
                    "Content-Type": "application/json",
                },
                json={
                    "agent_id": settings.voqalize_agent_id,
                    "init": init,
                    "config": config,
                },
            )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Voqalize signal request failed: {exc}",
            ) from exc

    if r.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Voqalize connect failed: {r.text}",
        )

    return r.json()


@router.get("/session/connect/readiness")
async def voice_session_connect_readiness(
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict[str, Any]:
    """Return Voqalize configuration readiness without exposing credential values.

    Used by the frontend to gate the voice agent UI. Fail-closed: if required
    credentials are absent, the voice agent is not offered.
    """
    return check_full_readiness().to_dict()


@router.websocket("/voice")
async def voice_websocket(
    ws: WebSocket,
    session_id: str = Query(...),
) -> None:
    """WebSocket route that Voqalize dials for each session.

    Runs the RESQBrain over the socket. Verifies the brain-connection token
    and expects the agent this route serves.
    """
    # Lazy import to avoid circular import (agents.tools imports api.v1 routes)
    from app.agents.brain import RESQBrain  # noqa: PLC0415

    await ws.accept()
    token = ws.headers.get("authorization")
    try:
        await run_session(
            _WsChannel(ws),
            brain=lambda: RESQBrain(),
            session_id=session_id,
            token=token,
            expect_agent=settings.voqalize_agent_id,
        )
    except SessionRejected:
        await ws.close(code=4000)
    except WebSocketDisconnect:
        pass
    except Exception:
        with contextlib.suppress(Exception):
            await ws.close(code=1011)
