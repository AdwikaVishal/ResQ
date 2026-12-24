# Administrative scripts

## Provision a dispatcher or responder account

Run the CLI from the backend directory. It requires an explicit email and
role, prompts twice for a password without echoing it, and records the
provisioning event in `audit_logs`.

```bash
cd backend
python -m scripts.provision_account --email operator@example.com --role DISPATCHER
```

Use `RESPONDER` for a responder account. The command does not accept a password
argument, create accounts automatically, or expose a public role-change route.
It uses the database configured by the backend environment, so select and
verify the intended database before running it.
