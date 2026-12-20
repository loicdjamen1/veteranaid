# VeteranAid architecture v2

| Field | Value |
| --- | --- |
| Version | v2.2, 2026-12-20 (section 1.1 overrides) |
| Status | **Design of record.** Supersedes `docs/architecture/hld.md` v0.5, `docs/architecture/dfd.drawio` and `docs/architecture/dfd/flows.md` (v1), which are kept unchanged for history |
| Scope | The full production design. Only the demo profile is ever deployed, from the same modules (section 6) |
| Owner | Enterprise architect (Claude); decisions by the founder, Loic Djamen |
| Method | TOGAF ADM, light pass (phases C and D, with E and F as tables) |
| Diagrams | `dfd-v2.drawio` (five pages) and `runtime-v2.drawio`, with SVG and PNG previews, built by `generator/` |
| Fictional | VeteranAid is a fictional company. All data is simulated and marked SAMPLE |

## Contents

1. [Change history](#1-change-history)
2. [Data flow diagrams](#2-data-flow-diagrams)
3. [Data entity catalog](#3-data-entity-catalog)
4. [Trust boundary crossings](#4-trust-boundary-crossings)
5. [High-level design](#5-high-level-design)
6. [Deployment profiles](#6-deployment-profiles)
7. [Architecture decisions](#7-architecture-decisions)
8. [Gaps and questions](#8-gaps-and-questions)
9. [Traceability](#9-traceability)
10. [Handover to the threat model](#10-handover-to-the-threat-model)

## 1. Change history

| Version | Date | Change | Why | Decisions |
| --- | --- | --- | --- | --- |
| v2.0 | 2026-12-17 | New file set in `docs/architecture/v2/`. v1 kept and marked superseded | The README described the approved stack and AI assistant; the design documents had to match | Architecture v2 approval, 2026-12-17 |
| v2.0 | 2026-12-17 | Container platform is Amazon EKS: namespace, node group and Pod Identity role per organization; default-deny NetworkPolicies | Separation visible in the platform | HD-9, ADR-42 (supersedes ADR-03), ADR-27, ADR-28 |
| v2.0 | 2026-12-17 | EKS platform guardrails: Kyverno, signed images, Secrets Store CSI Driver, AWS Load Balancer Controller, optional Argo CD | Stop unsafe pods before they start; no secrets in Git | HD-11 (pending ratification), ADR-29 to ADR-34 |
| v2.0 | 2026-12-17 | AI assistant in the design: chat service steps 7.1 to 7.10, one knowledge base per organization on S3 Vectors, one read-only tool, Bedrock in-Region in us-east-1. Build deferred | Useful answers without new leak paths | HD-10, ADR-15, ADR-39, ADR-40, ADR-43, ADR-44; decision of 2026-12-17 on own case status |
| v2.0 | 2026-12-17 | Asynchronous work through SQS queues per organization, routed by EventBridge | Retries and back-pressure; IDs only in messages | ADR-35, ADR-36 |
| v2.0 | 2026-12-17 | Automatic responder (Lambda) that can switch the chatbot off or disable a partner key | Response in seconds, even if the cluster is the problem | ADR-37 |
| v2.0 | 2026-12-17 | Security log copied by Firehose to a separate log-archive account with S3 Object Lock | An audit trail a compromised workload account cannot change | ADR-38 |
| v2.0 | 2026-12-17 | Live updates not adopted; no connection store | No requirement needs them | ADR-41 |
| v2.0 | 2026-12-17 | Network tiers made explicit: public, private, isolated; VPC endpoints for AWS APIs; NAT for allow-listed egress only | Data stores have no route to the internet | ADR-22 |
| v2.0 | 2026-12-17 | Chat transcripts kept 30 days; one term "organization"; US English | Founder decisions | Decisions log, 2026-12-17 |
| v2.0 | 2026-12-17 | New data flow diagram pages L2-AI, L2-UPLOAD and L2-LOG. v1 had level 1 only | The AI path, the upload pipeline and logging changed the most | - |
| v2.1 | 2026-12-20 | Chat session context: the last 10 turns of the current session, held in memory only. D9 chat history is write-only: the chat service never reads it back. Coding agents are in the threat model scope and never hold AWS or production credentials | Fewer stored-injection paths and less personal data per model call; agents are a delivery risk | Decisions log, 2026-12-20 |
| v2.2 | 2026-12-20 | Section 1.1 added: overrides O-1 to O-13 from the threat model decisions | Founder decisions after the independent threat model; the body is updated in the next version | Decisions log, 2026-12-20 |

### 1.1 Overrides from the threat model of 2026-12-20 (read before building)

The founder decided these on 2026-12-20 (`docs/decisions.md`; threat model `docs/security/2026-12-20_threat-model_v1.md`). **Where this document says otherwise, the decision below wins.** Added by the AI Security Engineer; the architect folds them into the sections, diagrams and ADRs in the next version (challenge log C42 to C62).

| # | Overrides | Decision | Requirement |
| --- | --- | --- | --- |
| O-1 | 5.2 component 7.0; ADR-40; HD-2 | Chat service runs **once per organization** (namespace, node group, role) | SR-26 |
| O-2 | 2.1 step 7.6; I-17; ADR-40 | **No case-status tool in the chat pipeline.** The website shows a status card from the organization API; the model never receives case data; the chat service holds no token an organization API accepts | SR-27 |
| O-3 | ADR-44; Q-01 | In-Region Bedrock in us-east-1 through the **`bedrock-mantle`** private endpoint, SigV4 only, no Bedrock API keys, stateless; Guardrails **Classic** tier; SCP over both Bedrock endpoints. Q-01 closes after the founder's console check | SR-24 |
| O-4 | 5.2 components 6.0 and 9.0; HD-2; SR-25 | Malware scanner and email sender run **once per organization**. HD-2 (shared services) now covers only the edge and router | SR-35 |
| O-5 | HD-3; component 2.0 | Internal tokens signed with an **asymmetric AWS KMS key (ES256)** that never leaves KMS; per-organization audience; pinned algorithm | SR-33 |
| O-6 | 5.1 runtime view; ADR-42 | Auth service runs alone on its own node group **`identity`** | SR-33 |
| O-7 | ADR-05; ADR-12 | Application database users sign in with **RDS IAM authentication**; only the RDS-managed master password exists | SR-41 |
| O-8 | ADR-33; HD-11 | **Argo CD not adopted** in release one; deploys from GitHub Actions on `main` with the founder's approval | SR-38 |
| O-9 | ADR-25 | GitHub OIDC trust only for `main` and the `demo` environment; pull-request workflows get no AWS role | SR-38 |
| O-10 | ADR-07 (CloudFront) | No caching on API paths; `Cache-Control: no-store` on every API response | SR-34 |
| O-11 | L2-UPLOAD F07 | Scan verdict is an object tag only the scanner role can set; only clean files get links | SR-36 |
| O-12 | HLD 7.1 (local profile) | Local stand-ins, same control: the auth container generates its ES256 key pair in memory at start-up (never in `.env` or a file); per-organization database users with passwords from `.env` (Postgres containers can't do IAM sign-in); `clamav-maryland` and `clamav-virginia` containers (separation never differs by profile) | SR-18, SR-33, SR-35, SR-41 |
| O-13 | Project instructions; README | No agent acts in an AWS console tab | SR-39 |

## 2. Data flow diagrams

Notation: external entities are white rectangles, processes are grey rounded rectangles, data stores are open-ended boxes, and trust boundaries are red dashed outlines. Every flow is labeled "data (classification), protocol". Classifications: Public, Internal, Confidential, Restricted. The full flow list, with IDs, is in [`flows-v2.md`](flows-v2.md).

| Page | What it shows | Image |
| --- | --- | --- |
| L0 | Context. Bedrock is its own external entity in the AI zone (TB5); the log archive is its own account (TB6) | [L0](dfd/l0.png) |
| L1 | Every process and store: chat service 7.0, chat counters D8, chat history D9 (in each organization's database), knowledge bases D17 and D18, queues D15 and D16. No live-update service or connection store (ADR-41) | [L1](dfd/l1.png) |
| L2-AI | The AI assistant step by step, each step mapped to the OWASP Top 10 for LLM Applications, plus knowledge-base ingestion | [L2-AI](dfd/l2-ai.png) |
| L2-UPLOAD | Upload pipeline: accept, quarantine, event, queue, scan, clean, store, download | [L2-UPLOAD](dfd/l2-upload.png) |
| L2-LOG | Security logging, detection, archive and automatic response | [L2-LOG](dfd/l2-log.png) |

![Level 0 data flow diagram](dfd/l0.png)

### 2.1 L2-AI steps and the risks they address

| Step | What our code does | OWASP LLM risk addressed | Requirement |
| --- | --- | --- | --- |
| 7.1 Check token | Reads organization and veteran ID from the signed token only; rejects anything else | LLM08 vector and embedding weaknesses (wrong-organization retrieval), LLM02 sensitive information disclosure | SR-5, SR-19 |
| 7.2 Kill switch and cap | Stops at once if the kill switch is on; refuses the 21st message of the day | LLM10 unbounded consumption | SR-15, NFR-31, NFR-25 |
| 7.3 Redact | Removes names, IDs, email addresses, SSN-like and VA-number-like strings and document text | LLM02 sensitive information disclosure | SR-6, NFR-24 |
| 7.4 Input screen | Our injection screen, then Bedrock Guardrails on the prompt. Flagged messages go to 7.9 | LLM01 prompt injection | SR-6, SR-22 |
| 7.5 Retrieve | Queries only the knowledge base of the organization in the token, with an `org` filter set by our code | LLM08 vector and embedding weaknesses, LLM04 data and model poisoning (only reviewed content is indexed) | SR-19, SR-23 |
| 7.6 Tool call | `get_my_case_status()` has no parameters; our code calls the organization's API with the veteran's own token, read scope only | LLM06 excessive agency | SR-20, SR-1 |
| 7.7 Model call | In-Region call through a VPC endpoint. The system prompt holds no secrets or access rules. Context is the current session's last 10 redacted turns only; D9 is never read back | LLM07 system prompt leakage, LLM03 supply chain (approved model ARN only) | SR-24, ADR-44 |
| 7.8 Output check | Bedrock Guardrails on the answer, then our output filter. Plain text only | LLM05 improper output handling, LLM09 misinformation | SR-21, SR-6 |
| 7.9 Refuse or hand off | Fixed reply or caseworker handoff; the chat text is not passed on | LLM09 misinformation | SR-6, FR-17 |
| 7.10 Record | Redacted exchange to D9 through the organization's API; a security event to D10 without chat text | LLM02 sensitive information disclosure | SR-8, NFR-12, NFR-11 |
| 14.0 Ingestion | Only guidance approved by the organization's program manager is chunked, embedded and tagged with `org` | LLM04 data and model poisoning | SR-23 |

**A model refusal is never counted as a control.** Every step above runs in our code and has a test in `docs/security/test-plan.md`.

## 3. Data entity catalog

Every store has one owner, a classification, an organization key (how it is kept to one organization) and a retention period. Retention values not yet agreed are marked **Question** and listed in section 8.

| Store | Holds | Owner | Classification | Organization key | Retention | Location |
| --- | --- | --- | --- | --- | --- | --- |
| D1 identity DB | Veteran and partner logins (Argon2 hashes), roles, organization, staff mappings, partner key hashes | Founder | Confidential | `org` column on every user and partner | Life of the account, then the case retention (FR-23) | RDS identity |
| D2 org_maryland DB | Profiles, eligibility, cases, claim status, notes, referrals, intake queue, award periods | Maryland program manager | Restricted | Separate database, user and KMS key | 3 years after the award's final financial report (FR-23) | RDS org_maryland |
| D3 org_virginia DB | Same as D2, for Virginia | Virginia program manager | Restricted | Separate database, user and KMS key | Same as D2 | RDS org_virginia |
| D4 quarantine | Unscanned uploads | Program manager of the organization | Restricted | Organization's bucket, prefix `quarantine/`, organization's key | Until scanned (5 minutes, NFR-29); rejected files deleted | S3, one bucket per organization |
| D5 clean file store | Cleaned, re-encoded documents | Program manager of the organization | Restricted | Organization's bucket and key | Same as the case (FR-23) | S3, one bucket per organization |
| D8 chat counters | Random user ID and daily message count | Security engineer | Internal | Random ID only; no organization data | 2 days | Chat service cache |
| D8b chat session context | The last 10 turns of the current chat session, redacted | Security engineer | Confidential | Bound to the signed-in session, which carries one organization | In memory only; gone when the session ends or after 15 minutes idle. Never written to disk, never read back from D9 | Chat service memory |
| D9 chat history | Redacted chat exchanges | Security engineer (only reader) | Confidential | Inside D2 or D3, written through that organization's API | **30 days** (FR-17, decision 2026-12-17) | Organization database |
| D10 security log | JSON events: IDs, role, organization, event, reason, request data. No veteran data, no chat text | Security engineer | Internal | `org` field on each event | 12 months (NFR-33) | CloudWatch Logs |
| D11 / D12 audit tables | Who viewed or changed which record, and when (FR-29, FR-30) | Program manager of the organization | Confidential | Inside D2 or D3 | **Question Q-03** (proposed: same as the case) | Organization database |
| D13 / D14 backups | Encrypted copies of D2, D3 and the file stores | Program manager of the organization | Restricted | One backup vault and key per organization | **Question Q-04** (proposed: 35 days in production, 1 day in demo) | AWS Backup |
| D15 / D16 queues | Scan and email jobs: object or event IDs only | Founder (platform) | Internal | One queue set per organization, organization's key | **Question Q-05** (proposed: 4 days; dead-letter queue 14 days) | SQS |
| D17 / D18 knowledge bases | Chunks and vectors of reviewed guidance; no veteran data | Program manager of the organization | Internal | One knowledge base, index and key per organization; `org` metadata | **Question Q-06** (proposed: until the guidance is replaced) | Bedrock Knowledge Bases on S3 Vectors |
| D19 / D20 guidance sources | Approved guidance documents | Program manager of the organization | Internal | Organization's source bucket | **Question Q-06** (proposed: versioned; old versions 90 days) | S3 |
| D21 log archive | Copy of D10 | Security engineer | Internal | `org` field on each event | 12 months, Object Lock (NFR-33) | S3 in the log-archive account |
| C1 chat configuration | System prompt, guardrail settings, allow-list, model ARN | Security engineer | Internal | Shared; holds no organization data | Version history in Git | Repository and AWS configuration |

Not stored: Bedrock model invocation logs with prompt or answer text (SR-24); live-update connections (ADR-41); SSNs (C34, open).

## 4. Trust boundary crossings

| Boundary | Crossing | Data (classification) | Flows | Control | Requirement |
| --- | --- | --- | --- | --- | --- |
| TB1 to TB2 | Browsers and partner systems to the edge | Requests, uploads, chat (Restricted) | L1-F01 to F03 | TLS, AWS WAF, rate limits | SR-2, SR-7, NFR-32, NFR-35 |
| TB1 to Cognito | Staff sign-in | Credentials and MFA (Confidential) | L1-F04 | Cognito with MFA required | SR-3, NFR-18 |
| TB2 to TB3 | Edge to auth service, chat service and static sites | Session, signed token (Internal) | L1-F06, F08, F11 | Internal TLS; network policy | SR-4 |
| TB3 to TB4-MD or TB4-VA | Edge forwards a request with a signed token | Request + token (Restricted) | L1-F09, F10 | The organization API checks the signature and that the token's organization is its own | SR-5, FR-03 |
| TB3 to TB4 | Chat tool reads own case status | Status fields (Confidential) | L1-F14, F19; L2-AI-F09 | Veteran's own token, read scope only; SR-1 check in the API | SR-20, SR-1 |
| TB3 to TB4 | **Knowledge-base retrieval** | Query and passages (Internal) | L1-F15, F20; L2-AI-F07 | Knowledge base chosen from the token by our code; `org` filter | SR-19 |
| Into TB4 | **Knowledge-base ingestion** | Approved guidance, chunks and vectors (Internal) | L2-AI-F20, F21 | Program manager approval; write access for the pipeline only; personal-data scan | SR-23 |
| TB4 to TB3 | Queues to shared scanner and email sender | IDs only (Internal) | L1-F16, F17, F25, F26 | Consumer uses the role of the job's organization | SR-25 |
| TB3 to TB4 | Scanner reads and verdicts files | File bytes (Restricted) | L1-F18, F27; L2-UPLOAD-F06 | Organization role; nothing stored by the scanner | SR-1, SR-25 |
| TB3 to TB5 | **Model call** | Redacted prompt, passages and status (Confidential) | L0-F08; L1-F22; L2-AI-F11 | Redaction, injection screen, guardrails, VPC endpoint, in-Region only, approved model ARN | SR-6, SR-21, SR-24 |
| TB3 to TB6 | Security log delivery | Events (Internal) | L1-F31; L2-LOG-F05 | Cross-account role; Object Lock | SR-12 |
| TB3 to SES | Email | Fixed text and address (Confidential) | L1-F28 | Fixed templates; no case content | SR-14, NFR-09 |
| TB3 to internet | NAT egress | Signature and key downloads (Public) | Runtime view | Allow-list | ADR-22 |
| TB4-MD to TB4-VA | **None** | - | - | No flow, role, key, queue, index or backup is shared | SR-5 |

## 5. High-level design

### 5.1 Runtime view

![Runtime view](runtime-v2.png)

Source: [`runtime-v2.drawio`](runtime-v2.drawio).

| Tier or account | What runs there | Route to the internet |
| --- | --- | --- |
| Public subnets | Application Load Balancer with WAF; NAT gateway | Inbound HTTPS to the ALB only |
| Private subnets | EKS node groups `shared`, `maryland`, `virginia`; VPC endpoints | Outbound through NAT, allow-listed (ClamAV signatures, Cognito public keys) |
| Isolated subnets | RDS identity, org_maryland, org_virginia | **None** |
| Regional services (endpoints) | S3, SQS, KMS, Secrets Manager, ECR, CloudWatch, GuardDuty, Security Hub, EventBridge, Lambda, Firehose | Reached only through VPC endpoints from the cluster |
| AI zone (TB5) | Bedrock model and Guardrails, knowledge bases | Reached through a VPC endpoint, in us-east-1 only |
| Management account | AWS Organizations, SCPs (us-east-1 only), budgets, AI budget | - |
| Log-archive account (TB6) | S3 with Object Lock | - |

### 5.2 Component catalog

| # | Component | Runs on | Responsibility | Holds credentials for | Requirements served |
| --- | --- | --- | --- | --- | --- |
| 1.0 | Edge gateway | CloudFront, ALB, WAF, router in namespace `shared` | TLS, WAF, rate limits, routing by the token's organization | TLS certificates only | FR-02, NFR-01, NFR-32, NFR-35, SR-5, SR-7 |
| 2.0 | Auth service | Namespace `shared` | Veteran and partner sign-in, sessions, lockout, account recovery, staff mapping from Cognito, partner registration, signed 5-minute tokens | D1; token-signing key | FR-04, FR-05, FR-06, FR-19, FR-20, FR-28, FR-35, FR-37, FR-38, NFR-07, NFR-08, NFR-14, NFR-15, NFR-18, NFR-19, SR-2, SR-3, SR-7, SR-10 |
| 3.0 | Website | CloudFront with a private S3 origin | Veteran pages, privacy notice, times shown in America/New_York | None | FR-25, FR-31, NFR-26, NFR-27, NFR-30, NFR-34 |
| 4.0 | Admin portal | CloudFront with a private S3 origin; separate domain | Staff pages; Cognito sign-in; staff admin account lookup | None | FR-20, FR-21, FR-32, NFR-26, NFR-34, SR-3, SR-11 |
| 5.1 / 5.2 | Organization APIs | Namespaces `maryland`, `virginia` | All record logic; SR-1 checks; deny by default; uploads; reports; retention; audit | Own database user, bucket, queue and key; auth public key | FR-01, FR-02, FR-03, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-13, FR-18, FR-21, FR-22, FR-23, FR-26, FR-27, FR-28, FR-29, FR-30, FR-34, NFR-04, NFR-05, NFR-06, NFR-10, NFR-11, NFR-16, NFR-20, NFR-38, NFR-41, SR-1, SR-4, SR-5, SR-7, SR-12 |
| 5.1a | Upload accept | Inside 5.1 / 5.2 | Type by content, size limits, random ID, quarantine | Own bucket | FR-14, NFR-28, SR-1 |
| 5.3 | File cleaner | Inside 5.1 / 5.2 | Re-encode images, strip metadata, flatten or reject PDFs | Own bucket | FR-14, NFR-21, SR-1 |
| 6.0 | Malware scanner | Namespace `shared` | ClamAV scan of jobs from the organization's queue; stores nothing | Role of the job's organization | NFR-23, NFR-29, SR-1, SR-25 |
| 7.0 | Chat service (steps 7.1 to 7.10) | Namespace `shared` | Section 2.1. Built later (HD-10) | Pod Identity role for Bedrock and knowledge-base retrieval; no database credentials | FR-17, NFR-24, NFR-25, NFR-31, SR-6, SR-15, SR-17, SR-19, SR-20, SR-21, SR-22, SR-24 |
| 8.1 / 8.2 | Download origins | Separate domain per organization | Serve files as attachments with signed, short-lived links | Read-only access to own file store | FR-15, NFR-22, SR-1 |
| 9.0 | Email sender | Namespace `shared` | Fixed-template, contentless emails from the organization's queue | SES permission | FR-06, FR-16, NFR-09, SR-14 |
| 10.0 | Log collector | Namespace `shared` | Sanitize and write one JSON line per event | Log group write | FR-24, FR-33, NFR-12, NFR-13, SR-8 |
| 11.0 | Alerting | CloudWatch | Rules D01 to D13 | - | FR-36, NFR-42, SR-15 |
| 12.0 | Responder | AWS Lambda | Kill switch on; disable a partner key; log every action | Two settings only | SR-15, NFR-25 |
| 13.0 | Event router | Amazon EventBridge | Upload events to scan queues; findings and alarms to the responder | - | SR-1, SR-15 |
| 14.0 | Knowledge-base ingestion | Bedrock Knowledge Bases job per organization | Chunk, embed and tag approved guidance | Read own guidance source; write own index | SR-23 |
| 15.0 | Log delivery | Amazon Data Firehose | Copy D10 to the log archive | Cross-account write | SR-12, NFR-33 |
| P | Platform | Terraform modules, EKS, CI | Encryption, backups, tags, budgets, profiles, signed images, fake data only | CI uses GitHub OIDC only | NFR-02, NFR-03, NFR-17, NFR-36, NFR-37, NFR-39, NFR-40, NFR-43, NFR-44, NFR-45, NFR-46, SR-9, SR-13, SR-16, SR-18 |

### 5.3 Interfaces added in v2

The v1 interface catalog (I-01 to I-12, `docs/architecture/hld.md` section 6.2) still applies. New interfaces:

| # | From | To | Data | Protocol | Authentication |
| --- | --- | --- | --- | --- | --- |
| I-13 | S3 quarantine prefix | EventBridge | Object created (ID) | S3 event | AWS service |
| I-14 | EventBridge | Organization scan queue | Scan job (ID) | SQS | Queue policy |
| I-15 | 6.0, 9.0 | Organization queues | Jobs (IDs) | SQS | Pod Identity role of the job's organization |
| I-16 | 7.0 | Knowledge base of the token's organization | Query, `org` filter / passages | Bedrock agent runtime via VPC endpoint | Chat service Pod Identity role |
| I-17 | 7.0 | Organization API, `GET /veteran/case-status` | Status fields | HTTPS (internal) | Veteran's own token, read scope |
| I-18 | EventBridge | 12.0 Responder | Finding or alarm | Lambda invoke | AWS service |
| I-19 | 12.0 | Chat kill switch setting; 2.0 partner key status | Setting change | AWS API; HTTPS (internal) | Responder role |
| I-20 | D10 | 15.0, then log archive | Events | Subscription filter; cross-account delivery | Firehose role |

## 6. Deployment profiles

Production and demo are built from the same Terraform modules and Helm charts. Only the settings below differ.

| Setting | Production | Demo | Why demo differs | Risk accepted |
| --- | --- | --- | --- | --- |
| Availability Zones | 2 | 1 | Cost | No availability target in demo (NFR-01 applies to production) |
| NAT gateways | 1 per AZ | 1 | Cost | Egress stops if the one NAT fails; no data risk |
| EKS nodes | 2 per node group | 1 small node per node group | Cost | A node failure stops that organization's service during the demo |
| Replicas per service | At least 2 | 1 | Cost | Same as above |
| RDS instances | Multi-AZ, production sizes | Single-AZ, smallest size | Cost | No failover; restore takes longer |
| Backup retention (D13, D14) | 35 days (Q-04) | 1 day | Demo data is SAMPLE and rebuilt each time | Cannot restore older demo data; it is fake |
| Log retention (D10) | 12 months | 12 months, archive included | Same | None |
| Budgets | Production estimate | $25 a month cap (AS-57) | Cost control | Demo stops if the cap is reached |
| Domain names | Production names | Demo names | Separation of URLs | None |
| Alarms | All D01 to D13 | All D01 to D13 | Same | None |
| Bedrock | Built later (HD-10) | Built later (HD-10) | Same | None |

**Identical in both, by construction** (security settings are constants inside the modules, never variables):
- sign-in rules, staff MFA, deny-by-default permission table;
- per-organization namespace, node group, role, database, bucket, queue, knowledge base and key;
- default-deny NetworkPolicies, Kyverno policies, signed images;
- TLS, WAF rules, encryption at rest with customer-managed keys;
- upload quarantine and scan;
- chat steps 7.1 to 7.10;
- JSON security log, audit tables, log archive with Object Lock;
- no long-lived credentials; secrets only in Secrets Manager.

Showcase and local profiles are unchanged from v1 (`docs/architecture/hld.md` section 7.3). Cost estimates per profile are in the same section.

## 7. Architecture decisions

Full records: [`docs/architecture/adr.md`](../adr.md). Replaced decisions are marked "Superseded by ADR-xx" and never deleted.

| ADR | Decision | Status |
| --- | --- | --- |
| ADR-01 | AWS, us-east-1 | Agreed |
| ADR-02 | AWS Organizations: management and workload accounts; v2 adds the log-archive account (ADR-38) | Proposed (HD-6) |
| ADR-03 | Amazon ECS on AWS Fargate | **Superseded by ADR-42** |
| ADR-04 | Amazon ECR | Proposed (HD-4) |
| ADR-05 | Amazon RDS for PostgreSQL, one instance per organization plus identity | Proposed (HD-4); layout agreed |
| ADR-06 | Amazon S3, one bucket per organization | Proposed (HD-4) |
| ADR-07 | CloudFront with a private S3 bucket for static sites | Agreed (HD-7) |
| ADR-08 | Application Load Balancer | Proposed (HD-4) |
| ADR-09 | AWS WAF | Proposed (HD-4) |
| ADR-10 | AWS Certificate Manager | Proposed (HD-4) |
| ADR-11 | AWS KMS, one key per organization | Proposed (HD-4) |
| ADR-12 | Secrets Manager plus EKS Pod Identity roles | Proposed (HD-4); no long-lived keys agreed |
| ADR-13 | Amazon Cognito staff user pool | Agreed |
| ADR-14 | Own auth service for veterans and partners | Agreed |
| ADR-15 | Amazon Bedrock with Guardrails as an extra layer | Agreed; build deferred (HD-10) |
| ADR-16 | Amazon SES | Proposed (HD-4) |
| ADR-17 | ClamAV | Agreed; shared use proposed |
| ADR-18 | CloudWatch Logs and alarms | Proposed (HD-4) |
| ADR-19 | AWS CloudTrail | Proposed |
| ADR-20 | GuardDuty, Security Hub, AWS Config | Proposed |
| ADR-21 | AWS Backup, one vault per organization | Proposed (HD-4) |
| ADR-22 | VPC: private subnets, NAT gateway, VPC endpoints | Proposed (HD-4) |
| ADR-23 | Budgets, spend limit and AI budget | Agreed |
| ADR-24 | Terraform | Agreed |
| ADR-25 | GitHub Actions with OIDC to AWS | Proposed |
| ADR-26 | Docker Compose for the local profile | Agreed |
| ADR-27 | Kubernetes NetworkPolicies, default deny | Agreed |
| ADR-28 | EKS Pod Identity | Agreed |
| ADR-29 to ADR-34 | Helm, Kyverno, Secrets Store CSI Driver, AWS Load Balancer Controller, Argo CD (optional), cosign | Proposed (HD-11, EKS platform guardrails) |
| ADR-35 | Amazon SQS, queues per organization | Agreed |
| ADR-36 | Amazon EventBridge | Agreed |
| ADR-37 | AWS Lambda, responder only | Agreed |
| ADR-38 | Firehose to a log-archive account (streaming decision: no Kinesis Data Streams) | Agreed |
| ADR-39 | Bedrock Knowledge Bases, one per organization | Agreed |
| ADR-40 | Chat orchestration in our own code | Agreed |
| ADR-41 | Live updates not adopted | Agreed |
| ADR-42 | **Amazon EKS** (container platform; supersedes ADR-03) | Agreed (HD-9) |
| ADR-43 | **Amazon S3 Vectors** (vector store) | Agreed |
| ADR-44 | **Model and region:** in-Region inference in us-east-1, no cross-region profile | Agreed; model ID to confirm (Q-01) |

Design decisions HD-1 to HD-11 are in `docs/architecture/hld.md` section 11. HD-1 to HD-6 and HD-11 are pending ratification; HD-7 to HD-10 are agreed.

## 8. Gaps and questions

| # | Question | Recommendation | Owner | Blocks |
| --- | --- | --- | --- | --- |
| Q-01 | **Data residency:** do the chosen chat model and the embeddings model run in us-east-1 without cross-region inference? | Before the chatbot is built, confirm in the Bedrock console and the AWS model list that the chosen Claude model has in-Region support in US East (N. Virginia), and that Amazon Titan Text Embeddings V2 runs on-demand in us-east-1. If not, bring the choice back to the founder; do not enable a cross-region profile by default (ADR-44, SR-24) | Founder, with the architect | Chatbot build |
| Q-02 | **When is the chatbot built?** | Later, as decided (HD-10, confirmed 2026-12-17): after login, roles and organization separation | Founder | - |
| Q-03 | Audit table (D11, D12) retention | Same as the case (FR-23), so the audit trail outlives the record it describes | Founder | FR-29, FR-30 |
| Q-04 | Backup retention (D13, D14) in production | 35 days | Founder | NFR-02, NFR-39 |
| Q-05 | Queue message retention (D15, D16) | 4 days; dead-letter queue 14 days | Founder | SR-25 |
| Q-06 | Knowledge-base content and source retention (D17 to D20) | Keep until replaced; old source versions 90 days | Founder | SR-23 |
| Q-07 | SSN storage (C34) and HMIS sharing (C35) | Unchanged from v1: no SSN; HMIS as an external system with its own requirements | Founder | Profile and referral stories |
| Q-08 | Ratify HD-1 to HD-6 and HD-11 (EKS platform guardrails) | Agree | Founder | Build tickets |

| Gap | From v1 to v2 | Work package |
| --- | --- | --- |
| G10 | EKS cluster module, Helm charts, Kyverno policies, kind test in CI | VAID-100, VAID-101, VAID-102 |
| G11 | Queues, EventBridge rules and the Lambda responder | New tasks under VAID-25 |
| G12 | Log-archive account, Firehose and Object Lock | New task under VAID-25 |
| G13 | Knowledge bases, ingestion job and AI test suite | Under VAID-31 (chatbot epic), when the build starts |

## 9. Traceability

Generated by `generator/trace.py`. Every functional requirement (FR), non-functional requirement (NFR), security requirement (SR), design decision (HD) and architecture decision (ADR) must appear on at least one v2 artifact. The table lists where each is found.

<!-- TRACE:BEGIN -->
Checked: FR 38, NFR 46, SR 25, HD 11, ADR 44. Missing: 0.

| ID | Found in |
| --- | --- |
| FR-01 | High-level design; Deployment profiles |
| FR-02 | High-level design; Gaps and questions |
| FR-03 | Trust boundary crossings; High-level design |
| FR-04 | High-level design |
| FR-05 | High-level design |
| FR-06 | High-level design |
| FR-07 | High-level design |
| FR-08 | High-level design |
| FR-09 | Trust boundary crossings; High-level design |
| FR-10 | High-level design |
| FR-11 | Data flow diagrams; High-level design |
| FR-12 | Data flow diagrams; High-level design |
| FR-13 | High-level design |
| FR-14 | High-level design |
| FR-15 | High-level design |
| FR-16 | High-level design |
| FR-17 | Data flow diagrams; Data entity catalog; High-level design |
| FR-18 | Trust boundary crossings; High-level design |
| FR-19 | High-level design |
| FR-20 | High-level design |
| FR-21 | High-level design |
| FR-22 | High-level design |
| FR-23 | Data entity catalog; High-level design; Gaps and questions |
| FR-24 | Data flow diagrams; High-level design |
| FR-25 | Data flow diagrams; High-level design |
| FR-26 | High-level design |
| FR-27 | High-level design |
| FR-28 | High-level design |
| FR-29 | Data entity catalog; High-level design; Gaps and questions |
| FR-30 | Data entity catalog; High-level design; Gaps and questions |
| FR-31 | Data flow diagrams; High-level design |
| FR-32 | Trust boundary crossings; High-level design |
| FR-33 | Data entity catalog; High-level design |
| FR-34 | High-level design |
| FR-35 | Trust boundary crossings; High-level design |
| FR-36 | High-level design |
| FR-37 | High-level design |
| FR-38 | High-level design |
| NFR-01 | High-level design; Deployment profiles |
| NFR-02 | High-level design; Gaps and questions |
| NFR-03 | High-level design |
| NFR-04 | High-level design |
| NFR-05 | High-level design |
| NFR-06 | High-level design |
| NFR-07 | High-level design |
| NFR-08 | High-level design |
| NFR-09 | Trust boundary crossings; High-level design |
| NFR-10 | High-level design |
| NFR-11 | Data flow diagrams; High-level design |
| NFR-12 | Data flow diagrams; High-level design |
| NFR-13 | High-level design |
| NFR-14 | High-level design |
| NFR-15 | High-level design |
| NFR-16 | High-level design |
| NFR-17 | High-level design |
| NFR-18 | Trust boundary crossings; High-level design |
| NFR-19 | High-level design |
| NFR-20 | High-level design |
| NFR-21 | High-level design |
| NFR-22 | High-level design |
| NFR-23 | High-level design |
| NFR-24 | Data flow diagrams; High-level design |
| NFR-25 | Data flow diagrams; High-level design |
| NFR-26 | High-level design |
| NFR-27 | High-level design |
| NFR-28 | High-level design |
| NFR-29 | Data entity catalog; High-level design |
| NFR-30 | High-level design |
| NFR-31 | Data flow diagrams; High-level design |
| NFR-32 | Trust boundary crossings; High-level design |
| NFR-33 | Data entity catalog; High-level design |
| NFR-34 | High-level design |
| NFR-35 | Trust boundary crossings; High-level design |
| NFR-36 | High-level design |
| NFR-37 | High-level design |
| NFR-38 | High-level design |
| NFR-39 | High-level design; Gaps and questions |
| NFR-40 | High-level design |
| NFR-41 | High-level design |
| NFR-42 | High-level design |
| NFR-43 | High-level design |
| NFR-44 | High-level design |
| NFR-45 | High-level design |
| NFR-46 | High-level design |
| SR-1 | Data flow diagrams; Trust boundary crossings; High-level design; flows-v2.md and diagrams |
| SR-2 | Trust boundary crossings; High-level design |
| SR-3 | Trust boundary crossings; High-level design |
| SR-4 | Trust boundary crossings; High-level design |
| SR-5 | Data flow diagrams; Trust boundary crossings; High-level design; flows-v2.md and diagrams |
| SR-6 | Data flow diagrams; Trust boundary crossings; High-level design |
| SR-7 | Trust boundary crossings; High-level design |
| SR-8 | Data flow diagrams; High-level design |
| SR-9 | High-level design |
| SR-10 | High-level design |
| SR-11 | High-level design |
| SR-12 | Trust boundary crossings; High-level design |
| SR-13 | High-level design |
| SR-14 | Trust boundary crossings; High-level design |
| SR-15 | Data flow diagrams; High-level design |
| SR-16 | High-level design |
| SR-17 | High-level design |
| SR-18 | High-level design |
| SR-19 | Data flow diagrams; Trust boundary crossings; High-level design |
| SR-20 | Data flow diagrams; Trust boundary crossings; High-level design |
| SR-21 | Data flow diagrams; Trust boundary crossings; High-level design |
| SR-22 | Data flow diagrams; High-level design |
| SR-23 | Data flow diagrams; Trust boundary crossings; High-level design; Gaps and questions |
| SR-24 | Data flow diagrams; Data entity catalog; Trust boundary crossings; High-level design; Gaps and questions |
| SR-25 | Trust boundary crossings; High-level design; Gaps and questions |
| HD-1 | Architecture decisions; Gaps and questions |
| HD-2 | Architecture decisions; Gaps and questions |
| HD-3 | Architecture decisions; Gaps and questions |
| HD-4 | Architecture decisions |
| HD-5 | Architecture decisions; Gaps and questions |
| HD-6 | Architecture decisions; Gaps and questions |
| HD-7 | Architecture decisions |
| HD-8 | Architecture decisions |
| HD-9 | Change history; Architecture decisions |
| HD-10 | Change history; High-level design; Deployment profiles; Architecture decisions; Gaps and questions; flows-v2.md and diagrams |
| HD-11 | Change history; Architecture decisions; Gaps and questions |
| ADR-01 | Architecture decisions |
| ADR-02 | Architecture decisions |
| ADR-03 | Change history; Architecture decisions |
| ADR-04 | Architecture decisions |
| ADR-05 | Architecture decisions |
| ADR-06 | Architecture decisions |
| ADR-07 | Architecture decisions |
| ADR-08 | Architecture decisions |
| ADR-09 | Architecture decisions |
| ADR-10 | Architecture decisions |
| ADR-11 | Architecture decisions |
| ADR-12 | Architecture decisions |
| ADR-13 | Architecture decisions |
| ADR-14 | Architecture decisions |
| ADR-15 | Change history; Architecture decisions |
| ADR-16 | Architecture decisions |
| ADR-17 | Architecture decisions |
| ADR-18 | Architecture decisions |
| ADR-19 | Architecture decisions |
| ADR-20 | Architecture decisions |
| ADR-21 | Architecture decisions |
| ADR-22 | Change history; Trust boundary crossings; Architecture decisions |
| ADR-23 | Architecture decisions |
| ADR-24 | Architecture decisions |
| ADR-25 | Architecture decisions |
| ADR-26 | Architecture decisions |
| ADR-27 | Change history; Architecture decisions |
| ADR-28 | Change history; Architecture decisions |
| ADR-29 | Change history; Architecture decisions |
| ADR-30 | Change history; Architecture decisions |
| ADR-31 | Change history; Architecture decisions |
| ADR-32 | Change history; Architecture decisions |
| ADR-33 | Change history; Architecture decisions |
| ADR-34 | Change history; Architecture decisions |
| ADR-35 | Change history; Architecture decisions |
| ADR-36 | Change history; Architecture decisions |
| ADR-37 | Change history; Architecture decisions |
| ADR-38 | Change history; Architecture decisions |
| ADR-39 | Change history; Architecture decisions |
| ADR-40 | Change history; Architecture decisions |
| ADR-41 | Change history; Data flow diagrams; Data entity catalog; Architecture decisions; flows-v2.md and diagrams |
| ADR-42 | Change history; Architecture decisions |
| ADR-43 | Change history; Architecture decisions |
| ADR-44 | Change history; Data flow diagrams; Architecture decisions; Gaps and questions |
<!-- TRACE:END -->

## 10. Handover to the threat model

For the AI Security Engineer (Prompt 05), AI path first:

1. **L2-AI, steps 7.1 to 7.10 and ingestion 14.0:** direct and indirect prompt injection (through the question and through knowledge-base content), cross-organization retrieval, tool misuse, system prompt leakage, output handling, cost exhaustion. Frameworks: OWASP LLM Top 10, OWASP agentic AI threats, MITRE ATLAS.
2. **TB3 to TB5 model call and Q-01:** data residency and the approved model ARN.
3. **Knowledge-base ingestion (TB4):** poisoned or unapproved guidance; personal data entering the index.
4. **TB3 to TB4 crossings:** signed tokens, the chat tool's token, the shared scanner and email sender using organization roles (SR-25).
5. **EKS platform:** namespaces, node groups, Pod Identity, NetworkPolicies, Kyverno, image signing. Framework: MITRE ATT&CK for containers and cloud.
6. **Logging and response:** log-archive integrity, the responder's narrow role, alert coverage D01 to D13.
7. **Unchanged v1 areas:** access and routing, partner API, uploads (now with queues).

The v1 threat model (`docs/security/threat-model.md`) covers the v1 design and must be redone on this architecture.
