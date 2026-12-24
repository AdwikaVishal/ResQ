"""Shared user creation and privileged CLI provisioning logic."""

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import AuditLog, Responder, User, UserRole


class DuplicateEmailError(ValueError):
    """Raised when an account already exists for the supplied email."""


class InvalidProvisioningRoleError(ValueError):
    """Raised when the requested account role is not provisionable by CLI."""


def create_user(
    db: Session,
    *,
    email: str,
    password: str,
    role: UserRole,
    full_name: str | None = None,
    phone: str | None = None,
    audit_metadata: Mapping[str, str] | None = None,
) -> User:
    """Create a user and optional audit event in one database transaction."""
    if db.scalar(select(User.id).where(User.email == email)) is not None:
        raise DuplicateEmailError("A user with this email already exists")

    user = User(
        email=email,
        password_hash=hash_password(password),
        role=role,
        full_name=full_name,
        phone=phone,
    )
    db.add(user)
    try:
        db.flush()
        if role == UserRole.RESPONDER:
            db.add(Responder(user_id=user.id, skills=[], availability="off_duty"))
        if audit_metadata is not None:
            db.add(
                AuditLog(
                    action="user.provision",
                    entity_type="user",
                    entity_id=user.id,
                    new_values={"email": email, "role": role.value, **dict(audit_metadata)},
                )
            )
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as exc:
        db.rollback()
        if db.scalar(select(User.id).where(User.email == email)) is not None:
            raise DuplicateEmailError("A user with this email already exists") from exc
        raise
    except Exception:
        db.rollback()
        raise


def provision_privileged_user(
    db: Session,
    *,
    email: str,
    password: str,
    role: str,
    provisioned_by: str,
) -> User:
    """Create a dispatcher or responder and record the CLI provisioning event."""
    normalized_role = role.strip().upper()
    if normalized_role not in {UserRole.DISPATCHER.value, UserRole.RESPONDER.value}:
        raise InvalidProvisioningRoleError("Role must be DISPATCHER or RESPONDER")
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters")
    if not email.strip():
        raise ValueError("Email is required")

    return create_user(
        db,
        email=email.strip(),
        password=password,
        role=UserRole(normalized_role),
        audit_metadata={"provisioning_method": "cli", "provisioned_by": provisioned_by},
    )
