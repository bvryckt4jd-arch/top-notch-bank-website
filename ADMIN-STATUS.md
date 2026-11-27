# Top Notch Bank admin console status

The admin console shell is available at /admin.html after deployment.

## Current status
- UI shell only; it is not an authenticated private admin application.
- No real balances, customer data, API calls, payment initiation, or withdrawals are enabled.
- All financial values are shown as unavailable rather than fabricated.
- The page is marked noindex, but this is not access control.

## Required before production
1. Obtain partner approval and a signed agreement covering the exact products.
2. Obtain production API documentation and credentials through the partner's secure channel.
3. Implement a server-side backend; never expose partner secrets in browser JavaScript.
4. Add secure administrator authentication, MFA, role permissions and session controls.
5. Implement a double-entry ledger, idempotent payment processing, signed webhook verification, audit logs and reconciliation.
6. Distinguish partner-held customer liabilities from Top Notch Technologies Limited's own available funds.
7. Complete security, compliance and partner certification before handling real customer funds.

Do not use this static page to collect BVN, NIN, passwords, OTPs, API secrets or other sensitive data.