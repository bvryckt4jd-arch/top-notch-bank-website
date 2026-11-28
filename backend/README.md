# TOP NOTCH PAY API

Pre-licensing merchant-processing foundation for TOP NOTCH PAY, company applicant: Top Notch Technologies Limited. Paystack is the priority provider.

## Implemented in this repository

- Admin-authenticated merchant record creation and manual activation (API keys are shown once; only SHA-256 hashes are stored).
- Merchant-authenticated payment-intent creation and retrieval.
- Per-merchant idempotency keys and NGN integer minor-unit amounts (kobo).
- Paystack hosted-checkout adapter and server-to-server verification primitive.
- Signed Paystack webhook validation and durable webhook inbox with duplicate suppression.
- Initial PostgreSQL schema and Alembic migration for merchants, payment intents, webhook inbox and append-only ledger lines.
- Health/readiness and admin processing-status endpoints.

## Critical launch boundary

This is not yet a live payment processor, not a Paystack partnership, and not permission to aggregate third-party merchants. Live checkout is gated by BOTH `PAYMENT_EXECUTION_ENABLED=true` and `PAYSTACK_ADAPTER_APPROVED=true`; both remain false. The webhook endpoint also refuses events unless the Paystack adapter has been explicitly configured. Do not turn these switches on until Paystack gives written approval for the platform/aggregator use case, CBN authorisation and the permitted funds-flow/settlement model are confirmed, production credentials are issued, and independent security/compliance sign-off is complete.

The current webhook endpoint only authenticates and stores events. It deliberately does not mark payments successful. A separate worker must verify each event's transaction against Paystack, apply strict amount/currency/reference/merchant matching, and only then post balanced ledger entries. This worker and reconciliation/settlement controls remain outstanding.

## Endpoints

- `GET /health`
- `GET /ready`
- `POST /admin/merchants` — requires `X-Admin-Key`; returns merchant API key once.
- `POST /admin/merchants/{merchant_id}/activate` — requires `X-Admin-Key`; manual KYB review must happen outside this API before activation.
- `GET /admin/processing-status` — requires `X-Admin-Key`.
- `POST /v1/payment-intents` — requires `X-Merchant-Key` and `Idempotency-Key`; pre-approval records intent only and returns no checkout URL.
- `GET /v1/payment-intents/{intent_id}` — requires `X-Merchant-Key`.
- `POST /webhooks/paystack` — signed event inbox only.

## Database setup

Set `DATABASE_URL` in the Render service environment, then run the migration from the `backend` directory:

```bash
alembic upgrade head
```

Do not run migrations until a PostgreSQL database has been provisioned and its backup/retention plan reviewed. The API returns 503 for database-backed endpoints until `DATABASE_URL` is configured.

## Render environment

Keep these values as shown until approvals:
- `APP_ENV=prelicensing`
- `PAYMENT_EXECUTION_ENABLED=false`
- `PAYSTACK_ADAPTER_APPROVED=false`
- `PAYSTACK_SECRET_KEY=` (empty)
- `ADMIN_API_KEY=` (generate a strong random value and store only in Render secrets)
- `DATABASE_URL=` (not provisioned yet)

Never paste secrets into chat or commit them to GitHub. Set secrets directly in Render.

## Paystack partnership application

Paystack's published support material explains standard Registered Business onboarding and required company records, but that standard merchant onboarding is not the same as platform/aggregator approval. Request a written commercial/compliance review for this exact model:
- Top Notch Technologies Limited is applying for a standalone PSSP authorisation and wants to provide payment gateway/technology services to independently onboarded downstream merchants.
- Ask whether Paystack will contract with Top Notch as a platform/PSSP, whether submerchant onboarding is supported for this use case, who is merchant of record, how settlement and refunds/disputes flow, whether split settlement is allowed, what reserves/rolling holds apply, and which licence/CBN documents Paystack requires before sandbox and production access.
- Do not onboard downstream merchants or collect their payments under an ordinary single-merchant account without written permission.

Official references:
- Paystack API: https://paystack.com/docs/api/
- Paystack webhooks: https://paystack.com/docs/payments/webhooks/
- Paystack Nigeria compliance: https://support.paystack.com/en/articles/2123970
- Paystack business activation: https://support.paystack.com/en/articles/6543554
- Paystack merchant terms: https://paystack.com/terms

## Outstanding before a credible production launch

- Paystack written platform/aggregator approval and executed agreement.
- CBN authorisation and current legal opinion on the exact funds flow.
- Production PostgreSQL, backups, restore tests, least-privilege access and monitoring.
- Worker/queue for verified webhook processing, retries, reconciliation, refunds and settlement.
- Balanced double-entry ledger posting with immutability controls and independent reconciliation.
- Merchant KYB/UBO verification, sanctions/PEP screening, risk limits, complaints, disputes and AML/CFT operations.
- Rate limiting, key rotation/revocation, audit trail, incident response, penetration test and privacy review.
- Provider certification and end-to-end test evidence.

No card PAN or CVV is stored. Use Paystack-hosted checkout/tokenisation only.
