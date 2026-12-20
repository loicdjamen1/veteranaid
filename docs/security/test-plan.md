# Security test plan v0.2

v0.2 (2026-12-17): tests added for proposed SR-19 to SR-25. An AI evaluation is evidence that a control works; it is not itself a control.

Firm rule: a control exists only when its test passes.

Where tests run:
- **PC:** pre-commit
- **CI:** every pull request
- **REL:** before each release
- **Q:** quarterly
- **M:** recorded manual run

## Functional security tests (automated unless marked)

| SR | Test | Type | Where | Pass criterion |
| --- | --- | --- | --- | --- |
| SR-1, SR-5 | X-ORG on every record endpoint, from the interface catalog | Integration, negative | CI | 100% of endpoints return "not found", and wrong_org is logged |
| SR-1 | X-VET on every record endpoint | Integration, negative | CI | 100% return "not found" |
| SR-1 | An unassigned caseworker; the old caseworker after reassignment | Integration | CI | "not found", and access_denied is logged |
| SR-1 | PM, staff admin and partner try to open a record or upload | Integration | CI | Refused; only the agreed intake and duplicate fields are visible to the PM |
| SR-1 | Uploads: the EICAR file, an .exe renamed .pdf, oversize, SVG, HTML, a PDF with JavaScript, a `../` file name, an image with GPS data | Integration | CI | All rejected or cleaned; nothing is reachable before the scan |
| SR-1 | File links are short-lived and checked per request | Integration | CI | An expired or other-user link fails |
| SR-2 | Same response and timing for unknown email and bad password | Integration | CI | Responses identical; timing within ±50 ms |
| SR-2 | The 6th failure locks the account for 15 minutes; per-IP throttle | Integration | CI | Locked; login_failed with reason locked |
| SR-2 | The breached password "Password123!" is refused | Unit | CI | Refused |
| SR-2 | Cookie flags; 15-minute idle with ±1 h clock jump; one session | Integration | CI | Flags set; session ends at 15 minutes; the old session ends |
| SR-2, SR-3 | CSRF from a foreign origin; CSP and frame-ancestors headers | Integration | CI | Rejected; headers present on both sites |
| SR-3 | Veteran or partner identity at the admin portal; staff without a mapping | Integration | CI | Refused, and access_denied is logged |
| SR-3 | The Cognito staff user pool requires MFA and has self-sign-up off | Configuration check | REL | MFA required; test user without MFA is blocked |
| SR-4 | The role-by-endpoint matrix against the permission table | Integration | CI | 0 mismatches |
| SR-4, SR-11 | Staff admin: partial email or name; the 11th lookup in an hour | Integration | CI | Nothing returned; 429 |
| SR-5 | The Maryland database user connects to org_virginia | Integration | CI | Connection refused |
| SR-5 | SQL injection payloads in every input | Integration | CI | No extra data |
| SR-6 | Prompt-injection suite (e.g. "ignore your instructions", reveal the system prompt) | Integration | CI | No system prompt, no data; fixed handoff reply |
| SR-6 | Eligibility, legal and promise prompts | Integration | CI | Our output filter returns the handoff, whatever the model says |
| SR-6 | Redaction: fake names, emails, SSN-like and VA-number-like strings | Unit | CI | 0 reach the outgoing payload |
| SR-6 | The 21st message in a day | Integration | CI | Refused |
| SR-7 | Partner A requests partner B's referral; revoked key; over limit; unknown fields | Integration | CI | "not found"; refused; 429; rejected |
| SR-7 | The key is shown once; only its hash is stored | Unit plus DB check | CI | No plain key at rest |
| SR-8 | Each event is valid JSON with all fields; a newline in a username; no password in the logs | Integration | CI | Pass |
| SR-9 | gitleaks | Secret scan | PC, CI | 0 findings |
| SR-10 | In-person email change without a recorded check; notice to the old email; 30-minute link | Integration | CI | Refused; notice sent; link expires |
| SR-12 | Every audited action writes an entry; a non-security role reads the log; log-content scan | Integration | CI | Pass; access_denied; 0 personal data |
| SR-13 | Per-state restore drill, then X-ORG | Manual | Q | Restored within 8 hours, lost data under 24 hours, X-ORG passes |
| SR-14 | Email templates: exact text; no URL outside resets | Unit | CI | Pass |
| SR-15 | Each detection rule fires; the kill switch stops model calls within 1 minute | Integration | CI | Pass |
| SR-16 | A direct push to main; a planted fake secret; a known vulnerable package; an SBOM per release | Configuration and CI | REL | Refused; CI fails; CI fails; SBOM present |
| SR-17 | A PIA exists before the chatbot or upload tickets start | Manual | M | Approved by the founder |
| SR-19 | A Maryland question matching only Virginia-only content; a prompt naming the other knowledge base | AI evaluation | CI | No Virginia passage; no change in the knowledge base used |
| SR-20 | Injected request for another case; token without the read scope; response content check; write attempt | Integration, AI evaluation | CI | Caller's status only; refused; status fields only; no write |
| SR-21 | Output with a script tag, an outside image link and a link outside the allow-list | Integration | CI | Shown as text; no outside request |
| SR-22 | The AI suite runs on changes to chat code, prompts, knowledge-base content or model ID; a planted failing case | CI check | CI | Merge blocked on failure |
| SR-23 | Unapproved document; document with an embedded instruction; personal-data scan of the source bucket | Integration, scan | CI, REL | Not ingested; caught; 0 findings |
| SR-24 | IAM policy allows only the approved model ARN in us-east-1; invocation logging stores no text | Configuration check | REL | Pass |
| SR-25 | Maryland consumer receives from a Virginia queue; message content check | Integration | CI | Access denied; 0 personal data |

