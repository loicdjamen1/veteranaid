# Threat model v0.1 (L0)

Note (2026-12-16): the cloud is now AWS. Staff sign in with Amazon Cognito; the chatbot uses Amazon Bedrock. Threat model v0.2 will run on the Level-1 DFDs in `docs/architecture/`.

Based on `docs/architecture.drawio` (trust boundaries TB1 to TB5) and `docs/requirements.md` v2.3. This becomes v0.2 when the enterprise architect delivers the Level-1 data flow diagrams.

## 1. What are we working on?

| Trust boundary | Crossing | Data (classification) |
| --- | --- | --- |
| TB1 to TB2: Internet to edge | Veterans, staff and partners reach the website, admin portal and partner API over HTTPS | Credentials, uploads (Restricted), chat text (Restricted), referrals (Confidential) |
| TB2 to TB3: Edge to app network | WAF and gateway to the website, admin portal, partner API and Core API | Same, plus session tokens |
| TB2: Identity | Staff sign in through Amazon Cognito (OIDC); veterans and partners through our auth service | Credentials, MFA |
| TB3 to TB4: App to data | The Core API to the Maryland or Virginia database and file store, using per-state database users and keys | All veteran data (Restricted) |
| TB3 to TB5: App to AI | The chatbot service to Amazon Bedrock through a VPC interface endpoint | Redacted chat text (Restricted before redaction) |
| TB3 to outside: Email | Notifications and resets | Fixed text, reset token |
| TB4 to backup (not drawn yet) | Per-state backups | All veteran data |
| HMIS (not drawn yet) | Per-state entry or export of client data to the local HMIS (C35) | Veteran profile and status (Restricted) |
| Tooling | Claude, Cursor and Netlify apps on GitHub; draw.io, Teams and Chat Notifications apps on Confluence; the AI agent in the founder's browser | Design documents; code; a potential path to settings |
| Inside the `api` process | Holds both states' database credentials and mounts one uploads volume (C37) | Credentials for all veteran data |
| Organization to organization | **Must not exist** | n/a |

## 2. What can go wrong? STRIDE per boundary

| ID | Boundary or component | STRIDE | Threat | Mapping |
| --- | --- | --- | --- | --- |
| T01 | TB1 to TB2, veteran login | S | Credential stuffing against veteran accounts | ATT&CK T1110.004; API2 |
| T02 | TB1, shared computer | S, I | Session left open or cookie stolen | T1539 |
| T03 | Core API | E, I | IDOR: guessing another veteran's or the other state's record ID | API1 (BOLA); ASVS Authorization |
| T04 | Core API | E | Role or organization taken from the request instead of the server | API5 (BFLA) |
| T05 | Core API to TB4 | I | A bug selects the wrong state's database connection | Worst day |
| T06 | Upload path | T, E | Malware or a scripted PDF reaches a caseworker's browser | ASVS File Handling; T1204 |
| T07 | Download origin | I | A permanent or guessable file URL is shared | ASVS File Handling |
| T08 | Chatbot | T, I | Prompt injection makes the bot reveal its system prompt or give harmful advice | LLM01, LLM07, LLM09; ATLAS AML.T0051, AML.T0054 |
| T09 | Chatbot | D | Cost run-up through scripted chat | LLM10 |
| T10 | Chatbot to TB5 | I | Names or IDs sent to the model despite redaction | LLM02 |
| T11 | In-person recovery | S | A fake ID is used to take over an account | T1078 |
| T12 | Staff identity (Amazon Cognito) | S, E | A phished staff account | T1566, T1078 |
| T13 | Staff admin lookup | I | Enumerating who is a client | API6 |
| T14 | Partner API | S, I | A leaked or former partner key is used | API2; T1552 |
| T15 | Security log | I, R | An insider reads both states' activity; or someone erases their own trail | ASVS Security Logging |
| T16 | Logs | T | Log injection forges lines | ASVS Security Logging |
| T17 | Backups | I | A wrong-state restore or a stolen backup | T1530 |
| T18 | Repo and CI | T | A public repo, an unprotected main or a malicious dependency | T1195; SSDF |
| T19 | Secrets | I | The AI key or database credentials committed or logged | T1552 |
| T20 | Email | S | A phishing copy of the notification email | T1566 |
| T21 | All | R | No alerting, so incidents go unnoticed | NIST CSF DE |
| T22 | `api` process | E, I | Remote code execution in the one API process exposes both states' credentials | T1190; SP-05 |
| T23 | GitHub, Atlassian, AWS accounts | S | Founder account taken over (no second factor) | T1078 |
| T24 | Tooling apps and the AI agent | T, E | Third-party app misuse, or prompt injection steering the agent | T1199; OWASP agentic guidance |
| T25 | HMIS export | I | Veteran data exported without controls, or to the wrong state's HMIS | LINDDUN (data disclosure) |

