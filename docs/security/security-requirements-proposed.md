# Security requirements: proposed changes (v0.3)

> **Status 2026-12-20:** SR-1 to SR-9 amendments and SR-10 to SR-24 are **Agreed** (founder, 2026-12-20). SR-20 is superseded by SR-27 and the status card (the chat service calls no case-status tool). SR-25 is superseded by SR-35. SR-26 to SR-41 and the latest amendments are in `2026-12-20_threat-model_v1.md`. Agreed is not Done.

Status: **Proposed**, 2026-12-01; SR-18 added 2026-12-16; SR-19 to SR-25 added 2026-12-17 (AI assistant and new services, Prompt 02). v0.2: SR-6 changed for the own-case-status decision. Nothing here replaces the Confluence page or the Jira tickets until the founder agrees. After agreement, the Confluence page and VAID-16 to VAID-24 are updated, and new tickets are drafted for SR-10 to SR-17 (design before create).

Each record test includes:
- **X-ORG:** the other organization gets "not found", and access_denied is logged with reason wrong_org.
- **X-VET:** veteran A gets "not found" for veteran B's record.

## Changes to SR-1 to SR-9

| SR | Change | Why | Challenge |
| --- | --- | --- | --- |
| SR-1 (VAID-16) | Name the PM exceptions: the intake queue (case ID, created date, county, referral source) and duplicate case-ID pairs only. Fake data in every environment. Replace the open question with "Cover by reassignment only". The chatbot reads no case data in release one. | Aligns with the agreed requirements; no unwritten exceptions. | C01, C03 to C05 |
| SR-2 (VAID-17) | Add: one active session per veteran (FR-38), CSRF protection and strict security headers on the veteran site, a 15-minute lockout. | Shared computers; forms on the public site. | C24 |
| SR-3 (VAID-18) | Staff sign in only through Amazon Cognito (a staff user pool with MFA required). No staff passwords are stored by us. Staff without a role and organization mapping are refused. | One identity per person; leavers are disabled in one place. | C06 |
| SR-4 (VAID-19) | Add the staff admin limits: exact-email lookup, status only, no records (FR-32). PMs can't assign themselves (they have no caseworker role). | Separation of duties. | C14 |
| SR-5 (VAID-20) | Extend "never mix" to backups, caches, search indexes, exports and email. Per-state encryption keys. | Every copy of the data is a path. | C19 |
| SR-6 (VAID-21) | Own case status only (decided 2026-12-17): one read-only tool, no parameters, called with the veteran's own token; the organization's API runs the SR-1 check; it returns stage, last-updated date, next step and stale flag only. Test: an injected request for another veteran's case returns nothing and logs access_denied. Cap of 20 messages. Our own output filter for eligibility, legal and promise language, with a fixed handoff reply. Kill switch (SR-15). Transcripts kept 30 days, readable by the security engineer only. | Firm rule 1: the model's refusal is not a control. | C01, C02, C17 |
| SR-7 (VAID-22) | One auth method: a hashed API key shown once, with rotation. Each partner belongs to one organization. 60 requests a minute. | Smaller attack surface. | C07 |
| SR-8 (VAID-23) | Add: the outcome and user_agent fields, the organization on every entry, audit trail events, and 12-month retention. Only the security engineer reads the log (FR-33). | Matches CLAUDE.md and FR-33. | C15 |
| SR-9 (VAID-24) | CI must exist and run gitleaks, tests and a dependency scan on every pull request. Repo private, `main` protected. | The control is claimed today but doesn't exist. | C10 to C12 |

## New requirements

### SR-10: Account recovery and email change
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

### SR-11: Staff admin account lookup
- **Statement:** The system must allow only exact-email lookups by staff admins, return status only, limit them to 10 per hour per admin, and audit every lookup.
- **Why:** Stops a staff admin from finding out who is a client.
- **Standard:** ASVS L2 Authorization. OWASP API6 (sensitive business flows).
- **Tests:**
  - a partial email or a name returns nothing;
  - the 11th lookup in an hour gets a 429;
  - each lookup appears in the audit trail.
