# 15 · Security and credential management

**I01 · Revision 3 baseline · 26 December 2026.** Check session validity after waits, including before returning private reads and completing sign-in. Retain observed invalidation even when business effects roll back. Web-only startup and the worker-withheld fallback need only the serving credentials. Validate owner record structure during recovery and rehearse actual sign-in on a separate disposable restore.

**AMI** · Design draft 0.4 · 27 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Authority](08%20-%20Policy%20and%20Authorization%20System.md) · [Next · Evaluation](16%20-%20Agent%20Performance%20Evaluation.md)

The primary security objective is to prevent unauthorized financial actions while preserving the owner's ability to stop automation and inspect outstanding exposure. AMI also protects private account information, source material and paid API access. This design covers the Windows installation and the later cloud deployment. No credentials are created or required by this document.

## 1. Trust boundaries

The browser asks for actions. The FastAPI service authenticates the owner, resolves current state and applies policy. Workers perform specific tasks under their assigned permissions. A hosted model receives selected evidence and can suggest an action. Only the dispatch gate can start an approved submission. See [system architecture](02%20-%20System%20Architecture.md), [database ordering](11%20-%20Database%20and%20Data%20Structures.md) and [conversation controls](13%20-%20Conversational%20Interface.md).

| Component | Access it needs | Access to withhold |
| --- | --- | --- |
| Dashboard browser | Authenticated session and authorized data projections | Kraken credentials, model keys, database access, webhook URLs and direct order endpoints |
| Dashboard API | Session validation, read views, authenticated commands, policy and stop state | Direct venue submission, withdrawal capability and unrestricted credential export |
| Market and account collectors | Licensed source access and narrowly scoped Kraken read permission for observed data | Order creation, cancellation, withdrawal and changes to owner policy |
| Analyst adapters | Separate provider keys, approved evidence and bounded model requests | Raw statements, trading keys, owner cookies, approval secrets and arbitrary network tools |
| Portfolio and risk services | Reconciled ledger views, constraints, model inputs and risk event writes | Venue secrets and the ability to grant their own exceptions |
| Simulator | Authorized paper attempts and its own simulated ledger | A live order adapter or live trading credentials |
| Discord worker | Sanitized outbox projection, delivery records and its own destination credential | General portfolio queries, chat history, financial commands and account secrets |
| Future live dispatcher | Only the active route's required trading and reconciliation capabilities, bounded attempts and stop state | Withdrawal, transfer, policy editing, analyst prompts and unrelated service secrets |

These are logical permissions. Modules running under one operating-system identity share that identity's exposure. For deployment, enforce the boundaries with separate service identities, database grants and restricted secret access wherever the process boundary matters. Do not claim that two Python modules in one process provide isolation. A future live dispatcher requires a distinct execution identity and proof that only one sender owns the route.

## 2. Deployment and owner sessions

**Windows pilot.** Bind only to loopback, restrict accepted host and origin values and serve the dashboard and API from one local HTTPS origin. Verify the server identity and the scope of browser trust before authenticated tests. The Windows fixture uses the dedicated profile described in section 3. Keep Secure cookies enabled. Require an authenticated owner session even on the local machine. Do not expose the server on the LAN, through an automatic tunnel or via a public development URL. The pilot has no live execution route. Read-only account access remains optional for fixture-based tests.

**Cloud production candidate.** Restrict dashboard access to an authenticated private entry point over TLS. Require multifactor authentication for the owner and separate runtime identities from deployment administration. Restrict database and internal worker access to the services that require it. Keep live routing disabled after deployment or restore until ownership, permissions, stop state and reconciliation are verified.

