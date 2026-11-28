# TOP NOTCH PAY API

This folder is the planned API service for TOP NOTCH PAY. It is deliberately separate from the existing static marketing website.

## Current state

Pre-licensing scaffold only. Payment execution is disabled. No real provider credentials, bank settlement account, CBN licence, merchant funds or live payment capability are configured.

## Planned stack

- Python 3.12+
- FastAPI
- PostgreSQL
- SQLAlchemy/Alembic
- Background worker for webhooks and reconciliation
- Provider adapter layer

## Deployment

Deploy this directory as a separate Render web service with root directory `backend`, plus a managed PostgreSQL database and worker. Do not deploy with production secrets until access controls, database migrations, tests, TLS, monitoring and backups are configured.

## Required secrets (set in Render Dashboard; never commit)

- `DATABASE_URL`
- `APP_ENV`
- `PAYMENT_EXECUTION_ENABLED` (must remain `false` until regulatory launch approval)
- Provider-specific secret keys only after a signed partner agreement and production account approval.

## Provider integration status

No provider has been selected or authorised for this new TOP NOTCH PAY scope. The earlier Top Notch Bank project discussed Bankly, but that was a separate bank-partner model and is not automatically carried over. A provider adapter must not be enabled without an approved commercial agreement, production credentials and verified settlement flow.
