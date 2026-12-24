"""Provision a dispatcher or responder account from an interactive CLI."""

import argparse
import getpass
import sys

from app.db.session import SessionLocal
from app.services.user_provisioning import (
    DuplicateEmailError,
    InvalidProvisioningRoleError,
    provision_privileged_user,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a dispatcher or responder account (interactive password prompt)."
    )
    parser.add_argument("--email", required=True, help="Email address for the new account")
    parser.add_argument(
        "--role",
        required=True,
        choices=("DISPATCHER", "RESPONDER"),
        help="Privileged account role to create",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    password = getpass.getpass("New account password: ")
    confirmation = getpass.getpass("Confirm password: ")
    if password != confirmation:
        print("Passwords did not match.", file=sys.stderr)
        return 2
    if len(password) < 8:
        print("Password must contain at least 8 characters.", file=sys.stderr)
        return 2

    try:
        with SessionLocal() as db:
            user = provision_privileged_user(
                db,
                email=args.email,
                password=password,
                role=args.role,
                provisioned_by=getpass.getuser(),
            )
    except DuplicateEmailError:
        print("A user with this email already exists.", file=sys.stderr)
        return 1
    except (InvalidProvisioningRoleError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except Exception:
        # Database errors can include connection details; never echo them in a
        # terminal that may be recorded or shared.
        print("Account provisioning failed; check server-side logs.", file=sys.stderr)
        return 1

    print(f"Provisioned {user.role.value} account {user.email} (id {user.id}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
