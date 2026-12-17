# VeteranAid release one: consolidated requirements and Jira backlog (handover)

| Field | Value |
| --- | --- |
| Version | v3.1, 2026-12-16 (NFR-43 set, NFR-44 to NFR-46 added: design for production, deploy on demand) |
| Owner | Loic Djamen (founder). Prepared by Claude: Product Owner, Enterprise Architect and AI Security Engineer skills |
| Sources | `docs/requirements.md` v2.3, `docs/architecture/2026-12-01_requirements-review.md`, `docs/security/` v0.2, `docs/decisions.md`, Claude project doc `2026-12-01_veteranaid-product-requirements_v2` |
| Data | Fictional. All people, figures and records are invented |

## 0. Instructions for Claude Code

Read this section first. It says what to do with this file and what not to do.

1. **Add this file to the repo** as `docs/requirements-backlog.md`:
   - on a branch named `docs/VAID-5-requirements-backlog`;
   - commit message: `VAID-5: Add consolidated requirements and backlog`;
   - open a pull request for Loic to review.
2. **Before that, check the open pull requests #1 to #4.** They hold the source files. If they are not merged, say so in the PR description and don't merge them yourself; Loic merges them in order 1, 2, 3, 4.
3. **Add no application code.** This is a docs-only change. Build nothing from this file until:
   - the B1 to B6 tickets in section 2 are Done; and
   - each item has a Jira ticket with tests.
4. **Status decides what may be built:**
   - **Ready:** agreed by the founder; build it once it has a Jira ticket.
   - **Proposed:** recommended by the AI Security Engineer, not agreed yet. Do not build.
   - **Blocked:** waiting on a founder decision. Do not build the blocked part.
5. **Jira tickets are not created from this file automatically.** Section 7 is a draft backlog. Loic approves it, then the tickets are created in project VAID (design before create).
6. **Keep CLAUDE.md in step.** Once Loic agrees B3, B4 and the Proposed SRs, update CLAUDE.md rule 4 (the chatbot reads no case data; the daily cap is 20) and `.env.example` (`CHAT_MAX_MESSAGES_PER_USER_PER_DAY=20`) in a separate PR.
7. **Every feature that touches records needs two tests:**
   - **X-ORG:** a user from the other organization gets "not found", and access_denied is logged with reason wrong_org;
   - **X-VET:** veteran A gets "not found" for veteran B's record.

## 1. Personas

| ID | Persona | Organization | Sees |
| --- | --- | --- | --- |
| P-01 | Veteran | Maryland or Virginia | Only their own records and uploads |
| P-02 | Caseworker | One state only | Only the cases currently assigned to them |
| P-03 | Program manager | One state, at least 2 per state | Aggregates, the intake queue (case ID, date, county, referral source) and duplicate case-ID pairs. Never records |
| P-04 | Staff admin | VeteranAid | Staff mappings, partner keys, veteran account status by exact email. Never records |
| P-05 | Referral partner | One state (API only) | Status of the referrals it sent |
| P-06 | Grant officer | External, per state | Grant reports sent outside the system |
| P-07 | Security engineer (role) | VeteranAid | The security log, the audit trail and chat transcripts (30 days). No veteran records |

## 2. Must fix before any build (security review B1 to B6)

| # | Fix | Why | Owner | Status |
| --- | --- | --- | --- | --- |
| B1 | Make the repo private. Protect `main` (pull requests, 1 review, passing checks, no force-push). Remove the Cursor and Netlify GitHub apps unless you use them. Turn on 2FA (preferably a passkey) on the GitHub account if it isn't on already. | The repo is **public**, `main` is unprotected, and two third-party apps not in the plan can read (and may write) the code. GitHub asked to confirm access by email only, which suggests the account may not have 2FA (please check). | Founder | Open |
| B2 | Add CI that runs gitleaks, the tests, SAST and a dependency scan on every pull request. Turn on Dependabot security updates. | SR-9 and VAID-24 say gitleaks runs "in CI", but there are **no workflows**. A control without a test doesn't count. | Claude Code (CI), founder (setting) | Open |
| B3 | Settle the chatbot's scope in one place: no case data in release one. **Seven sources disagree:** Confluence SR-1 and SR-6, Jira VAID-21, CLAUDE.md rule 4, the architecture diagram, and the Data inventory (case and claim status rows) all say it reads the veteran's case; FR-17 (agreed) says it doesn't. | Builders follow whichever they read first. Case access is a new leak path (OWASP LLM02). | Founder, then PO | Open |
| B4 | Settle the chatbot cap at 20. Confluence SR-6, Jira VAID-21 and `.env.example` say 50. | Tests can't pass against two numbers. | PO, Claude Code | Open |
| B5 | Align the Data inventory with the agreed requirements. It says the audit log is read by staff admins and PMs (FR-33: security engineer only); that chat transcripts are read by the veteran and caseworker and kept in the state file store (FR-17: security engineer only, 30 days); and that veteran logins live in the identity provider (FR-19: veterans in our identity database). | The Data inventory is what the architect and builders use to decide who reads what. Three access rules contradict the agreed ones. | PO | Open |
| B6 | Decide how the API holds credentials. The planned Docker Compose design runs **one `api` process with both states' database passwords and one uploads volume** for both states. | One bug or one compromise of that process reaches both states: the worst day. Defense in depth needs a second barrier. Recommendation: one API container per state (each with only its own database user, key and uploads folder), behind a small router that picks the container from the signed-in user's organization. | Founder, then EA | Open |

## 3. Functional requirements (v2.3)

| ID | Area | Requirement | Priority | Stories | Status |
| --- | --- | --- | --- | --- | --- |
| FR-01 | Organizations | Every user, case, document, referral and report belongs to exactly one organization: Maryland or Virginia. | Must | All | Ready |
| FR-02 | Access | Every request is checked on the server against role, organization and (for records) current assignment. Deny by default. | Must | All | Ready |
| FR-03 | Access | Cross-organization or cross-veteran requests return "not found" and log access_denied. | Must | All | Ready |
| FR-04 | Veteran account | Veteran self sign-up with email verification. The veteran picks their state (organization) at sign-up and cannot change it; a change goes through the state-move process. | Must | US-01 | Ready |
| FR-05 | Sign-in | Same error for an unknown user and a bad password. Lockout for 15 minutes (elapsed time) after 5 failures. 15-minute elapsed idle timeout. | Must | US-02, US-03 | Ready |
| FR-06 | Sign-in | Password reset sends a single-use link only to the email on file. | Must | US-04, US-27 | Ready |
| FR-07 | Sign-in | The assigned caseworker can record an in-person photo ID check and change a veteran's email. The reset goes to the new email. A contentless notice goes to the old email, and the change is recorded in the audit trail. [EA M5] | Must | US-05 | Ready |
| FR-08 | Intake | One open case per veteran. A new case enters its organization's intake queue. | Must | US-06 | Ready |
| FR-09 | Intake | The intake queue shows only case ID, created date, county and referral source. | Must | US-07 | Ready |
| FR-10 | Assignment | Only a program manager of the same organization can assign or reassign. Access follows the current assignment at once. | Must | US-07, US-08 | Ready |
| FR-11 | Cases | Possible duplicates within one organization are shown only to that organization's program managers, as a pair of case IDs. The PM assigns both cases to one caseworker, who confirms and links them. No flag is shown to caseworkers. No automatic merge. [EA H4] | Should | US-09 | Ready |
| FR-12 | Cases | Claim status is entered manually and shown with a "last updated" date. Stale flag after 30 days. | Must | US-10, US-12 | Ready |
| FR-13 | Cases | Case closure with a reason code: resolved, moved state, withdrawn, linked duplicate. Nothing is sent to the other organization. | Must | US-13 | Ready |
| FR-14 | Documents | Upload accepts PDF, JPEG and PNG, checked by content. Limits: 10 MB per file, 20 files per case. Statuses: checking, accepted, rejected (with a plain reason). Result within 5 minutes. | Must | US-14 | Ready |
| FR-15 | Documents | Accepted documents are served as downloads only, to the veteran and the assigned caseworker. After closure, the veteran keeps download access for 30 days. | Must | US-15, US-16 | Ready |
| FR-16 | Notifications | Contentless email ("You have an update, please sign in") on assignment, status change, document result and closure. The sender name and subject are neutral ("Account update") and do not name VeteranAid or homelessness services. [EA M6] | Should | US-17 | Ready |
| FR-17 | Chatbot | General-help chatbot. Own case status only, through one read-only tool with the veteran's own token (AS-09, changed 2026-12-17). No eligibility decisions, legal advice or promises. Handoff to the caseworker without the chat text. Cap of 20 messages per veteran per day. Transcripts are kept only for abuse and safety review, readable only by the security engineer, for 30 days. [EA M1] | Must | US-18, US-19 | Ready |
| FR-18 | Partner API | Each partner is registered to one organization. Submit a referral (it goes to that organization's intake queue), read the status of own referrals, withdraw while the status is "received". | Must | US-20 to US-22 | Ready |
| FR-19 | Staff admin | Staff identities live only in the single staff identity provider (decision 2026-11-16), which creates, disables and resets them. Our system maps each staff identity to exactly one role and one organization, and refuses staff with no mapping. A staff admin cannot remove a caseworker's mapping while the caseworker has assigned cases. Revoke partner keys within 1 business day of a partnership ending. [EA H1] | Must | US-23, US-24, US-26 | Ready |
| FR-20 | Admin portal | Admin portal sign-in goes only through the staff identity provider, with MFA enforced there. Veteran and partner identities cannot sign in to it. [EA H1] | Must | US-25 | Ready |
| FR-21 | Reporting | The program manager dashboard shows aggregate counts for their own organization only. | Must | US-28 | Ready |
| FR-22 | Reporting | Grant report for one organization and period, frozen at its as-of date. Later updates go into the next report. The PM downloads it as CSV or PDF for their own organization only; the file name and contents name the organization; each download is audited. Sending it to the grant officer happens outside the system. [EA M2] | Must | US-29 | Ready |
| FR-23 | Retention | Delete cases and documents 3 years after the final financial report date of the grant award period that funded the case (FR-34; confirm against grant terms). Delete chat transcripts after 30 days. [EA H5, M1] | Could | US-30 | Ready |
| FR-24 | Security log | Log login_succeeded, login_failed and access_denied as JSON lines, with no personal data. | Must | All | Ready |
| FR-25 | Time | Store times in UTC and show them in America/New_York. Deadlines are whole dates. | Must | All | Ready |
| FR-26 | Eligibility | The assigned caseworker records eligibility and income check results on the case. The system never decides eligibility itself. | Must | US-31 | Ready |
| FR-27 | Case notes | The assigned caseworker adds and reads notes on the case. Veterans, program managers and staff admins cannot see notes. | Must | US-32 | Ready |
| FR-28 | Veteran profile | A veteran updates their own contact details. An email change needs the current password and verification of the new email. | Should | US-33 | Ready |
| FR-29 | Audit trail | Every assignment, reassignment, closure, linking and staff account change records who, when and the case or account ID. | Must | US-07, US-08, US-26, US-34 | Ready |
| FR-30 | Audit trail | Every view or download of a veteran record records who, when and the record ID. | Should | US-34 | Ready |
| FR-31 | Privacy | At sign-up the veteran sees a plain privacy notice (what is collected, who sees it, how long it is kept) and agrees before the account is created. | Must | US-35 | Ready |
| FR-32 | Staff admin | A staff admin finds a veteran account only by the exact email the veteran gives, and sees only its status (active, locked, unverified). No list, no partial search, no names. Actions: unlock, re-send a reset to the email on file. [EA H2] | Must | US-27 | Ready |
| FR-33 | Security log | The security log and the audit trail hold only IDs, roles, organization, event, reason, time and request data, never veteran data. Every entry carries its organization. Only the security engineer role can read them. This shared store is the only permitted cross-organization store, and it holds no veteran data. [EA H3] | Must | All | Ready |
| FR-34 | Grants | Each case records the grant award period that funded it. Each award period records its organization and the date its final financial report was submitted. [EA H5] | Must | US-30 | Ready |
| FR-35 | Partner API | A staff admin registers a partner in exactly one organization. The API key is shown once, at creation, and only its hash is stored. Rotation issues a new key and revokes the old one. A partner serving both states registers once per state. [EA H8, L1] | Must | US-20, US-23 | Ready |
| FR-36 | Monitoring | Alert the security engineer on: 10 or more access_denied events from one user or IP in 10 minutes; any access_denied with reason wrong_org; 20 or more login_failed events in 10 minutes. [EA M3] | Must | US-39 | Ready |
| FR-37 | Veteran account | A veteran can close their account. Sign-in stops, and records stay until retention ends. [EA M7] | Should | US-30 | Ready |
| FR-38 | Sessions | One active session per veteran. A new sign-in ends the previous session. [EA L3] | Should | US-03 | Ready |

Note: FR-17 (chatbot: own case status only since 2026-12-17; 20 messages a day) is the agreed rule. Older text in CLAUDE.md, Confluence SR-6, Jira VAID-21, `.env.example` and the Data inventory says otherwise. Those are being aligned (B3, B4, B5).

## 4. Non-functional requirements (v2.3)

| ID | Category | Requirement | Target | How tested | Status |
| --- | --- | --- | --- | --- | --- |
| NFR-01 | Availability | Veteran site, admin portal and partner API are up | ≥ 99.5% per calendar month | Uptime check every minute; monthly report | Ready |
| NFR-02 | Recovery | Maximum data loss (RPO), per organization and for identity | ≤ 24 hours | Quarterly restore drill per organization against a known record, then the X-ORG test [EA H6] | Ready |
| NFR-03 | Recovery | Time to restore service (RTO) | ≤ 8 hours | Same drill, timed to passing smoke tests and the X-ORG test | Ready |
| NFR-04 | Capacity | Release-one load | Per state: 300 active veterans, 8 caseworkers, 2 PMs. 15 partners. 50 concurrent users | Load test on seeded fake data; zero errors caused by load | Ready |
| NFR-05 | Separation | Cross-organization records returned | 0 | X-ORG test on every record endpoint in CI; a failure blocks release | Ready |
| NFR-06 | Separation | Cross-veteran records returned | 0 | X-VET test on every record endpoint in CI | Ready |
| NFR-07 | Sessions | Idle timeout, unaffected by clock changes | 15 minutes elapsed | Test with simulated ±1 hour daylight-saving jump | Ready |
| NFR-08 | Sign-in | Lockout threshold | 5 failed attempts | Test the 6th attempt | Ready |
| NFR-09 | Privacy | Personal fields in notification emails, and service-identifying sender names or subjects | 0 | Template test: sender, subject and body equal the approved fixed text | Ready |
| NFR-10 | Data quality | Stale claim status flag | 30 days | Test a case last updated 31 days ago | Ready |
| NFR-11 | Retention | Case and document retention; chat retention | 3 years after the award period's final financial report; 30 days | Retention job test with fake records either side of each limit | Ready |
| NFR-12 | Logging | Sensitive values in logs (passwords, tokens, keys, names, SSNs, VA file numbers, document text, chat text) | 0 | Log scan on CI test-run output | Ready |
| NFR-13 | Logging | Extra log lines injected through user input | 0 | Test with newline and control characters in inputs | Ready |
| NFR-14 | Security | Password storage | Argon2 hashes only | Unit test on stored value format; no plain text in the database | Ready |
| NFR-15 | Security | Session cookie flags | HttpOnly, Secure and SameSite on every session cookie | Response header test | Ready |
| NFR-16 | Security | SQL built from strings | 0 (parameterized queries only) | Static analysis rule in CI | Ready |
| NFR-17 | Security | Secrets committed to the repo | 0 | gitleaks before every commit and in CI; never bypassed | Ready |
| NFR-18 | Security | Staff sign-ins without MFA; staff identities outside the staff identity provider | 0; 0 | Identity provider policy check; test that sign-in without MFA is refused; test that no staff password is stored in our identity database | Ready |
| NFR-19 | Security | Partner keys stored in clear text | 0 (hash only) | Database check plus a unit test | Ready |
| NFR-20 | Security | Partner requests with unknown or invalid fields accepted | 0 | Schema tests with extra and malformed fields | Ready |
| NFR-21 | Uploads | Image metadata in served files | 0 | Upload a fake JPEG with EXIF data; check the served file | Ready |
| NFR-22 | Uploads | Documents served inline or without safe headers | 0 (Content-Disposition: attachment and X-Content-Type-Options: nosniff, from a separate origin) | Response header test | Ready |
| NFR-23 | Uploads | Files reachable before the malware scan passes | 0 | Test with the EICAR test file | Ready |
| NFR-24 | Chatbot | Names, IDs or document text in model requests | 0 | Redaction test with fake personal data; inspect the outgoing payload | Ready |
| NFR-25 | Chatbot | Spending | Spend limit and Bedrock AI budget on | AWS spend limit and AI budget check before each release | Ready |
| NFR-26 | Accessibility | Standard | WCAG 2.2 AA | Automated scan plus a manual screen-reader pass on core flows | Ready |
| NFR-27 | Performance | Page load | p95 ≤ 3 s on a 1.6 Mbps connection | Throttled browser test on core pages | Ready |
| NFR-28 | Uploads | Size limits | 10 MB per file, 20 files per case | Test at and over each limit | Ready |
| NFR-29 | Uploads | Scan turnaround | ≤ 5 minutes | Timed test from upload to accepted or rejected | Ready |
| NFR-30 | Usability | Reading level of veteran-facing text | ≤ grade 8 | Readability check | Ready |
| NFR-31 | Chatbot | Daily cap | 20 messages per veteran per day | Test the 21st message | Ready |
| NFR-32 | Partner API | Rate limit | 60 requests per minute per key | Test the 61st request | Ready |
| NFR-33 | Logging | Security log retention | 12 months | Configuration check | Ready |
| NFR-34 | Compatibility | Supported clients | Latest 2 versions of Chrome, Edge, Safari, Firefox; screens 360 px and up | Cross-browser test on core flows | Ready |
| NFR-35 | Security | Traffic over plain HTTP | 0 (HTTPS only; HTTP redirects) | Request each endpoint over HTTP | Ready |
| NFR-36 | Security | Data at rest | Databases, uploads and backups encrypted | Configuration check per environment | Ready |
| NFR-37 | Security | Known vulnerable dependencies at release | 0 critical or high | Dependency scan in CI | Ready |
| NFR-38 | Security | Internal details (stack traces, SQL, file paths) in error responses | 0 | Force errors in tests; inspect responses | Ready |
| NFR-39 | Recovery | Backups that mix organizations | 0 (each organization and identity backed up, stored and restored separately) | Inspect backup sets; restore one organization and run X-ORG [EA H6] | Ready |
| NFR-40 | Data | Real personal data in any environment, including production | 0 | Seed and fixture check that every person and document is marked SAMPLE; secret and personal-data scan in CI [EA H7] | Ready |
| NFR-41 | Performance | API response time at peak load | p95 ≤ 1 second at 50 concurrent users on seeded fake data | Load test in CI before release [EA H9] | Ready |
| NFR-42 | Monitoring | Time from a triggering event to an alert (FR-36) | ≤ 15 minutes | Generate triggering events in test; time the alert | Ready |
| NFR-43 | Cost | Monthly AWS spend | Demo and showcase account: ≤ $25 a month (AS-57), with alerts at 50%, 80% and 100% and a spend limit. Production: estimate documented (HLD 7.4), not run | Budget, alert and spend-limit configuration check | Ready |
| NFR-44 | Security | Security controls that differ between profiles (local, demo, production): authentication and MFA, authorization, customer separation, encryption, audit logging, least privilege, secrets | 0 (the local mechanism differences in HLD 7.1 are listed and agreed) | The same parity smoke test passes in local and demo; a CI check fails if security code reads the profile name; a Terraform policy scan finds no security setting exposed as a variable | Ready |
| NFR-45 | Cost | AWS resources without the required tags (Project, Environment, Org, Owner, DataClass, ManagedBy) | 0 | Policy scan on every Terraform plan; tag check in the demo smoke test | Ready |
| NFR-46 | Cost | Billable resources left after a demo teardown | 0 within 1 hour of `make demo-down` | Leftover check by tag after every demo | Ready |

## 5. Security requirements

SR-1 to SR-9 exist today: Confluence "Security requirements" and Jira VAID-16 to VAID-24. The changes to them and the new SR-10 to SR-17 are **Proposed** until the founder agrees.

### 5.1 Changes to SR-1 to SR-9 (Proposed)

| SR | Change | Why | Challenge |
| --- | --- | --- | --- |
| SR-1 (VAID-16) | Name the PM exceptions: the intake queue (case ID, created date, county, referral source) and duplicate case-ID pairs only. Fake data in every environment. Replace the open question with "Cover by reassignment only". The chatbot reads no case data in release one. | Aligns with the agreed requirements; no unwritten exceptions. | C01, C03 to C05 |
| SR-2 (VAID-17) | Add: one active session per veteran (FR-38), CSRF protection and strict security headers on the veteran site, a 15-minute lockout. | Shared computers; forms on the public site. | C24 |
| SR-3 (VAID-18) | Staff sign in only through Amazon Cognito (a staff user pool with MFA required). No staff passwords are stored by us. Staff without a role and organization mapping are refused. | One identity per person; leavers are disabled in one place. | C06 |
| SR-4 (VAID-19) | Add the staff admin limits: exact-email lookup, status only, no records (FR-32). PMs can't assign themselves (they have no caseworker role). | Separation of duties. | C14 |
| SR-5 (VAID-20) | Extend "never mix" to backups, caches, search indexes, exports and email. Per-state encryption keys. | Every copy of the data is a path. | C19 |
| SR-6 (VAID-21) | Own case status only, through one read-only tool with the veteran's own token; no documents, notes, names or IDs (changed 2026-12-17). Cap of 20 messages. Our own output filter for eligibility, legal and promise language, with a fixed handoff reply. Kill switch (SR-15). Transcripts kept 30 days, readable by the security engineer only. | Firm rule 1: the model's refusal is not a control. | C01, C02, C17 |
| SR-7 (VAID-22) | One auth method: a hashed API key shown once, with rotation. Each partner belongs to one organization. 60 requests a minute. | Smaller attack surface. | C07 |
| SR-8 (VAID-23) | Add: the outcome and user_agent fields, the organization on every entry, audit trail events, and 12-month retention. Only the security engineer reads the log (FR-33). | Matches CLAUDE.md and FR-33. | C15 |
| SR-9 (VAID-24) | CI must exist and run gitleaks, tests and a dependency scan on every pull request. Repo private, `main` protected. | The control is claimed today but doesn't exist. | C10 to C12 |

### 5.2 New requirements SR-10 to SR-17 (Proposed)

#### SR-10: Account recovery and email change
- **Statement:** The system must record the caseworker's in-person ID check (who, when, ID type; no ID number) before an email change. It must send a contentless notice to the old email, issue a reset link valid for 30 minutes to the new email only, and never let a caseworker set a password.
- **Why:** In-person recovery is the easiest account-takeover route.
- **Standard:** ASVS L2 Authentication (recovery). NIST CSF PR.AA. ATT&CK T1078.
- **Tests:**
  - an email change without a recorded check is refused;
  - the old email gets the notice;
  - the link expires at 30 minutes;
  - an unassigned caseworker is refused (X-VET).
- **Events:** the audit entry `email_changed_in_person`; access_denied.
- **Done when:** the tests pass and detection rule D05 fires in a test.

#### SR-11: Staff admin account lookup
- **Statement:** The system must allow only exact-email lookups by staff admins, return status only, limit them to 10 per hour per admin, and audit every lookup.
- **Why:** Stops a staff admin from finding out who is a client.
- **Standard:** ASVS L2 Authorization. OWASP API6 (sensitive business flows).
- **Tests:**
  - a partial email or a name returns nothing;
  - the 11th lookup in an hour gets a 429;
  - each lookup appears in the audit trail.
- **Done when:** the tests pass and D06 fires in a test.

#### SR-12: Audit trail and shared security log
- **Statement:**
  - The audit trail must record every record view, download, assignment, closure, linking, recovery and staff-account change.
  - Audit and security log entries carry no veteran data, and only the security engineer role can read them; each read is itself audited.
  - A veteran can see the role, first name and date of each view of their own record.
- **Why:** It proves who saw what, lets veterans spot snooping, and keeps the only shared store safe.
- **Standard:** ASVS L2 Security Logging. NIST CSF DE.CM, PR.AA.
- **Tests:**
  - every listed action writes an entry;
  - a non-security role reading the log gets access_denied;
  - a scan of the log content finds no names, emails or document text;
  - a veteran sees their own views and no one else's (X-VET).
- **Done when:** the tests pass.

#### SR-13: Backups per organization
- **Statement:** The system must back up the identity database and each organization's database and file store separately, encrypted with that organization's key, and restore each one separately.
- **Why:** A mixed or wrong restore is a cross-state exposure.
- **Standard:** NIST CSF PR.DS. AWS Backup best practices and the AWS Foundational Security Best Practices (backup and recovery).
- **Tests:** in the quarterly drill, restore Maryland only, then run X-ORG and confirm the Virginia data is untouched.
- **Done when:** the first drill is recorded.

#### SR-14: Notifications
- **Statement:** Notification emails must use the fixed sender, subject and body text, with no link and no personal data. Only password reset emails contain a link, which is single-use and expires in 30 minutes.
- **Why:** Privacy on shared inboxes; harder to phish.
- **Standard:** ASVS L2 Data Protection. LINDDUN (detecting).
- **Tests:** a template test (exact text, no URL); a reset link expiry test.
- **Done when:** the tests pass.

#### SR-15: Detection, response and the AI kill switch
- **Statement:** The system must raise the alerts in `detection-and-response.md` within 15 minutes. It must have a `CHATBOT_ENABLED` setting that turns the chatbot off without a deploy, showing the handoff message instead.
- **Why:** You can't respond to what you don't see. AI misuse needs an instant off switch.
- **Standard:** NIST CSF DE.AE, RS.MA. NIST AI RMF Manage. OWASP LLM10.
- **Tests:**
  - each detection rule fires in a test;
  - flipping the switch stops model calls within 1 minute and shows the handoff message.
- **Done when:** the tests pass and the playbooks are on the Incident runbook page.

#### SR-16: Secure delivery and supply chain
- **Statement:**
  - The repo must be private, with `main` protected (pull request, 1 review, passing checks, no force-push).
  - CI must run gitleaks, tests, a SAST scan and a dependency scan on every pull request, failing on any critical or high finding.
  - Dependencies must be pinned, and each release must produce an SBOM.
  - Releases are built only from `main`.
- **Why:** Most code compromises come through the pipeline or packages.
- **Standard:** NIST SSDF (SP 800-218) PO, PS, PW. SLSA build level 1 to 2. NIST CSF GV.SC.
- **Tests:**
  - a direct push to `main` is refused;
  - a planted fake secret fails CI;
  - a known vulnerable test package fails CI;
  - the SBOM file exists for each release.
- **Done when:** all four tests have been shown once.

#### SR-17: Privacy impact
- **Statement:** A privacy impact assessment must be completed before any story that adds a new type of personal data, new sharing, new AI use or new retention is built. The first two cover the chatbot and the uploads.
- **Why:** Health documents and AI use are high-risk processing.
- **Standard:** NIST Privacy Framework. LINDDUN.
- **Tests:** a manual check that the PIA exists and is approved before the related tickets move to In Progress.
- **Done when:** both PIAs are approved by the founder.

## 6. Agreed decisions that shape the requirements

| ID | Agreed value | Applies to |
| --- | --- | --- |
| AS-30 | A veteran picks their state at sign-up and can't change it; a change goes through the state-move process | FR-04 |
| AS-31 | Each partner is registered to one organization; its referrals go there | FR-18 (submit) |
| AS-32 | A lockout lasts 15 minutes of elapsed time | FR-05, NFR-08 |
| AS-33 | After closure, the veteran can download their own files for 30 days | FR-15 |
| AS-34 | WCAG 2.2 AA | NFR-26 |
| AS-35 | p95 page load ≤ 3 s on 1.6 Mbps | NFR-27 |
| AS-36 | 10 MB per file, 20 files per case | FR-14, NFR-28 |
| AS-37 | Scan result within 5 minutes | FR-14, NFR-29 |
| AS-38 | Grade 8 reading level | NFR-30 |
| AS-39 | 20 chatbot messages per veteran per day | FR-17, NFR-31 |
| AS-40 | 60 partner requests per minute per key | NFR-32 |
| AS-41 | Security logs kept 12 months | NFR-33 |
| AS-43 | Partner key revoked within 1 business day of the partnership ending | FR-19 |
| AS-45 | Grant report frozen at its as-of date; later updates go into the next report | FR-22 |
| AS-46 | Latest 2 browser versions; 360 px screens and up | NFR-34 |
| AS-49 | Veterans cannot see caseworker notes | FR-27 |
| AS-50 | Veterans update their own contact details; an email change needs the password and verification of the new email | FR-28 |
| AS-51 | Record views and downloads are audited (who, when, record ID) | FR-30 |
| AS-52 | Plain privacy notice and agreement at sign-up | FR-31 |
| AS-53 | 0 critical or high vulnerable dependencies at release | NFR-37 |
| AS-54 | No internal details in error responses | NFR-38 |
| AS-55 | Databases, uploads and backups encrypted at rest | NFR-36 |
| AS-56 | HTTPS only; HTTP redirects to HTTPS | NFR-35 |

Other agreed decisions (2026-12-01):
- Cover for an absent caseworker is by reassignment only.
- Staff admin support is account-only.
- A state move means close and reopen, with no data transfer.
- Program managers see the minimal intake queue only.
- Account recovery happens in person with the caseworker.
- Claim status is entered manually, with a 30-day stale flag.
- Notifications are contentless email.
- The release-one chatbot is general help only.
- Release-one scale: 300 active veterans and 8 caseworkers per state, 50 concurrent users.
- Targets: 99.5% availability, RPO 24 h, RTO 8 h.
- Times stored in UTC, shown in America/New_York.
- Staff sign in through Amazon Cognito; AWS is the approved cloud (2026-12-16).
- Fake data in every environment.

The full log is in `docs/decisions.md`.

## 7. Draft Jira backlog (design before create)

**Do not create these tickets until Loic approves this section.**

Conventions:
- Project: VAID.
- Each story's description holds the user story, its acceptance criteria (from `docs/requirements.md` and the requirements draft v2), the FRs and NFRs it covers, its security requirements, its tests, and "Done when".
- The security acceptance criteria go **inside** each story's "Done when". Separate security tickets exist only for cross-cutting controls.
- Labels: the feature label, plus `security` where an SR applies.
- Every story touching records includes X-ORG and X-VET in "Done when".

### 7.1 Epics

| Epic | Name | Scope | Security requirements | Label |
| --- | --- | --- | --- | --- |
| E0 | Platform security foundations | Must-fix items B1 to B6, SR-9, SR-16 | SR-9, SR-16 | `platform` |
| E1 | Veteran account and access | Sign-up, sign-in, sessions, recovery, profile, privacy notice, account closure | SR-2, SR-10, SR-14, SR-17 | `feature-website-login` |
| E2 | Intake and assignment | Intake queue, assignment, reassignment, duplicates | SR-1, SR-4, SR-5 | `feature-records-uploads` |
| E3 | Case, eligibility and claim status | Case view, claim status, eligibility checks, notes, closure | SR-1, SR-5 | `feature-records-uploads` |
| E4 | Documents | Upload, scan, download | SR-1, SR-5 | `feature-records-uploads` |
| E5 | Notifications | Contentless email | SR-14 | `feature-notifications` |
| E6 | Chatbot | General help, handoff, kill switch | SR-6, SR-15, SR-17 | `feature-chatbot` |
| E7 | Partner API | Partner registration, referrals, keys | SR-7 | `feature-partner-api` |
| E8 | Staff accounts and support | Staff identity, admin portal, leavers, support lookups | SR-3, SR-4, SR-11 | `feature-admin-portal` |
| E9 | Reporting and grants | Dashboard, grant report, award periods | SR-1, SR-5 | `feature-reporting` |
| E10 | Retention and privacy | Retention job, PIAs | SR-13, SR-17 | `feature-privacy` |
| E11 | Audit, detection and response | Audit trail, security log, alerting, playbooks | SR-8, SR-12, SR-15 | `feature-logging` |

### 7.2 Stories and tasks

| Draft ID | Type | Epic | Summary | Requirements | Status |
| --- | --- | --- | --- | --- | --- |
| T-B1 | Task | E0 | Make the repo private, protect main, remove unused apps, turn on 2FA | Security review B1 | Open (do first) |
| T-B2 | Task | E0 | Add CI that runs gitleaks, the tests, SAST and a dependency scan on every pull request | Security review B2 | Open (do first) |
| T-B3 | Task | E0 | Settle the chatbot's scope in one place: own case status only, read-only tool (decided 2026-12-17) | Security review B3 | Decided; update the sources |
| T-B4 | Task | E0 | Settle the chatbot cap at 20 | Security review B4 | Open (do first) |
| T-B5 | Task | E0 | Align the Data inventory with the agreed requirements | Security review B5 | Open (do first) |
| T-B6 | Task | E0 | Decide how the API holds credentials | Security review B6 | Open (do first) |
| T-SR16 | Task | E0 | CI pipeline: gitleaks, tests, SAST, dependency scan, SBOM | SR-9, SR-16, NFR-17, NFR-37 | Proposed |
| US-01 | Story | E1 | As a veteran, I want to create an account so that I can start a case online. | FR-04 | Ready |
| US-02 | Story | E1 | As a veteran, I want to sign in so that I can see my case. | FR-05 | Ready |
| US-03 | Story | E1 | As a veteran on a shared computer, I want my session to end when I leave so that the next person can't see my case. | FR-05, FR-38 | Ready |
| US-04 | Story | E1 | As a veteran, I want to reset my password by email so that I can get back in alone. | FR-06 | Ready |
| US-05 | Story | E1 | As a veteran who lost access to my email, I want my caseworker to help me in person so that I don't lose my case. | FR-07 | Ready |
| US-33 | Story | E1 | As a veteran, I want to update my contact details so that updates reach me. | FR-28 | Ready |
| US-35 | Story | E1 | As a veteran, I want a plain privacy notice so that I know who sees my information. | FR-31 | Ready |
| US-40 | Story | E1 | As a veteran, I want to close my account so that I can stop using the service. | - | Ready |
| US-41 | Story | E1 | As a veteran on a shared computer, I want an old session to end when I sign in elsewhere so that nobody can keep using it. | - | Ready |
| US-06 | Story | E2 | As a veteran, I want to start a case so that VeteranAid can help me. | FR-08 | Ready |
| US-07 | Story | E2 | As a PM, I want an intake queue so that every new case gets a caseworker. | FR-09, FR-10, FR-29 | Ready |
| US-08 | Story | E2 | As a PM, I want to reassign a case so that work continues when a caseworker is absent or leaving. | FR-10, FR-29 | Ready |
| US-09 | Story | E2 | As a caseworker, I want possible duplicate cases flagged so that one veteran has one case. | FR-11 | Ready |
| US-10 | Story | E3 | As a veteran, I want to see my case and claim status so that I know where things stand. | FR-12 | Ready |
| US-11 | Story | E3 | As a caseworker, I want to see only my assigned cases so that I work on the right veterans. | - | Ready |
| US-12 | Story | E3 | As a caseworker, I want to update claim status so that the veteran sees accurate progress. | FR-12 | Ready |
| US-13 | Story | E3 | As a caseworker, I want to close a case so that finished or moved cases stop appearing as active. | FR-13 | Ready |
| US-31 | Story | E3 | As a caseworker, I want to record eligibility and income check results so that the claim is built on checked facts. | FR-26 | Ready |
| US-32 | Story | E3 | As a caseworker, I want case notes so that I remember what was agreed. | FR-27 | Ready |
| US-14 | Story | E4 | As a veteran, I want to upload documents so that my caseworker has what the claim needs. | FR-14 | Ready |
| US-15 | Story | E4 | As a veteran, I want to download my own documents so that I keep copies, including before a state move. | FR-15 | Ready |
| US-16 | Story | E4 | As a caseworker, I want to download my assigned veterans' documents so that I can prepare claims. | FR-15 | Ready |
| US-17 | Story | E5 | As a veteran, I want an email when something changes so that I sign in at the right time. | FR-16 | Ready |
| US-18 | Story | E6 | As a veteran, I want to ask general questions any time so that I get help outside office hours. | FR-17 | Ready |
| US-19 | Story | E6 | As a veteran, I want to hand off to my caseworker so that a person handles my case. | FR-17 | Ready |
| US-20 | Story | E7 | As a partner, I want to submit a referral so that a veteran I serve gets help. | FR-18, FR-35 | Ready |
| US-21 | Story | E7 | As a partner, I want to check my referral's status so that I can follow up. | FR-18 | Ready |
| US-22 | Story | E7 | As a partner, I want to withdraw a referral so that mistakes don't become cases. | FR-18 | Ready |
| US-23 | Story | E7 | As a staff admin, I want to revoke a partner's key so that a former partner loses access. | FR-19, FR-35 | Ready |
| US-38 | Story | E7 | As a staff admin, I want to register a partner so that only real partners can send referrals. | - | Ready |
| US-24 | Story | E8 | As a staff admin, I want to create staff accounts with one role and one organization so that each person has the least access they need. | FR-19 | Ready |
| US-25 | Story | E8 | As staff, I want to sign in to the admin portal with MFA so that a stolen password is not enough. | FR-20 | Ready |
| US-26 | Story | E8 | As a staff admin, I want to disable a leaver's account so that access ends with employment. | FR-19, FR-29 | Ready |
| US-27 | Story | E8 | As a staff admin, I want to help a locked-out veteran so that they can get back in without me seeing their case. | FR-06, FR-32 | Ready |
| US-36 | Story | E8 | As a staff admin, I want to look up an account by exact email so that I can unlock it without seeing the veteran's details. | - | Ready |
| US-28 | Story | E9 | As a PM, I want aggregate figures for my organization so that I can manage the program. | FR-21 | Ready |
| US-29 | Story | E9 | As a PM, I want a grant report for my organization so that I can send it to the grant officer on time. | FR-22 | Ready |
| US-37 | Story | E9 | As a program manager, I want each case linked to its grant award period so that reports and retention are correct. | - | Ready |
| US-30 | Story | E10 | As the founder, I want records deleted after the retention period so that we don't hold data we no longer need. | FR-23, FR-34, FR-37 | Ready |
| US-34 | Story | E11 | As the security engineer, I want an audit trail so that I can prove who saw or changed what. | FR-29, FR-30 | Ready |
| US-39 | Story | E11 | As the security engineer, I want alerts on suspicious patterns so that attacks are noticed while they happen. | FR-36 | Ready |
| T-SR15 | Task | E11 | Detection rules D01 to D12 and the AI kill switch | SR-15, FR-36, NFR-42 | Proposed |
| T-SR17 | Task | E10 | Privacy impact assessments: chatbot and uploads (then HMIS) | SR-17 | Proposed |
| T-SR13 | Task | E10 | Per-state backups and a quarterly restore drill | SR-13, NFR-02, NFR-03, NFR-39 | Proposed |
| T-SRUPD | Task | E0 | Update Confluence "Security requirements" and Jira VAID-16 to VAID-24 to the agreed SR text | SR-1 to SR-9 | After founder agreement |

### 7.3 Existing Jira tickets

| Ticket | Action |
| --- | --- |
| VAID-16 to VAID-24 (SR-1 to SR-9) | Keep. Update the text once the founder agrees section 5.1. Assign an owner to each. Link each to the stories it protects ("relates to") |
| VAID-5 (Session 2 epic) | Re-plan around epics E0 to E3 for the first build: login, roles, admin portal, organization separation. Then run the baseline scan tagged `v0.1-before` |
| VAID-1, VAID-2, VAID-3 | Placeholder tickets. Close them, or delete them with the founder's approval |
| VAID-6, VAID-15 | Still open from Session 1 |

## 8. Open decisions (founder)

| # | Decision | Recommendation |
| --- | --- | --- |
| 1 | B3: the chatbot reads no case data in release one | **Decided 2026-12-17: own case status only, through one read-only tool with the veteran's own token** |
| 2 | B6: one API container per state | Agree |
| 3 | Store SSNs? (C34) | No. Store the VA file number only if a claim needs it, masked to the last 4 digits |
| 4 | HMIS data sharing per state (C35) | Add as an external system with its own requirements and PIA before the profile and referral stories |
| 5 | AS-57: monthly hosting budget (NFR-43) | Decided 2026-12-16: $25 a month for the demo and showcase account |
| 6 | Proposed SR changes and SR-10 to SR-17 | Agree, then update Confluence and Jira |
| 7 | Risk register sign-off (`docs/security/risk-register.md`) | Founder signs each risk |
| 8 | County or region in the intake queue (R15) | Keep county; accept R15 |
| 9 | Name a data owner per state per data set | The program manager of each state |

## 9. Traceability

- Every FR lists its stories (section 3), and every story lists its FRs (section 7.2).
- NFRs are tested as stated in section 4.
- SR tests are in `docs/security/test-plan.md`.
- Threats are in `docs/security/threat-model.md`.
- Risks are in `docs/security/risk-register.md`.
- Detection and playbooks are in `docs/security/detection-and-response.md`.