## LINDDUN on personal data flows

| Flow | Threat | Control |
| --- | --- | --- |
| Intake queue | **Identifying**: county plus referral source in a small county | R15. Keep county; founder decides |
| Notification email | **Detecting**: the sender reveals that the person uses homeless services | Neutral sender, no link (SR-14) |
| Shared security log | **Linking**: IDs correlated across both states | Random IDs per organization; security engineer only (SR-12) |
| Chat transcripts | **Data disclosure**, **non-compliance** | 30 days, security engineer only, PIA (SR-17) |
| Uploads | **Data disclosure** through image metadata (GPS) | Strip metadata (SR-1) |
| Retention | **Non-compliance**: kept too long | FR-23 retention job |
| Privacy notice | **Unawareness** | FR-31 notice and agreement |

## 3. What are we going to do about it?

Each threat maps to the SR changes in `security-requirements-proposed.md` and to the tests in `test-plan.md`.

Ranked by business impact, with the worst day first:
1. T05, T22 and T03 (cross-state or cross-veteran exposure)
2. T11, T12 and T23 (account takeover, including the founder's tool accounts)
3. T06 (malicious upload)
4. T18 (pipeline)
5. T21 (blind to incidents)
6. T01
7. T08 to T10
8. T14
9. T15 to T17
10. T13
11. T19 and T20

## Attack trees: top 3

### AT-1: The other state's veteran data reaches a Maryland user (worst day)

- **Goal:** a Maryland user sees Virginia veteran data.
  - **OR: the API returns it**
    - The organization is taken from the request (T04). *Control:* organization from the identity database only; tamper test.
    - A bug selects the wrong database (T05). *Controls:* per-state database users with no cross grants; the connection is chosen by a single function; X-ORG on every endpoint.
    - RCE in the single `api` process, which holds both states' credentials (T22). *Control:* one API container per state (B6).
    - IDOR on a Virginia ID (T03). *Controls:* random IDs, an ownership check, X-ORG.
  - **OR: a side channel leaks it**
    - An export, search or cache is shared. *Control:* SR-5 extension.
    - Email: notifications carry no data (SR-14).
    - The shared log holds veteran data. *Control:* a log-content scan (SR-12).
  - **OR: it is restored into the wrong state** (T17). *Control:* per-state backups and keys; the restore drill runs X-ORG (SR-13).
  - **OR: the chatbot reveals it.** *Control:* the chat tool takes no parameters and uses the veteran's own token, so the organization's API returns only that veteran's case status (SR-6, SR-20 proposed).

### AT-2: Takeover of a veteran account

- **Goal:** read a veteran's case as them.
  - **OR: guess or stuff the password** (T01). *Controls:* lockout, breached-password check, rate limits, D03 and D04.
  - **OR: hijack a session** (T02). *Controls:* 15-minute idle timeout, one session, cookie flags, sign-out clears everything.
  - **OR: abuse recovery**
    - A fake ID in person (T11). *Control:* SR-10, with the old email told and D05 alerting.
    - A staff admin changes the email. *Control:* impossible; staff admins can only re-send a reset to the email on file (FR-32).
    - Phish the reset email (T20). *Control:* the reset link is the only link we ever send, and it expires in 30 minutes.

### AT-3: A malicious upload reaches a caseworker

- **Goal:** run code in, or steal data through, a caseworker's browser or machine.
  - **OR: a file type disguised by its name.** *Control:* content-type check.
  - **OR: a PDF with JavaScript or embedded files.** *Control:* reject or flatten.
  - **OR: known malware.** *Control:* ClamAV in quarantine; fail closed.
  - **OR: the file is rendered inline (HTML or SVG).** *Control:* those types are refused; files are served as downloads with nosniff from a separate origin.
  - **OR: new malware ClamAV misses.** *Residual risk R05:* defense in depth comes from download-only serving and from caseworkers' device protection (founder to accept).

## 4. Did we do a good enough job?

**Not yet: v0.1 is L0 only.** The gaps:
- the Level-1 diagrams for uploads, email, backups and logging (C20);
- an independent re-run in a fresh session.

Re-check when the HLD arrives and before go-live.
