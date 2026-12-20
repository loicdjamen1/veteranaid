# Security challenge log

Open until each row is resolved. Status: Open, Agreed, Rejected (with the founder's reason), Done (tested).

Targets: REQ = `docs/requirements.md` v2.3 · SR = Confluence "Security requirements" · ARCH = `docs/architecture.drawio` and the Confluence Architecture page · REPO = GitHub repo, settings and CI · CL = CLAUDE.md · JIRA = project VAID · CONF = Confluence space and pages · DI = Confluence Data inventory.

## Conflicts between sources

| # | Target | Challenge | Why it matters (plain words) | Required change | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | SR-1, SR-6, JIRA VAID-21, CL rule 4, ARCH, DI | They say the chatbot reads the veteran's own case. REQ FR-17 (agreed) says no case data in release one. | Builders will follow whichever they read first. Case access adds a data-leak path (LLM02). | Align everything to "no case data in release one". Remove the "own case, read-only" flow from the diagram. | Founder, then PO, EA, Claude Code | Open (B3) |
| C02 | SR-6, JIRA VAID-21, `.env.example` | Cap of 50 messages a day vs FR-17's 20. | Two numbers mean no test can pass. | Use 20. | PO | Open (B4) |
| C03 | SR-1 | "Programme managers get aggregates only" doesn't cover the agreed intake queue and duplicate pairs. | An unwritten exception gets built wider than agreed. | Name the two exceptions and their exact fields. | PO | Open |
| C04 | SR-1, README | "Fake data in every environment except production" vs NFR-40 "every environment". | Implies real data is allowed somewhere. | Every environment. | PO | Open |
| C05 | SR-1 | The open question on caseworker cover is still on the page, although it was decided on 2026-12-01. | Readers think an exception path may still be built. | Replace it with the decision: reassignment only. | Security engineer (on agreement) | Open |
| C06 | SR-3, JIRA VAID-18 | Staff accounts and MFA described as ours; REQ FR-19 and FR-20 put staff identity in the staff identity provider (now Amazon Cognito, 2026-12-16). | Two staff identities means leavers survive in one of them. | Rewrite SR-3 around Amazon Cognito, with MFA required there. | PO | Open |
| C07 | ARCH | Partner flow is "API key + OAuth"; FR-35 says one key, shown once, hash only. | Two partner auth paths double the attack surface. | One method for release one: hashed API key (FR-35). OAuth client credentials considered for release two. | EA | Open |
| C08 | ARCH | The identity provider is drawn handling login for everyone; REQ says veterans and partners log in to our identity database. | Unclear trust boundary for veteran login. | Draw the veteran login path to our auth service and the staff path to Amazon Cognito (drawn in DFD L1-A, PR #7). | EA | Open |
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

## Tools, access and governance (GitHub, Jira, Confluence)

| # | Target | Challenge or attacker story | Why it matters | Required change | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- |
| C25 | REPO | Cursor and Netlify GitHub apps are installed on the repo. The plan says only the Claude app. | Every app with repo access is another way to read or change the code (least privilege). | Remove them if unused; otherwise record why they're needed and limit them to read access (B1). | Founder | Open |
| C26 | REPO | Dependabot security updates are off; Dependabot alerts couldn't be read. | Known-vulnerable packages go unnoticed once code arrives. | Turn on Dependabot alerts and security updates (B2). | Founder | Open |
| C27 | REPO | As an attacker with the founder's GitHub password, I log in without a second factor. GitHub confirmed access by email only, which suggests no 2FA (to verify). | The GitHub account controls the code, the apps and the settings. | Turn on 2FA, preferably a passkey (B1). Check the Atlassian and AWS accounts (including the AWS root user) the same way. | Founder | Open (verify) |
| C28 | REPO | Forking allowed while public; wiki enabled but unused. | Copies of the code outlive a later switch to private; unused features add attack surface. | Private repo removes forking; turn the wiki off. | Founder | Open |
| C29 | CONF | All licensed users can read and export the whole space; the Chat Notifications and Microsoft Teams apps have access; draw.io is on an evaluation license. | Today only the founder is a user. Anyone added later sees the full security design. Unused apps are extra data paths. | Before inviting anyone, restrict the space to named people. Remove the Teams and Chat Notifications apps if unused. | Founder | Open |
| C30 | JIRA | The project isn't private (any signed-in site user can browse). No ticket has an assignee or owner. VAID-1 to VAID-3 are placeholder tickets, two of them "In Progress". VAID-5 (planned 22 November) is still To Do. | Ownership and true status are controls: SR tickets without an owner don't get done, and false status hides that. | Make the project private when others join. Assign every SR ticket. Close or delete the placeholders (founder approval needed to delete). Update VAID-5. | Founder | Open |
| C31 | JIRA VAID-18, VAID-21 | Ticket text still says "authenticator app" (staff identity is now Amazon Cognito), "own case, read-only" and "50 messages". | The tickets are what builders read; they contradict the agreed requirements. | Update VAID-16 to VAID-24 after the founder agrees the SR changes. | Security engineer | Open |
| C32 | DI | The audit log is listed as readable by staff admins and PMs (own state). | FR-33: only the security engineer. Staff admin reading audit entries is a side door to veteran activity. | Align the Data inventory (B5). | PO | Open |
| C33 | DI | Chat transcripts are listed as readable by the veteran and caseworker, stored in the state file store. | FR-17: security engineer only, 30 days. Free text from vulnerable users must not spread. | Align (B5). | PO | Open |
| C34 | DI | The veteran profile holds the **SSN or VA file number**. The open question on full SSNs is unanswered. | The SSN is the most damaging field to lose. Many older veterans' VA file number **is** their SSN. | Don't collect the SSN in release one. Store the VA file number only if a claim needs it, as Restricted, masked to the last 4 digits on screen. Founder decides. | Founder | Open |
| C35 | DI | SSVF grantees normally enter client data into the local HMIS. This outbound data flow isn't in the requirements, the diagram or the threat model. | It's a new trust boundary and a new sharing of personal data: a privacy impact assessment trigger. | Add HMIS as an external system per state (manual entry or export), with its own requirements and PIA (SR-17). | PO, EA | Open |
| C36 | DI | No named data owner per state per data set. | Without an owner, nobody approves access or retention. | Name the PM of each state as data owner per data set. | Founder | Open |
| C37 | ARCH (Confluence) | As an attacker who finds one bug in the single `api` process, I use the Virginia database password it also holds. One uploads volume serves both states. | One process with both states' credentials removes the second barrier behind the API check (defense in depth, SP-05). | One API container per state with only its own credentials and uploads folder, behind a router (B6). | Founder, EA | Open |
| C38 | CONF Threat models, Incident runbook | Both pages are empty. | Security work exists only in this review. | Publish summaries of `threat-model.md` and `detection-and-response.md` once agreed. | Security engineer | Open |
| C39 | All tools | As a prompt injection hidden in a Jira ticket or Confluence page, I instruct the AI agent working in the founder's browser to change settings. Claude acts with the founder's full sign-in in Jira, Confluence and GitHub. | Too much agency for one actor (OWASP agentic AI guidance). | Keep the rule that destructive or permission changes need the founder's OK. Later: a dedicated bot account with scoped tokens for Jira and Confluence. Record agent changes in the decisions log. | Founder | Open |
| C40 | DI | Application logs: location "to confirm", read by "staff admin and engineers". | App logs are where personal data leaks by accident. | Define the location and readers in the HLD; NFR-12's log scan covers app logs too. | EA | Open |
| C41 | REPO, README | README says the VA "file number" is in the profile and "fake data except production". | Public documents describe sensitive fields and a weaker rule. | Update after B3 to B5 and C34. | PO | Open |


## Architecture v2 threat model (2026-12-20)

Source: `2026-12-20_threat-model_v1.md`.

| # | Target | Challenge | Why it matters (plain words) | Required change | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- |
| C42 | ARCH 5.2 (7.0), ADR-40 | Chat service is shared across organizations with one role for both knowledge bases | One bug mixes organizations | SR-26 | Founder, then EA | Agreed 2026-12-20 |
| C43 | ADR-40 vs L2-AI | Who triggers the tool, and does status reach the model? | Different threats, different tests | Status card by our code (R1-2); EA removes 7.6 from the chat pipeline, drops I-17, updates ADR-40 and L2-AI | EA | Agreed 2026-12-20; design change open |
| C44 | ADR-44, SR-24, Q-01 | In-Region route may be `bedrock-mantle`, not `bedrock-runtime`; Guardrails Standard is cross-Region | The residency guard misses the real call path | Amended SR-24; new ADR naming `bedrock-mantle` | EA; founder runs the console check | Agreed 2026-12-20; Q-01 open |
| C45 | ARCH 2.1 (7.6, 7.10) | Token for the tool call and the D9 write | Pod compromise acts as every chatting veteran | SR-27 (rewritten after R1-2) | EA | Agreed 2026-12-20 |
| C46 | ARCH 2.1 (7.3, 7.4) | Screening runs on the message only | Indirect injection through status and passages | SR-28 | EA | Agreed 2026-12-20 |
| C47 | SR-23, ARCH 14.0 | No ingestion approval workflow | Poisoned guidance tells veterans they qualify | Amended SR-23 | PO, EA | Agreed 2026-12-20 |
| C48 | DFD L2-AI | D8b missing; knowledge base drawn in two boundaries | We threat-model what is drawn | DM-2, DM-3 | EA | Open |
| C49 | SR-8, D07 | No chat event types | Detection rule can't fire | Amended SR-8 | Security engineer | Agreed 2026-12-20 |
| C50 | CLAUDE.md rule 4 | Still says the tool "calls the organization's API with the veteran's own token" | Claude Code builds from CLAUDE.md; it would rebuild the path we removed | Rewrite rule 4 for R1-2, R1-3, SR-26, SR-27; add the SR-32 rule that the encoded fixtures folder is data | EA, founder review | Open |
| C51 | REQ NFR-24, FR-17 | "0 names" can't be tested; FR-17 still describes the tool reading status | Untestable target; stale requirement | Re-word NFR-24 (R2-2); update FR-17 and the product requirements for R1-2 and R2-3 | PO | Open |
| C52 | `.env.example`, CLAUDE.md | Chat cap 50 (B4), "IAM task role" (ECS), rule 4 token path (C50) | Builders follow these files | Cap 20; Pod Identity wording; rule 4 per R1-2, R1-3 | Claude Code (ticket), founder review | Open |
| C53 | HLD 6.1, HD-2 (AP-02) | Shared scanner and email sender with both roles | One exploit reaches both organizations | SR-35 (R3-1); HD-2 narrowed to edge and router only | EA | Agreed 2026-12-20 |
| C54 | HLD 6.1, HD-3, ADR-12 | Token key in Secrets Manager; no audience or algorithm rule | Forged token = worst day | SR-33 (R3-2) | EA | Agreed 2026-12-20 |
| C55 | Project instructions ("Azure portal checks"), README | Browser agent allowed in cloud console | Breaks the 2026-12-20 agent decision | Change the project instructions to R3-3 (founder edits the Claude project; Claude can't) | Founder | Agreed 2026-12-20; edit open |
| C56 | HD-11, ADR-33 | Argo CD optional | Cluster-wide writer fed by Git | Mark ADR-33 "not adopted in release one" (R3-4) | EA | Agreed 2026-12-20 |
| C57 | ADR-25, HLD 7.2 | OIDC trust subject and workflow rules not specified | Agent branch to AWS | SR-38 | EA, Claude Code | Open |
| C58 | ADR-27, HLD 7.1 | NetworkPolicy test on kind can pass without enforcement | False assurance | SR-37 canary | Claude Code | Open |
| C59 | L2-UPLOAD F07 | Verdict authentication not stated | Forged "clean" | SR-36 | EA | Open |
| C60 | ADR-07, HLD 7.2 | CloudFront caching of API paths not stated | Cached veteran data served to others | SR-34 | EA | Open |
| C61 | HLD 7.2, ADR-42 | Auth service on the shared node group | Escape from the router lands next to the token signer | Node group `identity` (R4-1) | EA | Agreed 2026-12-20 |
| C62 | ADR-05, ADR-12, `.env.example` | Database passwords | Copyable credential for veteran data | SR-41 (R4-2); local stand-in in HLD 7.1 | EA, Claude Code | Agreed 2026-12-20 |
