# VeteranAid requirements: functional and non-functional

| Field | Value |
| --- | --- |
| Version | v2.6, 2026-12-17 (chat transcript retention 30 days; architecture v2) |
| Source | Product requirements draft v2 (Claude project doc `2026-12-01_veteranaid-product-requirements_v2`), plus the security rules in CLAUDE.md |
| Owner | Product Owner (Claude). Ratified by Loic Djamen, founder |
| Next reviews | Enterprise architect, then secure design (AI Security Engineer) |
| Data | Fictional. All people and figures are invented |

## How to read the Status column

| Status | Meaning | Can Claude Code build it? |
| --- | --- | --- |
| **Ready** | Agreed by the founder or already a project rule | Yes, once it has a Jira ticket with tests |
| **Blocked: AS-xx** | Agreed in principle, but one value waits on a founder decision. None at v2.4 | Not the blocked part |
| **Proposed** | Recommended, not yet agreed. None at v2.3 | No |

Two standing tests apply to every requirement that touches records:
- **X-ORG:** a user from the other organization gets "not found", and access_denied is logged with reason wrong_org.
- **X-VET:** veteran A gets "not found" for veteran B's record, and access_denied is logged.

## Functional requirements

Priority is MoSCoW for release one (Must, Should, Could, Won't).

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
| FR-17 | Chatbot | General-help chatbot. It may read **the signed-in veteran's own case status only** (stage, last-updated date, next step, stale flag) through one read-only tool that uses the veteran's own token; no documents, notes, names or IDs (AS-09, changed 2026-12-17). No eligibility decisions, legal advice or promises. Handoff to the caseworker without the chat text. Cap of 20 messages per veteran per day. Transcripts are kept only for abuse and safety review, readable only by the security engineer, for 30 days. [EA M1] | Must | US-18, US-19 | Ready |
| FR-18 | Partner API | Each partner is registered to one organization. Submit a referral (it goes to that organization's intake queue), read the status of own referrals, withdraw while the status is "received". | Must | US-20 to US-22 | Ready |
| FR-19 | Staff admin | Staff identities live only in the single staff identity provider, Amazon Cognito (decision 2026-12-16), which creates, disables and resets them. Our system maps each staff identity to exactly one role and one organization, and refuses staff with no mapping. A staff admin cannot remove a caseworker's mapping while the caseworker has assigned cases. Revoke partner keys within 1 business day of a partnership ending. [EA H1] | Must | US-23, US-24, US-26 | Ready |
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

## Non-functional requirements

| ID | Category | Requirement | Target | How tested | Status |
| --- | --- | --- | --- | --- | --- |
| NFR-01 | Availability | Veteran site, admin portal and partner API are up (production profile; the demo profile accepts lower availability, HLD 7.3) | ≥ 99.5% per calendar month | Uptime check every minute; monthly report | Ready |
| NFR-02 | Recovery | Maximum data loss (RPO), per organization and for identity (production profile) | ≤ 24 hours | Quarterly restore drill per organization against a known record, then the X-ORG test [EA H6] | Ready |
| NFR-03 | Recovery | Time to restore service (RTO) (production profile) | ≤ 8 hours | Same drill, timed to passing smoke tests and the X-ORG test | Ready |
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

## Agreed decisions (2026-12-01)

Agreed by the founder on 2026-12-01. These values are now part of the requirements above.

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

Full stories, personas, infrastructure needs and open questions are in the v2 product requirements draft.

## Changes in v2.3 (enterprise architect review, agreed 2026-12-01)

Source: `docs/architecture/2026-12-01_requirements-review.md`. Rows changed by the review are tagged [EA Hx], [EA Mx] or [EA Lx].

| Finding | Change |
| --- | --- |
| H1 | FR-19, FR-20, NFR-18: one identity source for staff, with MFA enforced there |
| H2 | FR-32: staff admin finds veteran accounts by exact email only, status only |
| H3 | FR-33: shared security log and audit trail hold no veteran data; security engineer only |
| H4 | FR-11: possible duplicates go to program managers as case ID pairs |
| H5 | FR-34, FR-23, NFR-11: each case is tied to its grant award period |
| H6 | NFR-02, NFR-03, NFR-39: backups and restores per organization |
| H7 | NFR-40: fake data only, in every environment |
| H8 | FR-35: partner registration and key issue |
| H9 | NFR-41: API p95 ≤ 1 second at 50 users |
| M1 | FR-17, FR-23, NFR-11: chat transcripts kept 30 days, for safety review only |
| M2 | FR-22: grant report download and audit |
| M3 | FR-36, NFR-42: security alerting |
| M4 | NFR-43: hosting budget (amount open: AS-57) |
| M5 | FR-07: notice to the old email |
| M6 | FR-16, NFR-09: neutral sender and subject |
| M7 | FR-37: veteran closes account |
| M8 | Stories for FR-26 to FR-38 below |
| M9 | No change: the architecture's interface catalog becomes the X-ORG and X-VET endpoint list |
| L1 | FR-35: one registration per state |
| L2 | Open: the security engineer assesses whether county should be a region |
| L3 | FR-38: one active session per veteran |

| ID | Open value | Unblocks |
| --- | --- | --- |
| AS-57 | $25 a month for the demo and showcase account; agreed 2026-12-16 | NFR-43 |
| AS-58 | Success metric: the percentage of new cases assigned to a caseworker within 2 business days (target from AS-42), reported per organization; agreed 2026-12-17 | US-28, FR-21 |

## Stories for FR-26 to FR-38 (v2.3)

Each also carries X-ORG and X-VET where it touches records.

**US-31 (FR-26)** As a caseworker, I want to record eligibility and income check results so that the claim is built on checked facts.
- Given an assigned case, when I record a check result, then it is saved with my ID and the date.
- Unhappy: Given a case not assigned to me, then the response is "not found". The system never sets an eligibility result by itself.

**US-32 (FR-27)** As a caseworker, I want case notes so that I remember what was agreed.
- Given an assigned case, when I add a note, then only the currently assigned caseworker can read it.
- Unhappy: Given a veteran, PM or staff admin requests the notes, then the response is "not found".

**US-33 (FR-28)** As a veteran, I want to update my contact details so that updates reach me.
- Given I enter my password and a new email, when I confirm through the link sent to the new email, then the email changes and the old email gets a contentless notice.
- Unhappy: Given a wrong password, then nothing changes.

**US-34 (FR-29, FR-30, FR-33)** As the security engineer, I want an audit trail so that I can prove who saw or changed what.
- Given a record view, download, assignment or account change, then an audit entry records who, when, the ID and the organization, with no veteran data.
- Unhappy: Given any role other than the security engineer, when it requests the audit trail, then it is denied and access_denied is logged.

**US-35 (FR-31)** As a veteran, I want a plain privacy notice so that I know who sees my information.
- Given sign-up, when I reach the last step, then I see the notice and must agree before the account is created.
- Unhappy: Given I decline, then no account is created and nothing is stored.

**US-36 (FR-32)** As a staff admin, I want to look up an account by exact email so that I can unlock it without seeing the veteran's details.
- Given an exact email, when I search, then I see only the status, with unlock and re-send reset.
- Unhappy: Given a partial email or a name, then no result is returned.

**US-37 (FR-34)** As a program manager, I want each case linked to its grant award period so that reports and retention are correct.
- Given a new case, when it is assigned, then it records the current award period of its organization.
- Unhappy: Given an award period from the other organization, then it cannot be chosen.

**US-38 (FR-35)** As a staff admin, I want to register a partner so that only real partners can send referrals.
- Given a new partner and one organization, when I register it, then the key is shown once and only its hash is stored.
- Unhappy: Given I try to view the key later, then only its creation date and last use are shown.

**US-39 (FR-36)** As the security engineer, I want alerts on suspicious patterns so that attacks are noticed while they happen.
- Given 10 access_denied events from one user in 10 minutes, then I get an alert within 15 minutes.
- Unhappy: Given the alert cannot be sent, then the failure itself is logged and retried.

**US-40 (FR-37)** As a veteran, I want to close my account so that I can stop using the service.
- Given I confirm with my password, then sign-in stops and my caseworker is told the account is closed.
- Unhappy: Given records still inside retention, then they are kept until retention ends.

**US-41 (FR-38)** As a veteran on a shared computer, I want an old session to end when I sign in elsewhere so that nobody can keep using it.
- Given an active session, when I sign in on another device, then the first session ends.
- Unhappy: Given the old session sends a request, then it is treated as signed out.

## Changes in v2.4 (design for production, deploy on demand, agreed 2026-12-16)

| Change | Rows |
| --- | --- |
| AS-57 set to $25 a month for the demo and showcase account; NFR-43 now Ready | AS-57, NFR-43 |
| Availability and recovery targets apply to the production profile | NFR-01 to NFR-03 |
| New: security parity across profiles, required tags, demo teardown | NFR-44, NFR-45, NFR-46 |

No existing ID changed. See `docs/architecture/hld.md` v0.3, section 7.3.

## Changes in v2.5 (founder decisions, agreed 2026-12-17)

| Change | Rows |
| --- | --- |
| AS-09 changed: the chatbot may read the signed-in veteran's own case status only, through one read-only tool that uses the veteran's own token. It was "reads no case data" | AS-09 (product requirements v2), FR-17 |
| New: success metric | AS-58 |
| One term for Maryland and Virginia: "organization"; US English everywhere | All (applied in the presentation pass) |

No existing ID changed or removed.

## Changes in v2.6 (founder decisions, agreed 2026-12-17)

| Change | Rows |
| --- | --- |
| Chat transcript retention is 30 days, readable only by the security engineer (FR-17 already says so). AS-08 keeps 3 years for case records; its 90-day transcript value is replaced | AS-08 (product requirements v2), FR-17 |
| Architecture v2 is the design of record: `docs/architecture/v2/architecture-v2.md` | All |

No existing ID changed or removed.
