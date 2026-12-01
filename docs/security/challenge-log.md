# Security challenge log

Open until each row is resolved. Status: Open, Agreed, Rejected (with the founder's reason), Done (tested).

Targets: REQ = `docs/requirements.md` v2.3 · SR = Confluence "Security requirements" · ARCH = `docs/architecture.drawio` · REPO = GitHub settings and CI · CL = CLAUDE.md.

## Conflicts between sources

| # | Target | Challenge | Why it matters (plain words) | Required change | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | SR-1, SR-6, CL rule 4, ARCH | They say the chatbot reads the veteran's own case. REQ FR-17 (agreed) says no case data in release one. | Builders will follow whichever they read first. Case access adds a data-leak path (LLM02). | Align everything to "no case data in release one". Remove the "own case, read-only" flow from the diagram. | Founder, then PO, EA, Claude Code | Open (B3) |
| C02 | SR-6 | Cap of 50 messages a day vs FR-17's 20. | Two numbers mean no test can pass. | Use 20. | PO | Open (B4) |
| C03 | SR-1 | "Programme managers get aggregates only" doesn't cover the agreed intake queue and duplicate pairs. | An unwritten exception gets built wider than agreed. | Name the two exceptions and their exact fields. | PO | Open |
| C04 | SR-1 | "Fake data in every environment except production" vs NFR-40 "every environment". | Implies real data is allowed somewhere. | Every environment. | PO | Open |
| C05 | SR-1 | The open question on caseworker cover is still on the page, although it was decided on 2026-12-01. | Readers think an exception path may still be built. | Replace it with the decision: reassignment only. | Security engineer (on agreement) | Open |
| C06 | SR-3 | Staff accounts and MFA described as ours; REQ FR-19 and FR-20 put staff identity in Entra ID. | Two staff identities means leavers survive in one of them. | Rewrite SR-3 around Entra ID, with MFA and conditional access enforced there. | PO | Open |
| C07 | ARCH | Partner flow is "API key + OAuth"; FR-35 says one key, shown once, hash only. | Two partner auth paths double the attack surface. | One method for release one: hashed API key (FR-35). OAuth client credentials considered for release two. | EA | Open |
| C08 | ARCH | The identity provider is drawn handling login for everyone; REQ says veterans and partners log in to our identity database. | Unclear trust boundary for veteran login. | Draw the veteran login path to our auth service and the staff path to Entra ID. | EA | Open |
| C09 | SR-1 | "A veteran can see who has opened their record and when" has no FR. | An untraced promise: built differently or not at all. | Add an FR (Proposed SR-12): the veteran sees role, first name and date of each view. | PO | Open |

## Gaps

| # | Target | Attacker story | Why it matters | Required change | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- |
| C10 | REPO | As an outsider, I read the public repo to learn the security design and the planned routes. | Free reconnaissance. Also against the project rule that the repo is private. | Make it private (B1). | Founder | Open |
| C11 | REPO | As anyone with write access (or a stolen token), I push straight to `main`. | No review, no checks, no audit. | Protect `main`: PR, 1 review, status checks, no force-push (B1). | Founder | Open |
| C12 | REPO, SR-9 | As a developer, I commit a key; nothing in CI catches it because CI doesn't exist. | SR-9 claims a control that doesn't run. | CI with gitleaks, tests and a dependency scan (B2). | Claude Code | Open |
| C13 | REQ FR-07 | As a fraudster with a fake ID, I convince a caseworker to change "my" email, then reset the password. | The in-person path is the easiest takeover route. | SR-10: recorded ID check, notice to the old email, reset link valid 30 minutes, alert on more than 3 recoveries per caseworker per week. | PO | Open |
| C14 | REQ FR-32 | As a staff admin, I script exact-email lookups to learn which people are VeteranAid clients. | Exact lookup still confirms that an account exists. | SR-11: rate-limit lookups (10 per hour), audit each lookup, alert on more than 20 a day. | PO | Open |
| C15 | REQ FR-33 | As an insider with log access, I correlate user IDs across both states. | The shared log is the only cross-state store. | SR-12: only the security engineer role reads it; reads are audited; IDs are random per organization. | PO | Open |
| C16 | REQ FR-16 | As a phisher, I copy the plain "Account update" email and add my own link. | Users can't tell a real notice from a fake. | Notification emails contain no links; they say to visit the site directly. Reset emails are the only ones with a link. | PO | Open |
| C17 | REQ FR-17, SR-6 | As a user, I prompt the bot into promising a benefit. Today's control relies on the model's refusal. | Firm rule 1: the model refusing isn't a control. | SR-6: an output filter in our code blocks eligibility, legal and promise language; a fixed handoff reply; a kill switch (SR-15). | PO, Claude Code | Open |
| C18 | REQ | No requirement for detection rules or incident response; the Incident runbook page is empty. | Attacks go unnoticed; nobody knows what to do on the worst day. | SR-15 and `detection-and-response.md`. | Security engineer | Open |
| C19 | REQ, ARCH | Backups don't appear in the diagram; per-state keys apply to the databases but not, so far, to backups. | A backup is a full copy of a state's data outside its normal controls. | SR-13: per-state backups encrypted with that state's key, and the restore drill runs the X-ORG test. | EA | Open |
| C20 | ARCH | Missing from the diagram: the ClamAV quarantine, the separate download origin, the email service, the security log and alerting. | You can't threat-model a flow that isn't drawn. | Add them to the Level-1 data flow diagrams. | EA | Open |
| C21 | REQ | The supply chain has only "dependency scan" (NFR-37). No SBOM, pinned versions or build provenance. | Compromised packages are a top attack route (ATT&CK T1195). | SR-16: pinned dependencies, an SBOM per release, CI from protected `main` only. | PO | Open |
| C22 | REQ | No privacy impact assessment for the chatbot (new AI use) or the uploads (health documents). | Both are triggers for an impact assessment. | SR-17: a PIA before the chatbot and upload stories are built. | Security engineer | Open |
| C23 | REQ FR-09 (L2) | As a PM in a rural county, I identify the one veteran from a small county. | Re-identification from quasi-identifiers. | Keep the county (needed for assignment), and record it as risk R15 for the founder to accept or reduce. | Founder | Open |
| C24 | SR-2, SR-3 | CSRF protection and security headers are required only on the admin portal. | The veteran site has forms and sessions too. | Apply CSRF protection and strict headers (CSP, frame-ancestors none) to the veteran site as well. | PO | Open |
