# TOP NOTCH PAY API

This folder is the API service for TOP NOTCH PAY. It is separate from the existing static marketing website.

## Current state

Pre-licensing build. Payment execution is disabled. No real provider credentials, CBN licence, merchant funds, approved settlement account or live payment capability are configured.

## Initial provider adapter

A Paystack API adapter has been added for hosted checkout initialization, server-to-server transaction verification and HMAC-SHA512 webhook signature verification.

**Important:** This is an integration code scaffold, not an active Paystack partnership. Paystack's merchant/platform terms and written approval must confirm that the proposed PSSP/merchant-aggregation model is permitted. A normal merchant account must not be repurposed to process third-party merchants' transactions without express authorisation. The adapter is not exposed through a public payment endpoint yet.

Official API references:
- https://paystack.com/docs/api/
- https://paystack.com/docs/payments/webhooks/
- https://paystack.com/docs/payments/payment-channels/

Paystack documents NGN amounts in kobo (integer minor units), hosted checkout, transaction verification and signed webhooks. We verify server-to-server and do not trust browser redirects as proof of payment.

## Planned stack

- Python 3.12+
- FastAPI
- PostgreSQL for payment intents, merchant data, webhook inbox and immutable ledger
- SQLAlchemy/Alembic migrations
- Background worker for webhook delivery, reconciliation and settlement jobs
- Provider adapter layer

## Deployment

The initial Render service is a pre-licensing API shell only. Production payment processing requires a managed PostgreSQL database, worker/queue, monitoring, backups, secrets management, merchant authentication, idempotency, immutable double-entry ledger, webhook inbox/retry controls, reconciliation and operational approvals.

## Required secrets (set in Render Dashboard; never commit)

- `DATABASE_URL` (not yet provisioned)
- `PAYMENT_EXECUTION_ENABLED=false`
- `PAYSTACK_ADAPTER_APPROVED=false`
- `PAYSTACK_SECRET_KEY` (only after written provider approval and production onboarding)

## Provider selection and approval gates

Paystack is the first technical adapter candidate because its published docs support NGN payments and transaction verification. Flutterwave is a possible alternative/second adapter; its v4 API documents charges, transfers, refunds, settlements and webhooks: https://developer.flutterwave.com/v4/api

Before enabling either provider, obtain written confirmation that the commercial agreement permits Top Notch to act as a PSSP and process payments for downstream merchants, confirm the permitted funds flow and settlement model, complete KYB/underwriting, receive production credentials, configure signed webhooks, and pass end-to-end reconciliation and security tests.

## Safety rules

- Never store raw card PAN or CVV; use provider-hosted checkout/tokenisation.
- Never mark a transaction successful from a client redirect.
- Verify provider webhooks and transaction status server-to-server.
- Use integer minor currency units and immutable double-entry ledger entries.
- Keep all payment execution flags false until regulatory, partner and security launch gates are signed off.
