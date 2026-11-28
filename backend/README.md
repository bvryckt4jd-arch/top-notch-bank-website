# TOP NOTCH PAY API

Paystack-first pre-licensing merchant-processing foundation for Top Notch Technologies Limited.

## Implemented

- Admin-authenticated merchant records and manual KYB activation.
- One-time merchant API key display; only SHA-256 key hashes are stored.
- Paystack Connect adapter for sub-merchant account creation and connected-account hosted checkout.
- Connect account linkage/status/setup URL stored per merchant.
- Merchant-authenticated payment intents, NGN minor units (kobo), idempotency, and retrieval.
- Signed Paystack webhook verification and durable deduplicated webhook inbox.
- PostgreSQL schema and Alembic migrations for merchants, Connect links, intents, webhooks and ledger lines.

## Mandatory safety gates

All three switches remain false:
- `PAYMENT_EXECUTION_ENABLED=false`
- `PAYSTACK_ADAPTER_APPROVED=false`
- `PAYSTACK_CONNECT_APPROVED=false`

Connect account creation is locked until written Paystack approval. Checkout additionally requires all three gates and a linked Connect sub-merchant. A merchant's normal Paystack account must not be used to process other merchants' transactions without written approval.

Paystack Connect documentation describes standard and express onboarding models, differing KYC/risk responsibilities, sub-merchant account creation and connected-account checkout via the `X-Connect-Account` header. Confirm that Connect is currently offered to Top Notch in Nigeria, this use case is accepted, and the documented endpoints are available to your account before activating. Documentation access is not proof of production entitlement.

## API

- `GET /health`, `GET /ready`
- `POST /admin/merchants` (X-Admin-Key): create pending merchant; returns API key once.
- `POST /admin/merchants/{id}/activate` (X-Admin-Key): only after external KYB approval.
- `POST /admin/merchants/{id}/paystack-connect` (X-Admin-Key): locked unless adapter and Connect approval flags are true. Requires explicit split type, platform share and risk-bearer selection.
- `POST /v1/payment-intents` (X-Merchant-Key + Idempotency-Key): pre-approval stores intent only, never creates checkout.
- `GET /v1/payment-intents/{id}` (X-Merchant-Key).
- `POST /webhooks/paystack`: validates signature and stores event; it does not mark a payment successful.
- `GET /admin/processing-status` (X-Admin-Key).

## Database

Set Render `DATABASE_URL`, then from `backend/` run `alembic upgrade head`. Migration 0001 creates core records; 0002 adds Paystack Connect account linkage. Do not run until a persistent database, backups, retention, access controls and restore process are selected. Current Render deployment has no database attached.

## Paystack partnership request

Request written platform/Connect review through Paystack Contact Sales: https://paystack.com/contact. Ask specifically about Paystack Connect availability and production eligibility for a Nigeria-based PSSP applicant, sub-merchant onboarding, standard vs express model, risk-bearing, KYC delegation, platform pricing, settlement, split controls, reserves, refunds/chargebacks, webhook and reconciliation requirements, and regulatory prerequisites. The Paystack Service Partner Program is for development/design/marketing services and is not payment-platform approval.

Official references:
- Paystack Contact: https://paystack.com/contact
- Paystack Nigeria compliance: https://support.paystack.com/en/articles/2123970
- Paystack Merchant Terms: https://paystack.com/terms
- Paystack API: https://paystack.com/docs/api/
- Paystack Connect docs currently surfaced at: https://pilot-connect.d111ulzzlm5kvf.amplifyapp.com/payments/connect/ (confirm current account eligibility and production availability directly with Paystack).

## Still outstanding

- Written Paystack Connect/platform agreement and production eligibility.
- CBN authorisation and legal sign-off for the exact PSSP funds flow.
- Persistent PostgreSQL and backup/restore validation.
- Worker for server-to-server transaction verification, webhook retries, refunds, reconciliation and settlement.
- Balanced immutable double-entry ledger posting and independent reconciliation.
- Merchant KYB/UBO, AML/CFT, sanctions/PEP, fraud, disputes, complaints and risk operations.
- Security review, rate limits, key rotation/revocation, audit trail, monitoring and incident response.

Never store card PAN or CVV. Use hosted checkout/tokenisation. Never treat a browser redirect or webhook receipt alone as proof of payment.
