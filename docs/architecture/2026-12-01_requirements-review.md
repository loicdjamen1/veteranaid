# Enterprise architect: requirements review and challenge

> Note (2026-12-16): the cloud is now AWS and staff identity is Amazon Cognito (see `docs/decisions.md`). References to Entra ID below are as of this review's date.

| Field | Value |
| --- | --- |
| Date | 2026-12-01 |
| Reviewer | Enterprise Architect (Claude, skill togaf-enterprise-architect), Step 1 |
| Reviewed | `docs/requirements.md` v2.2 (31 FRs, 38 NFRs, all Ready), product requirements draft v2 (personas, US-01 to US-30, INF-01 to INF-16) |
| Context read | Project instructions, CLAUDE.md, `docs/decisions.md`, `docs/architecture.drawio` |
| Goes to | Product Owner (owns the requirements). Nothing below changes a requirement until the founder agrees it |
| Data | Fictional |

## Step 0: tailoring

**Depth:** small project, so a light ADM pass from Preliminary to F, with G and H as checklists. VeteranAid has one product, one team and one founder who signs off.

**Decision owner:** Loic Djamen.

## Verdict

**Ready for design with changes.** The requirements are well numbered, tested and agreed. They still have 9 high-severity findings, which break the "Maryland and Virginia never mix" rule, the SR-1 rule or an earlier decision, or which can't be designed without an answer. Resolve those before Phase B (business), C (data and applications) and D (technology). The medium and low findings can be settled during design.

## Findings

Severity:
- **High:** blocks design, or conflicts with a rule or decision.
- **Medium:** design can start, but the gap must close before build.
- **Low:** note for later.

### High

| # | Requirement ID | Check | Finding | Why it matters | Recommended change |
| --- | --- | --- | --- | --- | --- |
| H1 | FR-19, FR-20, NFR-18, US-24 to US-26 | Consistent | Staff accounts, MFA and disabling are written as features of our own system. The 2026-11-16 decision says staff sign in with Entra ID. | If both are built, staff have two identities and leavers can stay active in one of them. That's a classic account-takeover gap. | One identity source for staff. Recommend Entra ID for staff (it handles MFA, disabling and password resets); our system only maps each Entra user to one role and one organization. Veterans and partners stay in our identity database. The founder ratifies the 2026-11-16 decision. |
| H2 | US-27, FR-06, AS-02 | Consistent | To unlock a veteran or re-send a reset, a staff admin must find the veteran's account. Searching or browsing veteran accounts shows names or emails from both states. | Rule: staff admins never see veteran records. An account list is personal data from both organizations on one screen. | The staff admin finds an account only by the exact email the veteran gives, and sees only the account status (active, locked, unverified). No list, no partial search, no name. |
| H3 | FR-24, FR-29, FR-30, NFR-33 | Consistent | The security log and the audit trail cover both organizations. Project rule 1 says no path, including logs, may cross organizations. | A shared log isn't a leak if it holds no veteran data, but today no requirement says who may read it or what it may hold. | Add a requirement: the security log and the audit trail hold IDs, roles, organizations and reasons only (no veteran data); only the security engineer role can read them; each entry carries its organization. Record a decision that this shared store is allowed under rule 1. |
| H4 | FR-11, US-09 | Consistent | A possible-duplicate flag appears when a caseworker views a case. The match may be a case assigned to another caseworker. | The flag reveals that another case exists for this veteran. That's information the caseworker is not assigned to see (SR-1). | Send possible matches to the program manager's intake view as a pair of case IDs only. The PM reassigns both to one caseworker, who then confirms and links them. |
| H5 | FR-23, NFR-11, AS-08 | Complete | Retention is "3 years after the grant's final financial report". No requirement links a case to a grant award period, and that report's date isn't stored anywhere. | Without it, the retention job can't work out when to delete, so data is either kept forever or deleted too early. | Add an FR: each case records the grant award period that funded it, and each award period records the date its final financial report was submitted. Retention counts from that date. |
| H6 | NFR-02, NFR-03, INF-02, INF-03 | Complete | Backups and restores are specified once for the whole system. | A combined backup, or a restore of the wrong set, can put one state's data in the other's database. That's a cross-organization path. | Backups are taken, stored and restored per organization (plus identity). The restore drill runs per organization, and then the X-ORG test runs. |
| H7 | AS-24 vs project rule 6 | Consistent | AS-24 says fake data "outside production". Project rule 6 says fake data only, with no exception. | "Outside production" implies production may hold real data. For this course project, nothing should. | Reword it as "Fake data only, in every environment, including production." |
| H8 | FR-18, FR-19, AS-31 | Complete | There are requirements for submitting referrals and revoking keys, but none for registering a partner or issuing its key. | The first key handover is where keys leak, for example by being emailed in plain text. | Add an FR: a staff admin registers a partner in one organization; the key is shown once, at creation, and only its hash is stored; rotation issues a new key and revokes the old one. |
| H9 | NFR-04, NFR-27 | Testable | Capacity is tested as "zero errors at 50 users". Page load is tested on the network. No target exists for server response time under load. | We can't size the platform in Phase D or prove the system stays usable at peak. | Add an NFR: API p95 response time ≤ 1 second at 50 concurrent users on seeded fake data. Load test in CI before release. |

