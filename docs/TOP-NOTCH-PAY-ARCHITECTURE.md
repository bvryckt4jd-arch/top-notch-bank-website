# TOP NOTCH PAY — Production Architecture

Legal entity: Top Notch Technologies Limited  
Initial market: Nigeria  
Brand: TOP NOTCH PAY  
Status: Pre-licensing build; payment execution disabled until regulatory and partner gates are met.

## Product scope

TOP NOTCH PAY is planned as a merchant payment gateway and, subject to the final CBN licence category, may later expand into switching and processing. The first release is designed around merchant checkout, payment links, transaction status, refunds, webhooks, reconciliation and merchant settlements.

## Regulatory boundary

The platform must not:
- accept customer funds into an unlicensed Top Notch-controlled pool account;
- issue stored value or customer wallets unless separately authorised;
- represent a pending, simulated or provider-unverified payment as successful;
- initiate settlement or payout without a licensed bank/settlement partner and approved operational procedures;
- process live transactions before the required CBN authorisation and partner certifications are in force.

The public website may explain the proposed service but must not imply that Top Notch is already licensed.

## Logical services

1. Merchant portal — onboarding status, API credentials, checkout configuration, transaction reports, refunds and settlement statements.
2. API gateway — versioned REST API, request validation, merchant authentication, rate limits and idempotency.
3. Payment orchestration — provider routing, payment-intent lifecycle and provider-specific adapters.
4. Webhook service — signature verification, replay protection, event delivery and retry queue.
5. Ledger — immutable, double-entry journal; all amounts stored as integer minor units; no floating-point money.
6. Reconciliation — compare internal records with provider/bank settlement reports and flag breaks.
7. Risk and compliance — merchant due diligence, transaction monitoring, sanctions/PEP screening through approved vendors, case management and audit trail.
8. Admin console — least-privilege access, dual control for sensitive operations, maker-checker approvals and immutable admin audit logs.
9. Reporting — fees, refunds, chargebacks, settlements, operational and regulatory reporting.

## Core payment lifecycle

created -> requires_customer_action -> processing -> succeeded | failed | cancelled | expired

A provider callback is not trusted until its signature, timestamp, event identity and transaction reference have been verified. Duplicate callbacks must be harmless. A payment is marked succeeded only after authoritative provider verification, not because a browser redirects to a success page.

## Ledger principles

- Double-entry postings must balance for every journal.
- Posted journal entries are immutable; corrections use compensating entries.
- Use integer minor units and explicit ISO currency codes.
- Separate customer/merchant payable, provider clearing, fees, refunds, chargebacks and settlement accounts.
- Every posting carries a unique source reference and idempotency key.
- Never expose an editable admin balance or allow manual balance inflation.

## Security baseline

- TLS everywhere; secrets stored only in managed secret storage.
- Never store raw card PAN or CVV. Use hosted fields/tokenisation from a PCI-compliant acquiring partner.
- Verify webhook signatures and prevent replay.
- Enforce MFA for privileged operators, role-based access and dual approval for payouts/refunds above policy thresholds.
- Encrypt sensitive personal data at rest and restrict access by purpose.
- Centralised logs must redact secrets, credentials, PAN and sensitive identity data.
- Independent penetration testing, vulnerability management, backups and disaster-recovery exercises before production.

## Initial deployment topology

- Web frontend and merchant portal.
- Stateless API service.
- Background worker for webhook delivery, reconciliation and settlement jobs.
- Managed PostgreSQL for transactional records.
- Redis-compatible queue/cache where required.
- Object storage for statements and compliance evidence.
- Separate production and non-production environments with separate credentials and databases.

## Provider adapter contract

Each provider adapter must implement:
- create payment/checkout session;
- verify transaction server-to-server;
- parse and authenticate webhook;
- initiate refund where permitted;
- fetch settlement/reconciliation data where available.

A provider is not enabled merely by adding API keys. Legal agreement, permitted use case, production credentials, webhook configuration, settlement account approval, certification and end-to-end testing are required.

## Launch gates

1. Confirm CBN licence category and written regulatory advice.
2. Confirm Top Notch Technologies Limited's CAC status, objects/MEMART, share capital and corporate records meet the selected category.
3. Complete governance, AML/CFT, KYC/KYB, risk, complaints, dispute, privacy, information-security, business-continuity and incident-response policies.
4. Obtain required CBN approval/licence and any scheme/acquirer certifications.
5. Sign participating-bank, acquiring/technical-provider and merchant agreements as applicable.
6. Complete independent security assessment, reconciliation testing, disaster-recovery testing and operational readiness review.
7. Enable live payment execution only after all launch gates are signed off.
