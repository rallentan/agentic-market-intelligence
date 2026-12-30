# Iteration 01 — Application Foundation · Regression Verification 06

30 December 2026 · Independent reviewer — Codex, separate review session

**PASS — Ready for owner acceptance.** R6-01 (Medium, previously blocking) is resolved. No material regression attributable to the correction was found. M0 remains open and I02 remains in planning.

## Scope and candidate

The Software Review and Verification policy (v1.0) permits regression verification for this single Operations recovery decision. I examined [Review 06 §3](01%20-%20Application%20Foundation%20Review%206.md#3-blocking-finding), the writer, both recovery paths and their regression evidence against [I01 T08 and ARCH6](../iterations/01%20-%20Application%20Foundation.md#required-extensions-after-review-05), [design 11](../design/11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification) and [design 20](../design/20%20-%20Deployment%20and%20Infrastructure.md#i01-isolated-fixture).

Using Windows PowerShell 5.1 and the [documented fingerprint procedure](01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint), I independently matched the working tree on `main` at base `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. All 55 inputs were untracked.

| Input | Independently computed SHA-256 |
| --- | --- |
| Corrected 55 inputs | `ADE00E2DAC2182AA327DD1B08CA1759470A905C1309EB10574E4AF9D5EFB88BA` |
| [176 mandatory IDs](../../backend/tests/required.txt) | `9B3AFDF283C11CBF7D2BD9FF9D20E0351C51AC91E1916723043198515BFAF0A0` |
| First 175 entries including line endings | `9F7881EE0F99DDDA127B267E75F6397CE05D40D989B820B246ADE97B4F494599` |

In memory only, I removed the appended test and its ID and restored the prior pending expression `not verified and failed and job["lease_until"] == failed + LEASE`. The resulting 55 inputs reproduced Review 06’s `C9FE9F39AF313A166288BA652513F244B59E84D78516BF5C2F7D7975B1E45CE0`. This isolates the implementation change to that branch and confirms unchanged scheduling, migrations, dashboard, authorization and prior tests. Documentation and ignored outputs are outside the fingerprint.

## Independent assessment

The [worker](../../backend/src/ami/modules/operations/infrastructure.py#L53) locks job then pulse. The [transaction](../../backend/src/ami/bootstrap/runtime.py#L164) commits the heartbeat with any due claim and its outcome. At expiry or later, a pending job must renew for 30 seconds on failure or complete on success. An abort leaves no new heartbeat. Accordingly, [the verifier](../../backend/src/ami/modules/operations/infrastructure.py#L129) correctly requires a recorded failure, its exact 30-second lease, no completion audit and `failed_at <= last_seen < lease_until` for a pending job with activity. Offline time alone cannot invalidate it. Both [direct verification and the stopped-copy drill](../../backend/src/ami/bootstrap/recovery.py#L13) use this check.

The [new integration case](../../backend/tests/test_integration.py#L2122) uses real ticks, fixed offsets and independent database assertions. It restores the ETF mark before verification and forks the stopped renewed fixture. Its expected times come from the scenario, without calling the production predicate to compute them.

| Evidence in seconds from first failure | Assessment |
| --- | --- |
| Failure 0, heartbeat +29, expiry +30 | Both paths accept. The strict upper bound also permits any representable instant just before expiry. |
| Restart and failure at +30 | Both accept the renewed +60 lease. Equality with the new failure is valid. |
| Replace only failure and deadline with 0 and +30 | With heartbeat +30 and count unchanged, both paths must raise the job evidence error. This closes the original early retry path through recovery. Authenticated Stop still commits generation 1. |
| Intact restart +31, ticks +60 and +90 | Still pending at +31. Completion and the sole verification audit remain at +60, with no lease after +90. |

The completed and inherited history checks remain intact. [Existing coverage](../../backend/tests/test_integration.py#L1969) accepts altered historical totals while retaining completion and audit checks. No retry reconstruction or capacity calculation returned.

## Reused execution evidence and handoff

Under the [frequency rules](../iterations/00%20-%20Development%20Standards.md#verification-frequency), I reused Review 06’s original reproduction and [Remediation 06’s focused failure, subsequent pass and full run](01%20-%20Application%20Foundation%20Remediation%206.md#handoff-evidence). The pre-fix case stopped at direct acceptance. Review 06 documented both erroneous acceptances. I checked the inventory, suite gate and shutdown checks independently. I did not execute tests or witness cleanup.

The matching 30 December `Check.ps1 -Suite All` record reports Windows PowerShell 5.1, Chrome 159, PostgreSQL 17.12, Python 3.14.6, pytest 9.2.0 and Node 24.22.3. All 176 unique cases passed (54 Fast, 108 Integration, 14 Chrome), matching my inventory counts. No missing, extra, skipped, expected-failure or failed cases. Exit 0 in 441.60 seconds wall time, confirmed PostgreSQL exit and PID removal, and no new temporary AMI directories remaining.

**T08 and ARCH6 pass within the local scope.** Carry forward Review 06’s unaffected conclusions and deferred advisories R6-02, R6-03, R5-06 and R5-07. No escalation is warranted. Structural and semantic checks cannot establish restore origin or freshness.

The owner retains the [walkthrough and acceptance decision](01%20-%20Application%20Foundation%20Review%206.md#11-maintainability-owner-gates-and-disposition), including isolated setup, second-machine denial, physical shutdown and restart, control and retry checks, independent restore comparison and separate sign-in rehearsal. Record the reviewed checkpoint, evidence and owner decision before closing M0. This review authorizes no subsequent implementation.
