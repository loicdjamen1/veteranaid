# Data flow catalog (generated from the DFD model)

> **Superseded by architecture v2** (2026-12-17): see [`docs/architecture/v2/architecture-v2.md`](../v2/architecture-v2.md). This file is kept unchanged for history.

Every flow on every DFD page, with its data, classification and protocol. Source of truth: `docs/architecture/dfd.drawio`. Images: `docs/architecture/dfd/*.svg`.

## L0: context

| # | From | To | Data | Classification | Protocol | Direction |
| --- | --- | --- | --- | --- | --- | --- |
| L0-F01 | Veteran | 0 | sign-in, case view, uploads, chat | Restricted | HTTPS | both |
| L0-F02 | Referral partner system | 0 | referrals, status | Confidential | HTTPS + API key | both |
| L0-F03 | Staff: caseworker, | Amazon Cognito | staff sign-in + MFA | - | OIDC | one way |
| L0-F04 | Amazon Cognito | 0 | ID token | Confidential | OIDC | one way |
| L0-F05 | Staff: caseworker, | 0 | case work, reports, admin | Restricted | HTTPS + Cognito session | both |
| L0-F06 | Staff: caseworker, | Grant officer (per state) | grant report file (aggregate) | - | outside the system | one way (planned) |
| L0-F07 | 0 | Security engineer | security log, alerts | Internal | HTTPS, security role only | one way |
| L0-F08 | 0 | Amazon Bedrock model | redacted chat text / reply | Internal | HTTPS via VPC endpoint | both |
| L0-F09 | 0 | Amazon SES | fixed-text notice, reset link | Confidential | TLS API | one way |
| L0-F10 | Amazon SES | Veteran | notice or reset link | Confidential | SMTP over TLS | one way |
| L0-F11 | 0 | HMIS (per state) | client data entry | Restricted | not designed yet | one way (planned) |

## L1-A: access and routing by organization

| # | From | To | Data | Classification | Protocol | Direction |
| --- | --- | --- | --- | --- | --- | --- |
| L1-A-F01 | Veteran | 1.0 Edge gateway | sign-in, requests | Confidential | HTTPS | one way |
| L1-A-F02 | Staff browser | 1.0 Edge gateway | requests + session | Confidential | HTTPS | one way |
| L1-A-F03 | Partner system | 1.0 Edge gateway | API key + referral | Confidential | HTTPS | one way |
| L1-A-F04 | Staff browser | Amazon Cognito | sign-in + MFA | - | OIDC | one way |
| L1-A-F05 | Amazon Cognito | 2.0 Auth service | ID token | Confidential | OIDC | one way |
| L1-A-F06 | 1.0 Edge gateway | 2.0 Auth service | session check -> user, role, org | Internal | HTTPS (internal) | one way |
| L1-A-F07 | 2.0 Auth service | D1 identity DB | read/write | Confidential | SQL as identity user | both |
| L1-A-F08 | 1.0 Edge gateway | 3.0 Website | pages | Public | HTTPS | one way |
| L1-A-F09 | 1.0 Edge gateway | 4.0 Admin portal | admin pages, staff only | Internal | HTTPS | one way |
| L1-A-F10 | 1.0 Edge gateway | 5.1 Maryland API | request + org=maryland | Restricted | HTTPS (internal) | one way |
| L1-A-F11 | 1.0 Edge gateway | 5.2 Virginia API | request + org=virginia | Restricted | HTTPS (internal) | one way |
| L1-A-F12 | 5.1 Maryland API | D2 org_maryland DB | records | Restricted | SQL as maryland user | both |
| L1-A-F13 | 5.2 Virginia API | D3 org_virginia DB | records | Restricted | SQL as virginia user | both |

## L1-B: documents (upload, scan, download)

| # | From | To | Data | Classification | Protocol | Direction |
| --- | --- | --- | --- | --- | --- | --- |
| L1-B-F01 | Veteran | 1.0 Edge gateway | upload or download request | Restricted | HTTPS | one way |
| L1-B-F02 | Assigned caseworker | 1.0 Edge gateway | download request | Confidential | HTTPS | one way |
| L1-B-F03 | 1.0 Edge gateway | 5.1 Maryland API | request + org=maryland | Restricted | HTTPS (internal) | one way |
| L1-B-F04 | 5.1 Maryland API | D4 MD quarantine | file under random ID | Restricted | file write | one way |
| L1-B-F05 | D4 MD quarantine | 6.0 Malware scanner | file bytes | Restricted | clamd stream | one way |
| L1-B-F06 | 6.0 Malware scanner | 5.3 File cleaner (MD) | verdict: clean or reject | Internal | TCP (internal) | one way |
| L1-B-F07 | D4 MD quarantine | 5.3 File cleaner (MD) | clean file | Restricted | file read | one way |
| L1-B-F08 | 5.3 File cleaner (MD) | D5 MD file store | cleaned file | Restricted | file write | one way |
| L1-B-F09 | 5.1 Maryland API | 8.1 MD download origin | signed link after SR-1 check | Internal | HTTPS | one way |
| L1-B-F10 | D5 MD file store | 8.1 MD download origin | file | Restricted | file read | one way |
| L1-B-F11 | 8.1 MD download origin | Assigned caseworker | file as attachment, nosniff | Restricted | HTTPS (separate origin) | one way |

