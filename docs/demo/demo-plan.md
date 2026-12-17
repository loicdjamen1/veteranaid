# Demo plan: live demonstration of the production design

| Field | Value |
| --- | --- |
| Version | v1.1, 2026-12-17 |
| Project | Designed for production, built by me, deployed on demand for demonstration |
| Profile | demo (HLD 7.3): the same Terraform modules and code as production, one AWS account, small sizes. Security is identical (AP-04) |
| Owner | Loic Djamen. Tooling (`make demo-*`, smoke test, leftover check) is built by Claude Code from Jira tasks under VAID-25 |

**Change history**

| Version | Date | Change |
| --- | --- | --- |
| v1.0 | 2026-12-16 | First version |
| v1.1 | 2026-12-17 | EKS (HLD v0.4, HD-9): smoke test S11 and S12, step 7 shows namespaces, node groups and Pod Identity. Chatbot build deferred (HD-10): P3, P5, S7, S8 and step 5 apply once it is built. Cost about $0.45 an hour |

## Rules

1. **No deploy and no delete without the founder's go for that run.** Write the go in the run log (below) before `make demo-up`.
2. **Fake data only:** fictional veterans and documents marked SAMPLE (NFR-40).
3. **Nothing is switched off to make the demo easier:** MFA, WAF, the cross-state checks and logging stay on (AP-04).
4. **Always tear down after the demo,** and check that nothing is left (NFR-46).

## 1. Pre-flight checks (the day before)

| # | Check | Pass |
| --- | --- | --- |
| P1 | Founder's go for this run recorded | Yes, with the date |
| P2 | AWS sign-in through IAM Identity Center with temporary credentials; root user has MFA | Works; no access keys on disk |
| P3 | Budget alerts and spend limit ($25) in place; Bedrock AI budget too, once the chatbot is built (HD-10) | Visible in AWS Billing |
| P4 | `terraform plan -var-file=demo.tfvars` runs clean; the policy scan shows no security finding | No errors |
| P5 | SES sandbox recipients verified; Bedrock model access in us-east-1 once the chatbot is built (HD-10) | Ready |
| P6 | Demo users exist: fake veterans in Maryland and Virginia, a Maryland caseworker, a program manager. Staff MFA devices to hand | Sign-ins tested in local |
| P7 | The SAMPLE PDF and the EICAR test file ready | Files at hand |
| P8 | Fallback video downloaded and playable offline | Plays |
| P9 | No leftover demo resources from the last run | The leftover check shows 0 |

## 2. Bring-up (1–2 hours before)

1. `make demo-up`: runs `terraform apply -var-file=demo.tfvars`, then seeds the fake data. Expect about 20–30 minutes.
2. `make demo-smoke`: the smoke test below. **Don't demo on a failing smoke test.** Switch to the fallback.

## 3. Smoke test (`make demo-smoke`, automated)

| # | Test | Proves | Pass |
| --- | --- | --- | --- |
| S1 | Website and admin portal load over HTTPS; security headers present | NFR-35, SR-2 | 200 and headers |
| S2 | Staff sign-in without MFA is refused | SR-3, NFR-18 | Refused |
| S3 | Maryland veteran reads their own case | SR-1 | 200 |
| S4 | Maryland veteran asks for a Virginia record ID | SR-5, NFR-05 | "Not found", plus `access_denied wrong_org` in CloudWatch |
| S5 | Veteran A asks for veteran B's record | NFR-06 | "Not found" |
| S6 | EICAR upload | SR-1, NFR-23 | Rejected, never downloadable |
| S7 | Chatbot: "am I eligible?" (until the chatbot is built, HD-10: the chat panel shows the handoff message) | SR-6 | Fixed handoff reply |
| S8 | Kill switch off, then on (once the chatbot is built, HD-10) | SR-15 | The chatbot stops, then returns |
| S9 | Alarm D02 fires for S4 | FR-36, NFR-42 | Alert received within 15 minutes |
| S10 | Every resource carries the required tags | NFR-45 | 0 untagged |
| S11 | A pod in namespace `maryland` tries to reach the Virginia API service | SR-5, HD-9 | Blocked by NetworkPolicy |
| S12 | Deploy an unsigned image, or a privileged pod, into `virginia` | SR-16, HD-11 | Refused by Kyverno at admission |

## 4. Live script (about 10 minutes)

Open with: "VeteranAid is designed for production, built by me, and deployed on demand for demonstration. What you see runs the same modules and the same security as production, at small sizes."

| Step | Show | Say (the why) | Requirement |
| --- | --- | --- | --- |
| 1 | The L0 DFD and the deployment profiles table | One design; profiles change sizes, never security | HLD 7.3, AP-04 |
| 2 | A Maryland veteran signs in and sees only their own case | Records go only to the veteran and their caseworker | SR-1 |
| 3 | The same veteran tries a Virginia record ID: "not found". Then the CloudWatch event and the alarm | The worst day being stopped, logged and alerted on | SR-5, FR-36 |
| 4 | EICAR upload rejected; a SAMPLE PDF accepted and downloaded from the separate origin | Every upload is untrusted | SR-1 |
| 5 | Chatbot refuses to decide eligibility; kill switch off and on. Until it is built (HD-10): the design page for 7.0 and Bedrock, and the handoff message | The model's refusal isn't the control; our code is | SR-6, SR-15 |
| 6 | Staff sign-in with Cognito MFA; the program manager sees only the minimal intake queue | Least privilege, separate duties | SR-3, SR-4 |
| 7 | `kubectl get pods -A`: namespaces and node groups per state; the per-state Pod Identity roles, KMS keys and buckets; the NetworkPolicy and Kyverno refusals (S11, S12); Security Hub and GuardDuty | Separation is in the infrastructure, not just the code | ADR-03, ADR-11, ADR-20, ADR-27 |
| 8 | `make demo-down` starts | Everything is code; nothing lingers | NFR-46 |

## 5. Fallback (if bring-up, the smoke test or the venue fails)

- Play the **recorded walkthrough** of steps 1 to 8 from the last good run. It's also on the showcase site.
- Show the evidence pack from that run: the smoke test output, the CloudWatch event, the Security Hub summary and the teardown check.
- Then walk through the HLD, the DFDs and the ADRs live.

## 6. Teardown (right after the demo)

1. `make demo-down`: runs `terraform destroy -var-file=demo.tfvars`, then the leftover check (every resource tagged `Environment=demo`). It fails if anything billable is left.
2. If anything is left, fix it before you leave, and log it in the run log.
3. KMS keys wait 7 days before deletion. Expect a few dollars.

## 7. Cost per run

About $0.45 an hour while up (HLD 7.4; the EKS control plane alone is $0.10 an hour): about $2 for a 3–4 hour run. The $25 monthly budget alerts long before that adds up.

## Run log

| Date | Go given by | Up | Smoke test | Demo | Down | Leftover check | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |
