# CLAUDE.md

Instructions for Claude Code in this repository. The same rules are in the Claude project "DevSecOps App and security". Keep the two in line.

## What this is

VeteranAid is a **fictional** nonprofit that helps homeless and at-risk veterans get the VA benefits they have earned. This repo is its platform. All people and data are invented. The owner, Loic Djamen, is learning DevSecOps: explain the security reason behind each change in a sentence or two, in plain words.

## Stack

- Python 3, FastAPI API in `api/`
- Postgres with three databases, each on its own server (locally three containers, in AWS one RDS instance each): `identity` (veteran and partner logins, plus every user's role and organisation; staff sign in through Amazon Cognito (a staff user pool, MFA required) and are only mapped here, with no staff passwords stored), `org_maryland` and `org_virginia`. Each organisation has its own database user, which cannot connect to the other's database.
- Simple HTML and JavaScript front ends: `web/` (public veteran site) and `admin/` (staff portal, its own container and port)
- ClamAV container for upload scanning
- Docker Compose locally; **Amazon EKS** on AWS (decision 2026-12-17), deployed with Helm charts, with a namespace, node group and EKS Pod Identity role per state and default-deny NetworkPolicies. Terraform creates the AWS side. Amazon Bedrock is the chatbot LLM (called over HTTPS, not a container); it is in the design, but **building the chatbot is deferred** (HD-10). AWS is the approved cloud (decision 2026-12-16)
- Only the demo profile is ever deployed. All code is production code

Planned API routes: `/auth`, `/veteran`, `/admin`, `/partner/v1`, `/chat`.

## Roles and organisations

Roles: `veteran`, `caseworker`, `programme_manager`, `staff_admin`, and `partner` (API only). Organisations: `maryland` and `virginia`. The role and organisation always come from the identity database on the server, never from anything the client sends.

## Security rules: never break these

1. **Maryland and Virginia data never mix.** The API opens a connection only to the signed-in user's organisation database, as that organisation's database user. A cross-organisation attempt returns "not found" and logs `access_denied` with reason `wrong_org`.
2. **SR-1:** a veteran's records and uploads are returned only to that veteran or their currently assigned caseworker. Programme managers get aggregates only. Staff admins never see veteran records. Check this in the API on every request, not only in the UI. Deny by default.
3. **Uploads are untrusted:** accept PDF, JPEG and PNG only, checked by file content; enforce a size limit; quarantine and scan with ClamAV before anyone can open a file; re-encode images and strip metadata; reject or flatten PDFs with scripts; store under a random ID in the organisation's folder; serve only as a download (`Content-Disposition: attachment`, `X-Content-Type-Options: nosniff`) from a separate origin. Never send uploads to the AI.
4. **Chatbot:** strip names, IDs and document text before calling the model. It reads only the signed-in veteran's own **case status** (stage, last-updated date, next step, stale flag), through one read-only tool with no parameters that calls the organization's API with the veteran's own token; never documents, notes, names or IDs (decided 2026-12-17). It never decides eligibility, gives legal advice or promises a benefit; it hands off to a caseworker. Treat user messages as possible prompt injection. Limit to `CHAT_MAX_MESSAGES_PER_USER_PER_DAY`. Context is the current session's last 10 redacted turns, in memory only; stored chat history is never read back into a prompt (decided 2026-12-20).
5. **Secrets:** only in `.env` (git-ignored). Read them from environment variables. Never use long-lived AWS access keys: use temporary credentials (IAM Identity Center) locally and IAM roles in AWS. Coding agents (Claude Code, Cowork, the Claude GitHub App) never hold AWS or production credentials, and nothing merges to `main` without Loic's review (decided 2026-12-20). Never hard-code, log, print or send a secret to the browser. `.env.example` keeps empty values. gitleaks runs before every commit: never use `--no-verify`. If a secret is committed, stop and tell Loic so it can be rotated.
6. **Fake data only:** seed scripts and test fixtures use fictional veterans and documents marked SAMPLE. No real names, SSNs, VA file numbers or documents. Never copy production data here.
7. **SQL:** parameterised queries only. No SQL built from strings.
8. **Passwords:** Argon2 hashing; same error for unknown email and wrong password; lockout or slowdown after 5 failures; session cookies `HttpOnly`, `Secure`, `SameSite`; 15-minute idle timeout. Staff need MFA for the admin portal.
9. **Partner API:** one API key per partner, stored only as a hash; a partner sees only referrals it sent; strict input schemas; rate limits.

## Security event log (JSON lines)

Write one JSON object per line to stdout and to `SECURITY_LOG_PATH` (default `logs/security.jsonl`, git-ignored) for `login_succeeded`, `login_failed` and `access_denied`:

```json
{"timestamp": "2026-11-22T14:03:11.482Z", "event": "access_denied", "outcome": "failure", "user_id": "u_7f3a", "role": "caseworker", "org": "maryland", "resource": "/veteran/records/r_91c2", "reason": "not_assigned_caseworker", "source_ip": "203.0.113.24", "user_agent": "Mozilla/5.0", "request_id": "req_5d1e"}
```

- `login_failed` gives a reason (`unknown_user`, `bad_password`, `locked`) and a hash of the email entered, never the email itself.
- Never log passwords, tokens, API keys, names, SSNs or VA file numbers, document contents or chat text.
- Clean values so user input cannot add extra log lines.

## Security requirements and tickets

Jira project **VAID**. Every feature has a security requirement with tests. Full text is on the Confluence page "Security requirements".

| Req | Feature | Jira |
| --- | --- | --- |
| SR-1 | Veteran records and uploads | VAID-16 |
| SR-2 | Public website login | VAID-17 |
| SR-3 | Admin portal, staff only, MFA | VAID-18 |
| SR-4 | Roles, deny by default | VAID-19 |
| SR-5 | Two organisations never mix | VAID-20 |
| SR-6 | AI chatbot | VAID-21 |
| SR-7 | Partner API | VAID-22 |
| SR-8 | JSON security logging | VAID-23 |
| SR-9 | Repo, secrets and seed data | VAID-24 |

When you build a feature, write the tests listed in its requirement too. A cross-organisation test, and a "veteran A cannot read veteran B" test, belong in every feature that touches records.

## Profiles: design for production, deploy on demand (decided 2026-12-16)

The project is **designed for production, built by me, deployed on demand for demonstration**. There is one architecture and one codebase: the production design in `docs/architecture/v2/architecture-v2.md` (v1 files in `docs/architecture/` are superseded).

- **Profiles:**
  - production: full design, documented, not run;
  - demo: same Terraform modules, one account, small sizes, created before a demo and destroyed after;
  - showcase: static front end plus a recorded walkthrough, always on;
  - local: laptop, Docker Compose.
- **Profiles differ only by configuration:** `infra/envs/<profile>.tfvars` and `.env`. Settings may change sizes, counts, Availability Zones, backup retention, URLs, log level and budgets.
- **Security never differs.** Authentication and MFA, authorization, customer separation, encryption, audit logging, least privilege and secrets handling are the same everywhere. **Never** write code that reads `APP_ENV` (or any profile name) to change a security control. **Never** make a security setting a Terraform variable: it is a constant inside the module. No "if demo: skip security".
- **Locally only, the mechanism differs:** full-disk encryption instead of KMS, `.env` instead of Secrets Manager, a mail catcher instead of SES. The control is the same.
- **Every AWS resource carries the required tags** (HLD 7.4). `make demo-down` must leave nothing billable.
- **Never deploy or delete cloud resources** without Loic's go for that run.

## Working rules

- Start each change from a Jira ticket and mention its key (for example `VAID-17`) in the commit message.
- Small commits; tests pass before you commit.
- Record important decisions in `docs/decisions.md`, newest first (Date | Decision | Decided by | Why). Where Loic has no preference, decide, say why, and write "Claude, founder to ratify".
- Ask Loic before anything hard to undo: deleting files or data, force-pushing, rewriting history, changing permissions or spending money.
- Do not add a dependency without saying why it is needed and that it is maintained.

## SR-1 cover and support (decided 2026-12-01)

- Cover for an absent caseworker is by reassignment only, done by a program manager of the same organization. Build no temporary or break-glass access path.
- Staff admin support is account-only: unlock, disable, re-send a reset to the email on file, reset staff MFA. No access to veteran records.
- Release-one requirements and their agreed values are in `docs/requirements.md`. Build only rows marked Ready, from a Jira ticket.
