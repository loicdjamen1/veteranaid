# Architecture decision records: one per service

| Field | Value |
| --- | --- |
| Version | v1.0, 2026-12-16 |
| Project | Designed for production, built by me, deployed on demand for demonstration |
| Owner | Enterprise Architect (Claude). Decisions are ratified by Loic Djamen, founder |
| Scope | Every service in the production design (`docs/architecture/hld.md` v0.3). Every profile uses the same service; profiles change only sizes and counts (HLD 7.3) |

**Change history**

| Version | Date | Change |
| --- | --- | --- |
| v1.0 | 2026-12-16 | First version: ADR-01 to ADR-26, taken from the HLD and the decisions log. No new technology |

**Status:**
- **Agreed:** the founder decided it (see `docs/decisions.md`).
- **Proposed:** in the HLD, pending ratification (HD-1 to HD-6).

Each record says why the service is there. This is the interview answer to "why did you use X?".

| ADR | Service | Need it meets | Decision and why | Alternatives considered | Consequences and risks | Status | Links |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADR-01 | AWS (approved cloud), region us-east-1 | One approved boundary for all data | AWS, in us-east-1: close to both states, with wide Bedrock model choice | Azure (the earlier choice) | One vendor to secure; needs regional failover thinking later | Agreed (AWS, 2026-12-16); region Proposed (HD-6) | Decision 2026-12-16, HD-6 |
| ADR-02 | AWS Organizations (management account plus one workload account) | Spend controls; the Bedrock AI budget block can only be set from a management account | Management account for billing and budgets only; one workload account for the app | Per-state accounts (stronger, costlier; later step) | Account-level separation is not used yet; per-state roles, keys, databases and buckets carry the separation | Proposed (HD-6) | HLD 7.2 |
| ADR-03 | Amazon ECS on AWS Fargate | Run the containers without servers to patch | One service and one IAM task role per component and per state; the same images as the local profile | Amazon EKS (more to operate); AWS App Runner | IAM policies must keep the state roles apart; tested by X-ORG and a policy check | Proposed (HD-4) | HD-1, AP-01 |
| ADR-04 | Amazon ECR | A private registry for the images | Private repositories with image scanning on push | Docker Hub (public by default) | Image tags must be immutable | Proposed (HD-4) | SR-16 |
| ADR-05 | Amazon RDS for PostgreSQL, one instance per state plus identity | Separate databases per state (SR-5) with backups | Three instances; each state API reaches only its own | One instance with three databases (cheaper, weaker) | Three instances cost more; the same layout in every profile (AP-04) | Proposed (HD-4); layout agreed 2026-12-16 | SR-5, SR-13 |
| ADR-06 | Amazon S3 for documents, one bucket per state | Store uploads separately per state; signed short-lived downloads | Private buckets, Block Public Access, SSE-KMS with the state key, presigned URLs from a separate origin | Amazon EFS (no signed links) | Presigned URL lifetime must stay at 5 minutes | Proposed (HD-4) | SR-1, FR-14, FR-15 |
| ADR-07 | Amazon CloudFront with a private S3 bucket for static sites | Serve the website and admin portal; the always-on showcase | Origin Access Control; WAF on CloudFront; the ALB serves the API only | Static containers behind the ALB (v0.2) | Cache and security-header rules live in the `static_site` module | **Agreed (HD-7, 2026-12-16)** | HLD 7.2, 7.3 |
| ADR-08 | Application Load Balancer | Route API traffic to the per-state services | Accepts traffic only from CloudFront; routes by the organization in the signed token | Amazon API Gateway (a different routing model) | A fixed monthly cost while running | Proposed (HD-4) | HD-1, HD-3 |
| ADR-09 | AWS WAF | Block common web attacks and rate-limit sign-in | Managed rule groups plus rate-based rules on CloudFront and the ALB, in every profile | None at the edge (not acceptable) | Rules need tuning to avoid blocking real users | Proposed (HD-4) | SR-2, NFR-32 |
| ADR-10 | AWS Certificate Manager | TLS certificates | Managed certificates with automatic renewal | Manual certificates | None significant | Proposed (HD-4) | NFR-35 |
| ADR-11 | AWS KMS, one customer-managed key per state | Per-state encryption, so a restore can't mix states | Separate keys for each state's database, bucket and backups | AWS-managed keys | Key policies and rotation need a written process; 7-day minimum deletion wait | Proposed (HD-4) | SR-5, SR-13, NFR-36 |
| ADR-12 | AWS Secrets Manager plus IAM task roles | No secrets in code; least privilege | Database passwords and signing keys in Secrets Manager; services use task roles, never access keys | Parameters in environment files | Each secret costs a little per month | Proposed (HD-4); no long-lived keys agreed 2026-12-16 | Rule 5 |
| ADR-13 | Amazon Cognito staff user pool | Staff sign-in with MFA; one place to disable a leaver | MFA required, self-sign-up off; a separate free pool for the local profile | Microsoft Entra ID (the earlier choice) | The founder's own AWS root user also needs MFA | **Agreed (2026-12-16)** | FR-19, FR-20, SR-3 |
| ADR-14 | Our auth service (FastAPI) for veterans and partners | Veteran and partner sign-in per agreed rules (Argon2, lockout, one session); signed internal tokens | Built into the platform; issues 5-minute tokens checked by each state API | Cognito for veterans too (not agreed) | We own its security tests | Agreed (FR-04 to FR-07); tokens Proposed (HD-3) | SR-2, AP-03 |
| ADR-15 | Amazon Bedrock (plus Bedrock Guardrails as an extra layer) | The general-help chatbot | Called through a VPC endpoint with the chatbot's task role; our redaction, filter, cap and kill switch stay the control | Azure AI Foundry (the earlier choice) | Guardrails don't replace our filter (firm rule 1) | **Agreed (2026-12-16)** | FR-17, SR-6 |
| ADR-16 | Amazon SES | Contentless notification email | A verified neutral sending domain; sandbox in the demo profile | A third-party email API | Leaving sandbox needs an AWS request | Proposed (HD-4) | FR-16, SR-14 |
| ADR-17 | ClamAV (container) | Malware scan before any upload is reachable | A stateless scanner service; stores nothing (AP-02) | Amazon GuardDuty Malware Protection for S3 | Signature updates must be monitored | Agreed (project rule 3); shared use Proposed (HD-2) | SR-1, NFR-23 |
| ADR-18 | Amazon CloudWatch Logs and alarms | The JSON security log, the audit trail and alerting | One log group (no veteran data), 12-month retention, alarms D01 to D13 | A SIEM (more cost) | Alarm tuning needed | Proposed (HD-4) | SR-8, FR-36, NFR-33 |
| ADR-19 | AWS CloudTrail | A record of every AWS API action | On in every AWS profile | None (not acceptable) | Storage cost is small | Proposed | SR-12 |
| ADR-20 | Amazon GuardDuty, AWS Security Hub, AWS Config | Threat detection, posture checks, configuration history | The `security_baseline` module, in every AWS profile | Manual reviews | Small per-account cost | Proposed | SR-15, NFR-44 |
| ADR-21 | AWS Backup, one vault per state | Per-state backups and restores (SR-13) | A vault encrypted with that state's key; quarterly restore drill per state | RDS snapshots only | Restore drills take effort | Proposed (HD-4) | NFR-02, NFR-03, NFR-39 |
| ADR-22 | Amazon VPC: private subnets, NAT gateway, VPC endpoints | Keep services off the internet; reach Bedrock and AWS services privately | Private subnets; endpoints for Bedrock and other AWS services | Public subnets (not acceptable) | NAT gateway hourly cost; one NAT in demo | Proposed (HD-4) | SP-06 |
| ADR-23 | AWS Budgets, spend limit and Bedrock AI budget | The spending-limit rule, and the $25 demo budget | Alerts at 50%, 80% and 100%; spend limit; AI budget that blocks new Bedrock usage | Alerts only (don't stop spending) | Billing data can lag; the in-code chat cap acts first | Agreed (AS-57, 2026-12-16) | NFR-25, NFR-43 |
| ADR-24 | Terraform | One set of modules for every AWS profile | Modules plus `production`, `demo` and `showcase` tfvars; security fixed inside the modules | Console clicks (not repeatable) | State files must be stored securely | Agreed (HD-8, 2026-12-16) | NFR-44 to NFR-46 |
| ADR-25 | GitHub Actions with OIDC to AWS | CI checks and, later, deploys without stored keys | Short-lived role credentials; `validate` and scans on every PR; never `apply` from CI without the founder's go | Stored access keys (not acceptable) | Needs B1 and B2 first | Proposed | SR-16 |
| ADR-26 | Docker Compose (local profile) | Build and test for free on a laptop | The same images; three Postgres containers; real Cognito and Bedrock | Local Kubernetes | Some mechanisms differ (HLD 7.1) | Agreed (2026-11-16; three containers 2026-12-16) | HLD 7.1 |