### Medium

| # | Requirement ID | Check | Finding | Why it matters | Recommended change |
| --- | --- | --- | --- | --- | --- |
| M1 | FR-17, AS-08 | Consistent | The chatbot reads no case data, but its transcripts are kept for 90 days. The purpose of keeping them is not stated. | Data with no purpose should not be kept (data minimization). Transcripts are Restricted data. | State the purpose (abuse and safety review only), who may read them (the security engineer), and that they carry no account link after 30 days. Or don't store them at all. Recommend: keep 30 days, security engineer only. |
| M2 | FR-22, US-29 | Complete | The grant report's format and how it reaches the grant officer are not defined. | The report leaves our system. A wrong recipient or a wrong file is a cross-organization disclosure. | The PM downloads the report (CSV and PDF) for their own organization only; the file name and contents name the organization; download is audited. Sending it to the grant officer happens outside the system. |
| M3 | Detect (NIST CSF), FR-24 | Complete | Security events are logged, but nothing watches them. | A log that nobody reads finds nothing. Attacks such as ID guessing show up as bursts of access_denied events. | Add a requirement: alert the security engineer within 15 minutes on 10 or more access_denied events from one user or IP in 10 minutes, any wrong_org event, or 20 or more login_failed events in 10 minutes. |
| M4 | All | Complete | There is no cost ceiling for hosting. Only the chatbot has a spending limit. | Phase D product choices need a budget, and a nonprofit can't absorb surprise bills. | Add a constraint: a monthly hosting budget (founder to set), with alerts at 50%, 80% and 100%. |
| M5 | FR-07, US-05 | Complete | When the caseworker changes a veteran's email in person, the old email isn't told. | If the in-person check is fooled, the real veteran never finds out that their account was taken over. | Send a contentless notice to the old email when the email changes. Record the change in the audit trail. |
| M6 | FR-16, NFR-09 | Complete | Contentless email still shows the sender, "VeteranAid". | On a shared or watched inbox, the sender alone tells someone that the person is a homeless-services client. | Use a neutral sender name and subject line, for example "Account update". |
| M7 | US-30 | Complete | US-30 says a veteran's account "can be disabled" on request, but there is no FR for it. | Veterans need a way to stop using the service, even when their records must be kept. | Add an FR: a veteran can close their account; sign-in stops, and the records stay until retention ends. |
| M8 | FR-26 to FR-31 | Traceable | The six FRs added in v2.1 have no user stories or acceptance criteria. | Without stories there are no acceptance tests, so "done" can't be proven. | The Product Owner adds stories, each with Given/When/Then and one unhappy path. |
| M9 | NFR-05, NFR-06 | Testable | "Every record endpoint" has no list of endpoints to check against. | You can't prove every endpoint is covered without the list. | Covered by the architecture: the Phase C interface catalog becomes the list the X-ORG and X-VET tests run against. No change to the requirement needed. |

### Low

| # | Requirement ID | Check | Finding | Recommended change |
| --- | --- | --- | --- | --- |
| L1 | AS-31 | Complete | A partner that serves both states must register twice, with two keys. | Accept this. Record it as intended behavior, because it keeps each key inside one organization. |
| L2 | FR-09 | Consistent | County plus referral source in a small queue could point to one person in a rural county. | Ask the security engineer to assess whether county should become a region. |
| L3 | FR-05 | Complete | Concurrent sessions are not addressed. | Recommend one active session per veteran: a new sign-in ends the old one, which helps on shared computers. |

## Ready check

All 69 requirements are marked Ready. After this review, these should go back to Blocked until the findings are agreed:
- H1: FR-19, FR-20, NFR-18
- H2: US-27
- H4: FR-11
- H5: FR-23, NFR-11

The rest can be designed now.

## What the Product Owner should do next

1. Take H1 to H9 to the founder for agreement, one recommendation each.
2. Update `docs/requirements.md` and add stories for FR-26 to FR-31 (M8).
3. Hand back to the Enterprise Architect for the Preliminary phase (principles) and Phase A (vision).

## Resolution (2026-12-01)

The founder agreed every recommendation except two. M4's dollar amount stays open as AS-57, and L2 goes to the security engineer. The changes are in `docs/requirements.md` v2.3 under "Changes in v2.3". The "Ready check" above no longer applies, because the findings are agreed.
