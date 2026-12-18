# VeteranAid high-level design (HLD) v0.5

> **Superseded by architecture v2** (2026-12-17): see [`docs/architecture/v2/architecture-v2.md`](v2/architecture-v2.md). This file is kept unchanged for history.

| Field | Value |
| --- | --- |
| Date | 2026-12-17 |
| Status | **Draft for review (v0.5).** Design choices marked *pending ratification* wait for the founder |
| Project | Designed for production, built by me, deployed on demand for demonstration |
| Rule | **Design for production, deploy on demand.** One architecture and one codebase describe the full production system. Profiles differ only by configuration. Security never differs between profiles (AP-04, section 7.3) |
| Author | Enterprise Architect (Claude, skill togaf-enterprise-architect): Phase C (data, applications) and Phase D (technology), light pass |
| Inputs | Decision 2026-12-16 (AWS, Amazon Cognito for staff, Amazon Bedrock; PR #8), `docs/requirements/requirements-backlog.md` (v3.0, AWS edits in PR #8), `docs/requirements.md` v2.3, `docs/architecture/2026-12-01_requirements-review.md`, `docs/security/` v0.2, `docs/decisions.md`, CLAUDE.md, Jira epics VAID-25 to VAID-36 |
| Diagrams | `docs/architecture/dfd.drawio` (source: L0 and L1-A to L1-E), images in `docs/architecture/dfd/`, flow catalog in `docs/architecture/dfd/flows.md` |
| Next reviewer | AI Security Engineer (skill veteranaid-secure-design), in a fresh session: threat model v0.2 on these DFDs |
| Data | Fictional |

**Change history**

| Version | Date | Change |
| --- | --- | --- |
| v0.1 | 2026-12-16 | First draft (Azure target) |
| v0.2 | 2026-12-16 | Moved to AWS: Cognito for staff, Bedrock, SES, ECS on Fargate (decision 2026-12-16) |
| v0.3 | 2026-12-16 | Design for production, deploy on demand: one production architecture with four profiles (7.3); AP-04 security parity; local profile uses three Postgres containers and a Cognito staff pool; HD-7 static sites on CloudFront with private S3; HD-8 profiles; cost, tags, budget and teardown (7.4); demo plan and ADRs linked. Agreed items unchanged except where noted |
| v0.4 | 2026-12-17 | Compute moves from ECS on Fargate to **Amazon EKS** (HD-9, founder's request): node groups and namespaces per state, EKS Pod Identity, NetworkPolicies, Kyverno, Helm, signed images (HD-11); new `eks_cluster` module; costs updated. Bedrock and the chatbot LLM stay in the design; building the chatbot is deferred (HD-10). Only the demo profile is deployed |
| v0.5 | 2026-12-17 | The chatbot may read the signed-in veteran's own case status through one read-only tool that uses the veteran's own token (founder decision; AS-09, SP-08, 7.0, G4). Architecture v2 will draw it |

**Tailoring:** this is a small project (one product, one team, one decision owner), so the ADM is done as a light pass. Phases C and D are covered here. The gap list and roadmap (Phases E and F) are short, at the end.

## 1. Purpose, scope and release boundary

**In scope:** release one, as defined by the Must and Should stories in the requirements backlog:
- veteran website and login;
- admin portal;
- one state API per organization;
- intake, cases, claim status, documents;
- contentless email;
- the general-help chatbot;
- partner API;
- reporting;
- audit, logging and alerting;
- backups.

This HLD describes **one architecture: the production system** on AWS, the approved cloud (decision 2026-12-16). Production is fully designed and documented, but not run. The same design is deployed through four profiles that differ only by configuration (section 7.3):
- **production:** the full design (documented, not run);
- **demo:** the same Terraform modules in one AWS account at small sizes, created before a demo and destroyed after;
- **showcase:** the static front end and a recorded walkthrough, always on;
- **local:** a laptop, with Docker Compose.

Fake data only in every profile (NFR-40). Security never differs between profiles (AP-04).

**Out of scope:**
- VA system integration;
- SMS;
- a chatbot that reads case records, documents or notes (it may read the veteran's own case status only, decided 2026-12-17);
- data transfer between states;
- break-glass access;
- native apps;
- HMIS integration (open, C35).

## 2. Principles that apply

The 12 security principles in `docs/security/principles.md` (SP-01 to SP-12) are proposed and not yet agreed. This design follows them, and three of them shape it most:

| Principle | How it shapes this design |
| --- | --- |
| SP-01 Separation first | Each state has its own API process, database user, encryption key, file store, download origin and backups. No component holds both states' credentials. |
| SP-05 Defense in depth | A cross-state read needs four failures at once: the router, the token check in the state API, the database user grant, and the encryption key. |
| SP-08 AI is contained | The chatbot service holds no database credentials. It reads only the signed-in veteran's own case status, through the organization's API with the veteran's own token. Its safeguards run in our code. A kill switch turns it off without a deploy. |

Architecture principles added by this design (*pending ratification*):

| # | Name | Statement | Why |
| --- | --- | --- | --- |
| AP-01 | One state, one process | Any component that reads or writes veteran records serves exactly one organization. | One bug or break-in then reaches one state at most. This is the worst-day risk (R01, R19). |
| AP-02 | Stateless shared services only | A shared component may process both states' data only if it stores nothing, holds no database credentials, and logs no content. Examples: the malware scanner, the notification sender, the edge gateway. | Running two copies of every utility costs more and adds little, because a stateless service has nothing to leak at rest. The security engineer must agree this exception. |
| AP-03 | Identity decides the organization | The organization comes from a token signed by the auth service, never from the URL, a header the browser sets, or the request body. | Stops organization tampering (T04). |
| AP-04 | Security parity across profiles | Every profile runs the same security controls: authentication and MFA, authorization, customer separation, encryption, audit logging, least privilege and secrets handling. Security settings are fixed inside the modules and code, never per-profile variables. Profiles may change only sizes, counts, availability zones, backup retention, URLs and budgets. No "if demo: skip security" code. | A demo that is weaker than production proves nothing, and a skipped control tends to reach production later. |

## 3. Context (L0) and stakeholders

![DFD L0](dfd/l0.svg)

| Stakeholder | Concerns | Views they need |
| --- | --- | --- |
| Founder (decision owner) | The worst day, grants, cost, ratifying choices | L0, product choices, risks |
| Veterans | Privacy, ease on a phone or shared computer | (journeys, Phase B) |
| Caseworkers, program managers | Access only to their own state and work | L1-A, L1-B |
| Grant officers | Accurate per-state reports | Reporting (L1-A, FR-22) |
| AI Security Engineer | Trust boundaries, sensitive flows | All DFDs, section 8 |
| Claude Code (builders) | What to build, the interfaces, the tests | Sections 6, 7, 9 |

## 4. Business view (summary)

- **Capabilities:** intake, assignment, case management, eligibility recording, documents, claim tracking, referrals, reporting, support, and security operations.
- **Roles and their limits:** see the requirements backlog, section 1 (P-01 to P-07). Two duties stay separate:
  - program managers assign but can't read records;
  - caseworkers read but can't assign.
- **User journeys:** not drawn yet. Phase B is the next architecture step after this review.

## 5. Data view

### 5.1 Data stores (every store has one owner and a classification)

| Store | Holds | Owner | Classification | Retention | Location (target) |
| --- | --- | --- | --- | --- | --- |
| D1 identity DB | Veteran and partner logins (Argon2 hashes), roles, organization, staff mappings, partner key hashes | Founder (identity) | Confidential | Life of the account, plus retention | RDS for PostgreSQL, identity instance |
| D2 org_maryland DB | Profiles, eligibility results, cases, claim status, notes, referrals, intake queue, award periods, audit table (D11), chat transcripts (D9) | Maryland program manager | Restricted | FR-23: 3 years after the award period's final financial report; transcripts 30 days | RDS for PostgreSQL, Maryland instance |
| D3 org_virginia DB | Same as D2, for Virginia | Virginia program manager | Restricted | Same | RDS for PostgreSQL, Virginia instance |
| D4 / D4-VA quarantine | Unscanned uploads | State PM | Restricted | Until scanned (5 minutes target); rejected files deleted | Per-state S3 bucket, `quarantine/` prefix |
| D5 / D5-VA file store | Clean, re-encoded documents | State PM | Restricted | Same as the case | Per-state S3 bucket, state KMS key |
| D8 chat counters | Random user ID and message count per day | Security engineer | Internal | 2 days | Chatbot service cache |
| D10 security log | JSON events: IDs, role, organization, event, reason, request data. **No veteran data** | Security engineer | Internal | 12 months | CloudWatch Logs log group (shared; AP-02, FR-33) |
| D13 / D14 backups | Encrypted copies of D2 and D3 and the file stores | State PM | Restricted | Platform backup retention (35 days proposed) | Per-state AWS Backup vault, state KMS key |

**Open:**
- the SSN question (C34). The design assumes **no SSN is stored**;
- the VA file number is Restricted and masked to the last 4 digits on screen.

### 5.2 Data flows

There are 62 flows across 6 DFD pages, each with its data, classification and protocol, in `docs/architecture/dfd/flows.md`. Flows of Restricted data cross only these trust boundaries:
- the internet to the edge (TLS);
- the edge to a single state API;
- a state API to its own stores;
- a state API to the stateless scanner (file bytes, not stored);
- the chatbot service to the AI platform (redacted text only, over a private endpoint).

**No flow crosses between Maryland and Virginia.** L1-A, L1-B and L1-C show the separation line explicitly.

| Page | Topic |
| --- | --- |
| [L1-A](dfd/l1-a.svg) | Access and routing by organization |
| [L1-B](dfd/l1-b.svg) | Documents: upload, scan, download |
| [L1-C](dfd/l1-c.svg) | Chatbot: general help only |
| [L1-D](dfd/l1-d.svg) | Partner referrals |
| [L1-E](dfd/l1-e.svg) | Logging, audit, alerting, notifications, backups |

### 5.3 Data lifecycle

| Stage | Rule |
| --- | --- |
| Create | Only through a state API, after the SR-1 check; the organization is set from the token (AP-03) |
| Store | Per-state database and storage, encrypted with the state key |
| Share | Only to the veteran and their assigned caseworker. Aggregates go to program managers. Nothing goes to another state. HMIS is open (C35) |
| Archive | None in release one |
| Delete | A nightly retention job per state (FR-23); rejected uploads at once; transcripts after 30 days |

## 6. Application view

### 6.1 Components

| # | Component | Responsibility | Holds credentials for | Serves |
| --- | --- | --- | --- | --- |
| 1.0 | Edge gateway | TLS, WAF and rate limits, routing by organization (asks 2.0, then forwards to 5.1 or 5.2) | None (TLS certificate only) | Both states (stateless, AP-02) |
| 2.0 | Auth service | Veteran and partner sign-in, sessions, lockout, staff mapping from Amazon Cognito, issues short-lived internal tokens signed with its private key | D1 only; the token-signing private key | Both states (identity only) |
| 3.0 | Website | Static veteran pages, served by CloudFront from a private S3 bucket (HD-7) | None | Public |
| 4.0 | Admin portal | Static staff pages, served by CloudFront from a private S3 bucket (HD-7); separate domain; Cognito sign-in | None | Staff |
| 5.1 | Maryland API | All Maryland record logic; SR-1 checks; deny by default; uploads; reports; retention job | D2 (Maryland user), Maryland storage, Maryland key; the auth public key | **Maryland only** |
| 5.2 | Virginia API | Same image as 5.1, Virginia configuration | D3, Virginia storage and key | **Virginia only** |
| 5.3 | File cleaner | Re-encodes images, strips metadata, flattens or rejects PDFs. Runs inside 5.1 and 5.2 | Its state's storage | One state |
| 6.0 | Malware scanner | ClamAV; scans a stream; stores nothing | None | Both states (AP-02, *pending ratification*) |
| 7.0 | Chatbot service | Kill switch, daily cap, redaction, injection screen, output filter, handoff | The AI endpoint key; **no database credentials**; the veteran's own short-lived token for one read-only status call | Both states (own case status only) |
| 8.1 / 8.2 | Download origins | Serve files as attachments from a separate domain, using signed short-lived links | Read-only access to its state's file store | One state each |
| 9.0 | Notification sender | Sends fixed-text emails from template IDs; stores nothing | The email service key | Both states (AP-02) |
| 10.0 / 11.0 | Log collector, alerting | Sanitize JSON events, store them in D10, run rules D01 to D12 | The log workspace | Shared (no veteran data) |

**How a request reaches the right state (AP-03):**
1. The edge sends the session to 2.0.
2. 2.0 returns a short-lived signed token: user, role, organization, 5-minute expiry.
3. The edge forwards the request and token to the matching state API.
4. The state API checks the signature with the auth **public** key and rejects any token whose organization isn't its own. It returns "not found" and logs access_denied with reason wrong_org.

A routing bug alone can't expose the other state, because the state API holds neither the other state's credentials nor a valid token for it.

### 6.2 Interface catalog

| # | From | To | Data | Protocol | Authentication | Rate |
| --- | --- | --- | --- | --- | --- | --- |
| I-01 | Browser | Edge | All web traffic | HTTPS (TLS 1.2+) | Session cookie (HttpOnly, Secure, SameSite) | WAF and per-IP limits |
| I-02 | Partner system | Edge, `/partner/v1` | Referrals, status | HTTPS | API key (hash in D1) | 60 per minute per key (NFR-32) |
| I-03 | Staff browser | Amazon Cognito (staff user pool), then 2.0 | Sign-in, ID token | OIDC | Cognito, with MFA required | Cognito |
| I-04 | Edge | 2.0 | Session check, then token | HTTPS (internal) | Network policy, internal only | - |
| I-05 | Edge | 5.1 or 5.2 | Request plus signed token | HTTPS (internal) | Token signature, plus an organization match | - |
| I-06 | 5.x | Own DB | Records | Postgres over TLS | That state's DB user | - |
| I-07 | 5.x | 6.0 | File bytes | clamd stream (internal network) | Network policy | - |
| I-08 | 5.x | 9.0 | Template ID, address | HTTPS (internal) | Service identity | - |
| I-09 | 9.0 | Amazon SES | Fixed text, address | TLS API | EKS Pod Identity role | - |
| I-10 | 7.0 | Amazon Bedrock | Redacted text | HTTPS via VPC interface endpoint | EKS Pod Identity role (no API key in AWS) | 20 messages per veteran per day |
| I-11 | 7.0 | 5.x via the edge | Handoff flag, transcript | HTTPS (internal) | The veteran's token | - |
| I-12 | All | 10.0 | JSON events | stdout | - | - |

**The X-ORG and X-VET tests run against every route behind I-05 and I-11** (NFR-05, NFR-06). This catalog is the endpoint list that challenge C/M9 asked for.

## 7. Technology view

### 7.1 Local profile: Docker Compose (*pending ratification*, decides B6 / VAID-42)

The same services and security as production, on a laptop. It runs the same images and the same code paths.

| Service | Image or role | Network | Secrets (from `.env`) | Volumes |
| --- | --- | --- | --- | --- |
| `edge` | Reverse proxy with forward-auth and routing by header (Caddy proposed) | public, internal | Local TLS only | - |
| `auth` | FastAPI | internal | Identity DB user, token-signing private key | - |
| `api-maryland` | FastAPI (shared image, `ORG=maryland`) | internal | **Maryland DB user only**, auth public key | `uploads-md`, `quarantine-md` |
| `api-virginia` | FastAPI (`ORG=virginia`) | internal | **Virginia DB user only**, auth public key | `uploads-va`, `quarantine-va` |
| `files-maryland`, `files-virginia` | Download origins (separate ports, standing in for separate domains) | public via edge | Link-signing key per state | Read-only own store |
| `chat` | FastAPI | internal, plus outbound to Bedrock | Temporary AWS credentials from IAM Identity Center sign-in (never long-lived access keys), `BEDROCK_MODEL_ID`, `CHATBOT_ENABLED`, cap of 20 | - |
| `notify` | Small sender; a local mail catcher in development | internal | None locally (Amazon SES through an IAM role in AWS) | - |
| `web`, `admin` | Static files | public via edge (separate ports) | - | - |
| `clamav` | ClamAV daemon | internal | - | Signatures only |
| `db-identity`, `db-maryland`, `db-virginia` | **Three Postgres containers**, one per database, as in production (one RDS instance each). Each has its own user, password and volume, so no single database server holds both states (agreed 2026-12-16) | internal | Each container's own credentials only | `pgdata-identity`, `pgdata-md`, `pgdata-va` |

This replaces today's single `api` service and single `uploads` volume, which challenge C37 and must-fix B6 flagged.

**Kubernetes manifests locally:** CI also installs the Helm charts on a free local Kubernetes cluster (kind), so the manifests, NetworkPolicies and Kyverno policies are tested without AWS. Day-to-day development stays on Docker Compose.

**Staff sign-in locally:** a real Amazon Cognito staff user pool for the local profile (free tier), with MFA required. There is no mock login, so the sign-in code path is the same as production.

**Same control, different mechanism (agreed 2026-12-16):** these are the only local differences, and the control stays the same:

| Control | Production and demo | Local | Condition |
| --- | --- | --- | --- |
| Encryption at rest | AWS KMS (per-state keys) | Full-disk encryption on the laptop | Disk encryption must be on; fake data only |
| Secrets | AWS Secrets Manager plus EKS Pod Identity roles | `.env` (git-ignored, gitleaks), temporary AWS credentials | Never committed, logged or sent to a browser |
| Email | Amazon SES | A local mail catcher | Same fixed templates and the same template tests |

**Changes needed in repo files** (Claude Code, after ratification): `docker-compose.yml`, `.env.example` (split the secrets per state and set the chat cap to 20), and CLAUDE.md (stack and rule 4).

### 7.2 Production on AWS (*pending ratification*; documented, not run)

**Region and accounts (HD-6):**
- Region: **us-east-1 (N. Virginia)**. It's close to both states and has the widest Bedrock model choice.
- Accounts: **AWS Organizations** with a management account (billing, budgets and spend controls only) and one workload account for release one.
- Reason for the separate management account: an AI budget can block new Bedrock usage in linked accounts only from a management account.
- Per-state workload accounts would be the strongest separation. They're recorded as a later step, because they add networking and cost.

| Need | Choice | Why it fits | Alternatives | Risk |
| --- | --- | --- | --- | --- |
| Run containers (HD-9) | **Amazon EKS:** one cluster per AWS account, with managed node groups `shared`, `maryland` and `virginia`. Each state's pods run only in that state's namespace and on that state's nodes (taints and tolerations). Each workload has its own Kubernetes service account, mapped by **EKS Pod Identity** to an IAM role that reaches only its own state's database secret, KMS key and bucket. NetworkPolicies deny by default, so no Maryland pod can reach a Virginia service. The cluster API endpoint is private | The same container images as the local profile. Separation shows at three levels: namespace, node group and IAM role (AP-01, SP-05). Kubernetes is the platform most employers run | Amazon ECS on Fargate (v0.2 and v0.3; simpler); one shared node group (weaker) | More to operate (upgrades, add-ons). Keep the Kubernetes version in standard support, because extended support costs 6 times as much |
| Databases | Amazon RDS for PostgreSQL: **one instance per state, plus one for identity** | Separate instances give separate admins, KMS keys, backups and restores (SR-13); automated backups with point-in-time restore | One instance with three databases (cheaper, weaker separation) | Three instances cost more; confirm against AS-57 |
| Files | Amazon S3: **one bucket per state**, with `quarantine/` and `clean/` prefixes; Block Public Access on; SSE-KMS with the state key; short-lived presigned URLs for download | The S3 bucket domain is naturally a separate origin; bucket policies tie each bucket to one state's Pod Identity role | Amazon EFS (no signed links) | Presigned URL lifetime must stay short (5 minutes) |
| Malware scan | ClamAV container (as in Compose) | Same as the tested build; low cost | Amazon GuardDuty Malware Protection for S3 (managed, priced per GB scanned) | Signature updates must be monitored |
| Keys and secrets | AWS KMS: **one customer-managed key per state**, plus one shared; AWS Secrets Manager for database passwords and signing keys, mounted into pods by the Secrets Store CSI Driver (AWS provider); EKS Pod Identity roles (no access keys) | Per-state keys make the backup and restore boundary real | AWS-managed keys; plain Kubernetes Secrets | Key policies and rotation need a written process |
| Edge | Application Load Balancer created by the AWS Load Balancer Controller from a Kubernetes Ingress, with AWS WAF (managed rule groups and rate-based rules); TLS certificates from AWS Certificate Manager. It forwards to the in-cluster router (1.0), which picks the state API from the signed token | TLS, WAF and rate limits in front of the API | Amazon API Gateway | The ALB and WAF have fixed monthly costs while running |
| Static sites (HD-7) | The website and admin portal are served by **Amazon CloudFront from a private S3 bucket** (Origin Access Control; Block Public Access on). An AWS WAF web ACL sits on CloudFront. The ALB serves the API only and accepts traffic only from CloudFront | No containers just to serve files; one front door with one WAF; the bucket is never public | Static containers behind the ALB (v0.2) | CloudFront cache rules and security headers must be set in the module |
| Staff identity | Amazon Cognito: a **staff user pool** with MFA required and self-sign-up off; one pool per state is an option | One vendor; a leaver is disabled in one place (FR-19, FR-20) | Microsoft Entra ID (not chosen, 2026-12-16) | The founder's AWS root user also needs MFA (B1) |
| AI (build deferred, HD-10) | Amazon Bedrock is the chatbot LLM. The chatbot service (7.0) calls it through a VPC interface endpoint with its Pod Identity role. Amazon Bedrock Guardrails (prompt-attack and sensitive-information filters) are an extra layer. **In the design now; the chatbot is built later** | Bedrock doesn't store or log prompts and completions and doesn't use them for training | - | Guardrails are an extra layer, not the control; our redaction, output filter and cap stay |
| Email | Amazon SES, with a verified neutral sending domain | Inside the approved cloud; fixed text only | A third-party email API | SES starts in sandbox mode; leaving it needs an AWS request |
| Logs and alerts | Amazon CloudWatch Logs (D10, 12-month retention, KMS-encrypted), metric filters and alarms for D01 to D12; AWS CloudTrail for AWS API activity; security engineer role only | Native, low effort | Amazon Security Lake or a SIEM (more capability, more cost) | Retention set to 365 days (NFR-33) |
| Backups | AWS Backup: **one vault per state**, encrypted with that state's KMS key; RDS point-in-time restore | Per-state restore boundary (SR-13, NFR-39) | RDS snapshots only | The restore drill must run per state |
| Build and deploy | GitHub Actions builds, scans, makes an SBOM for and signs each image (cosign) into Amazon ECR, using GitHub OIDC with an IAM role (no stored AWS keys). Helm charts deploy the images to EKS. Argo CD (GitOps) is proposed (HD-11). The demo is deployed only with the founder's go | No long-lived deploy keys (SR-16); every deployed image is signed and scanned | `kubectl apply` by hand | Needs B1 and B2 first |
| EKS platform guardrails (HD-11, *pending ratification*) | Add-ons managed by Terraform: AWS Load Balancer Controller, EKS Pod Identity Agent, Secrets Store CSI Driver (AWS provider), **Kyverno** admission policies (only signed images from our ECR; no privileged pods; a state's pods only in its own namespace and node group; required labels), **Argo CD** (GitOps, optional), and Kubernetes **CronJobs** in each state namespace for retention and the stale-claim flag | Policy as code stops an unsafe pod before it starts; GitOps shows exactly what runs | Pod Security Standards alone; deploys from GitHub Actions only | Each add-on needs upgrades; keep the list short |
| Spend controls | An AWS spend limit on the workload account, an AWS AI budget that **blocks new Bedrock usage** at its cap (set from the management account), AWS Budgets alerts at 50%, 80% and 100%, and the 20-message cap in our code | Replaces Azure's credit-subscription spending limit; keeps project rule 4's "spending limit on" true | Budget alerts only (they don't stop spending) | Billing data can lag, so the in-code cap is the first line |

**Profiles:** production, demo, showcase and local (section 7.3). **Fake data in all four** (NFR-40). **Account-wide S3 Block Public Access is on in every AWS account.**

### 7.3 Deployment profiles (HD-8)

One set of Terraform modules and one codebase. Each profile is a configuration file (`infra/envs/<profile>.tfvars`; local uses Docker Compose with the same images).

| Profile | Purpose | Where and when | What changes (configuration only) | Why | Risk accepted (never security) |
| --- | --- | --- | --- | --- | --- |
| production | The full design | Documented, `terraform plan` only; **not run** | Nothing: the reference values (2 tasks per service across 2 AZs, backups 35 days, all alarms) | It's the design | None |
| demo | Live demonstration | One AWS workload account (HD-6), created by `make demo-up` before a demo and destroyed by `make demo-down` after; **only with the founder's go for that run** | 1 Availability Zone, 1 NAT gateway, 1 replica per service, one small node per node group, smallest instance sizes, backups kept 1 day, SES in sandbox (verified recipients only), Bedrock AI budget $5 | Cost: about $0.45 an hour instead of about $420 a month | Availability, RPO and RTO targets (NFR-01 to NFR-03) are not met. An AZ outage ends the demo; the fallback video covers it |
| showcase | Always-on public face | CloudFront flat-rate Free plan (WAF and DDoS included) with a private S3 bucket | Only the static site module: the website and admin pages show "Live demo offline" and link the recorded walkthrough. No backend, no data, no sign-in | Costs about $0 a month | No live functions; the video stands in for them |
| local | Building and testing | A laptop, Docker Compose, free | Containers in place of managed services (section 7.1) | Free and fast | Same control, different mechanism for encryption at rest, secrets and email (section 7.1) |

**Security controls that are identical in every profile that runs the app (local, demo, production):**
- sign-in rules (Argon2, lockout, sessions);
- staff MFA through Cognito;
- the permission table, deny by default;
- the per-state API, database, bucket, key and role;
- signed internal tokens;
- TLS;
- the upload quarantine and scan;
- the chatbot redaction, filter, cap and kill switch;
- the JSON security log and the audit trail;
- WAF rules;
- least-privilege EKS Pod Identity roles, per-state namespaces and node groups, and default-deny NetworkPolicies;
- secrets never in code.

Showcase runs none of the app, and keeps the same TLS, headers, WAF and private bucket as production's static sites.

**Terraform modules (built by Claude Code from Jira tasks):**

| Module | Contents | Used by |
| --- | --- | --- |
| `network` | VPC, subnets, NAT, VPC endpoints | production, demo |
| `edge` | ALB, AWS WAF (API), ACM certificates | production, demo |
| `static_site` | CloudFront, private S3 bucket, Origin Access Control, WAF, security headers | production, demo, showcase |
| `identity` | Cognito staff pool (MFA required), auth service | production, demo |
| `eks_cluster` (new) | The EKS cluster, node groups `shared`, `maryland` and `virginia`, the add-ons and Kyverno policies (HD-11); private API endpoint; control-plane audit logs to CloudWatch | production, demo |
| `state_stack` | **Used once per state:** that state's namespace, NetworkPolicies, service account and Pod Identity role, RDS instance, S3 bucket, KMS key and backup vault | production, demo |
| `chatbot` | Kubernetes deployment, Bedrock endpoint and guardrail, kill switch setting (built later, HD-10) | production, demo |
| `notify`, `scanner` | Kubernetes deployments for email (SES) and ClamAV | production, demo |
| `logging` | CloudWatch log groups, CloudTrail, metric filters and alarms D01 to D13 | production, demo |
| `security_baseline` | GuardDuty, Security Hub, AWS Config, account-wide S3 Block Public Access | production, demo, showcase |
| `cost_controls` | AWS Budgets alerts, spend limit, Bedrock AI budget | all AWS profiles |

**Rule for variables:** module variables may set sizes, counts, availability zones, backup retention, domain names and budgets. Security settings are constants inside the modules, so no tfvars file can switch one off. CI runs `terraform validate` and a policy scan on every profile; it never runs `apply`.

### 7.4 Cost, tags, budget and teardown

**Cost per profile** (estimates, us-east-1 on-demand, December 2026; check with the AWS Pricing Calculator before any run):

| Profile | Cost |
| --- | --- |
| production | About $420 a month if it ran (EKS control plane about $73, six worker nodes, four databases, NAT, ALB, WAF, security services). It is not run |
| demo | About $0.45 an hour while up (EKS control plane $0.10 an hour, three small nodes, small databases, NAT, ALB): about $2 for a 3–4 hour session, plus a few dollars for KMS keys waiting for deletion |
| showcase | About $0–1 a month (CloudFront flat-rate Free plan; S3 storage) |
| local | $0 |

**Budget (AS-57, agreed 2026-12-16):** $25 a month on the demo and showcase account, with:
- AWS Budgets alerts at 50%, 80% and 100%;
- an AWS spend limit;
- a Bedrock AI budget that blocks new usage at its cap (set from the management account, HD-6).

**Tags (NFR-45):** every resource carries `Project=veteranaid`, `Environment=<profile>`, `Org=maryland|virginia|shared`, `Owner=loic`, `DataClass=fake` and `ManagedBy=terraform`, set through Terraform `default_tags`.

**One-command teardown (NFR-46):** `make demo-down` runs `terraform destroy` with `demo.tfvars`, then a leftover check that lists every resource tagged `Environment=demo` and fails if any is still billable. KMS keys enter their 7-day deletion wait.

**Nothing is deployed or deleted without the founder's go for that run.** The bring-up, smoke test, live script and fallback are in `docs/demo/demo-plan.md`.

## 8. Security architecture

| Area | Design |
| --- | --- |
| Trust boundaries | TB1 Internet · TB2 Edge · TB3 App network (private) · TB4-MD and TB4-VA (per state; nothing crosses) · TB5 AI platform |
| Identity | Veterans and partners: 2.0 auth service (Argon2, lockout, one session). Staff: Amazon Cognito staff user pool with MFA required. Internal: short-lived tokens signed by 2.0 and checked by each state API (AP-03) |
| Authorization | Deny by default in each state API: permission table by role and action; assignment check for records (SR-1, SR-4) |
| Separation | Per-state process, database user, key, storage, download origin and backup (SR-5, SR-13) |
| Secrets | `.env` locally (git-ignored, gitleaks); AWS Secrets Manager, KMS and EKS Pod Identity roles in AWS. No secret reaches a browser or a log |
| Uploads | Quarantine, scan, clean, store, download from a separate origin as an attachment with nosniff (SR-1) |
| AI | Own case status only, through one read-only tool with the veteran's token; redaction and an injection screen before the model; output filter after it; cap of 20; kill switch (SR-6, SR-15) |
| Logging and audit | JSON events to D10 (no veteran data, security engineer only); per-state audit tables for record views (D11, D12); alerts D01 to D12 (SR-8, SR-12, SR-15) |
| Kubernetes | Per-state namespaces and node groups; EKS Pod Identity per service account; default-deny NetworkPolicies; Kyverno admission policies; private cluster endpoint; cluster admin only through an IAM Identity Center role; EKS audit logs in CloudWatch (HD-9, HD-11) |
| Delivery | Private repo, protected `main`, CI scans, SBOM, signed images, OIDC deploys (SR-16; must-fix B1 and B2) |
| Framework mapping | NIST CSF 2.0 (PR.AA, PR.DS, PR.PS, DE.CM, DE.AE, RS.MA, GV.SC); OWASP ASVS L2; OWASP API Top 10; OWASP LLM Top 10; NIST AI RMF; AWS Foundational Security Best Practices and the CIS AWS Foundations Benchmark for the account setup |

## 9. NFR mapping (main NFRs)

| NFR | Design element | Test |
| --- | --- | --- |
| NFR-01 availability 99.5% | EKS: at least 2 replicas per public service, node groups across 2 Availability Zones; RDS | CloudWatch Synthetics canaries |
| NFR-02/03 RPO 24 h, RTO 8 h | Postgres point-in-time restore; storage versioning; per-state restore runbook | Quarterly drill per state, then X-ORG |
| NFR-04 / NFR-41 capacity, p95 ≤ 1 s at 50 users | Stateless apps; connection pooling per state API | Load test in CI on Compose |
| NFR-05/06 no cross-org or cross-veteran reads | AP-01, AP-03, per-state DB users | X-ORG and X-VET across the interface catalog |
| NFR-07/08 sessions, lockout | 2.0 auth service | Integration tests with a clock jump |
| NFR-12/13 log content, injection | 10.0 collector sanitizes; libraries log IDs only | Log scan in CI |
| NFR-14 to NFR-20 security controls | Sections 6 and 8 | Per `docs/security/test-plan.md` |
| NFR-21 to NFR-23 uploads | Components 5.3, 6.0, 8.x | EICAR, metadata and header tests |
| NFR-24/25/31 chatbot | 7.0, with the cap in D8 and the spending limit | Redaction, injection and cap tests |
| NFR-26/27/30/34 accessibility, speed, reading level, browsers | Static front ends 3.0 and 4.0 | Automated checks |
| NFR-36 encryption at rest | Customer-managed keys per state | Configuration check |
| NFR-39 backups per state | D13, D14 | Backup inspection |
| NFR-43 hosting budget | `cost_controls` module; section 7.4 | Budget and alert configuration check |
| NFR-44 security parity across profiles (new) | AP-04; security constants in modules | Parity smoke test in local and demo; CI check that security code never reads the profile name |
| NFR-45 required tags (new) | Terraform `default_tags` | Policy scan on every plan |
| NFR-46 demo teardown leaves nothing billable (new) | `make demo-down` with the leftover check | Run after every demo |

## 10. Gaps and roadmap

| # | Gap (today → design) | Domain | Work package (Jira) |
| --- | --- | --- | --- |
| G1 | One `api` service with both states' secrets → one API per state behind the router | Application, technology | VAID-42 (B6) |
| G2 | Single `uploads` volume → per-state quarantine and stores, plus download origins | Data | E4 (VAID-29) |
| G3 | No auth service or internal token → 2.0 with signed short-lived tokens | Application | E1 (VAID-26), E8 (VAID-33) |
| G4 | Chatbot sources say "own case, 50 a day" → own case status only through a read-only tool (decided 2026-12-17), 20 a day, kill switch | Application | VAID-39, VAID-40 (B3, B4) |
| G5 | No CI or branch protection → CI scans, OIDC deploys | Technology | VAID-37, VAID-38 (B1, B2) |
| G6 | `docs/architecture.drawio` and the Confluence Architecture page show the old flows | Docs | Update after review |
| G7 | No user journeys | Business | Phase B, next |
| G8 | No Terraform modules or profile settings → modules and `production`, `demo`, `showcase` tfvars (7.3) | Technology | New tasks under VAID-25 |
| G9 | No demo tooling → `make demo-up`, `demo-smoke`, `demo-down` and the leftover check | Technology | New tasks under VAID-25 |
| G10 | No EKS cluster module or Helm charts → `eks_cluster` module, one Helm chart per service, Kyverno policies, kind test in CI | Technology | New tasks under VAID-25 |

**Order:**
1. B1, B2 (repo and CI);
2. G1 and G3 (per-state APIs, auth, token);
3. G2 (documents);
4. G4 (chatbot);
5. the rest by epic.

Separation foundations come first.

## 11. Risks, assumptions, open questions, decisions

**Design decisions pending ratification:**

| # | Decision | Recommendation | Why |
| --- | --- | --- | --- |
| HD-1 | One API process per state, behind a router (B6) | Agree | Removes the single process holding both states' credentials (R19) |
| HD-2 | Shared stateless services allowed (AP-02): edge, scanner, notification sender, chatbot | Agree, after the security engineer reviews | Duplicating them adds cost, not safety, because they store nothing |
| HD-3 | Internal signed tokens with a 5-minute life, checked by each state API (AP-03) | Agree | A second barrier behind the router |
| HD-4 | AWS product choices in 7.2 | Agree, apart from the edge and the number of database servers, which wait for AS-57 | Fit and cost |
| HD-5 | Chat transcripts stored per state through the state API (D9), not in the chatbot | Agree | Keeps Restricted text inside its state, and the chatbot without credentials |
| HD-6 | Region us-east-1; AWS Organizations with a management account and one workload account; per-state accounts later | Agree | Needed for the Bedrock budget block; per-state accounts add cost now |
| HD-7 | Website and admin portal on CloudFront with a private S3 bucket and WAF; the ALB serves the API only | **Agreed 2026-12-16** | One front door, no public bucket, near-zero cost for showcase |
| HD-8 | Design for production, deploy on demand: four profiles (7.3), security parity (AP-04), cost, tags, budget and teardown (7.4) | **Agreed 2026-12-16** (founder's rule) | One architecture to explain; live only when needed; nothing weaker in a demo |
| HD-9 | Compute on **Amazon EKS**: node groups `shared`, `maryland`, `virginia`; a namespace per state; EKS Pod Identity; default-deny NetworkPolicies. Replaces ECS on Fargate | **Agreed 2026-12-17** (founder's request) | Kubernetes is what employers run; separation shows at namespace, node and IAM level |
| HD-10 | Bedrock and the chatbot stay in the design; **building the chatbot is deferred**. Until it's built, the kill switch keeps it off and veterans see the handoff message | **Agreed 2026-12-17** (founder) | Build separation and records first; a feature that is off weakens no security control |
| HD-11 | **EKS platform guardrails**: AWS Load Balancer Controller, Pod Identity Agent, Secrets Store CSI Driver, Kyverno, Argo CD (optional), CronJobs | *Pending ratification* (Claude, founder to ratify) | Policy as code and GitOps; each add-on has an ADR |

**Assumptions:**
- No SSN is stored (C34, open).
- HMIS is out of scope for release one (C35, open).
- Both states use America/New_York time.

**Open questions:**
1. Resolved: AS-57 is $25 a month for the demo and showcase account. Production keeps one database server per state, because separation is the same in every profile (AP-04).
2. SSN: confirm none.
3. HMIS: each state's system and the method (manual entry or export).
4. Whether the founder wants a pen test before the first AWS deploy.

**Risks this design reduces:**
- R01 and R19 (cross-state exposure): AP-01, AP-03.
- R09 (wrong-state restore): per-state backups and keys.
- R06 (chatbot): own case status only, read-only tool, our own filter.

**New risks this design adds:**
- RD-1: the router or token setup is misconfigured. *Mitigation:* the token organization check in each API, and X-ORG tests.
- RD-2: a shared stateless service later starts storing data. *Mitigation:* the AP-02 check in the PR checklist.

## Handover to the AI Security Engineer

- **Diagrams:** `docs/architecture/dfd.drawio` (L0, L1-A to L1-E). 62 flows in `dfd/flows.md`.
- **Trust boundaries:** TB1 to TB5, plus TB4-MD and TB4-VA.
- **Restricted flows to check first:**
  - L1-A session check and request routing (L1-A-F06, F10, F11);
  - L1-B upload and scan (F04 to F07);
  - L1-C redaction and handoff (F05, F08);
  - L1-E audit (F02, F03).
- **For security review:** HD-1 to HD-5, AP-02 in particular.
- **Next ADM step after review:** Phase B user journeys, then update the Confluence Architecture page and `docs/architecture.drawio`.
