# Iteration 01 — Application Foundation · Independent Review 06

29 December 2026 · Independent reviewer — Codex, separate review session · Specification 0.9 · Remediation 05

## 1. Executive summary

**FAIL. Keep M0 open and I02 in planning.** A stopped copy passed recovery with an obsolete failure timestamp and lease. The last committed heartbeat showed the worker had already reached that lease’s deadline. On resumption the opening check ran **29 seconds early**. This violates the current operational recovery requirement even if the retry counter is completely ignored.

The failure required deliberately inconsistent synthetic storage. I found no evidence that normal operation creates that inconsistency, that a completed job ran twice, or that a committed Stop was lost. Stop remained available and persisted through the experiment. No financial activity was involved.

Four Review 05 findings are resolved, one is resolved through the approved scope revision and two remain deferred. The new blocker concerns a different relationship between current records. The matching 175-case handoff passes its entire inventory. [Design 21 §1](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md#independent-iteration-review), lines 24–41, gives the demonstrated failure precedence.

| Acceptance impact | ID | Severity | Basis | Result |
| --- | --- | --- | --- | --- |
| **Blocking** | R6-01 | Medium | Existing mandatory acceptance requirement violated | T08 and ARCH6. The drill accepts a pending lease contradicted by the last heartbeat. |
| Advisory · new | R6-02 | Low | Maintainability improvement | A worker timeout drives a portfolio connection warning even after a successful snapshot. |
| Advisory · new | R6-03 | Low | Maintainability improvement | The verification guide still gives the previous inventory totals. |
| Advisory · carried | R5-06 | Low | Optional hardening | Additional implicit local-time call forms remain outside the checker. |
| Advisory · carried | R5-07 | Low | Optional hardening | Quoted SQL prose can still produce a false ownership error. |

**Total — one blocker and four advisories**, including two previously deferred. Owner-only gates are separate.

## 2. Candidate and decision boundary

I reviewed the working tree against [I01](../iterations/01%20-%20Application%20Foundation.md) lines 3–19, 116–122 and 124–312, [Development Standards](../iterations/00%20-%20Development%20Standards.md) lines 21–32 and 113–157, and [traceability](../iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence) lines 84–98. The interview governs owner intent. I used the root guides, the five iteration documents, designs 00–02, 08, 11, 12, 15 and 20–28, the [architecture assessment](01%20-%20Application%20Foundation%20Architecture%20Assessment.md), [Review 05](01%20-%20Application%20Foundation%20Review%205.md) and [Remediation 05](01%20-%20Application%20Foundation%20Remediation%205.md) to distinguish current obligations from earlier recommendations. File and line references below refer to the reviewed working tree.

| Identifier | Independently established value |
| --- | --- |
| Branch and base | `main`, `f815fa6171bcb23f461801c0dc6e1e38aa63621f` |
| Initial status | 16 tracked modifications, no staged changes, 70 untracked files. All 55 implementation inputs were untracked. HEAD alone cannot reproduce this candidate. |
| Source inventory SHA-256 | `C9FE9F39AF313A166288BA652513F244B59E84D78516BF5C2F7D7975B1E45CE0` |
| `backend/tests/required.txt` SHA-256 | `9F7881EE0F99DDDA127B267E75F6397CE05D40D989B820B246ADE97B4F494599` |
| First 169 entries, original bytes through the line break | `4D8BA90E46994F3F26B99265E47A0C9438585493C7007A1535D0A8B6E77A45BC`, identical to Remediation 04 |
| Current inventory | 175 unique IDs and 175 collected cases, zero unmatched. Fast 54, Integration 107, Browser 14. The first 150 contain 44, 97 and 9 respectively. |
| Data and environment | `opening-v1` and `cash-v1`, schema 005, Windows PowerShell Desktop 5.1.26100.10248, Google Chrome 159.0.8154.113, PostgreSQL 17.12, Python 3.14.6, pytest 9.2.0, Node 24.22.3, npm 11.6.2, uv 0.13.15 |

I ran `git rev-parse HEAD`, `git status --porcelain=v1 -uall`, inspected staged and ignored paths and reproduced [the fingerprint method](01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint) at lines 19–28. I sorted `git ls-files --cached --others --exclude-standard -- backend frontend scripts` with Windows PowerShell `Sort-Object`. Each line contains lowercase file SHA-256, two spaces and its forward-slash path. I hashed the UTF-8 lines joined with LF, without a final newline. Both current hashes matched before and after the probes. The review included implementation, tests, saved contracts, migrations, scripts, manifests, locks and the built dashboard. Documentation and ignored outputs are outside that hash.

### Applicable scope and superseded obligations

- I01 covers one owner, loopback HTTPS, two isolated synthetic books, exact USD projections, deployment Stop and separately confirmed release, one local verification job, restart and a cold drill. Financial integrity and authority remain strict. Data checks apply to this defined fixture. Only nonconsequential telemetry receives best-effort treatment.
- The owner explicitly retired historical retry-count reconstruction and capacity arithmetic for `verify-opening-v1`. The decision is reflected in I01 lines 271 and 280, design 11 lines 164–166, design 20 lines 95–103, design 21 line 41 and Remediation 05 lines 13–15 and 77–79. The implementation removed that arithmetic. Basic activity, outcome, lease, interval, completion and audit checks remain required. The exception cannot apply to financial attempts, reservations, receipts or reconciliation.
- Design 27 lines 88–100 and I01 lines 272–285 retain the specified positive and negative architecture examples and defer the two extra checker forms. Human review supplements these checks. The limitations below do not establish an application violation.
- I01 lines 287–291 and the current verification policy replace earlier dual-shell, dual-browser and repeated-suite prescriptions. All four stopped upgrade paths remain in scope. No first accepted database baseline has been selected.
- The 12 mapped requirements in §6 receive partial evidence only. Real account intake, live marks, portfolio strategy, drawdown decisions, financial approvals, reservations, transport, paid calls, models, Discord, cloud and continuous monitoring remain outside I01. The sender race belongs to I12. I found no out-of-scope runtime capability. The roadmap’s recording transport is future work under the narrower I01 scope.

## 3. Blocking finding

### R6-01 · Current failure lease conflicts with a committed heartbeat

**Medium · Existing mandatory acceptance requirement violated · Blocking.** [I01 §5](../iterations/01%20-%20Application%20Foundation.md#required-extensions-after-review-05) lines 248, 271 and 280 require T08 to verify the current outcome and lease, including equality, regardless of the diagnostic total. [Design 11 §5](../design/11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification) lines 164–166 requires a 30-second failure lease across restarts. [Design 20 §6](../design/20%20-%20Deployment%20and%20Infrastructure.md#i01-isolated-fixture) lines 97–103 requires rejection of contradictions between worker activity, outcomes and the current lease. Design 21 line 41 names an invalid lease as a recovery failure. This is an operational defect in a synthetic job. Its bounded effect determines severity.

**Expected.** For an incomplete job after a failed check, the last committed tick must precede the recorded lease deadline. At equality or later that tick must claim the due job. It either completes the job or records another failure and advances the lease. If the transaction aborts, its heartbeat also rolls back. A long offline interval alone is valid. Compare the recorded heartbeat with the lease, never the wall time of the drill.

**Independent reproduction.** On a disposable fresh 005 cluster I used the real worker tick with an injected UTC clock. Times are seconds after 22 December 2026, 15:00 UTC. I temporarily removed the ETF mark to make verification fail and restored it before each drill. All drills used stopped sources with jobs disabled.

| Step | Last heartbeat | Last failure | Lease until | Completed | Observation |
| --- | ---: | ---: | ---: | ---: | --- |
| Fail at 0, tick again at 29 | 29 | 0 | 30 | — | No early claim. Direct and cold checks accepted the intact pending job. |
| Restart and fail at equality | 30 | 30 | 60 | — | A second attempt was due. Direct and cold checks accepted the new lease. |
| Substitute only the earlier failure and lease | 30 | 0 | 30 | — | **Direct verification and the cold drill both accepted.** Retained heartbeat, boundaries and counter stayed unchanged. |
| Restart the isolated candidate at 31 with valid holdings | 31 | 0 | — | 31 | The job completed with one verification audit, before its actual deadline of 60. The subsequent cold check passed. |

For the third row, I changed only `pulse.failed_at` and `job.lease_until` back to their first values. The counter stayed at two. I confirmed direct Stop still committed at generation 1 before the cold check. The drill returned that stopped generation, $12,000 and $500, with three audit rows. After the early completion the stop remained active and the audit count was four.

**Cause.** `backend/src/ami/modules/operations/infrastructure.py:53–102` locks job then pulse and writes the heartbeat, claim and outcome in the same transaction (`backend/src/ami/bootstrap/runtime.py:164–169`). The incomplete branch at `infrastructure.py:129–146` checks the absence of a completion audit and equality of the lease to failure plus 30 seconds. Lines 149–198 check whether the failure fits an activity interval. Neither checks that the latest committed heartbeat still falls inside that pending lease. `backend/src/ami/bootstrap/recovery.py:13–44` accepts the result.

**Why this blocks.** The contradiction is visible entirely within the copy. A pending job with a last tick at its own unchanged deadline cannot result from this writer. No earlier count, missing tick, outside timestamp or proof of authenticity is needed. The early completion demonstrates an operational consequence. The verifier can certify a copy that should stay isolated.

**Smallest correction.** In Operations’ incomplete-job recovery branch require `failed_at <= last_seen < lease_until` alongside the existing checks, for evidence governed by this tick contract. Preserve documented inherited limits. Add the intact +29 case, genuine renewal at +30, and the substituted pair to direct and stopped-copy coverage. Verify the intact renewal prevents a +31 claim and permits +60. Retain completed-job idempotency and independent Stop. No retry reconstruction, new table or online Stop dependency is needed.

## 4. Advisory findings

### R6-02 · A health timeout also casts doubt on a newly read portfolio

**Low · Maintainability improvement · Advisory.** Design 12 lines 112–116 assigns availability feedback to each view. `README.md:41` says an unavailable worker check affects only system health. In Chrome, I blocked only the pulse table. After a real health 503 I selected Paper B. Portfolio returned HTTP 200, `cash-v1`, no missing-data reason and $500. Stop committed at generation 1. Chrome displayed both “Worker health unavailable” and “Connection unverified · Portfolio may be stale”. A health 200 removed both warnings with **zero additional snapshot responses**.

`frontend/src/main.tsx:404–405` passes the presence of a health result as the portfolio’s connection flag. `frontend/src/Portfolio.tsx:134–142,164–179` uses it for the warning. `frontend/src/Health.tsx:19–43` clears health on a failed read. This can confuse an owner about which refresh is needed. The snapshot remained available with its correct age, values and scope. Its timestamp never advanced with health. The warning made no Stop claim and no actual snapshot error was lost. I01 line 231 requires caution about stale views but specifies no exact connection-warning rule for this combination. I therefore treat this as a wording and coupling issue. Describe the failed health check in its own panel and base any portfolio connectivity warning on portfolio or connectivity evidence. Preserve genuine offline warnings.

### R6-03 · Verification guide gives only the previous counts

**Low · Maintainability improvement · Advisory.** `README.md:85` accurately labels the 54/104/11 figures as Remediation 04, but those are the only totals in the guide. A reader comparing a current run sees six extra cases. `backend/tests/required.txt:170–175` and `STATUS.md:5–7` account for them. The gate loads the right file. Link the current inventory or give 54/107/14 at the next documentation update. This discrepancy has no effect on execution.

### Carried tooling advisories

**R5-06 and R5-07 · Low each · Optional hardening · Advisory — deferred.** Keep the manual checks described in design 27 line 98. The two limitations were independently confirmed below. No expanded parser or new enforcement rule is necessary for acceptance.

## 5. Review 05 reassessment

The original evidence is in Review 05 lines 34–113. The dispositions below distinguish the original defect from adjacent behavior. For brevity, `B`, `I` and `F` denote `backend/tests/test_browser.py`, `backend/tests/test_integration.py` and `backend/tests/test_fast.py`.

| ID | Disposition | Cause, current behavior and regression evidence |
| --- | --- | --- |
| R5-01 | **Resolved** | A generic service error used to publish a second Stop verdict. `backend/src/ami/bootstrap/api.py:86–98` now returns neutral failure text. `frontend/src/control.ts:54–129` and `main.tsx:135–200,212–279,294–360,377–405` own the signed-in verdict and supersession. B:576–676,708–788 cover actual pulse timeouts while clear and stopped, conflicting injected prose, a failed control read, fresh verification and a surviving portfolio failure. My modal and preview-fault probes found one verdict. R6-02 concerns a separate caution. |
| R5-02 | **Resolved through approved scope revision** | The old upper bound could never prove the lower count implied by recorded ticks. The verifier now checks basic activity and outcome categories without packing historical retries. Claims depend on completion and lease. A widened, capped increment prevents diagnostic overflow. I:1851–1966,1969–2036 exercise count changes, saturation, lease equality, completion suppression and audit. The original reduced-count example can legitimately pass. R6-01 concerns an invalid current lease with the count held fixed. |
| R5-03 | **Resolved** | Earlier state sampling preceded final validation. `bootstrap/runtime.py:28–71` now returns the guarded sample after successful persistence. `bootstrap/api.py:166–187` publishes it and preserves issue time in `X-AMI-Preview-Issued`. `modules/policy/infrastructure.py:26–68` preserves the deadline. `frontend/src/control.ts:130–140` takes the earlier of the two elapsed limits. I:1806–1844,2039–2119 and B:849–885 distinguish advancing, frozen and reversed time, replay and delivery delay. I independently verified both a shortened server deadline and a browser dismissal after a real wait. No v1 body change or new clock read was needed. |
| R5-04 | **Resolved** | A filtered empty array used to imply no exposure. `modules/portfolio/domain.py:26–79` and `infrastructure.py:106–115` check known membership and suppress incomplete totals. `frontend/src/Portfolio.tsx:186–252` requires completeness before a count, allocation or cash-only claim. F:523–558, I:1894–1902,1946–1956 and B:679–705,791–846 cover substitutions, missing lines, missing marks, no lines, intact A and B. Mixed missing data retained cash and reliable quantities in my Chrome check. |
| R5-05 | **Resolved** | A pre-close assertion could become the expected 503. I:1404–1441 now records the tentative row, ID and closed connection only after a subsequent operation fails. The test checks that witness outside the handler, then rollback, retry and single durable effect. An earlier exception leaves no witness and fails line 1422. My later interruption after receipt insertion independently confirmed rollback. |
| R5-06 | **Advisory — deferred** | F:40–65,140–145,470–499 checks selected bound methods and simple aliases. Independent samples accepted an explicit zone and flagged missing zones on both supported forms. The checker still accepts `datetime.fromtimestamp(0)` and `datetime.astimezone(value)`. Manual source inspection found no such application conversions. |
| R5-07 | **Advisory — deferred** | F:193–258,417–449,502–520 examines supported calls and write targets. I confirmed ordinary prose and an Operations write pass, while qualified foreign, multiple-target foreign and unsupported writes are flagged. A read-only SELECT containing the quoted words “Please update your records” is still flagged because the scanner matches words inside literals. No corresponding application write was found. |

Backend paths starting `bootstrap/` or `modules/` are relative to `backend/src/ami/`. Source names without a directory in a row refer to the directory just named there.

## 6. I01 compliance

Pass means sufficient evidence within the local automated and inspectable scope. Each decision combines source inspection with the matched handoff, supplemented by the independent observations in §§3–5 and 9. The owner gates in §11 remain open.

| Case and requirement contributions | Verdict | Decisive evidence |
| --- | --- | --- |
| I01-T01 · OP-01, AU-04 | Pass locally | Fresh installation, dedicated Chrome exception, negative certificate paths, loopback listener, host and origin checks. I:51–103,766–820,859–886. B:19–95,268–318. Physical isolation pending. |
| I01-T02 · AU-04, UX-02 | Pass | Credential rotation, revocation, CSRF, failed reads, exclusive session and review deadlines, rollback and rewind. A valid reversed session retains Stop. I:106–118,430–468,497–557,954–976,1444–1585. |
| I01-T03 · PF-01, UX-01, OP-02 | Pass | Same seed reuses identity. Three $3,000 lines plus $3,000 cash give $12,000 at 09:00 CST, UTC−06:00. Missing evidence suppresses totals and preserves known facts. I:121–147,1040–1093. F:523–558. B:679–705,791–846. |
| I01-T04 · MD-08, UX-03 | Pass | Book and snapshot mismatches are refused. Selection validates its version. A delayed A reply cannot overwrite B’s $500. Returning to A preserves its identity. I:121–147,449–468,918–951. B:100–148. |
| I01-T05 · RK-05, OP-03, OP-05 | Pass locally | B Stop persists across restart and A selection. Authenticated load, reload and reconnect under a catalog barrier, pending polls, modal and web-only operation preserve access. I:150–169,230–264,560–625,1578–1585. B:124–158,447–523. |
| I01-T06 · RK-05, AU-04, UX-03 | Pass | Original receipt 1 can accompany clear 3. New Stop defeats an older review. Reverse ordering ends stopped. Distinct confirmation, same-ID replay, conflicting terms, lost responses, supersession and independent errors covered. I:172–207,838–856,1357–1401,1588–1690,2039–2119. B:321–380,526–676,708–788. |
| I01-T07 · OP-01, OP-02, RK-05 | Pass | Waiting, failure precedence, future pulse, 15-second boundary, repeated 01:30 CDT/CST, gaps, database interruption and recovered status. I:150–169,210–227,823–835,1404–1441,1746–1758,1806–1844. B:166–265,708–788. Independent post-receipt interruption left no partial effect. |
| I01-T08 · OP-01, UX-03, RK-05 | **Fail** | Intact cold copies, retained identities, history and missing controls, activity gaps and all staged versions have evidence. R6-01 fails mandatory semantic consistency. I:291–411,679–729,766–820,1143–1214,1693–1743,1851–2036. External freshness remains a separate owner gate. |
| I01-T09 · PF-02, OP-03, OP-05 | Pass in fixture | Runtime route, job and resolver inventories, effective grants, synthetic log and DOM markers, local request checks and dependency inspection. I:51–103,733–755,1257–1354. B:63–95,158–163. `backend/tests/gates.py:4–10`. No system-wide traffic claim. |

**Delivery tasks.** I01.1–.5 provide the workspace, migrations, private access, projection and control paths, subject to physical verification. I01.6 remains incomplete because of R6-01. I01.7 has automated evidence and this review, with acceptance and checkpoint outstanding. No broader design 01 requirement is closed by these local results.

## 7. Architecture and actual impact

| Gate | Verdict | Review evidence |
| --- | --- | --- |
| ARCH1 · Import direction | Pass | F:15–168,285–302,362–415,470–499. Nested workflows, relative imports, re-exports, private adapters, cycles, drivers and direct reads have paired checks. No current peer edge. `workflows.py:5–97` uses public contracts. |
| ARCH2 · Domain isolation | Pass for specified forms | F:55–145,331–344,362–415,470–499. Injected time and explicit values keep domain code deterministic. R5-06 bounds enforcement. |
| ARCH3 · Ownership | Pass for specified forms | F:174–264,304–314,417–449,502–520. I:733–755,1257–1305. Owner map, schema comparison, live role and column grants and reviewed provisioning exceptions agree. R5-07 bounds enforcement. |
| ARCH4 · Compatibility | Pass | I:121–147,1040–1068,1217–1254,1578–1585. Nineteen saved v1 exchanges compare complete responses with generated identities substituted. Null, zero, wrong scope, stale version and exact amounts retain their meanings. Session GET is separately checked. |
| ARCH5 · Exclusions | Pass | `bootstrap/api.py:108–190`, `bootstrap/runtime.py:164–179`, `bootstrap/secrets_store.py:7–31`, I:1308–1348. Eleven operations on nine paths, built assets, one recognized job, local roles and TLS only. No external financial adapter. |
| ARCH6 · Invariants and recovery | **Fail** | Direct Stop progress, command ordering, protected time, interruption, audit and idempotency have strong evidence. The incomplete-job recovery contradiction in R6-01 remains. |
| ARCH7 · Critical workflow coverage | Pass for required inventory and owner display | F:273–282,452–467, `backend/tests/conftest.py:75–106`, B:526–885. All named scenarios remain registered. Whole-page verdicts and durable effects agree in the observed dashboard cases. R6-01 is an additional failing recovery input under ARCH6. No required ID disappeared or skipped result counted as a pass. |

**Foundational, high regression risk.** The forecast at I01 lines 116–122 fits the actual ownership and contract impact. Identity handles session observations. Policy owns the restriction and preview. Operations owns receipts, audit, job and pulse. Portfolio owns fixture meaning. The migration sections map 14 tables to Identity 2, Policy 2, Portfolio 4 and Operations 6. Operations owns the shared history view. No new schema version, peer edge, service or runtime dependency was needed.

The modular monolith retains independently testable sign-in, projection, control and worker paths. Public protocols separate workflow decisions from PostgreSQL adapters. `bootstrap/runtime.py:13–64,74–161` composes the adapters, brackets private fact reads with short observations and rechecks applicable scope. Catalog and target-key waits precede the final selection lock. Commands acquire session, deployment and applicable preview in order. Tentative effects share a savepoint, allowing refusal to preserve Identity’s invalidation. The outer transaction commits before acknowledgement. The worker orders job before pulse and performs the synthetic check locally. Health, catalog and worker recovery are absent from direct Stop.

The private guarded helper also affects sign-in, logout and selection. The additive preview header and capped diagnostic increment are localized compatibility choices. Splitting polling, time, health and portfolio out of the dashboard reduced the number of places that must agree on a control verdict. The entry point still coordinates commands and the dialog. The residual feedback coupling is R6-02. Removing hypothetical retry arithmetic was proportionate. R6-01 needs one relationship between existing records, with no reason to restore a second scheduling model.

## 8. Verification reused and test quality

**Reused full-suite evidence.** [Remediation 05 §11](01%20-%20Application%20Foundation%20Remediation%205.md#11-verification-results), lines 102–135, records one `.\scripts\Check.ps1 -Suite All` on this fingerprint and inventory, 29 December from 17:27:03 to 17:33:29 CST. It reports Ruff format and lint, mypy, Prettier, TypeScript and Vite success, **175 passed**, zero missing, unregistered, skipped or failed mandatory cases, 377.75 seconds pytest, 385.58 seconds wall time and exit 0. It records passing-ID comparison, PostgreSQL exit and PID removal, no new temporary AMI directories and unchanged hashes. The earlier sandbox startup failure and cleanup and the four expected pre-correction failures are separate from this result.

The handoff, status and traceability agree. `scripts/Check.ps1:8–30` selects the inventory and propagates failure. `backend/tests/conftest.py:23–53,75–106` creates isolated fixture databases and compares actual call outcomes, including skip and expected-failure handling. `bootstrap/cluster.py:115–158` preserves uncertain shutdowns and requires confirmed database exit. I accepted the dated execution record for the matched candidate. I did not independently observe that historical execution or use older ignored logs as its transcript. No Setup, individual suite or All rerun was warranted under Development Standards lines 117–124.

### Changed assertions and coverage

I compared the five documented changes at Remediation 05 lines 94–100 with the current assertions and the earlier reports. The matching 169-entry prefix proves no ID removal or rename. The previous untracked test bodies were unavailable in Git, so I could not compare them line by line. The current assertions and named scenarios support the specific changes below.

| Changed case | Assessment |
| --- | --- |
| `R4_dashboard` · B:576–676 | Replaces dependence on exact backend prose with a deliberately conflicting input and a component-owned warning. Keeps 409, 503, late delivery, lost reply, recovery, unrelated error and 403 branches. Appropriate for R5-01. |
| `R4_incomplete_dashboard` · B:679–705 | Retains totals, remaining line, Stop and B switch. Adds partial label and negative count and cash-only assertions. Strengthened. |
| `R4_stopped_copy[attempts]` · I:1851–1966 | Accepts the distorted total, verifies no +29 claim and rejects a wrong lease on direct and cold paths. Legitimate scope change. Its wrong lease disagrees with the failure time, so it misses R6-01. |
| `R4_retry_intervals` · I:1969–2011 | Actual ticks at 0, 29, 30, 100 and 130 retain the lease checks. Accepting totals five and two retires only historical feasibility. The test still checks completion, later suppression, inherited evidence, missing audit and Stop. |
| `M8_ARCH6_disconnect_after_control_update` · I:1404–1441 | Separates fault observation from HTTP exception translation and checks durable effects before and after retry. Strengthened. |

The six additions at `required.txt:170–175` cover counter saturation, final samples, a blocked preview, independent feedback, holdings transitions and elapsed bounds. The new Chrome delay example adjusts an observation and elapsed offsets. It establishes the request-start limit and guards against charging processing time twice. The real preview wait in §9 additionally exercised the receipt-relative limit. A single integrated version of that check would be useful when timing logic next changes.

The strongest tests compare explicit expected transitions with independent database reads, e.g. I:1642–1690, and verify progress before releasing actual barriers, e.g. I:414–427,560–625 and B:447–503. Some Chrome assertions depend on completing actions before the next five-second poll. The delayed-reply tests use explicit holds, and the health test checks HTTP outcomes and durable state. No timing flake was demonstrated. Inventory names alone would give weak assurance. The external disconnect witness illustrates why checking the injected failure matters.

## 9. Independently performed verification

I used Windows PowerShell 5.1 explicitly for fixture work and only Google Chrome for browser checks. I ran short review programs outside the repository with the installed backend interpreter, bytecode writes disabled and generated credentials confined to disposable fixtures. They used the candidate’s API, worker, verification and Chrome server helpers. No project test or implementation file was edited. The review programs printed sanitized observations. Their essential inputs, orderings and outcomes are recorded here and in §§3–5.

| Check | Independent observation |
| --- | --- |
| Source and inventory | §2 hashes matched. A collection-only pytest invocation with `-p no:cacheprovider -q --collect-only tests` from `backend` yielded exactly 175 unique IDs. Collection ran no test bodies. Independent checker samples are in §5. |
| Build | From `frontend`, `node node_modules/vite/bin/vite.js build --outDir <review-directory>` produced HTML, JS and CSS byte-identical to the served build. I checked both dependency locks. All 364 Python distribution entries had hashes and all 74 resolved npm packages had integrity fields. No package download was needed. |
| PostgreSQL recovery | The two valid cold controls passed. The deliberately stale lease passed unexpectedly on both verification paths and affected resumption. See the complete trace in §3. The probe process exited 0 because it recorded the observed outcomes. The required rejection failed. |
| Guarded time and replay | With a real PostgreSQL barrier at preview insertion, issue was +580, final verification +599 and expiry +600 relative to sign-in. Release at +599.25 succeeded. After rewind to +598, replay returned historical receipt 1 with current clear generation 2 and verification +598. The retained maximum stayed +599.25. A new Stop reached 3 and a new preview was refused with 403. |
| Later interruption than R5-05 | I injected a connection close at audit entry after receipt insertion. Inside the transaction I saw stopped generation 4, four receipts and a closed connection. HTTP returned 503. An independent read found generation, receipt and control-audit counts of 3/3/3. Same-ID retry and replay gave 4/4/4 and verified stopped state. |
| Whole dashboard | After opening verification I removed the stock line and ETF mark on the isolated fixture. A showed partial holdings, $3,000 cash, ETF quantity 20, unavailable totals and no allocation or count. With a release dialog open, a real pulse lock caused health 503. Keyboard Stop inside the dialog committed stopped generation 2 with two receipts and two events before unlock. Health recovery removed its warning and left the incomplete book visible. |
| Independent failures and recovery | With all A lines absent, Chrome displayed unavailable holdings. Cancel restored focus. A failed B snapshot containing conflicting server prose left the control verdict intact. A real locked-control preview 503 made only unknown current. Release disappeared, Stop remained available and fresh verification recovered stopped 2 while the snapshot warning persisted. Portfolio retry restored cash-only B. Restoring A and confirming a fresh review ended clear at 3/3/3. No unexpected page requests or page errors in this trace. |
| Layout and focus | Inspected rendered 375-pixel degraded and restored pages and a 1040-pixel cash-only page. Measured the partial page, cards, status, summary, rows and table at 320, 375, 661, 861 and 1280 CSS pixels. No measured horizontal overflow above one pixel. Tab order reached modal Stop. The separate fresh B check exposed R6-02. This is bounded accessibility evidence. |
| Browser expiry | In a separate Chrome fixture I held preview insertion while advancing only server UTC. Issue +1, final +120 and expiry +121 left one verified second. The modal appeared and closed about 1.35 seconds after the reply with the server still at +120. Generation stayed stopped at 1 with no release receipt. No browser clock or response substitution in this probe. |

The first temporary-script invocation had a malformed path and exited before any fixture work. The corrected invocation and subsequent review programs exited 0. Disposable PostgreSQL contexts confirmed shutdown and removal. Chrome and temporary web processes closed. I checked the review directory contents, removed the review scripts, build and synthetic screenshots and confirmed directory absence. `git diff --check` exited 0. Git reported an unreadable pre-existing ignored pytest cache during ignored-path inspection. I left it alone. I found no credentials, logs, browser profiles or database copies in the candidate inventory. The report is the sole project addition.

## 10. Recovery, safety and operational readiness

| Assurance boundary | Conclusion |
| --- | --- |
| Structural integrity | **Pass for the reviewed structures.** Schema, singleton deployment, bootstrap, owner verifier structure, A/B opening identities, exact lines, balances, receipt sequence, job inventory and associated audit are checked. I:679–729,1004–1093,1851–1966. A structural verifier check cannot establish password possession. |
| Semantic consistency | **Fail under R6-01.** Bootstrap order, gaps in audit numbers, per-session context, prior-event time, release consumption, generation order, missing control refusal, activity intervals and completion audit have positive and negative evidence. The pending lease still admits a contradiction. |
| Independent origin and freshness | **Owner comparison pending.** Synthetic controls and cold copies establish local behavior only. An internally coherent older copy can omit later restrictions. Compare against separately retained records and test sign-in on another disposable restore. No production recovery objective is certified. |

**Storage and upgrades.** `backend/migrations/001_foundation.sql:1–63` assigns owners and scoped keys. `002_remediation.sql:1–100` adds timing, evidence, roles, opening identities and precision constraints. `003_consistency.sql:1–83` adds key protection, single consumption and inherited boundaries. `004_history.sql:1–69` adds causal timing checks. `005_bootstrap_order.sql:1–70` requires bootstrap first while preserving sequence gaps. Transient sessions and dependent reviews are invalidated on upgrade. `bootstrap/migrate.py:12–52`, `bootstrap/main.py:54–83` and `bootstrap/recovery.py:13–44` keep initial installation, stopped staging and read-only verification separate.

Reused I:291–411,1143–1214,1847–1848 cover stopped 1–4 to 005, preserved restrictions and records, grants and sign-in. Failed 3 and 4 migrations exercise rollback. The inherited prefix lacks complete earlier worker boundaries. Revision 2 with an unexplained pulse and no boundaries can require external evidence. Issuance has no separate durable sequence for comparison across sessions. Preserve these documented limits. Keep the source offline, retain later evidence and use a compatible verified latest backup or forward repair. Never reseed or clear a stop to make recovery succeed.

**Access and lifecycle.** `bootstrap/api.py:25–137`, `modules/identity/infrastructure.py:41–117` and `modules/policy/domain.py:6–12` implement the local HTTPS, host, origin and request-token boundary, Argon2 verification, opaque server sessions, Secure/HttpOnly/Strict cookies, eight-hour expiry, rotation and revocation. Review validity is bounded by session expiry, ten-minute recency and two minutes after issue. Observed reversal blocks release without removing direct Stop from a still-valid session. `bootstrap/main.py:27–51,86–134`, `cluster.py:37–76,115–158`, `secrets_store.py:14–47`, `tls.py:17–49` and `scripts/Open.ps1:5–23` support private staging, user-scoped DPAPI, dedicated Chrome, loopback targeting and confirmed shutdown. The Chrome exception is key-specific and does not require an otherwise trusted chain to match that key. The runtime roles share a Windows identity. Neither boundary establishes production isolation.

I reviewed all six scripts, the lock-based setup and the README recovery path. Web-only fallback avoids worker secret resolution. Normal shutdown signals the worker, bounds web drain, joins the worker and checks database exit. B:383–444 exercises web-only drain with test-owned storage. I:766–820 exercises the worker process and cold restart. I:889–915 checks preservation on uncertain shutdown. The matching evidence does not substitute for physical Ctrl+C, a second machine or a fresh uncached installation. No owner installation, real account, paid service, external integration or system trust change was used.

## 11. Maintainability, owner gates and disposition

**I02 can use these boundaries once M0 closes.** Direct workflows, small ports, deterministic calculations and typed projections are proportionate. Additional services, speculative infrastructure and a general SQL parser would add cost without fixing the observed defect. Git history cannot measure churn of this untracked implementation. The following are integration costs already anticipated in [I02 lines 11–38 and 105–112](../iterations/02%20-%20Kraken%20Integration.md#architectural-impact-assessment), separate from the acceptance findings.

- `001_foundation.sql:5–17` keys a single snapshot per book. `modules/portfolio/infrastructure.py:66–115` reads it and checks an exact two-book inventory. `workflows.py:12–44` fixes paper mode. Versioned observations and a separate profile need explicit scope and an upgrade preserving both v1 paper meanings.
- `modules/operations/infrastructure.py:53–149` assumes one local opening job. Keep that verification distinct from future refresh claims and conditional publication. Source I/O must remain outside the transaction. Do not generalize the diagnostic exception to consequential work.
- Policy timing also appears in the Operations history view. Keep paired transition examples when those rules evolve. The frontend split improves locality. Keep future observation freshness tied to snapshot evidence. A change to authority or Stop semantics requires a renewed foundational assessment.

**Outstanding owner-only acceptance after a successful independent review.** Follow [I01 §6](../iterations/01%20-%20Application%20Foundation.md#6-owner-walkthrough-and-completion) and [Review 02 §6](01%20-%20Application%20Foundation%20Review%202.md#6-limits-owner-acceptance-and-i02-readiness) on a designated isolated fixture. Preserve existing installations.

1. Reproduce setup on the owner’s Windows configuration, use interactive local setup and dedicated Chrome, verify the origin, sign-in and fixture labels, and confirm second-machine denial. Compare A’s timestamp, quantities and balances and B’s $500.
2. Stop from B, switch to A, perform physical console shutdown and restart, and compare the same deployment and generation. Check fresh web-only Waiting, interrupted-worker Delayed after 15 seconds, and keyboard and pointer Stop inside review.
3. Demonstrate a lost reply, uncertainty, durable recheck and identical retry. Supersede a review with a newer Stop, cancel once, confirm a fresh release of only the manual restriction, sign out and check stale access refusal.
4. Compare a stopped isolated restore with independent owner, deployment, restriction, generation, book, balance, receipt, audit and worker evidence. Rehearse sign-in separately. Preserve uncertain installations offline.
5. Identify the reviewed Git checkpoint, record the walkthrough, limitations, status, traceability and owner decision, and hand off the approved interfaces only after closure.

**Final disposition — FAIL.** Correct R6-01 and add the valid and invalid recovery cases from §3. Obtain one successful `.\scripts\Check.ps1 -Suite All` on the corrected fingerprint, then independently recheck the affected guarantees before the owner walkthrough. This review makes no remediation, status or historical edits, commit, push, M0 closure or authorization for financial activity.
