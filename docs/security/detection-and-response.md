# Detection rules and incident playbooks v0.1

Source events are the JSON security log (login_succeeded, login_failed, access_denied) and the audit trail. Every alert goes to the security engineer within 15 minutes (NFR-42). Every rule has a test that triggers it (SR-15).

## Detection rules

| ID | Pattern | Threshold | Severity | First response |
| --- | --- | --- | --- | --- |
| D01 | access_denied from one user or IP | ≥ 10 in 10 min | High | Check for IDOR probing; consider suspending the account (PB2) |
| D02 | access_denied with reason wrong_org | Any 1 | **Critical** | PB1 |
| D03 | login_failed across all accounts | ≥ 20 in 10 min | High | Credential stuffing: check the WAF and add an IP block (PB2) |
| D04 | Lockouts (login_failed with reason locked) from one IP | ≥ 3 accounts in 10 min | High | Block the IP (PB2) |
| D05 | In-person email changes by one caseworker | > 3 in 7 days | Medium | Review with the PM (PB2) |
| D06 | Staff admin account lookups | > 20 in 1 day per admin | Medium | Review for enumeration |
| D07 | Chatbot output-filter or injection-filter hits | ≥ 5 in 1 hour | Medium | PB5; consider the kill switch |
| D08 | Partner API 401 or 429 bursts from one key | ≥ 50 in 10 min | Medium | PB6 |
| D09 | `CHATBOT_ENABLED` changed | Any | Info | Confirm it was intended |
| D10 | Audit trail or security log read by any role other than the security engineer | Any | **Critical** | Treat as a compromise (PB1) |
| D11 | Secret found by CI or pre-commit, or by GitHub secret scanning | Any | High | PB3 |
| D12 | A new GitHub app, deploy key, webhook or collaborator, or a branch protection change | Any | High | Confirm with the founder; remove if unknown |
| D13 | An AWS resource without the required tags, or a demo resource still running more than 12 hours after bring-up | Any | Medium | Run `make demo-down` and the leftover check (NFR-46); with the founder's go |

D14 to D22 added 2026-12-20 (SR-40, architecture v2 threat model):

| ID | Pattern | Threshold | Severity | First response |
| --- | --- | --- | --- | --- |
| D14 | Kyverno admission denial | Any | High | Check who deployed what; PB7 if unexpected |
| D15 | GuardDuty finding of high severity (EKS, runtime, S3, IAM) | Any | **Critical** | PB7; isolate the node or pod |
| D16 | Change to IAM roles, trust policies, SCPs or the GitHub OIDC provider | Any | High | Confirm with the founder; revert if unknown |
| D17 | KMS key disabled or scheduled for deletion | Any | **Critical** | Cancel the deletion; PB7 |
| D18 | Bucket policy or Block Public Access change | Any | High | Confirm; revert if unknown |
| D19 | Bedrock model invocation logging turned on | Any | High | Turn off; check what was logged (SR-24) |
| D20 | Denied `AssumeRoleWithWebIdentity` from GitHub | Any | High | Check which branch or workflow tried (SR-38) |
| D21 | Security log delivery to the archive fails | Any | High | Fix delivery; check for a gap |
| D22 | Chat events (`chat_input_blocked`, `chat_output_blocked`, `chat_tool_denied`) per organization | ≥ 5 in 1 hour | Medium | PB5 (replaces the D07 source) |

## Incident playbooks

Each playbook follows six steps: detect, contain, assess, notify, recover, learn.

**Notifications are the founder's call.** That includes the grant officers, the affected veterans, and any legal or contractual notice. The playbooks prepare the facts; they don't send anything.

### PB1: Cross-state or cross-veteran exposure (worst day)

1. **Contain:** take the affected route offline, or put the site in maintenance mode. Keep all logs.
2. **Assess:** from the audit trail, work out which records, which users and when.
3. **Founder decides on notifications** (both grant officers, the affected veterans).
4. **Recover:**
   - fix the bug;
   - add a regression test;
   - run X-ORG and X-VET in full;
   - bring the route back after the founder approves.
5. **Learn:** hold a review and update the threat model.

### PB2: Account takeover or credential stuffing

1. **Contain:** lock the affected accounts, end their sessions, and block the source IPs at the WAF.
2. **Assess:** what the attacker viewed (audit trail).
3. **Recover:**
   - the caseworker verifies the veteran in person;
   - set a new email and reset the password;
   - send a contentless notice.
4. **Founder decides on notifications.**

### PB3: Leaked secret

1. **Rotate the secret now**, before anything else.
2. Revoke the old value and check the provider's logs for any use of it.
3. Remove it from the code. Rewriting git history needs the founder's approval first.
4. Record what happened and the rotation time.

### PB4: Malware in an upload

1. **Confirm** the file stayed in quarantine. **Contain:** delete it and keep the hash.
2. **If any file reached a caseworker:** isolate that device, scan it, and check what else was downloaded.
3. Tell the veteran their file couldn't be accepted (with no detail).

### PB5: AI misuse or harmful output

1. **Kill switch:** set `CHATBOT_ENABLED=false`. Veterans see the handoff message: "Our assistant is unavailable. Your caseworker can help."
2. **Assess:** read the transcripts (security engineer only, within the 30-day retention) and the filter hits.
3. **Fix** the filter or the prompt, run the injection and eligibility suites, and turn the chatbot back on after the founder approves.

### PB6: Partner key compromise

1. **Revoke** the key, then issue a new one through the partner's verified contact.
2. **Assess:** referrals created or read with the old key.
3. Tell the partner.

### PB7: Platform compromise (EKS, AWS account or pipeline)

1. **Contain:** cordon and drain the affected node; for a pipeline event, disable the GitHub OIDC role's trust (the founder does this in the console).
2. **Assess:** CloudTrail, EKS audit logs and GuardDuty findings; which roles were used and what they touched. Check X-ORG on any data reached.
3. **Founder decides on notifications** (PB1 applies if any veteran data may have crossed organizations).
4. **Recover:** rebuild the node group from the module; rotate the KMS-signed token key version; re-run SR-37 and SR-38 checks.
5. **Learn:** update the threat model.

### AI kill switch (amended, SR-15)

The chat service reads `CHATBOT_ENABLED` on every request (cache at most 30 seconds). If it can't read the setting, chat is off. Turning it off clears all session context. The responder acts only on AWS-sourced events or our alarms, at most 3 actions an hour, and every action alerts the founder.

## Exercise

Run one tabletop exercise a quarter: PB1 first, then rotate through the others. Record the results here.
