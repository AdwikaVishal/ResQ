from typing import Any
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.api.v1 import assignments, dashboard, incidents, resources, responders
from app.db.session import SessionLocal
from app.models import User
from app.schemas import (
    AssignmentPrepare,
    IncidentCreate,
    Location,
)

from .safety import (
    SafetyError,
    enforce_dispatcher,
    validate_category,
    validate_coordinates,
    validate_uuid,
)
from .schemas import (
    AgentContext,
    AuthenticatedUser,
    CreateIncidentReportArgs,
    GetAvailableRespondersArgs,
    GetDashboardSummaryArgs,
    GetIncidentDetailsArgs,
    GetMissingIncidentInformationArgs,
    GetNearbyResourcesArgs,
    PrepareAssignmentArgs,
    SearchIncidentsArgs,
)


def _db() -> Session:
    return SessionLocal()


def _get_user(db: Session, user_id: UUID) -> User | None:
    return db.get(User, user_id)


def _require_user(db: Session, ctx: AgentContext) -> AuthenticatedUser:
    if ctx.user is None:
        raise SafetyError("Not authenticated")
    user = _get_user(db, ctx.user.id)
    if user is None or not user.is_active:
        raise SafetyError("User not found or inactive")
    return AuthenticatedUser(
        id=user.id,
        email=user.email,
        role=user.role.value if hasattr(user.role, "value") else str(user.role),
        full_name=user.full_name,
        phone=user.phone,
        is_active=user.is_active,
    )


# ---------------------------------------------------------------- A. create_incident_report

async def create_incident_report(
    brain_self: Any,
    args: CreateIncidentReportArgs,
) -> str:
    """Create an incident report from validated fields.

    The model must have already obtained user authorization before calling this
    tool. Returns the persisted incident UUID and status.
    """
    session = brain_self.session
    init = dict(session.init or {})
    user_id_raw = init.get("user_id")
    if user_id_raw is None:
        return "I cannot create a report without an authenticated session. Please log in first."

    try:
        uid = UUID(str(user_id_raw))
    except (ValueError, AttributeError, TypeError):
        return "Invalid user identity in session."

    validate_coordinates(args.latitude, args.longitude)
    category = validate_category(args.category)

    db = _db()
    try:
        user = _get_user(db, uid)
        if user is None or not user.is_active:
            return "Your session is no longer valid. Please log in again."

        payload = IncidentCreate(
            title=f"{category} incident reported",
            description=args.description,
            category=category,
            severity=args.reported_urgency,
            address=args.address,
            source="voqalize",
            location=Location(type="Point", coordinates=[args.longitude, args.latitude]),
        )

        result = incidents.create_incident(
            payload=payload,
            db=db,
            current_user=user,
        )

        incident_id = str(result.id)
        status = result.status

        from .actions import ShowIncidentOnMap
        session.dispatch(ShowIncidentOnMap(incident_id=incident_id))

        return (
            f"Incident report created. Reference {incident_id}. "
            f"Status: {status}. I have opened it on the map for you."
        )
    except HTTPException as exc:
        return f"Could not create the incident report: {exc.detail}"
    except SafetyError as exc:
        return f"Not authorized: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"Could not create the incident report: {exc}"
    finally:
        db.close()


# ---------------------------------------------------------------- B. search_incidents

async def search_incidents(
    brain_self: Any,
    args: SearchIncidentsArgs,
) -> str:
    """Search the backend incident registry. Returns matching records."""
    session = brain_self.session
    init = dict(session.init or {})
    user_id_raw = init.get("user_id")
    if user_id_raw is None:
        return "I cannot search incidents without an authenticated session."

    try:
        uid = UUID(str(user_id_raw))
    except (ValueError, AttributeError, TypeError):
        return "Invalid user identity in session."

    db = _db()
    try:
        user = _get_user(db, uid)
        if user is None or not user.is_active:
            return "Your session is no longer valid. Please log in again."


        from app.api.v1.incidents import list_incidents

        result = list_incidents(
            db=db,
            current_user=user,
            status_filter=args.status,
            severity=args.severity,
            category=args.category,
            lat=args.latitude,
            lon=args.longitude,
            radius_km=args.radius_km,
            sort_by="created_at",
            sort_dir="desc",
            limit=args.limit,
            offset=args.offset,
        )

        items = []
        for inc in result.items:
            items.append({
                "id": str(inc.id),
                "title": inc.title,
                "category": inc.category,
                "severity": inc.severity,
                "status": inc.status,
                "address": inc.address,
                "latitude": inc.latitude,
                "longitude": inc.longitude,
                "created_at": inc.created_at.isoformat() if inc.created_at else None,
            })

        from .actions import ShowResourceResults
        session.dispatch(ShowResourceResults(resources=items))

        if not items:
            return "No incidents matched your search."

        return (
            f"Found {result.total} incident(s). "
            f"Showing {len(items)} on screen. "
            f"I have displayed the matching results."
        )
    except HTTPException as exc:
        return f"Search failed: {exc.detail}"
    except SafetyError as exc:
        return f"Not authorized: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"Search failed: {exc}"
    finally:
        db.close()


# ---------------------------------------------------------------- C. get_incident_details

async def get_incident_details(
    brain_self: Any,
    args: GetIncidentDetailsArgs,
) -> str:
    """Retrieve actual incident information using UUID."""
    session = brain_self.session
    init = dict(session.init or {})
    user_id_raw = init.get("user_id")
    if user_id_raw is None:
        return "I cannot retrieve incident details without an authenticated session."

    incident_id = validate_uuid(str(args.incident_id), "incident_id")

    db = _db()
    try:
        user = _get_user(db, UUID(str(user_id_raw)))
        if user is None or not user.is_active:
            return "Your session is no longer valid. Please log in again."

        from app.api.v1.incidents import get_incident
        result = get_incident(
            incident_id=UUID(incident_id),
            db=db,
            current_user=user,
        )

        from .actions import OpenIncidentDetails
        session.dispatch(OpenIncidentDetails(incident_id=incident_id))

        return (
            f"Incident {incident_id}: {result.title}. "
            f"Category: {result.category}. Severity: {result.severity}. "
            f"Status: {result.status}. "
            f"{result.description or ''}"
        )
    except HTTPException as exc:
        return f"Could not retrieve incident: {exc.detail}"
    except SafetyError as exc:
        return f"Not authorized: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"Could not retrieve incident: {exc}"
    finally:
        db.close()


# ---------------------------------------------------------------- D. get_missing_incident_information

async def get_missing_incident_information(
    brain_self: Any,
    args: GetMissingIncidentInformationArgs,
) -> str:
    """Determine which required report fields remain missing."""
    missing: list[str] = []

    if not args.category:
        missing.append("category")
    if not args.description:
        missing.append("description")
    if not args.has_location:
        missing.append("location")

    return (
        "I still need: " + ", ".join(missing) + "."
        if missing
        else "You have provided all the required information."
    )


# ---------------------------------------------------------------- E. get_nearby_resources

async def get_nearby_resources(
    brain_self: Any,
    args: GetNearbyResourcesArgs,
) -> str:
    """Use the existing resource proximity API."""
    session = brain_self.session
    init = dict(session.init or {})
    user_id_raw = init.get("user_id")
    if user_id_raw is None:
        return "I cannot look up resources without an authenticated session."

    try:
        uid = UUID(str(user_id_raw))
    except (ValueError, AttributeError, TypeError):
        return "Invalid user identity in session."

    validate_coordinates(args.latitude, args.longitude)

    db = _db()
    try:
        user = _get_user(db, uid)
        if user is None or not user.is_active:
            return "Your session is no longer valid. Please log in again."

        result = resources.list_resources(
            db=db,
            current_user=user,
            resource_type=args.resource_type,
            status=args.status,
            lat=args.latitude,
            lon=args.longitude,
            radius_km=args.radius_km,
            limit=args.limit,
            offset=args.offset,
        )

        items = []
        for r in result.items:
            items.append({
                "id": str(r.id),
                "name": r.name,
                "type": r.type,
                "address": r.address,
                "status": r.status,
                "capacity": r.capacity,
                "latitude": r.latitude,
                "longitude": r.longitude,
            })

        from .actions import ShowResourceResults
        session.dispatch(ShowResourceResults(resources=items))

        if not items:
            return "No nearby resources found."

        return (
            f"Found {result.total} resource(s) nearby. "
            f"Showing {len(items)} on screen."
        )
    except HTTPException as exc:
        return f"Resource lookup failed: {exc.detail}"
    except SafetyError as exc:
        return f"Not authorized: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"Resource lookup failed: {exc}"
    finally:
        db.close()


# ---------------------------------------------------------------- F. get_available_responders

