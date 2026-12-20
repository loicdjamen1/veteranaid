# Risk register v0.1

Score = likelihood (1 to 5) times impact (1 to 5). Bands: 15 to 25 high, 8 to 14 medium, 1 to 7 low.

Risk appetite (Company story): **zero tolerance** for cross-state exposure, veteran data leaving the approved cloud or training models, the chatbot deciding eligibility or giving legal advice, and late or wrong grant reports. **Slower delivery and manual workarounds are acceptable.**

**The AI Security Engineer recommends a treatment; only the founder accepts a risk.** A risk without a signature stays open.

| ID | Risk | L | I | Score | Owner | Recommended treatment | Residual (L×I) | Founder sign-off |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | One state's veteran data shown to the other state (API bug, IDOR, wrong DB) | 2 | 5 | 10 | Founder; controls: Claude Code | **Reduce:** per-state DB users and keys, server-side org, X-ORG on every endpoint, pen test. Appetite is zero, so it can't be accepted above L1. | 1×5 = 5 | ☐ |
| R02 | Repo is public and `main` unprotected: design exposed, unreviewed changes | 4 | 3 | 12 | Founder | **Avoid:** make it private and protect `main` now (B1) | 1×3 = 3 | ☐ |
| R03 | Account takeover through in-person recovery or an email change | 3 | 4 | 12 | Founder; process: PMs | **Reduce:** SR-10, alert D05, caseworker training | 2×4 = 8 | ☐ |
| R04 | Credential stuffing against veteran accounts | 4 | 3 | 12 | Claude Code | **Reduce:** lockout, breached-password check, WAF rate limits, D03 and D04 | 2×3 = 6 | ☐ |
| R05 | A malicious upload reaches a caseworker | 3 | 4 | 12 | Claude Code | **Reduce:** content checks, ClamAV, flattening, download-only. **Residual to accept:** new malware the scanner misses | 2×3 = 6 | ☐ |
| R06 | Chatbot gives harmful, eligibility or legal answers | 3 | 4 | 12 | Founder | **Reduce:** our output filter, fixed handoff, kill switch, PIA. The model's refusal does not count | 2×3 = 6 | ☐ |
| R07 | A caseworker and PM collude to assign and browse cases | 2 | 4 | 8 | Founder | **Reduce:** audit trail, veterans can see who viewed them, D10 review | 1×4 = 4 | ☐ |
| R08 | A secret (AI key, DB credentials) leaks | 3 | 4 | 12 | Claude Code | **Reduce:** gitleaks in CI (B2), secret store, rotation playbook PB3 | 1×4 = 4 | ☐ |
| R09 | A backup is restored into the wrong state, or stolen | 1 | 5 | 5 | Founder | **Reduce:** per-state backups and keys, X-ORG drill (SR-13) | 1×5 = 5 | ☐ |
| R10 | A session is hijacked on a shared computer | 4 | 3 | 12 | Claude Code | **Reduce:** 15-minute idle, one session, sign-out clears everything | 2×3 = 6 | ☐ |
| R11 | A staff Cognito account is phished | 3 | 4 | 12 | Founder | **Reduce:** MFA required in the Cognito staff pool (phishing-resistant for staff admins recommended), least privilege, D02 and D03 | 2×3 = 6 | ☐ |
| R12 | A dependency or the pipeline is compromised | 2 | 4 | 8 | Claude Code | **Reduce:** SR-16 (pinning, SBOM, scans, protected main) | 1×4 = 4 | ☐ |
| R13 | A partner key leaks or outlives the partnership | 3 | 3 | 9 | Staff admin | **Reduce:** hashed key, shown once, revoked within 1 business day, D08 | 2×2 = 4 | ☐ |
| R14 | No detection or incident response: an attack goes unnoticed | 4 | 4 | 16 | Founder | **Reduce:** SR-15, the playbooks, a quarterly exercise | 2×3 = 6 | ☐ |
| R15 | A rural county in the intake queue identifies a veteran to the PM | 2 | 2 | 4 | Founder | **Accept** (county is needed for assignment), or reduce by showing a region | 2×2 = 4 | ☐ |
| R16 | Chatbot cost overrun | 2 | 2 | 4 | Founder | **Reduce:** spending limit, 20-message cap, kill switch | 1×2 = 2 | ☐ |

