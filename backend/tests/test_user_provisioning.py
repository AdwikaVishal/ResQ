import pytest

from app.core.security import verify_password
from app.models import AuditLog, Responder, User, UserRole
from app.services.user_provisioning import (
    DuplicateEmailError,
    InvalidProvisioningRoleError,
    provision_privileged_user,
)
from scripts.provision_account import build_parser


def test_provision_dispatcher_hashes_password_and_records_audit(db):
    password = "Strong-Dispatcher-Password"
    user = provision_privileged_user(
        db,
        email="new-dispatcher@resq.local",
        password=password,
        role="DISPATCHER",
        provisioned_by="test-operator",
    )

    assert user.role == UserRole.DISPATCHER
    assert user.password_hash != password
    assert verify_password(password, user.password_hash)

    event = db.query(AuditLog).filter(AuditLog.entity_id == user.id).one()
    assert event.action == "user.provision"
    assert event.entity_type == "user"
    assert event.user_id is None
    assert event.new_values == {
        "email": "new-dispatcher@resq.local",
        "role": "DISPATCHER",
        "provisioning_method": "cli",
        "provisioned_by": "test-operator",
    }
    assert "password" not in str(event.new_values).lower()
    assert user.password_hash not in str(event.new_values)


def test_provision_responder_creates_off_duty_profile(db):
    user = provision_privileged_user(
        db,
        email="new-responder@resq.local",
        password="Strong-Responder-Password",
        role="RESPONDER",
        provisioned_by="test-operator",
    )

    profile = db.query(Responder).filter(Responder.user_id == user.id).one()
    assert user.role == UserRole.RESPONDER
    assert profile.availability == "off_duty"
    assert profile.skills == []


def test_provision_rejects_duplicate_email(db, dispatcher_user):
    with pytest.raises(DuplicateEmailError):
        provision_privileged_user(
            db,
            email=dispatcher_user.email,
            password="Strong-Dispatcher-Password",
            role="DISPATCHER",
            provisioned_by="test-operator",
        )


@pytest.mark.parametrize("role", ["CITIZEN", "ADMIN", "", "UNKNOWN"])
def test_provision_rejects_invalid_role(db, role):
    with pytest.raises(InvalidProvisioningRoleError):
        provision_privileged_user(
            db,
            email="invalid-role@resq.local",
            password="Strong-Any-Password",
            role=role,
            provisioned_by="test-operator",
        )
    assert db.query(User).filter(User.email == "invalid-role@resq.local").count() == 0


def test_cli_requires_email_and_role_and_has_no_password_argument():
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args([])
    with pytest.raises(SystemExit):
        parser.parse_args(["--email", "person@resq.local", "--role", "DISPATCHER", "--password", "x"])
