# VeteranAid requirements: functional and non-functional

| Field | Value |
| --- | --- |
| Version | v2.2, 2026-12-01 (all open values agreed) |
| Source | Product requirements draft v2 (Claude project doc `2026-12-01_veteranaid-product-requirements_v2`), plus the security rules in CLAUDE.md |
| Owner | Product Owner (Claude). Ratified by Loic Djamen, founder |
| Next reviews | Enterprise architect, then secure design (AI Security Engineer) |
| Data | Fictional. All people and figures are invented |

## How to read the Status column

| Status | Meaning | Can Claude Code build it? |
| --- | --- | --- |
| **Ready** | Agreed by the founder or already a project rule | Yes, once it has a Jira ticket with tests |
| **Blocked: AS-xx** | Agreed in principle, but one value waits on a founder decision. None at v2.2 | Not the blocked part |
| **Proposed** | Recommended, not yet agreed. None at v2.2 | No |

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
| FR-07 | Sign-in | The assigned caseworker can record an in-person photo ID check and change a veteran's email. The reset goes to the new email. | Must | US-05 | Ready |
| FR-08 | Intake | One open case per veteran. A new case enters its organization's intake queue. | Must | US-06 | Ready |
| FR-09 | Intake | The intake queue shows only case ID, created date, county and referral source. | Must | US-07 | Ready |
| FR-10 | Assignment | Only a program manager of the same organization can assign or reassign. Access follows the current assignment at once. | Must | US-07, US-08 | Ready |
| FR-11 | Cases | Possible-duplicate flag within one organization. Linking is confirmed by the caseworker. No automatic merge. | Should | US-09 | Ready |
| FR-12 | Cases | Claim status is entered manually and shown with a "last updated" date. Stale flag after 30 days. | Must | US-10, US-12 | Ready |
| FR-13 | Cases | Case closure with a reason code: resolved, moved state, withdrawn, linked duplicate. Nothing is sent to the other organization. | Must | US-13 | Ready |
| FR-14 | Documents | Upload accepts PDF, JPEG and PNG, checked by content. Limits: 10 MB per file, 20 files per case. Statuses: checking, accepted, rejected (with a plain reason). Result within 5 minutes. | Must | US-14 | Ready |
| FR-15 | Documents | Accepted documents are served as downloads only, to the veteran and the assigned caseworker. After closure, the veteran keeps download access for 30 days. | Must | US-15, US-16 | Ready |
| FR-16 | Notifications | Contentless email ("You have an update, please sign in") on assignment, status change, document result and closure. | Should | US-17 | Ready |
| FR-17 | Chatbot | General-help chatbot. No case data. No eligibility decisions, legal advice or promises. Handoff to the caseworker without the chat text. Cap of 20 messages per veteran per day. | Must | US-18, US-19 | Ready |
| FR-18 | Partner API | Each partner is registered to one organization. Submit a referral (it goes to that organization's intake queue), read the status of own referrals, withdraw while the status is "received". | Must | US-20 to US-22 | Ready |
| FR-19 | Staff admin | Create and disable staff accounts (one role, one organization each). Revoke partner keys within 1 business day of a partnership ending. Cannot disable a caseworker who still has assigned cases. | Must | US-23, US-24, US-26 | Ready |
| FR-20 | Admin portal | The admin portal needs MFA. Veteran accounts cannot sign in to it. | Must | US-25 | Ready |
| FR-21 | Reporting | The program manager dashboard shows aggregate counts for their own organization only. | Must | US-28 | Ready |
| FR-22 | Reporting | Grant report for one organization and period, frozen at its as-of date. Later updates go into the next report. | Must | US-29 | Ready |
| FR-23 | Retention | Delete cases and documents 3 years after the grant's final financial report (confirm against grant terms). Delete chat transcripts after 90 days. | Could | US-30 | Ready |
| FR-24 | Security log | Log login_succeeded, login_failed and access_denied as JSON lines, with no personal data. | Must | All | Ready |
| FR-25 | Time | Store times in UTC and show them in America/New_York. Deadlines are whole dates. | Must | All | Ready |
| FR-26 | Eligibility | The assigned caseworker records eligibility and income check results on the case. The system never decides eligibility itself. | Must | New (Company story) | Ready |
| FR-27 | Case notes | The assigned caseworker adds and reads notes on the case. Veterans, program managers and staff admins cannot see notes. | Must | New (Data inventory) | Ready |
| FR-28 | Veteran profile | A veteran updates their own contact details. An email change needs the current password and verification of the new email. | Should | New | Ready |
| FR-29 | Audit trail | Every assignment, reassignment, closure, linking and staff account change records who, when and the case or account ID. | Must | US-07, US-08, US-26 | Ready |
| FR-30 | Audit trail | Every view or download of a veteran record records who, when and the record ID. | Should | New | Ready |
| FR-31 | Privacy | At sign-up the veteran sees a plain privacy notice (what is collected, who sees it, how long it is kept) and agrees before the account is created. | Must | New | Ready |

## Non-functional requirements

| ID | Category | Requirement | Target | How tested | Status |
| --- | --- | --- | --- | --- | --- |
| NFR-01 | Availability | Veteran site, admin portal and partner API are up | ≥ 99.5% per calendar month | Uptime check every minute; monthly report | Ready |
| NFR-02 | Recovery | Maximum data loss (RPO) | ≤ 24 hours | Quarterly restore drill against a known record | Ready |
| NFR-03 | Recovery | Time to restore service (RTO) | ≤ 8 hours | Same drill, timed to passing smoke tests | Ready |
| NFR-04 | Capacity | Release-one load | Per state: 300 active veterans, 8 caseworkers, 2 PMs. 15 partners. 50 concurrent users | Load test on seeded fake data; zero errors caused by load | Ready |
| NFR-05 | Separation | Cross-organization records returned | 0 | X-ORG test on every record endpoint in CI; a failure blocks release | Ready |
| NFR-06 | Separation | Cross-veteran records returned | 0 | X-VET test on every record endpoint in CI | Ready |
| NFR-07 | Sessions | Idle timeout, unaffected by clock changes | 15 minutes elapsed | Test with simulated ±1 hour daylight-saving jump | Ready |
| NFR-08 | Sign-in | Lockout threshold | 5 failed attempts | Test the 6th attempt | Ready |
| NFR-09 | Privacy | Personal fields in notification emails | 0 | Template test: body equals the approved fixed text | Ready |
| NFR-10 | Data quality | Stale claim status flag | 30 days | Test a case last updated 31 days ago | Ready |
| NFR-11 | Retention | Case and document retention; chat retention | 3 years after final financial report; 90 days | Retention job test with fake records either side of each limit | Ready |
| NFR-12 | Logging | Sensitive values in logs (passwords, tokens, keys, names, SSNs, VA file numbers, document text, chat text) | 0 | Log scan on CI test-run output | Ready |
| NFR-13 | Logging | Extra log lines injected through user input | 0 | Test with newline and control characters in inputs | Ready |
| NFR-14 | Security | Password storage | Argon2 hashes only | Unit test on stored value format; no plain text in the database | Ready |
| NFR-15 | Security | Session cookie flags | HttpOnly, Secure and SameSite on every session cookie | Response header test | Ready |
| NFR-16 | Security | SQL built from strings | 0 (parameterized queries only) | Static analysis rule in CI | Ready |
| NFR-17 | Security | Secrets committed to the repo | 0 | gitleaks before every commit and in CI; never bypassed | Ready |
| NFR-18 | Security | Staff accounts without MFA | 0 | Test: staff sign-in without MFA is refused | Ready |
| NFR-19 | Security | Partner keys stored in clear text | 0 (hash only) | Database check plus a unit test | Ready |
| NFR-20 | Security | Partner requests with unknown or invalid fields accepted | 0 | Schema tests with extra and malformed fields | Ready |
| NFR-21 | Uploads | Image metadata in served files | 0 | Upload a fake JPEG with EXIF data; check the served file | Ready |
| NFR-22 | Uploads | Documents served inline or without safe headers | 0 (Content-Disposition: attachment and X-Content-Type-Options: nosniff, from a separate origin) | Response header test | Ready |
| NFR-23 | Uploads | Files reachable before the malware scan passes | 0 | Test with the EICAR test file | Ready |
| NFR-24 | Chatbot | Names, IDs or document text in model requests | 0 | Redaction test with fake personal data; inspect the outgoing payload | Ready |
| NFR-25 | Chatbot | Spending | Hard spending limit on | Subscription setting check before each release | Ready |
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
