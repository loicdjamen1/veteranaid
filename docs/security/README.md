# Security review of VeteranAid requirements and design (v0.1)

| Field | Value |
| --- | --- |
| Date | 2026-12-01 |
| Reviewer | AI Security Engineer (Claude, skill veteranaid-secure-design) |
| Independence | **Limited.** This session also wrote `docs/requirements.md` and the enterprise architect review. Re-run steps 2 and 3 in a fresh session before go-live |
| Reviewed | Confluence "Security requirements" (SR-1 to SR-9), `docs/requirements.md` v2.3, `docs/architecture.drawio`, CLAUDE.md, repo and GitHub settings |
| Not yet available | Level-1 data flow diagrams and the HLD (enterprise architect, Phase C). The threat model is based on the L0 architecture diagram |
| Data | Fictional |

## Verdict: Approve with changes

Design can continue. **Nothing may be built until fixes B1 to B4 are done.** No VeteranAid Block rule is broken today, because nothing is built yet. But four places either claim a control that doesn't exist, or contradict each other about what data the chatbot can see.

| # | Must fix before build | Why it matters | Owner |
| --- | --- | --- | --- |
| B1 | Make the repo private and protect `main`: pull requests required, one review, no force-push. | The repo is **public** today. Anyone can read the security design, and nothing stops unreviewed changes reaching `main`. | Founder (permission change) |
| B2 | Add CI that runs gitleaks, the tests and a dependency scan on every pull request. | SR-9 says gitleaks runs "in CI", but there is no CI. A control without a test doesn't count. | Claude Code |
| B3 | Settle the chatbot's scope in one place. SR-1, SR-6, CLAUDE.md rule 4 and the architecture diagram say the chatbot reads the veteran's own case. FR-17 and AS-09 (agreed) say release one reads **no** case data. | Builders follow whichever text they read first. A chatbot with case access is a new leakage path (OWASP LLM02). | Founder, then Product Owner and Claude Code |
| B4 | Settle the chatbot's daily cap. SR-6 says 50 messages a day; FR-17 says 20 (agreed). | Same reason. The tests can't pass against two numbers. | Product Owner |

## Outputs

| File | What it holds |
| --- | --- |
| `principles.md` | 12 security principles for the enterprise architect's Preliminary phase |
| `challenge-log.md` | 24 challenges to the requirements, SR pages, architecture and repo, with attacker stories |
| `security-requirements-proposed.md` | Amended SR-1 to SR-9 and new SR-10 to SR-17, each mapped to a standard with tests. **Proposed** until the founder agrees |
| `threat-model.md` | The four questions, STRIDE per trust boundary, LINDDUN, ranking, and attack trees for the top 3 |
| `test-plan.md` | Every security test: type, where it runs, pass criterion. Scans and pen tests listed separately |
| `risk-register.md` | 16 risks scored 1 to 25, with recommended treatment. **Founder sign-off column empty** |
| `detection-and-response.md` | 11 detection rules, 6 incident playbooks and the AI kill switch |

## Frameworks: applicability record

| Framework | Applies? | Note |
| --- | --- | --- |
| NIST CSF 2.0 | Yes | Overall framework |
| OWASP ASVS 5.0, Level 2 | Yes | Default for the web, admin portal and API |
| OWASP API Security Top 10 (2023) | Yes | Partner API and every route |
| OWASP Top 10 for LLM Applications (2025), MITRE ATLAS | Yes | Chatbot |
| NIST AI RMF and Generative AI Profile (AI 600-1) | Yes | Chatbot governance |
| NIST SSDF (SP 800-218) and SP 800-218A, OWASP SAMM, SLSA, SBOM | Yes | Delivery (SR-16) |
| Microsoft cloud security benchmark, CIS benchmarks | Yes, at deployment | Once the HLD names the Azure services |
| ISO/IEC 42001, ISO/IEC 23894, UK AI code of practice, Google SAIF, CSA AI Controls Matrix | Cross-check only | No certification goal |
| EU AI Act | **No** | US-only service with no EU users. Re-check if that changes |
| OWASP MASVS | **No** | No mobile app in release one |
| IEC 62443 | **No** | Not an industrial system |

## Next steps

1. The founder fixes B1, then agrees or changes the Proposed SRs (`security-requirements-proposed.md`).
2. The founder signs the risk register.
3. The enterprise architect uses `principles.md` in its Preliminary phase and sends the Level-1 data flow diagrams back for threat model v0.2.