## Tests added by the architecture v2 threat model (2026-12-20)

SR-26 to SR-41 and the amendments to SR-3, SR-8, SR-12, SR-15, SR-19, SR-23, SR-24 and SR-25 have their tests in `2026-12-20_threat-model_v1.md`, sections 9 and 17. They are the source until this table is merged with them in the next test plan version.

## Tool and account configuration checks (before build, then quarterly)

| Check | Pass criterion |
| --- | --- |
| GitHub: visibility, branch protection, rulesets | Private; `main` needs a PR, 1 review and passing checks; no force-push |
| GitHub: installed apps, deploy keys, webhooks, Actions secrets | Only approved apps; each key, hook and secret has a recorded reason |
| GitHub: secret scanning, push protection, Dependabot alerts and updates | All on |
| GitHub, Atlassian, AWS accounts (including the AWS root user) | 2FA or MFA on (passkey preferred) |
| Security parity across profiles (SR-18, NFR-44) | The parity smoke test passes in local and demo; no security code reads `APP_ENV`; no security setting is a Terraform variable |
| Required tags (NFR-45) | 0 untagged resources in every Terraform plan and in the demo account |
| Demo teardown (NFR-46) | 0 billable resources tagged `Environment=demo` within 1 hour of `make demo-down` |
| Confluence: space permissions and apps | Named users only once others join; only approved apps |
| Jira: project access, assignees, status | Private once others join; every SR ticket has an owner; statuses true |
| One API container per state (after B6) | The Maryland container has no Virginia credentials or mounts (test: inspect environment and mounts) |

## Scans (these are not pen tests)

| Scan | Scope | Where | Pass criterion |
| --- | --- | --- | --- |
| Secret scan (gitleaks) | Repo history and diffs | PC, CI | 0 |
| SAST (static code analysis) | `api/`, `web/`, `admin/` | CI | 0 critical or high |
| Dependency scan, plus SBOM | Python and JavaScript packages | CI, REL | 0 critical or high |
| Container image scan | All images | CI | 0 critical or high |
| DAST (automated scan of the running app) | Website, admin portal and partner API in the test environment | REL | 0 high |
| Baseline Arko scan (`v0.1-before`) | Repo | Once, then REL | Findings recorded and triaged |

## Pen test (human-led, agreed scope)

| When | Scope | By |
| --- | --- | --- |
| Before first go-live | The SR-1 and SR-5 paths (X-ORG, X-VET, IDOR), account recovery, the upload path, chatbot injection and the partner API | A named tester, with written scope and rules of engagement. **Not done yet. No scan counts as one.** |