Use maintained identity and session libraries by default. The single-owner I01 session store is a scoped exception documented in section 3. Issue opaque server-managed sessions. Protect cookies from script access, use an appropriate SameSite policy and require Secure cookies over HTTPS. Use CSRF protection and origin validation for state-changing requests. Expire revoked sessions on the server, renew session identifiers after authentication and make sign-out invalidate pending previews. Configure session lifetimes before release. Never put session credentials in URLs or browser storage accessible to application scripts. See [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

For sensitive administrative changes, including stop release, require a recent verified session and a distinct confirmation of the exact terms. Bind a release to the deployment and current stop generation. A new activation invalidates an older release preview. Do not add a second confirmation dialog to the authenticated emergency stop. Verify its origin and session directly at the control service. It must remain available without an analyst call, a Discord connection or a functioning model budget. Reject expired or revoked sessions even on loopback. If the owner cannot authenticate or the response is lost, show “Stop status unknown” until verified. Offer reauthentication and independent venue checks. Never assume the browser can halt a disconnected server.

For an existing I01 session, [session retrieval](../iterations/01%20-%20Application%20Foundation.md#4-application-contract) validates the opaque cookie and returns only the session’s CSRF token to the same-origin client. Keep this value in memory, exclude it from logs and caches, and preserve origin and CSRF checks on every command. A service failure leaves status unknown. An expired or revoked session requires sign-in. Follow [design 28 §4](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence) for read timestamps, expiry and clock reversal.

## 3. Credential lifecycle

Maintain a registry of opaque references. Metadata includes service, environment, responsible identity, purpose, permitted scope, version, creation time, last verified use, expiry if supplied and revocation status. Store the secret separately. Never display a complete credential through the dashboard, including during diagnostics.

| Credential | Proposed storage and handling |
| --- | --- |
| Kraken read credentials | Use a dedicated read-only key with the minimum verified permissions for the selected account endpoints. Check scope against [Kraken API key guidance](https://support.kraken.com/articles/api-key-security). Reject overprivileged pilot configuration. |
| Future trading credential | Provision separately after production authorization. Grant only verified route permissions. Exclude funding, transfers and withdrawal management. Never load it into research or paper deployments. |
| OpenAI, Anthropic and Gemini keys | Separate by provider and environment. Restrict projects and spending where supported. Load only into their adapters. Revoking one key must not grant another provider its votes. |
| Discord webhook | Treat the whole URL as secret, including its path. Resolve it only in the sender. Disable URL logging and redact failed-request details. |
| Source providers, database and backup access | Use separate credentials by task. Keep migration privileges out of normal workers. Protect backup access independently from application credentials. |

On Windows, use an operating-system credential store under the intended runtime identity. If using [Windows user-scoped DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata), test recovery under that identity. In the cloud, resolve secrets through the deployment's managed secret store. Provision fresh credentials on migration. Do not copy Windows credential blobs into a cloud image.

Follow the [OWASP secrets management guidance](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html). For routine rotation, create a replacement, verify minimum scope using a read or provider-supported nonfinancial check, switch the reference, retire the old secret and record the result. Never place a real trade to test a key. If compromise is suspected, revoke or isolate the suspect access immediately. Do not preserve overlapping access for convenience.

### Windows fixture decision · 24 December 2026

For I01 use user-scoped [Windows DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) for each local database secret and the password of the encrypted TLS private key. Keep ACL protection as well. A short-lived password file for initdb stays under the private setup directory. The service opens the API role directly. Administrative credentials are confined to setup, explicit migration, isolated verification and tests. Pin both host and numeric host address, reject inherited routing and check the cluster directory before administrative work. Preserve uncertain temporary clusters for diagnosis. Recovery requires the matching Windows identity and recoverable DPAPI material.

For this single-owner pilot the server retains database sessions. Validate current identity, revocation, context and preview terms at each relevant decision point. Keep slow book work outside the authentication lock needed by Stop. Follow [design 28, sections 3–4](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#3-protect-progress-as-well-as-correctness) for synchronization and durable expiry. Argon2 verifies passwords. Random cookie verifiers stay server-side as digests. Revisit a maintained session provider before changing identity scope. Separate database roles and encrypted files do not isolate processes under the same Windows identity.

The [Windows launcher](../../README.md#first-launch) uses a key-specific certificate exception in a dedicated Chrome profile. It leaves the system trust store unchanged and can also accept a normally trusted certificate with another key. Record which verification path was tested. Keep browser trust distinct from application authentication. Web-only startup must resolve only the secrets its active components require.

## 4. Financial integrity and untrusted data

- Resolve book, mode, account, intent, current policy and funding from authenticated server state. At confirmation, atomically check the reviewed terms, expiry, owner session, book and context version. Consume the preview once and return the recorded result on an authorized retry. Reject a different payload under the same command ID. Signing out or switching books invalidates unused previews. Previously accepted commands retain their original scope and still require dispatch checks. A policy change, book switch or stale preview requires reassessment under [08](08%20-%20Policy%20and%20Authorization%20System.md).
- Record the approval basis for each parent. Check child totals including prior fills and commitments. Neither a new credential nor a restarted worker can reset the parent amount.
- Serialize stop activation and the beginning of transmission across every worker. A stop applies to the deployment even if the dashboard shows another book. Withhold execution when stop state, sender ownership, authority or durable recording is uncertain.
- Treat external documents, retrieved text, conversation content and model output as untrusted. Use bounded tool schemas, evidence IDs and server-side argument checks. Prevent instructions in source content from changing permissions or invoking administrative commands. Follow [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).
- Enforce provider-specific processing rights before every export. Never paste secrets into a prompt. If the owner enters a likely credential in chat, redact it before logging or forwarding, warn the owner and direct them to the credential-management flow. Detection is a secondary control.

## 5. Incident handling

| Incident | Immediate response | Evidence before resuming the affected function |
| --- | --- | --- |
| Suspected trading-key exposure | Stop automation, revoke the affected credential through the venue and inspect outstanding exposure independently. | Reconciled balances, orders, fills and commitments, verified replacement scope, reviewed incident and explicit owner release. |
| Untrusted owner session | Revoke the session and its previews. Review policy edits, grants and pending actions. Block dispatch under disputed authority and reconcile attempts already in flight. Stop affected automation if authority may have changed. | Reauthenticated owner, verified policy version, reviewed activity and new confirmations where required. |
| Discord webhook disclosure | Disable delivery to that destination and replace the webhook. Keep risk events visible locally. | A verified destination and sanitized test result. Never replay stale approvals. |
| Model-key disclosure or spending anomaly | Disable the affected adapter, revoke the key and preserve usage records. Apply ordinary quorum rules. | Verified credentials, reconciled charges and recorded coverage gap. |
| Restore, database outage or uncertain sender ownership | Disable dispatch. Preserve the distinction between confirmed stop and unknown status. | Verify persisted restrictions, reconcile in-flight attempts and prove exclusive ownership before allowing new dispatch. |

A revoked credential cannot establish whether an earlier order filled. Track the operational incident and the financial reconciliation independently. Keep secrets out of incident notes.

## Acceptance evidence

Use synthetic identifiers in an isolated installation. Tests should prove that a remote host cannot access the local dashboard, a stale tab cannot confirm P7 after P8, and a chat message cannot release a stop. Verify that a paper process cannot resolve a live credential and a notification worker cannot submit a financial command. Exercise the stop while inference and Discord are unavailable. Lose the acknowledgement, reconnect and read the persisted generation. A release preview for an older generation must fail. Concurrent confirmations of one preview must produce one recorded command. A session that switches books before confirmation must receive no authority from the old preview.

For `INT-125`, pause after admission and before transmission. Activate the stop in another authenticated view. Expect zero transmissions and no reuse of the old attempt after release. Repeat after simulated transmission and expect an unresolved attempt pending reconciliation. Inspect application logs, telemetry, backup samples, model requests and notification fixtures for synthetic secret markers. Their appearance outside the authorized secret boundary fails the rehearsal.

These checks support AU-03, AU-04, RK-05, UX-02, UX-03, OP-01 and OP-05. Deployment-specific identity, recovery and rotation procedures must be verified before live activation.

[Continue to 16 · Agent performance evaluation](16%20-%20Agent%20Performance%20Evaluation.md)