| R17 | The AI agent, working with the founder's full sign-in, is tricked by content in a page or ticket into a harmful change | 2 | 4 | 8 | Founder | **Reduce:** founder approval for destructive and permission changes; later a scoped bot account; agent actions logged | 1×4 = 4 | ☐ |
| R18 | Third-party apps with repo or Confluence access (Cursor, Netlify, Teams, Chat Notifications) are misused or compromised | 2 | 3 | 6 | Founder | **Avoid:** uninstall unused apps; keep a list of approved apps | 1×3 = 3 | ☐ |
| R19 | One API process holds both states' credentials, so one compromise reaches both states | 2 | 5 | 10 | Founder | **Reduce:** one API container per state (B6). Can't be accepted above L1 under the risk appetite | 1×5 = 5 | ☐ |
| R20 | SSNs are stored and then breached | 3 | 5 | 15 | Founder | **Avoid:** don't collect SSNs; mask VA file numbers (C34) | 1×4 = 4 | ☐ |
| R21 | Veteran data is sent to an HMIS without defined controls | 3 | 4 | 12 | Founder | **Reduce:** define the interface per state, PIA, audit each export (C35) | 2×3 = 6 | ☐ |
| R22 | The GitHub account (and possibly Atlassian and AWS) has no second factor | 3 | 5 | 15 | Founder | **Reduce:** 2FA with a passkey on all three accounts (verify first) | 1×5 = 5 | ☐ |
| R23 | The demo or local profile drifts weaker than production (a control switched off "just for the demo") | 2 | 4 | 8 | Founder | **Reduce:** AP-04, SR-18, CLAUDE.md profiles rule, CI parity checks | 1×4 = 4 | ☐ |
| R24 | Demo resources are left running after teardown and run up cost | 3 | 2 | 6 | Founder | **Reduce:** `make demo-down` with the leftover check (NFR-46), $25 budget alerts and spend limit, D13 | 1×2 = 2 | ☐ |

| R25 | Shared chat service mixes organizations' context or knowledge bases | 2 | 5 | 10 | Founder | **Reduce:** SR-26 (agreed), SR-30. Can't be accepted above L1 under the risk appetite | 1×5 = 5 | ☐ |
| R26 | Chat pod compromise used to act as chatting veterans | 2 | 4 | 8 | Founder | **Avoid:** R1-2 and SR-27, the chat pod holds no token the organization APIs accept | 1×2 = 2 | ☐ |
| R27 | Chat content leaves us-east-1, or a long-lived Bedrock API key is used | 3 | 4 | 12 | Founder | **Avoid:** amended SR-24; chatbot stays deferred until Q-01 closes in-Region | 1×4 = 4 | ☐ |
| R28 | Poisoned guidance or indirect injection makes the chatbot promise a benefit | 3 | 4 | 12 | Founder | **Reduce:** SR-28, amended SR-23, SR-22 | 2×3 = 6 | ☐ |
| R29 | Names or addresses in free text reach Bedrock and D9 despite redaction | 3 | 3 | 9 | Founder | **Reduce:** SR-28 with the Guardrails Classic PII filter (R2-2). **Residual for the founder to accept:** no filter finds every name | 2×3 = 6 | ☐ |
| R30 | Injection text in the repo steers a coding agent | 2 | 3 | 6 | Founder | **Reduce:** SR-32, founder review before merge (rule 11) | 1×3 = 3 | ☐ |
| R31 | Forged or minted internal token crosses organizations | 2 | 5 | 10 | Founder | **Reduce:** SR-33 (R3-2); auth node group `identity` (R4-1) | 1×5 = 5 | ☐ |
| R32 | API response cached and served to another user | 2 | 5 | 10 | Founder | **Reduce:** SR-34 | 1×5 = 5 | ☐ |
| R33 | Scanner exploit reaches both organizations | 2 | 5 | 10 | Founder | **Avoid:** SR-35 (agreed R3-1) | 1×4 = 4 | ☐ |
| R34 | Unscanned file promoted by a forged verdict | 2 | 4 | 8 | Founder | **Reduce:** SR-36 | 1×4 = 4 | ☐ |
| R35 | Agent branch or browser agent reaches AWS | 3 | 5 | 15 | Founder | **Avoid:** SR-38, SR-39 (R3-3, R3-4) | 1×5 = 5 | ☐ |
| R36 | Platform fails open (Kyverno down, NetworkPolicy not enforced, IMDS reachable) | 2 | 4 | 8 | Founder | **Reduce:** SR-37 | 1×4 = 4 | ☐ |
| R37 | Attacker activity in AWS goes unnoticed | 3 | 4 | 12 | Founder | **Reduce:** SR-40 | 2×3 = 6 | ☐ |
| R38 | A tool acting under the founder's GitHub sign-in merges to `main` (solo-owner ruleset has 0 approvals) | 2 | 4 | 8 | Founder | **Reduce:** SR-39 amendment (only admin merges, checks required); agents never merge; later a separate agent identity | 1×4 = 4 | ☐ |

R25 to R38 added 2026-12-20 from `2026-12-20_threat-model_v1.md` (architecture v2).

Sign-off: ____________________ (Loic Djamen, founder)   Date: __________
