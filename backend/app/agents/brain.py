import os
from typing import Any
from uuid import UUID

from openai import AsyncOpenAI
from voqalize.sdk import SpeechChunk, SpeechEnd, SpeechStart
from voqalize.sdk.openai import OpenAIBrain
from voqalize.sdk.voice import needs_result_now

from app.core.config import settings

from . import tools as _tools
from .context import (
    resolve_language,
)
from .prompts import get_instruction, get_policy_line
from .safety import emergency_advice, is_emergency
from .schemas import (
    DEFAULT_LANGUAGE,
    CreateIncidentReportArgs,
    GetAvailableRespondersArgs,
    GetDashboardSummaryArgs,
    GetIncidentDetailsArgs,
    GetMissingIncidentInformationArgs,
    GetNearbyResourcesArgs,
    PrepareAssignmentArgs,
    SearchIncidentsArgs,
)


class RESQBrain(OpenAIBrain):
    """RESQ Response Assistant — Voqalize Custom Agent Brain.

    Subclasses OpenAIBrain so the SDK runs the model tool loop automatically.
    Declares backend tools as bound methods and dispatches typed UI actions
    through session.dispatch.
    """

    def __init__(
        self,
        client: AsyncOpenAI | None = None,
        model: str | None = None,
        reasoning: str | None = "medium",
        max_tool_hops: int = 6,
        report_steps: bool = True,
    ) -> None:
        api_model = model or os.environ.get("VOQALIZE_MODEL", settings.voqalize_model)
        real_client = client or AsyncOpenAI(api_key=settings.openai_api_key or None)
        super().__init__(
            client=real_client,
            system_instruction=get_instruction(DEFAULT_LANGUAGE),
            model=api_model,
            reasoning=reasoning,
            max_tool_hops=max_tool_hops,
            report_steps=report_steps,
        )
        self._language: str = DEFAULT_LANGUAGE
        self._pending_report: dict[str, Any] = {}
        self._auth_granted: bool = False
        self._last_incident_id: str | None = None

    # ---------------------------------------------------------------- lifecycle

    async def on_session_start(self, session) -> None:
        init = dict(session.init or {})
        self._language = resolve_language(init.get("language"))
        self.system_instruction = get_instruction(self._language)
        self._pending_report = {}
        self._auth_granted = False
        self._last_incident_id = None

    # ---------------------------------------------------------------- tools

    @property
    def tools(self):
        return [
            self.create_incident_report,
            self.search_incidents,
            self.get_incident_details,
            self.get_missing_incident_information,
            self.get_nearby_resources,
            self.get_available_responders,
            self.prepare_assignment,
            self.get_dashboard_summary,
        ]

    @needs_result_now
    async def create_incident_report(self, args: CreateIncidentReportArgs) -> str:
        """Create an incident report after user authorization.

        Requires prior user authorization. Returns the persisted incident UUID
        and status, and opens the incident on the map.
        """
        if not self._auth_granted:
            return "I need your authorization before I can create this incident report. Please confirm."

        session = self.session
        init = dict(session.init or {})
        user_id_raw = init.get("user_id")
        if user_id_raw is None:
            return "I cannot create a report without an authenticated session. Please log in first."

        try:
            uid = UUID(str(user_id_raw))
        except (ValueError, AttributeError, TypeError):
            return "Invalid user identity in session."

        from app.db.session import SessionLocal
        from app.models import User

        db = SessionLocal()
        try:
            user = db.get(User, uid)
            if user is None or not user.is_active:
                return "Your session is no longer valid. Please log in again."

            result = await _tools.create_incident_report(self, args)
            self._auth_granted = False
            self._pending_report = {}
            return result
        finally:
            db.close()

    async def search_incidents(self, args: SearchIncidentsArgs) -> str:
        """Search the backend incident registry by category, severity, status, or location."""
        return await _tools.search_incidents(self, args)

    async def get_incident_details(self, args: GetIncidentDetailsArgs) -> str:
        """Retrieve actual incident information using UUID."""
        return await _tools.get_incident_details(self, args)

    async def get_missing_incident_information(self, args: GetMissingIncidentInformationArgs) -> str:
        """Determine which required report fields remain missing."""
        return await _tools.get_missing_incident_information(self, args)

    async def get_nearby_resources(self, args: GetNearbyResourcesArgs) -> str:
        """Find nearby resources using the resource proximity API."""
        return await _tools.get_nearby_resources(self, args)

    async def get_available_responders(self, args: GetAvailableRespondersArgs) -> str:
        """Retrieve authorized responder information."""
        return await _tools.get_available_responders(self, args)

    @needs_result_now
    async def prepare_assignment(self, args: PrepareAssignmentArgs) -> str:
        """Prepare an assignment for dispatcher review. Never auto-approves."""
        session = self.session
        init = dict(session.init or {})
        user_id_raw = init.get("user_id")
        if user_id_raw is None:
            return "I cannot prepare an assignment without an authenticated session."

        try:
            uid = UUID(str(user_id_raw))
        except (ValueError, AttributeError, TypeError):
            return "Invalid user identity in session."

        from app.db.session import SessionLocal
        from app.models import User

        db = SessionLocal()
        try:
            user = db.get(User, uid)
            if user is None or not user.is_active:
                return "Your session is no longer valid. Please log in again."

            if user.role != "DISPATCHER":
                return "Only dispatchers can prepare assignments."

            result = await _tools.prepare_assignment(self, args)
            return result
        finally:
            db.close()

    async def get_dashboard_summary(self, args: GetDashboardSummaryArgs) -> str:
        """Retrieve actual dashboard statistics."""
        return await _tools.get_dashboard_summary(self, args)

    # ---------------------------------------------------------------- user message

    async def on_user_message(self, session, msg) -> None:  # type: ignore[override]
        text = msg.text or ""
        turn_lang = msg.language or self._language
        if turn_lang:
            self._language = resolve_language(turn_lang)

        self.system_instruction = get_instruction(self._language)

        if is_emergency(text, self._language):
            self.append_note(emergency_advice(self._language))

        async for event in super().respond(session):
            yield event

    # ---------------------------------------------------------------- idle

    async def on_user_idle(self, session, idle) -> None:  # type: ignore[override]
        key = "greeting_hi" if self._language == "hi" else "greeting_en"
        line = get_policy_line(key, self._language)
        yield SpeechStart()
        yield SpeechChunk(line)
        yield SpeechEnd()
