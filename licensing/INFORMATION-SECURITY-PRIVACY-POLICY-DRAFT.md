# TOP NOTCH PAY — Information Security and Privacy Policy (Draft)

**Owner:** Information Security Lead / Data Protection Officer (appointments pending)  
**Approval:** Board approval pending  
**Status:** Draft for independent security and Nigerian privacy counsel review.

## 1. Security principles

Protect confidentiality, integrity, availability and traceability of merchant, customer, transaction and corporate data. Apply least privilege, secure-by-default design, separation of duties, encryption, monitoring and documented change control.

## 2. Identity and access

- Unique named accounts; no shared administrator accounts.
- MFA for all privileged and production access.
- Role-based access and least privilege.
- Joiner/mover/leaver approval and prompt access revocation.
- Periodic access recertification.
- Dual approval for high-risk administrative actions, refunds and payout/settlement operations.
- Privileged activity logs retained and reviewed.

## 3. Data protection

Maintain a data inventory, processing purposes, lawful bases, retention schedule, data-subject request process, processor register and data-protection impact assessment. Apply the Nigeria Data Protection Act and NDPC requirements as advised by counsel. Execute data-processing agreements with vendors and define cross-border transfer safeguards before international processing.

## 4. Payment card data

Use acquiring partner-hosted checkout or tokenisation. Do not store, log or transmit raw card PAN or CVV in Top Notch systems. Determine PCI DSS scope with the acquiring partner and a qualified assessor; complete applicable SAQ/AOC or other evidence before card acceptance.

## 5. Encryption and secrets

Use TLS for all external and internal service connections. Encrypt sensitive data at rest. Store API keys, database credentials, signing secrets and encryption keys in managed secret storage with rotation and access logging. Never commit secrets to Git, tickets or chat. Redact credentials and sensitive personal/payment data from logs.

## 6. Secure development

Use peer review, dependency scanning, secret scanning, SAST/DAST where appropriate, pinned dependencies, protected branches, environment separation, migration review and signed release approvals. Keep production data out of development/test environments unless irreversibly anonymised.

## 7. Vulnerability and incident management

Maintain an asset inventory and vulnerability register. Define severity-based remediation SLAs. Have a documented incident plan covering detection, triage, containment, evidence preservation, recovery, legal/regulatory/customer notifications and post-incident review. Test the plan at least annually and after major system changes.

## 8. Resilience

Maintain encrypted backups, tested restoration, recovery objectives approved by the board, infrastructure redundancy appropriate to risk, monitoring and service-provider outage procedures. Conduct disaster-recovery exercises and retain evidence.

## 9. Vendor and outsourcing risk

Perform due diligence on cloud, acquiring, identity verification, sanctions screening, analytics, messaging and support vendors. Assess security, data location, subcontractors, breach notification, audit rights, exit assistance, business continuity and regulator access. Obtain required CBN approvals/no-objections before outsourcing or material partnerships where required.

## 10. Privacy and security incident reporting

Escalate suspected personal-data breaches and security incidents immediately to the incident lead and DPO. Determine statutory and contractual notification obligations with counsel and notify regulators/data subjects within applicable deadlines.

## 11. Pre-production launch gates

No live card/payment data until access controls, logging, monitoring, vulnerability assessment, independent penetration testing, PCI scope, data-protection review, backup restoration and incident response are tested and approved.
