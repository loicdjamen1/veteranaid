# Security review of VeteranAid: requirements, design, tools and settings (v0.2)

| Field | Value |
| --- | --- |
| Date | 2026-12-01 |
| Reviewer | AI Security Engineer (Claude, skill veteranaid-secure-design) |
| Independence | **Limited.** This session also wrote `docs/requirements.md` and the enterprise architect review. Re-run steps 2 and 3 in a fresh session before go-live |
| Reviewed | Everything VeteranAid has so far in GitHub, Jira and Confluence. See "Sources reviewed" |
| Not yet available | Level-1 data flow diagrams and the HLD (enterprise architect, Phase C). The threat model is based on the L0 architecture diagram |
| Data | Fictional |

## Sources reviewed

| Source | What was checked |
| --- | --- |
| GitHub repo `loicdjamen1/veteranaid` | All files on every branch. **Full history (13 commits, all branches) scanned with gitleaks 8.30.1: no leaks found.** Open PRs #1 to #4 |
| GitHub settings | Visibility (**public**), branch protection (**none**), rulesets (none), Actions workflows (**none**), Actions secrets (none), deploy keys (none), webhooks (none), **installed apps: Claude, Cursor, Netlify**, secret scanning and push protection (**on**), Dependabot security updates (**off**), forking (allowed), wiki (on). Collaborators could not be read: the page needs the owner's re-authentication |
| Jira project VAID | All 24 tickets (descriptions, status, labels, assignees, comments), project access (team-managed, not private; any signed-in site user can browse) |
| Confluence space (personal) | All 10 pages: Company story, Org chart, Team roles, Product overview, Data inventory, Architecture, Threat models (**empty**), Security requirements, Decisions log, Incident runbook (**empty**). Space permissions: all licensed users can read and export; apps with access: draw.io, Chat Notifications, Microsoft Teams for Confluence. Only one human user: the founder |
| Requirements and decisions | `docs/requirements.md` v2.3, `docs/decisions.md`, the enterprise architect's review, the Claude project requirements draft v2 |

**What is working:** gitleaks pre-commit and a clean history; GitHub secret scanning and push protection on; `.env` and `logs/` git-ignored; `.env.example` has empty secrets; every SR ticket has a test and a "Done when"; only one human has access to Jira and Confluence.

## Verdict: Approve with changes

Design can continue. **Nothing may be built until fixes B1 to B6 are done.** No VeteranAid Block rule is broken today, because nothing is built yet. But the sources claim controls that don't exist, contradict each other about who sees chat transcripts, the audit log and case data, and the planned build puts both states' credentials in one process.

| # | Must fix before build | Why it matters | Owner |
| --- | --- | --- | --- |
| B1 | Make the repo private. Protect `main` (pull requests, 1 review, passing checks, no force-push). Remove the Cursor and Netlify GitHub apps unless you use them. Turn on 2FA (preferably a passkey) on the GitHub account if it isn't on already. | The repo is **public**, `main` is unprotected, and two third-party apps not in the plan can read (and may write) the code. GitHub asked to confirm access by email only, which suggests the account may not have 2FA (please check). | Founder |
| B2 | Add CI that runs gitleaks, the tests, SAST and a dependency scan on every pull request. Turn on Dependabot security updates. | SR-9 and VAID-24 say gitleaks runs "in CI", but there are **no workflows**. A control without a test doesn't count. | Claude Code (CI), founder (setting) |
| B3 | Settle the chatbot's scope in one place. **Decided 2026-12-17: own case status only, through one read-only tool with the veteran's own token; no documents, notes, names or IDs.** **Seven sources disagree:** Confluence SR-1 and SR-6, Jira VAID-21, CLAUDE.md rule 4, the architecture diagram, and the Data inventory (case and claim status rows) all say it reads the veteran's case; FR-17 (agreed) says it doesn't. | Builders follow whichever they read first. Case access is a new leak path (OWASP LLM02). | Founder, then PO |
| B4 | Settle the chatbot cap at 20. Confluence SR-6, Jira VAID-21 and `.env.example` say 50. | Tests can't pass against two numbers. | PO, Claude Code |
| B5 | Align the Data inventory with the agreed requirements. It says the audit log is read by staff admins and PMs (FR-33: security engineer only); that chat transcripts are read by the veteran and caseworker and kept in the state file store (FR-17: security engineer only, 30 days); and that veteran logins live in the identity provider (FR-19: veterans in our identity database). | The Data inventory is what the architect and builders use to decide who reads what. Three access rules contradict the agreed ones. | PO |
| B6 | Decide how the API holds credentials. The planned Docker Compose design runs **one `api` process with both states' database passwords and one uploads volume** for both states. | One bug or one compromise of that process reaches both states: the worst day. Defense in depth needs a second barrier. Recommendation: one API container per state (each with only its own database user, key and uploads folder), behind a small router that picks the container from the signed-in user's organization. | Founder, then EA |

## Outputs

| File | What it holds |
| --- | --- |
| `principles.md` | 12 security principles for the enterprise architect's Preliminary phase |
| `challenge-log.md` | 41 challenges across GitHub, Jira, Confluence, requirements and architecture, with attacker stories |
| `security-requirements-proposed.md` | Amended SR-1 to SR-9 and new SR-10 to SR-18 (SR-18 security parity, added 2026-12-16), each mapped to a standard with tests. **Proposed** until the founder agrees |
| `threat-model.md` | The four questions, STRIDE per trust boundary, LINDDUN, ranking, and attack trees for the top 3 |
| `test-plan.md` | Every security test: type, where it runs, pass criterion. Scans and pen tests listed separately |
| `risk-register.md` | 24 risks scored 1 to 25 (R23 and R24 added 2026-12-16), with recommended treatment. **Founder sign-off column empty** |
| `detection-and-response.md` | 13 detection rules (D13 added 2026-12-16), 6 incident playbooks and the AI kill switch |

## Frameworks: applicability record

| Framework | Applies? | Note |
| --- | --- | --- |
| NIST CSF 2.0 | Yes | Overall framework |
| OWASP ASVS 5.0, Level 2 | Yes | Default for the web, admin portal and API |
| OWASP API Security Top 10 (2023) | Yes | Partner API and every route |
| OWASP Top 10 for LLM Applications (2025), MITRE ATLAS | Yes | Chatbot |
| NIST AI RMF and Generative AI Profile (AI 600-1) | Yes | Chatbot governance |
| NIST SSDF (SP 800-218) and SP 800-218A, OWASP SAMM, SLSA, SBOM | Yes | Delivery (SR-16) |
| AWS Foundational Security Best Practices, CIS AWS Foundations Benchmark | Yes, at deployment | The HLD names the AWS services (v0.2) |
| ISO/IEC 42001, ISO/IEC 23894, UK AI code of practice, Google SAIF, CSA AI Controls Matrix | Cross-check only | No certification goal |
| EU AI Act | **No** | US-only service with no EU users. Re-check if that changes |
| OWASP MASVS | **No** | No mobile app in release one |
| IEC 62443 | **No** | Not an industrial system |

## Next steps

1. The founder fixes B1 (repo, branch protection, apps, 2FA), decides B3 and B6, then agrees or changes the Proposed SRs (`security-requirements-proposed.md`).
2. The founder signs the risk register.
3. The enterprise architect uses `principles.md` in its Preliminary phase and sends the Level-1 data flow diagrams back for threat model v0.2.