async def get_available_responders(
    brain_self: Any,
    args: GetAvailableRespondersArgs,
) -> str:
    """Retrieve authorized responder information."""
    session = brain_self.session
    init = dict(session.init or {})
    user_id_raw = init.get("user_id")
    if user_id_raw is None:
        return "I cannot look up responders without an authenticated session."

    try:
        uid = UUID(str(user_id_raw))
    except (ValueError, AttributeError, TypeError):
        return "Invalid user identity in session."

    db = _db()
    try:
        user = _get_user(db, uid)
        if user is None or not user.is_active:
            return "Your session is no longer valid. Please log in again."

        result = responders.list_responders(
            db=db,
            current_user=user,
            is_active=args.is_active,
            availability=args.availability,
        )

        items = []
        for r in result:
            items.append({
                "id": str(r.id),
                "user_id": str(r.user_id),
                "email": r.email,
                "full_name": r.full_name,
                "skills": r.skills or [],
                "availability": r.availability,
                "capacity": r.capacity,
                "is_active": r.is_active,
            })

        if not items:
            return "No responders available."

        names = ", ".join(i["full_name"] or i["email"] for i in items[:5])
        return f"Available responders: {names}. Showing {len(items)} on screen."
    except HTTPException as exc:
        return f"Responder lookup failed: {exc.detail}"
    except SafetyError as exc:
        return f"Not authorized: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"Responder lookup failed: {exc}"
    finally:
        db.close()


# ---------------------------------------------------------------- G. prepare_assignment

async def prepare_assignment(
    brain_self: Any,
    args: PrepareAssignmentArgs,
) -> str:
    """Call the existing assignment preparation endpoint.

    Never automatically approves an assignment. Returns the proposed assignment
    for dispatcher review.
    """
    session = brain_self.session
    init = dict(session.init or {})
    user_id_raw = init.get("user_id")
    if user_id_raw is None:
        return "I cannot prepare an assignment without an authenticated session."

    try:
        uid = UUID(str(user_id_raw))
    except (ValueError, AttributeError, TypeError):
        return "Invalid user identity in session."

    db = _db()
    try:
        user = _get_user(db, uid)
        if user is None or not user.is_active:
            return "Your session is no longer valid. Please log in again."

        enforce_dispatcher(user)

        payload = AssignmentPrepare(
            incident_id=args.incident_id,
            responder_id=args.responder_id,
            resource_id=args.resource_id,
        )

        result = assignments.prepare_assignment_endpoint(
            payload=payload,
            db=db,
            current_user=user,
        )

        assignment_id = result.get("id")
        status = result.get("status")
        score = result.get("score")
        reasons = result.get("reasons", [])

        from .actions import OpenAssignmentReview
        session.dispatch(OpenAssignmentReview(
            assignment_id=str(assignment_id),
            incident_id=str(args.incident_id),
            responder_id=str(args.responder_id),
            resource_id=str(args.resource_id) if args.resource_id else None,
            score=score,
            reasons=reasons,
        ))

        reason_text = "; ".join(reasons) if reasons else "standard matching"
        return (
            f"Assignment prepared for incident {args.incident_id}. "
            f"Proposed responder: {args.responder_id}. "
            f"Status: {status}. Score: {score}. "
            f"Reasons: {reason_text}. "
            f"It is ready for your review and approval — I will not approve it automatically."
        )
    except HTTPException as exc:
        return f"Could not prepare assignment: {exc.detail}"
    except SafetyError as exc:
        return f"Not authorized: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"Could not prepare assignment: {exc}"
    finally:
        db.close()


# ---------------------------------------------------------------- H. get_dashboard_summary

async def get_dashboard_summary(
    brain_self: Any,
    args: GetDashboardSummaryArgs,
) -> str:
    """Retrieve actual dashboard statistics."""
    session = brain_self.session
    init = dict(session.init or {})
    user_id_raw = init.get("user_id")
    if user_id_raw is None:
        return "I cannot retrieve the dashboard without an authenticated session."

    try:
        uid = UUID(str(user_id_raw))
    except (ValueError, AttributeError, TypeError):
        return "Invalid user identity in session."

    db = _db()
    try:
        user = _get_user(db, uid)
        if user is None or not user.is_active:
            return "Your session is no longer valid. Please log in again."

        result = dashboard.dashboard_summary(
            db=db,
            current_user=user,
        )

        return (
            f"Dashboard summary: {result.total_incidents} total incidents. "
            f"By category: {result.by_category}. "
            f"By severity: {result.by_severity}. "
            f"By status: {result.by_status}. "
            f"Unverified: {result.unverified_count}. "
            f"Proposed assignments: {result.proposed_assignments}. "
            f"Available resources: {result.available_resources}."
        )
    except HTTPException as exc:
        return f"Dashboard lookup failed: {exc.detail}"
    except SafetyError as exc:
        return f"Not authorized: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"Dashboard lookup failed: {exc}"
    finally:
        db.close()
