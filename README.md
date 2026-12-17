# VeteranAid

**Designed for production, built by me, deployed on demand for demonstration.**

![AWS](https://img.shields.io/badge/cloud-AWS%20us--east--1-232F3E?logo=amazonwebservices&logoColor=white)
![EKS](https://img.shields.io/badge/compute-Amazon%20EKS-FF9900?logo=kubernetes&logoColor=white)
![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC?logo=terraform&logoColor=white)
![Helm](https://img.shields.io/badge/deploy-Helm-0F1689?logo=helm&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![Postgres](https://img.shields.io/badge/data-PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Bedrock](https://img.shields.io/badge/AI-Amazon%20Bedrock%20(in%20design)-B42318)
![NIST CSF](https://img.shields.io/badge/framework-NIST%20CSF%202.0%20%C2%B7%20AI%20RMF-0B2545)
![OWASP](https://img.shields.io/badge/verify-OWASP%20ASVS%20L2-000000?logo=owasp&logoColor=white)
![gitleaks](https://img.shields.io/badge/secrets-gitleaks%20pre--commit-orange)
![Data](https://img.shields.io/badge/data-100%25%20fictional-lightgrey)

| What an employer should look at | Where |
| --- | --- |
| Production architecture on Amazon EKS, with two customers that never mix | [Architecture at a glance](#architecture-at-a-glance), [`docs/architecture/hld.md`](docs/architecture/hld.md) |
| A decision record for every service, with the alternatives | [`docs/architecture/adr.md`](docs/architecture/adr.md) |
| Data flow diagrams with trust boundaries (62 flows) | [`docs/architecture/dfd/`](docs/architecture/dfd/) |
| Threat model, risk register, detection and response | [`docs/security/`](docs/security/) |
| Requirements with IDs, traced to tests | [`docs/requirements.md`](docs/requirements.md) |
| How the live demo is created, checked and destroyed | [`docs/demo/demo-plan.md`](docs/demo/demo-plan.md) |

> VeteranAid is a fictional company. Its customers, people and figures are invented for this project. Real organisations are named only as competitors or as the source of real-world rules (DOL, state veterans' departments). All data in this repository is fake.

**VeteranAid helps low-income veterans who are homeless or about to lose their home get the benefits they have earned, so they can keep or find a stable home.**

Many of these veterans never file a claim, or give up partway, because they have no fixed address, no phone and no copy of their discharge papers. State offices and veterans service organisations help for free, but they wait for a veteran to book an appointment. VeteranAid goes to the veterans who never will. Outreach and a chatbot open at any hour make first contact. A real caseworker then stays with each veteran through eligibility, documents, the claim and housing.

Veterans pay nothing. The work is funded by federal grants, mainly the Supportive Services for Veteran Families (SSVF) grant and a smaller Department of Labor HVRP grant.

**Success metric:** the share of newly enrolled eligible veterans with a complete benefits claim filed within 30 days of intake, tracked separately for each state.

## Architecture at a glance

The full production design, on AWS. **Only the demo profile is ever deployed**, from the same Terraform modules and Helm charts, and only for a demonstration. The code is the real thing; production is documented, not run.

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Segoe UI, Helvetica, Arial','fontSize':'14px','primaryColor':'#EEF2F7','lineColor':'#51607A','clusterBkg':'#FAFBFD','clusterBorder':'#9AA6B8'}}}%%
flowchart TB
    classDef user fill:#E8F1FB,stroke:#1F5FAD,color:#0B2545
    classDef edge fill:#FFF4E5,stroke:#C26A00,color:#4A2A00
    classDef shared fill:#EEF2F7,stroke:#51607A,color:#1E2A3B
    classDef md fill:#E7F6EC,stroke:#1E7B3C,color:#0F3D1E
    classDef va fill:#F3EAFB,stroke:#6B3FA0,color:#2E1A47
    classDef ai fill:#FDECEC,stroke:#B42318,color:#4A0F0A
    classDef ops fill:#F5F5F5,stroke:#6B6B6B,color:#222

    V["Veteran<br/>browser"]:::user
    S["Staff<br/>caseworker · manager · admin"]:::user
    P["Referral partner<br/>API client"]:::user

    subgraph EDGE["Edge · TLS · AWS WAF"]
        CF["CloudFront<br/>web + admin static sites<br/>private S3 origin"]:::edge
        ALB["Application Load Balancer<br/>via AWS LB Controller"]:::edge
    end

    COG["Amazon Cognito<br/>staff pool · MFA required"]:::shared

    subgraph EKS["Amazon EKS · private API endpoint · Kyverno · default-deny NetworkPolicies"]
        direction TB
        subgraph NSS["namespace: shared · node group: shared"]
            RT["1.0 Router<br/>stateless"]:::shared
            AU["2.0 Auth service<br/>Argon2 · lockout · signed 5-min tokens"]:::shared
            CB["7.0 Chatbot service<br/>redact · screen · filter · cap · kill switch"]:::ai
            SC["ClamAV scanner"]:::shared
        end
        subgraph NSM["namespace: maryland · node group: maryland"]
            MDA["Maryland API<br/>Pod Identity role: MD only"]:::md
        end
        subgraph NSV["namespace: virginia · node group: virginia"]
            VAA["Virginia API<br/>Pod Identity role: VA only"]:::va
        end
    end

    subgraph DMD["Maryland data · own KMS key"]
        MDB[("RDS org_maryland")]:::md
        MS3[("S3 uploads · MD")]:::md
    end
    subgraph DVA["Virginia data · own KMS key"]
        VDB[("RDS org_virginia")]:::va
        VS3[("S3 uploads · VA")]:::va
    end
    IDB[("RDS identity")]:::shared

    subgraph AI["AI platform · in design, build deferred"]
        BR["Amazon Bedrock<br/>chatbot LLM + Guardrails<br/>no prompt storage · no training"]:::ai
    end

    OBS["CloudWatch · CloudTrail<br/>GuardDuty · Security Hub<br/>JSON security events"]:::ops

    V --> CF
    S --> CF
    V --> ALB
    S --> ALB
    P --> ALB
    S -. "MFA sign-in" .-> COG
    ALB --> RT
    RT --> AU
    AU --> IDB
    RT -- "signed token says MD" --> MDA
    RT -- "signed token says VA" --> VAA
    RT --> CB
    MDA --> MDB
    MDA --> MS3
    VAA --> VDB
    VAA --> VS3
    SC -. "scan in quarantine" .-> MS3
    SC -. "scan in quarantine" .-> VS3
    CB -. "redacted text only<br/>VPC endpoint" .-> BR
    MDA -. "JSON security events" .-> OBS
    VAA -. "JSON security events" .-> OBS
    MDA x-. "blocked: NetworkPolicy + separate IAM role" .-x VAA

    style EDGE fill:#FFFAF2,stroke:#C26A00
    style EKS fill:#F7F9FC,stroke:#1F5FAD,stroke-width:2px
    style NSS fill:#FFFFFF,stroke:#9AA6B8
    style NSM fill:#F3FBF5,stroke:#1E7B3C,stroke-width:2px
    style NSV fill:#FAF5FE,stroke:#6B3FA0,stroke-width:2px
    style DMD fill:#F3FBF5,stroke:#1E7B3C,stroke-dasharray: 5 3
    style DVA fill:#FAF5FE,stroke:#6B3FA0,stroke-dasharray: 5 3
    style AI fill:#FFF7F7,stroke:#B42318,stroke-dasharray: 5 3
```

**How the two customers stay apart.** Each state has its own Kubernetes namespace, its own node group, its own IAM role (EKS Pod Identity), its own database, bucket, KMS key and backup vault. NetworkPolicies deny traffic between them by default. The router picks the state from a signed token issued by the auth service, never from anything the client sends.

**Chatbot and Bedrock.** Both are part of the design (service 7.0 and Amazon Bedrock as the LLM). Building them is deferred (HD-10): until then the chatbot is switched off and veterans see a handoff to a caseworker.

### A cross-state attempt, stopped and alerted on

The worst day for VeteranAid is one customer seeing the other's data. This is what happens when a Maryland veteran asks for a Virginia record.

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Segoe UI, Helvetica, Arial','actorBkg':'#E8F1FB','actorBorder':'#1F5FAD','noteBkgColor':'#FFF4E5','noteBorderColor':'#C26A00'}}}%%
sequenceDiagram
    autonumber
    actor V as Maryland veteran
    participant W as AWS WAF + ALB
    participant R as Router (shared)
    participant A as Auth service
    participant MD as Maryland API
    participant DB as RDS org_maryland
    participant L as CloudWatch
    V->>W: GET /veteran/records/{Virginia record ID}
    W->>R: request passes WAF rules and rate limit
    R->>A: who is this session?
    A-->>R: signed 5-min token: role=veteran, org=maryland
    Note over R: The org comes from the identity database,<br/>never from the request
    R->>MD: forward to the Maryland API only
    MD->>DB: parameterised query as the Maryland DB user
    DB-->>MD: no row (Virginia data is not in this database)
    MD-->>V: 404 Not found
    MD->>L: access_denied · reason=wrong_org · no names, no record contents
    L-->>L: alarm D02 fires within 15 minutes
```

### Every upload is untrusted

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Segoe UI, Helvetica, Arial','primaryColor':'#EEF2F7','lineColor':'#51607A'}}}%%
flowchart LR
    classDef bad fill:#FDECEC,stroke:#B42318,color:#4A0F0A
    classDef ok fill:#E7F6EC,stroke:#1E7B3C,color:#0F3D1E
    classDef step fill:#EEF2F7,stroke:#51607A,color:#1E2A3B
    U["Upload from veteran<br/>or caseworker"]:::step --> T{"PDF, JPEG or PNG<br/>by content?<br/>under size limit?"}
    T -- no --> R1["Rejected"]:::bad
    T -- yes --> Q["Quarantine prefix<br/>random ID · state bucket"]:::step
    Q --> C{"ClamAV<br/>clean?"}
    C -- no --> R2["Deleted · access_denied logged"]:::bad
    C -- yes --> S["Images re-encoded, metadata stripped<br/>PDFs with scripts flattened or rejected"]:::step
    S --> K["clean prefix<br/>SSE-KMS with the state key"]:::ok
    K --> D["Download only, from a separate origin<br/>Content-Disposition: attachment<br/>X-Content-Type-Options: nosniff"]:::ok
    K -. "never" .-x AI["AI model"]:::bad
```

### The chatbot: our code is the control, not the model (in design)

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Segoe UI, Helvetica, Arial','primaryColor':'#EEF2F7','lineColor':'#51607A'}}}%%
flowchart LR
    classDef ctl fill:#EEF2F7,stroke:#51607A,color:#1E2A3B
    classDef ai fill:#FDECEC,stroke:#B42318,color:#4A0F0A
    classDef out fill:#E7F6EC,stroke:#1E7B3C,color:#0F3D1E
    M["Veteran message"] --> K{"Chatbot switched on?<br/>Under 20 messages today?"}:::ctl
    K -- no --> H["Handoff message:<br/>a caseworker will help"]:::out
    K -- yes --> R["7.2 Redact names, IDs,<br/>document text"]:::ctl
    R --> I["Prompt-injection screen"]:::ctl
    I --> B["Amazon Bedrock LLM<br/>+ Guardrails (extra layer only)"]:::ai
    B --> F["7.3 Output filter:<br/>no eligibility decision, legal advice<br/>or promise of a benefit"]:::ctl
    F --> O["Reply or handoff"]:::out
```

### One design, four profiles, same security

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Segoe UI, Helvetica, Arial','primaryColor':'#EEF2F7','lineColor':'#51607A'}}}%%
flowchart TB
    classDef code fill:#0B2545,stroke:#0B2545,color:#FFFFFF
    classDef run fill:#E7F6EC,stroke:#1E7B3C,color:#0F3D1E
    classDef doc fill:#EEF2F7,stroke:#51607A,color:#1E2A3B
    SRC["One codebase · one set of Terraform modules · one set of Helm charts<br/>security settings are constants in the modules, never variables"]:::code
    SRC --> PROD["production.tfvars<br/>full design · 2 AZs · 6 nodes<br/>documented, not run · about $420/month"]:::doc
    SRC --> DEMO["demo.tfvars<br/>same modules · 1 AZ · 3 small nodes<br/>make demo-up before, make demo-down after<br/>about $0.45/hour"]:::run
    SRC --> SHOW["showcase<br/>static site + recorded walkthrough<br/>always on · CloudFront flat-rate free plan"]:::run
    SRC --> LOC["local<br/>Docker Compose on a laptop<br/>Helm charts tested on kind in CI · free"]:::run
```

| Never differs between profiles | Can differ between profiles |
| --- | --- |
| Sign-in and MFA, authorization, customer separation, encryption, audit logging, least privilege, secrets handling | Sizes, counts, Availability Zones, backup retention, URLs, log level, budgets |

### Supply chain: from commit to cluster

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Segoe UI, Helvetica, Arial','primaryColor':'#EEF2F7','lineColor':'#51607A'}}}%%
flowchart LR
    classDef gate fill:#FFF4E5,stroke:#C26A00,color:#4A2A00
    classDef aws fill:#E8F1FB,stroke:#1F5FAD,color:#0B2545
    DEV["Commit"] --> GL["pre-commit<br/>gitleaks"]:::gate
    GL --> PR["Pull request<br/>protected main"]
    PR --> CI["GitHub Actions<br/>tests · X-ORG and X-VET tests<br/>SAST · dependency and IaC scans<br/>terraform validate"]:::gate
    CI --> KIND["Helm charts on kind<br/>NetworkPolicy + Kyverno tests"]:::gate
    KIND --> IMG["Build image · SBOM<br/>cosign sign"]:::gate
    IMG -- "GitHub OIDC<br/>no stored AWS keys" --> ECR["Amazon ECR<br/>scan on push"]:::aws
    ECR -- "founder's go for that run" --> EKSD["EKS demo<br/>Kyverno admits signed images only"]:::aws
```

### Data flow diagrams

The source is [`docs/architecture/dfd.drawio`](docs/architecture/dfd.drawio). Level 0 context:

![Level 0 data flow diagram](docs/architecture/dfd/l0.svg)

Level 1: [access and routing](docs/architecture/dfd/l1-a.svg) · [documents](docs/architecture/dfd/l1-b.svg) · [chatbot](docs/architecture/dfd/l1-c.svg) · [partner API](docs/architecture/dfd/l1-d.svg) · [logging, email and backups](docs/architecture/dfd/l1-e.svg)

### Security controls and how each is proven

| Control | Where it lives | Proven by |
| --- | --- | --- |
| Two customers never mix (SR-5) | Namespaces, node groups, Pod Identity roles, NetworkPolicies, separate databases and keys | X-ORG test in every feature; demo checks S4 and S11 |
| A veteran sees only their own records (SR-1) | Assignment check in each state API, deny by default | X-VET test in every feature |
| Staff need MFA (SR-3) | Amazon Cognito staff pool, MFA required | Sign-in without MFA refused (demo check S2) |
| Uploads are untrusted (SR-1) | Content-type check, ClamAV quarantine, re-encode, separate download origin | EICAR test file rejected (S6) |
| Only signed images run (SR-16) | cosign in CI, Kyverno admission policy | Unsigned image refused (S12) |
| No secrets in code (SR-9) | gitleaks pre-commit and CI; Secrets Manager; GitHub OIDC | Full-history gitleaks scan: no leaks |
| Security events (SR-8) | JSON lines: `login_succeeded`, `login_failed`, `access_denied` | Alarm D02 within 15 minutes (S9) |

Framework mapping: NIST CSF 2.0, NIST AI RMF, OWASP ASVS L2, OWASP API Top 10 and LLM Top 10 ([`docs/security/`](docs/security/)).

## What it does

- **Public website with login.** Veterans start a case, upload documents, track their claim and chat.
- **Admin portal for staff.** A separate site where caseworkers check eligibility and manage cases, and programme managers produce grant reports.
- **Public partner API.** Referral partners such as housing nonprofits submit referrals and check their status.
- **AI chatbot** on Amazon Bedrock. It answers questions at any hour and hands off to a caseworker. It never decides eligibility, gives legal advice or promises a benefit.

## Who uses it

There are two customer organisations, VeteranAid Maryland and VeteranAid Virginia, each run under its own federal grant. **Their data must never mix.**

| Role | Uses | Sees |
| --- | --- | --- |
| Veteran | Public website, chatbot | Only their own records and uploads |
| Caseworker | Admin portal | Only the veterans assigned to them, in their own organisation |
| Programme manager | Admin portal | Aggregate figures and grant reports for their own organisation |
| Staff admin | Admin portal | User accounts and settings; no veteran records |
| Partner (API client) | Partner API | Only the status of referrals it sent |

## What's sensitive

| Data | Why it matters |
| --- | --- |
| Veteran profiles: name, date of birth, contact details,  file number, housing status | Identifies vulnerable people |
| Eligibility and income checks | Financial information |
| Uploaded documents: DD-214s, IDs, pay stubs, leases, eviction notices | Some of the most sensitive documents anyone holds |
| Medical letters | Health information |
| Caseworker notes and chatbot transcripts | Free text that can contain anything a veteran said |
| Passwords, session tokens, partner API keys, AWS credentials | Give access to everything above |

Rules that follow from this:

- A veteran's records and uploads are visible only to that veteran and their own assigned caseworker (security requirement SR-1).
- Every upload is untrusted input: type-checked by content, malware-scanned and served only as a download.
- Veteran data is never sent to the AI platform in identifiable form and never used to train models.
- **Fake seed data only.** Fictional veterans and documents marked SAMPLE, in every environment (local, demo, showcase and production). Real data is never copied here.
- Secrets live only in `.env` locally, which is git-ignored, and gitleaks blocks commits that contain them.

## Stack (planned)

Python (FastAPI) API, Postgres, simple HTML and JavaScript front ends. On AWS: Amazon EKS with Helm charts, Amazon RDS for PostgreSQL, S3, CloudFront, Cognito, Bedrock and SES, all created by Terraform. On a laptop: Docker Compose, with the same container images.

The local services:

| Service | Purpose |
| --- | --- |
| `web` | Public veteran website |
| `admin` | Staff admin portal, its own container and port |
| `api` | FastAPI: `/auth`, `/veteran`, `/admin`, `/partner/v1`, `/chat` |
| `db` | Postgres with three databases: `identity`, `org_maryland`, `org_virginia`, each organisation with its own database user |
| `clamav` | Malware scan for uploads |

Security events are written as one JSON object per line to stdout and `logs/security.jsonl`: `login_succeeded`, `login_failed` and `access_denied`. Passwords, tokens, names, document contents and chat text are never logged.

## Status

Designed for production, built by me, deployed on demand for demonstration. No application code yet.

- **One architecture:** the production design is in [`docs/architecture/`](docs/architecture/): the HLD, the data flow diagrams (`dfd.drawio`, which supersedes the older `docs/architecture.drawio`) and an ADR for every service.
- **Compute:** Amazon EKS (decision 2026-12-17). Only the demo profile is deployed.
- **Four profiles, same security:** production (documented, not run), demo (created before a demo, destroyed after), showcase (static site plus a recorded walkthrough, always on) and local (laptop). They differ only by configuration. Security never differs.
- **Decisions and requirements:** [`docs/decisions.md`](docs/decisions.md) and [`docs/requirements.md`](docs/requirements.md). Also in Confluence.

## Setup

Requires Python 3 for [pre-commit](https://pre-commit.com).

```sh
pip install pre-commit
pre-commit install          # runs the gitleaks secret scan before every commit
pre-commit run --all-files  # scan everything once
cp .env.example .env        # fill in locally; .env is never committed
```

If gitleaks blocks a commit, remove the secret and rotate it. Do not bypass the hook with `--no-verify`.

## Chatbot spending limit

The chatbot runs on Amazon Bedrock in our own AWS account (decision 2026-12-16). Three controls keep spending capped:

- An AWS spend limit on the workload account.
- An AWS AI budget, set from the management account, that blocks new Bedrock usage when it reaches its cap.
- A per-veteran daily message cap in the API, which acts at once, because billing data can lag.

Budget alerts at 50%, 80% and 100% warn before the caps are reached. Locally, use temporary credentials from AWS IAM Identity Center; never put long-lived AWS access keys in `.env`.