## L1-C: chatbot (general help only, release one)

| # | From | To | Data | Classification | Protocol | Direction |
| --- | --- | --- | --- | --- | --- | --- |
| L1-C-F01 | Veteran | 1.0 Edge gateway | chat message / reply | Restricted | HTTPS | both |
| L1-C-F02 | 1.0 Edge gateway | 7.1 Kill switch + daily cap | message + random user ID | Restricted | HTTPS (internal) | one way |
| L1-C-F03 | 7.1 Kill switch + daily cap | D8 chat counters | count | Internal | local | one way |
| L1-C-F04 | 7.1 Kill switch + daily cap | 7.2 Input check + redaction | message (if enabled and under cap) | Restricted | in process | one way |
| L1-C-F05 | 7.2 Input check + redaction | Amazon Bedrock model | redacted text | Internal | HTTPS via VPC endpoint | one way |
| L1-C-F06 | Amazon Bedrock model | 7.3 Output filter (our code) | model reply | Internal | HTTPS | one way |
| L1-C-F07 | 7.3 Output filter (our code) | 1.0 Edge gateway | reply or fixed handoff text | Internal | HTTPS (internal) | one way |
| L1-C-F08 | 7.3 Output filter (our code) | 5.1 Maryland API | handoff flag + transcript | Restricted | HTTPS (internal), routed by org | one way |
| L1-C-F09 | 5.1 Maryland API | D9 MD chat transcripts | transcript | Restricted | SQL as maryland user | one way |

## L1-D: partner referrals

| # | From | To | Data | Classification | Protocol | Direction |
| --- | --- | --- | --- | --- | --- | --- |
| L1-D-F01 | Partner system | 1.0 Edge gateway | referral + API key / status | Confidential | HTTPS | both |
| L1-D-F02 | Staff admin | 1.0 Edge gateway | register partner, revoke key | Internal | HTTPS + Cognito session | one way |
| L1-D-F03 | 1.0 Edge gateway | 2.0 Auth service | key check / registration | Confidential | HTTPS (internal) | one way |
| L1-D-F04 | 2.0 Auth service | D1 identity DB | hash lookup, store hash (key shown once) | Confidential | SQL as identity user | both |
| L1-D-F05 | 1.0 Edge gateway | 5.1 Maryland API | referral, partner ID, org=MD | Confidential | HTTPS (internal) | one way |
| L1-D-F06 | 5.1 Maryland API | D2 org_maryland DB | insert, read own referrals | Confidential | SQL as maryland user | both |

## L1-E: logging, audit, alerting, notifications, backups

| # | From | To | Data | Classification | Protocol | Direction |
| --- | --- | --- | --- | --- | --- | --- |
| L1-E-F01 | 5.1 Maryland API | 10.0 Log collector | JSON security events | Internal | stdout | one way |
| L1-E-F02 | 5.1 Maryland API | D11 MD audit table | record view/download (IDs) | Restricted | SQL | one way |
| L1-E-F03 | 5.2 Virginia API | D12 VA audit table | record view/download (IDs) | Restricted | SQL | one way |
| L1-E-F04 | 10.0 Log collector | D10 Security log (shared) | sanitized lines | Internal | append-only | one way |
| L1-E-F05 | D10 Security log (shared) | 11.0 Alerting | events | Internal | query | one way |
| L1-E-F06 | 11.0 Alerting | Security engineer | alert | Internal | email | one way |
| L1-E-F07 | Security engineer | D10 Security log (shared) | read (security role only, audited) | Internal | HTTPS | one way |
| L1-E-F08 | 5.1 Maryland API | 9.0 Notification sender | template ID + address | Confidential | HTTPS (internal) | one way |
| L1-E-F09 | 9.0 Notification sender | Amazon SES | fixed text + address | Confidential | TLS API | one way |
| L1-E-F10 | Amazon SES | Veteran inbox | notice / reset link | Confidential | SMTP over TLS | one way |
| L1-E-F11 | D2 org_maryland DB | D13 MD backups | daily encrypted backup | Restricted | platform backup | one way |
| L1-E-F12 | D3 org_virginia DB | D14 VA backups | daily encrypted backup | Restricted | platform backup | one way |

Unlabeled arrows on L1-E (other sources to the log collector) carry the same flow as L1-E-F01: JSON security events (Internal) over stdout.