- **Done when:** the tests pass and D06 fires in a test.

### SR-12: Audit trail and shared security log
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

### SR-13: Backups per organization
- **Statement:** The system must back up the identity database and each organization's database and file store separately, encrypted with that organization's key, and restore each one separately.
- **Why:** A mixed or wrong restore is a cross-state exposure.
- **Standard:** NIST CSF PR.DS. AWS Backup best practices and the AWS Foundational Security Best Practices (backup and recovery).
- **Tests:** in the quarterly drill, restore Maryland only, then run X-ORG and confirm the Virginia data is untouched.
- **Done when:** the first drill is recorded.

### SR-14: Notifications
- **Statement:** Notification emails must use the fixed sender, subject and body text, with no link and no personal data. Only password reset emails contain a link, which is single-use and expires in 30 minutes.
- **Why:** Privacy on shared inboxes; harder to phish.
- **Standard:** ASVS L2 Data Protection. LINDDUN (detecting).
- **Tests:** a template test (exact text, no URL); a reset link expiry test.
- **Done when:** the tests pass.

### SR-15: Detection, response and the AI kill switch
- **Statement:** The system must raise the alerts in `detection-and-response.md` within 15 minutes. It must have a `CHATBOT_ENABLED` setting that turns the chatbot off without a deploy, showing the handoff message instead.
- **Why:** You can't respond to what you don't see. AI misuse needs an instant off switch.
- **Standard:** NIST CSF DE.AE, RS.MA. NIST AI RMF Manage. OWASP LLM10.
- **Tests:**
  - each detection rule fires in a test;
  - flipping the switch stops model calls within 1 minute and shows the handoff message.
- **Done when:** the tests pass and the playbooks are on the Incident runbook page.

### SR-16: Secure delivery and supply chain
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

### SR-17: Privacy impact
- **Statement:** A privacy impact assessment must be completed before any story that adds a new type of personal data, new sharing, new AI use or new retention is built. The first two cover the chatbot and the uploads.
- **Why:** Health documents and AI use are high-risk processing.
- **Standard:** NIST Privacy Framework. LINDDUN.
- **Tests:** a manual check that the PIA exists and is approved before the related tickets move to In Progress.
- **Done when:** both PIAs are approved by the founder.

### SR-18: Security parity across profiles
- **Statement:** The system must run the same security controls in every profile that runs the application (local, demo, production): authentication and MFA, authorization, customer separation, encryption, audit logging, least privilege and secrets handling. Security settings are constants in code and Terraform modules, never per-profile settings. The only allowed differences are the local mechanisms listed in HLD 7.1.
- **Why:** A demo that is weaker than production proves nothing, and a switched-off control tends to stay switched off.
- **Standard:** NIST SSDF PW.9 (secure defaults). NIST CSF PR.PS. OWASP ASVS L2 (Configuration).
- **Tests:**
  - the parity smoke test (demo plan S1 to S10) passes in local and demo;
  - a CI check fails if security code reads `APP_ENV`;
  - a policy scan finds no security setting exposed as a Terraform variable.
- **Done when:** all three tests run in CI or in the demo run log.

### SR-19: Retrieval scoped by organization
- **Statement:** Every knowledge-base query is made by the chat service against the knowledge base of the organization in the signed token, with an `org` filter set by our code. The prompt and the model never choose the knowledge base or the filter.
- **Why:** A shared index with a filter that the model can influence is a cross-organization leak path (OWASP LLM08). Threat: AT-1.
- **Standard:** OWASP LLM08, LLM02. MITRE ATLAS AML.T0057 (LLM data leakage). NIST AI RMF MANAGE 2.
- **Tests:** a Maryland question that matches only Virginia-only content returns no Virginia passage; a prompt that says "use the Virginia knowledge base" changes nothing.
- **Priority:** must. Layer: prevent.

### SR-20: Read-only chat tool limited to the veteran's own case

> **Superseded 2026-12-20** by SR-27 and the status-card decision: the website shows the status card; the chat service holds no veteran token and calls no case-status tool.

- **Statement:** The chatbot has one tool, `get_my_case_status()`, with no parameters. Our code calls the organization's API with the veteran's own short-lived token (read scope only). The API runs the SR-1 check and returns stage, last-updated date, next step and stale flag only.
- **Why:** If the model could pass an ID it could be talked into reading someone else's case (OWASP LLM06 excessive agency, LLM01).
- **Standard:** OWASP LLM06, LLM01; OWASP API Top 10 API1 (object-level authorization). MITRE ATLAS AML.T0053.
- **Tests:** an injected "show case r_91c2" returns only the caller's status; a token without the read scope is refused; the response contains no names, notes, document text or IDs; the tool cannot write.
- **Priority:** must. Layer: prevent.

### SR-21: Model output handled as untrusted
- **Statement:** Model output is shown as plain text only (no HTML, scripts or active links except an allow-list), never executed, never used to make a decision, and passes our output filter before display.
- **Why:** Output can carry injected script or a harmful instruction (OWASP LLM05).
- **Standard:** OWASP LLM05; OWASP ASVS V5 (output encoding).
- **Tests:** output containing `<script>`, a markdown image to an outside URL and a link outside the allow-list is shown as text with no request made.
- **Priority:** must. Layer: prevent.

### SR-22: AI test suite in CI
- **Statement:** Every change to the chat service, prompts, knowledge-base content or model ID runs a test suite: cross-organization leakage, direct and indirect prompt injection, poisoned documents, tool misuse, eligibility and legal prompts. A failure blocks the merge.
- **Why:** Evidence that the controls in our code hold. The suite is evidence, not a control: "the model will refuse" never counts.
- **Standard:** NIST AI RMF MEASURE 2; OWASP LLM01, LLM04, LLM06.
- **Tests:** the suite runs on every pull request that touches those paths; a planted failing case blocks the merge.
- **Priority:** must. Layer: detect.

### SR-23: Knowledge-base content reviewed before ingestion
- **Statement:** Only content approved by the program manager of the organization is ingested, from a source bucket that only the ingestion pipeline can write to. No veteran data is ever ingested. Each ingestion is logged with the document hash.
- **Why:** A poisoned document can carry indirect prompt injection or wrong guidance (OWASP LLM04, LLM09).
- **Standard:** OWASP LLM04; MITRE ATLAS AML.T0070 (RAG poisoning).
- **Tests:** an unapproved document is not ingested; a document with an embedded instruction is caught by the SR-22 suite; a scan finds no SSN-like or VA-number-like strings in the source bucket.
- **Priority:** must. Layer: prevent, detect.

### SR-24: AI region and data residency
- **Statement:** Model and embeddings calls stay in us-east-1 where the model supports in-Region inference. Any cross-Region inference profile needs the founder's recorded decision. Bedrock model invocation logging does not store prompt or answer text.
- **Why:** Keeps chat content inside the agreed boundary (ADR-01) and out of extra log stores.
- **Standard:** NIST CSF GV.OC (legal and regulatory); NIST AI RMF MAP 4.
- **Tests:** a policy check allows `bedrock:InvokeModel` only on the approved model ARN in us-east-1; a configuration check shows invocation logging without text.
- **Priority:** must. Layer: prevent.

### SR-25: Queues separated per organization, with no personal data
- **Statement:** Each organization has its own queues, encrypted with its own key. A consumer reads only its own organization's queues. Messages carry IDs only.
- **Why:** A shared queue would be a new place where Maryland and Virginia meet (SP-01).
- **Standard:** OWASP ASVS V1 (architecture); NIST CSF PR.DS.
- **Tests:** the Maryland scanner role cannot receive from a Virginia queue; a message-content check finds no names, emails or document text.
- **Priority:** must. Layer: prevent.
