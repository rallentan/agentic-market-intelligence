# Iteration 01 — Application Foundation · Independent Review 05

29 December 2026 · Independent reviewer — Codex, architecture and QA · [I01 specification 0.8](../iterations/01%20-%20Application%20Foundation.md) · [Remediation 04](01%20-%20Application%20Foundation%20Remediation%204.md)

## 1. Executive summary

**FAIL. Keep M0 open and I02 in planning.** The strongest evidence for a block is visible in one Chrome window. The header said “Automation stopped” at generation 1 and offered “Review release”. The alert below it said “Stop status unknown”. Both remained after a fresh successful read. The database contained exactly one Stop, one receipt and one corresponding audit event. The owner could not tell from the page which message to trust.

Fast, Integration and Browser passed. Each of three consecutive All runs passed **169 of 169** mandatory cases, including the prescribed regressions for all seven Review 04 findings. Additional cases exposed **four acceptance failures** and three advisory test issues. The other failures concerned certification of an impossible retry count, the time reported with commands and the description of missing holdings. None of the observations demonstrated a lost committed Stop, a duplicate job execution or a real financial effect.

| ID | Severity | Impact on acceptance | Affected evidence |
| --- | --- | --- | --- |
| R5-01 | High | Block — conflicting Stop messages after a health failure | T06, T07, ARCH6–7 |
| R5-02 | Medium | Block — a restored history can omit provable job attempts | T08, ARCH6 |
| R5-03 | Medium | Block — command responses can predate the final guarded observation | T06, T07, ARCH6 |
| R5-04 | Medium | Block — incomplete Paper A described as cash-only | T03, ARCH7 |
| R5-05 | Low | Advisory — the disconnect test can pass without disconnecting | ARCH6–7 |
| R5-06 | Low | Advisory — limited detection of implicit local time | ARCH2 |
| R5-07 | Low | Advisory — quoted SQL text can produce a false ownership error | ARCH3 |

No Critical finding. The [independent decision rule](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md#independent-iteration-review) at lines 24–41 of design 21 makes a demonstrated violation of an existing acceptance guarantee blocking. Severity describes the consequence within this Windows fixture. The advisory examples describe limits of the tests.

### Scope and candidate

- Reviewed the owner interview, project and iteration records, designs 00–02 and 21–28, and relevant storage, dashboard, access and deployment decisions in 11, 12, 15 and 20. The interview governs owner intent. The [iteration contract](../iterations/01%20-%20Application%20Foundation.md#4-application-contract) controls this demonstration. I used [Review 04](01%20-%20Application%20Foundation%20Review%204.md) and the subsequent self-review as claims to retest.
- HEAD was `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. The initial tree contained 16 tracked modifications and 64 untracked files. **All 51 implementation inputs were untracked.** I inspected the source, scripts, dependencies, contracts, tests, five migrations and ignored-product inventory. I excluded private installation contents. A checkout of HEAD alone cannot reproduce the reviewed application.
- I recomputed the inventory using the [published procedure](01%20-%20Application%20Foundation%20Remediation%204.md#2-candidate-identity). The 51-file SHA-256 was `ED95D996B8DBDDD0BB82C6F25B350B000E7E7AF2DB20C40D436C912C4B4F2038`. The required-case file was `4D8BA90E46994F3F26B99265E47A0C9438585493C7007A1535D0A8B6E77A45BC`. Both match the handoff. I used a byte-matched source copy in a temporary directory.
- All exercises used synthetic data, disposable local PostgreSQL clusters and temporary Google Chrome profiles. No owner profile, actual account, real credential, external data feed, order transport, paid service or Discord was used. This report is the sole project change. No implementation edits, remediation, commit, push or status edits.

## 2. Findings and reproduction evidence

Paths are repository-relative. **I01** below refers to `docs/iterations/01 - Application Foundation.md`. Numbered designs refer to their files in `docs/design/`. The evidence here records the observed results so reproduction does not depend on temporary logs or screenshots.

### R5-01 · High · A health error survives as a contradictory Stop verdict

**Basis and decision.** Block under I01 lines 136, 223–225 and 259 and design 12 lines 110–121. Only the control state should describe the current restriction. Preserve independent component errors without assigning them a control verdict.

**Observed in Chrome.** On a fresh fixture with a verified opening and a signed-in owner, I paused only the `pulse` read with a PostgreSQL table lock and requested a dashboard refresh. The real health request timed out with HTTP 503. No response body was substituted.

| Observation | Status strip | Alert |
| --- | --- | --- |
| Health read failed | Manual stop clear, generation 0 | Service unavailable. Stop status unknown |
| Pressed Stop by keyboard before releasing the lock | Automation stopped, generation 1, Review release available | Same alert |
| Released the lock and refreshed, health 200, worker Current, control verified at 15:00:02 UTC | Automation stopped, generation 1, Review release available | Same alert |

The independent database read under the barrier showed stopped, generation 1, one receipt and one Stop event. The database and the control strip agreed. An owner may press Stop again unnecessarily or doubt whether review is appropriate.

**Cause.** `backend/src/ami/bootstrap/api.py:86–89` adds a Stop verdict to a generic service exception. `frontend/src/main.tsx:484–496,567–576,721–737` stores the message in a separate error field. A healthy poll updates health only. `frontend/src/control.ts:73–105` clears reducer feedback only. The preservation test in `backend/tests/test_browser.py:590–598,659–667` supplies neutral portfolio wording and never exercises the actual generic error.

**Recommended correction.** Return component-neutral service errors outside control operations. Have only the control reducer render the restriction. Clear a recovered component’s own error and retain outstanding errors for other components. Exercise the real timeout with both clear and stopped states, check the entire visible page after recovery and assert the durable counts before lifting the barrier.

### R5-02 · Medium · The recovery drill accepts too few attempts for recorded worker ticks

**Basis and decision.** Block under I01 lines 240, 250, 263, design 11 lines 164–166, design 20 lines 95–103 and design 21 line 41. The contradiction is provable from a fresh installation’s retained observations. No assumption about unrecorded ticks or the beginning of an inherited history is necessary.

**Independent trace.** I made opening verification fail on a disposable fixture, retained a stopped generation and ran actual ticks with a distinct worker start at each indicated instant. Each tick therefore left a boundary. I restored the exact fixture before the last tick.

| Seconds after 15:00 UTC | 0 | 29 | 30 | 100 | 130 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Actual cumulative attempts | 1 | 1 | 2 | 3 | 4 |
| Outcome | Failed | Lease active | Failed | Failed | Completed |

The last failure was at +100 and completion at +130. The fresh job was due at 0. The tick at +30 was due at exact lease expiry. The recorded failure at +100 and success at +130 require two more attempts. The boundary rows preserved all five instants. The direct verifier and cold drill accepted four. The direct verifier rejected five and one. **Changing only the count to three made both checks pass.** They also accepted two. A separate Stop still advanced the generation to 2 with the worker discrepancy present.

**Cause and effect.** `backend/src/ami/modules/operations/infrastructure.py:53–101` claims pending work at every eligible committed tick. Lines 128–168 and 191–221 check outcome membership, lease spacing and an upper bound. They omit the minimum implied by known due ticks. `backend/src/ami/bootstrap/recovery.py:22–44` consequently reports a consistent restore even when known attempts are missing. This weakens recovery evidence. It does not imply that the running worker repeated a completed job.

**Recommended correction.** Reconcile the fixed outcomes and the minimum forced claims from known observations as well as maximum capacity. Respect unknown legacy prefixes. Add the intact and reduced-count traces to both direct and stopped-copy tests. Keep the check offline. Review `backend/tests/test_integration.py:1705–1719,1937–1966` where endpoint membership is tested by moving a completion without rebuilding the preceding attempt history, and only excessive counts are tested on the retry trace.

### R5-03 · Medium · Command replies report an earlier time than the final guarded check

**Basis and decision.** Block under I01 lines 203, 247 and 261 and design 28 lines 59–65. The final guarded UTC observation supplies verification time. The retained maximum protects deadlines. A release issue time, an audit time and a verification time have distinct meanings.

**Observed.** I recorded every sample from the injected clock on one synthetic session with no competing reads. In the first review request I held the preview insert, observed the database wait, advanced the clock by 119 seconds and released it. In the subsequent requests the clock advanced one second per sample. Times below are seconds from 15:00 UTC.

| Successful response | Reported verification | Final sample and stored maximum |
| --- | ---: | ---: |
| Initial Stop with frozen time | 0 | 0 |
| Preview across the wait, expires at +120 | 0 | 119 |
| GET control | 120 | 120 |
| Identical Stop replay | 122 | 123 |
| New Stop | 128 | 129 |
| New preview, expires at +252 | 131 | 133 |
| GET control again | 135 | 135 |

The replay kept generation 1. The new Stop produced generation 2 and two receipts in total. I advanced the test clock while the PostgreSQL wait was active. The ordinary GET path and the two-client rewind test worked. The issue is which successful observation reaches the caller. The first preview reported a 120-second interval when one server second remained at final validation. No late release was demonstrated.

**Cause.** `backend/src/ami/modules/policy/infrastructure.py:33–68` stamps state before later work. `backend/src/ami/workflows.py:80–97` returns the earlier result, including on replay. `backend/src/ami/bootstrap/runtime.py:47–63,132–137` uses a final sample for command validation but only the query path returns its final sample. The browser consumes the interval at `frontend/src/control.ts:123–127`. The clock stays fixed within each request in `backend/tests/test_integration.py:1785–1823`.

**Recommended correction.** Return the successful final guarded sample in command and preview verification fields. Preserve issue time, expiry, audit and prior receipt identity. Avoid an extra clock read. Test advancing time within each request, a real wait, a fixed clock and a rewind. Retain the existing refusal and rollback cases.

### R5-04 · Medium · The dashboard labels missing holdings as cash-only

**Basis and decision.** Block under I01 lines 136, 158–160 and 262 and design 11 line 170. A known empty book and missing evidence must stay distinct.

**Observed in Chrome.** After successful verification I removed all three holdings from a disposable Paper A and reloaded. The API returned `opening-v1`, an empty line array, $3,000 cash, null invested value and equity, and an incomplete-snapshot reason. Chrome correctly withheld the totals yet also displayed **“Holdings 0”** and **“Cash only · No open holdings”**. I switched to intact Paper B, which displayed the identical holdings claim and its correct $500. The misleading statement was confined to the UI.

**Cause and effect.** `backend/src/ami/modules/portfolio/domain.py:26–43,66–79` returns only reliable rows. `frontend/src/main.tsx:279–305` infers confirmed absence from the length of that filtered array. `backend/tests/test_browser.py:678–701` leaves two reliable rows, so its missing-ETF case never reaches the empty branch. An owner could mistake unavailable inventory for zero exposure.

**Recommended correction.** Use the completeness reason with the line count. Describe unavailable or partially verified inventory explicitly. Reserve cash-only wording for a verified empty snapshot. Cover zero, some and all expected lines, missing marks and intact B. Assert both the correct text and absence of the misleading text.

### R5-05 · Low · The disconnect test can pass before the intended failure

**Advisory, ARCH6–7.** `backend/tests/test_integration.py:1404–1420` asserts the pending Stop inside a request callback. An assertion failure there becomes the same 503 the test expects via `backend/src/ami/bootstrap/api.py:86–89`. In a separate run I replaced only the test double in memory with a deliberate assertion before close. It ran once, disconnected zero times and pytest still reported one pass. I then observed the unmodified callback from outside the request. The connection was open, generation 1 was tentatively stopped and the connection closed. The rollback and subsequent retry passed. This independently corroborates the current implementation and exposes a regression-test weakness. Record the pending row and disconnect flag in the double and assert them in the test process after the response.

### R5-06 · Low · The time-zone check recognizes only part of the syntax

**Advisory, ARCH2.** `backend/tests/test_fast.py:40–65,140–145,470–499` rejected the specified bound `value.astimezone()` and permitted an explicit zone. It accepted `datetime.astimezone(value)` and both direct and simply aliased `datetime.fromtimestamp(0)` in isolated domain examples. On this host the latter returned 18:00 on 31 December 1969 without a zone. Explicit UTC gave 00:00 on 1 January 1970. The checker treats the last positional argument as the zone and examines only one method name. Add paired examples for these standard forms or document the exact call shapes covered. No such application conversion was found.

### R5-07 · Low · Quoted SQL text can still trigger a false ownership failure

**Advisory, ARCH3.** `backend/tests/test_fast.py:193–215,216–258,502–520` accepted ordinary Python prose and owner writes, rejected a qualified foreign write, a multiple-target foreign write and an unsupported operation. It also rejected the read-only literal `SELECT 'Please update your records'` passed to `db.execute`. The target scanner treats words inside SQL string literals as DML. Record this limit and add a paired quoted-text case if extending the scanner. Keep unknown forms subject to review. No general-purpose parser is needed.

For R5-06 and R5-07 I applied I01 lines 100, 264–265 and design 27 lines 88–98. The specified examples work. The extra forms bound the assurance of the checker. They supply no evidence of an actual cross-owner write or host-dependent domain result.

## 3. Requirements and acceptance matrix

### I01-T01–T09

The verdict column combines execution, source inspection and independent controls. A pass applies only to the I01 portion. See I01 lines 227–275 and the [traceability register](../iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence). Test paths below are relative to `backend/tests/`.

| Case and requirements | Verdict | Expected behavior and evidence |
| --- | --- | --- |
| T01 · OP-01, AU-04 | Pass locally | Fresh synthetic installation, loopback HTTPS, private sign-in and request boundaries worked. Chrome accepted the approved fixture and rejected the negative certificate cases. `test_integration.py:51–103,766–820`, `test_browser.py:19–60,268–318`. Physical second-machine check remains open. |
| T02 · AU-04, UX-02 | Pass locally | Revocation, rotation, expiry at equality, reversal, missing request validation and failed reads preserved refusal. No new release receipt after denial. Stop remained available to a still-valid session. `test_integration.py:106–118,430–446,497–557,1423–1564,1770–1782`. |
| T03 · PF-01, UX-01, OP-02 | **Fail** | Reimport reused the same A identity. Three $3,000 positions plus $3,000 cash gave $12,000. As of 22 December 2026 at 09:00 CST, UTC−06:00. Missing marks and membership correctly suppressed totals. The all-missing display failed R5-04. `test_integration.py:121–147,1040–1093,1870–1924`, `test_browser.py:678–701`. |
| T04 · MD-08, UX-03 | Pass | A late A response did not replace B’s $500. Wrong book and snapshot IDs were refused. Switching back retained the original A snapshot. Stale selection lost to a competing switch or logout. `test_integration.py:121–147,449–468,918–951`, `test_browser.py:100–147`. |
| T05 · RK-05, OP-03, OP-05 | Pass for availability and persistence | B Stop survived restart and appeared in A. Keyboard Stop committed during blocked catalog access on first load, reload and reconnect. Web-only and interrupted-worker controls worked. `test_integration.py:150–169,230–264,560–625`, `test_browser.py:447–503` and the full lifecycle exercise below. R5-01 concerns conflicting feedback on a separate health read failure. |
| T06 · RK-05, AU-04, UX-03 | **Fail** | The S1 retry returned receipt 1, S2 defeated the old preview, fresh confirmation cleared at 3, S1 replay returned receipt 1 with clear 3, and changed terms failed. Reverse ordering ended stopped at 3. Lost replies, one-use review and concurrency tests passed. R5-01 and R5-03 fail the wider feedback and timing contract. `test_integration.py:172–207,838–856,1357–1401,1621–1669`, `test_browser.py:526–675`. |
| T07 · OP-01, OP-02, RK-05 | **Fail** | The repeated Central hour, outage gaps, missing, future and late pulses, unresolved failure precedence, database loss and atomic rollback passed. R5-01 and R5-03 still affect verification during disruption. `test_integration.py:210–227,823–835,1096–1105,1725–1737,1785–1823`, `test_browser.py:166–265`. |
| T08 · OP-01, UX-03, RK-05 | **Fail** | Intact cold copies, all four supported upgrade paths and refusal of missing or contradictory controls passed. The drill certified an impossible worker count in R5-02. `test_integration.py:291–411,679–729,766–820,1143–1214,1826–1967`. Owner-held freshness comparison remains open. |
| T09 · PF-02, OP-03, OP-05 | Pass for the fixture | Inspected registration, code, locks, role scope, synthetic marker tests and observed browser requests. No application path to an account, external order, model call, paid operation or message was found. `test_integration.py:733–755,859–886,1257–1354`, `test_browser.py:63–95,158–163`, `gates.py:4–10`. |

The 12 related requirement IDs above are partial contributions to later milestones. The other 24 — PF-03–07, MD-01–07, AU-01–03, AU-05–07, RK-01–04, RK-06 and OP-04 — are outside I01 under [traceability §§2–6](../iterations/00%20-%20Requirements%20Traceability.md#2-portfolio-and-data). No full production requirement is closed. I found no out-of-scope runtime capability. I treated the recording transport in design 22 line 27 as a later observation or simulation requirement. I01 lines 11–19 and 273 exclude order adapters and defer the sender race to I12.

### Delivery tasks and HTTP contract

| I01 work, lines 168–174 | Assessment |
| --- | --- |
| I01.1 · Workspace | Setup, locks, scripts, ignore rules and current inventory reproduced from the working tree. A reviewed Git checkpoint remains outstanding. |
| I01.2 · Storage | Fresh creation, constrained scope, ownership, exact replay, rollback and non-reseeding passed. Recovery consistency is partial under R5-02. |
| I01.3 · Owner access | Synthetic setup, authentication, renewal through sign-in, session query, refusal, expiry and sign-out passed. Interactive owner setup and physical isolation are deferred. |
| I01.4 · Projection | Correct server calculations, selection, known line identity, stale replies and time display. Partial under R5-04. |
| I01.5 · Controls | Commit, generation, receipt, audit, preview binding, cancellation and release worked. Partial under R5-01 and R5-03. |
| I01.6 · Worker | Heartbeat, retry, gap, restart, failed job, web-only operation and intact restore passed. Partial under R5-02. |
| I01.7 · Handoff | Automated evidence and this review are available. Independent acceptance, owner demonstration and the reviewed checkpoint remain open. |

The on-server route comparison and replay cover 11 operations on nine paths. `backend/src/ami/bootstrap/api.py:106–177` contains the three session operations, context read and selection, portfolio, health, control read, Stop, preview and release. The 19 exchanges in `backend/tests/contracts-v1.json` compare whole expected bodies after substituting generated identities. The separate existing-session query checks its minimal shape and independent availability. See `test_integration.py:1217–1254,1322–1325,1557–1564`. The six ordinary transition outcomes and the uncertain-commit branch at I01 lines 213–219 have executable evidence. Their persistence results held, with the display and timestamp limits above.

### Reassessment of prior findings

Every mandatory pair at I01 lines 255–265 passed as scripted. The following decisions distinguish the original correction from neighboring cases.

| Prior finding | Decision | Evidence and boundary |
| --- | --- | --- |
| R4-01 · Control state | **Partial** | `R4_dashboard` demonstrated preview conflict and unavailability, immediate reread, clear 2, stopped 3 and lost-reply recovery to 4. A separate health error still asserted a conflicting verdict, R5-01. |
| R4-02 · Bootstrap and book evidence | **Resolved in scope** | `R4_stopped_copy` and `R4_revision_four_upgrade` passed. I independently checked correct gaps, equal timestamps, a misplaced bootstrap, incorrect deployment reference and an absent book across selection and subsequent events. Online verification remained independent of book reconciliation. |
| R4-03 · Observed UTC | **Resolved for the reported rewind** | Both sessions agreed on Delayed at 15:01 and 15:03, Current at 15:05 and Delayed at 15:05:15 UTC. Stop at 15:03 preserved the maximum. R5-03 concerns another ordering within one request. |
| R4-04 · Membership | **Resolved for totals, partial for presentation** | The missing ETF, duplicate, unexpected, substituted and wrong-kind cases suppressed verified totals. Known cash and reliable rows survived. R5-04 covers the zero-reliable-row case. |
| R4-05 · Retry feasibility | **Partial** | The first-tick excess, +29/+30 transition and excessive attempts across a gap were handled. The opposite count error was accepted in R5-02. |
| R4-06 · Layers and time | **Resolved for the prescribed examples** | Direct workflow reads, presentation driver use and bound implicit conversions were rejected. Public readers, presentation imports and explicit zones passed. See R5-06 for limits. |
| R4-07 · Prose and writes | **Resolved for the prescribed examples** | Plain Python prose and authorized writes passed. Foreign writes through supported calls and bindings failed. See R5-07 for the SQL literal distinction. |

The retained Review 03 branches at I01 lines 243–251 also passed for the named conditions. H1 covers observed expiry and reversal, H2 covers Stop during catalog waits, H3 covers release prerequisites and audit order, M1 covers outcomes outside known worker intervals, M2 covers layer and writer pairs, and L1 distinguishes Waiting from Delayed. R5-02 concerns count feasibility beyond the outcome-location check.

## 4. Architecture and actual impact

**Foundational, high regression risk** remains appropriate. The [impact assessment](../iterations/01%20-%20Application%20Foundation.md#pre-implementation-impact-check--28-december-2026) at I01 lines 94–114 correctly anticipated the owners, shared evidence view, frontend reducer, changed use of time, staged upgrades and absence of an online catalog dependency for Stop. The current tree supports those boundaries. I could verify the present contracts and dependency graph, but no separate frozen pre-repair tree was available for an independent byte comparison of every historical file or test body.

- **Ownership.** The 14 public tables map to Identity (2), Portfolio (4), Policy (2) and Operations (6) under `backend/migrations/001_foundation.sql:4–63` and `002_remediation.sql:80–100`. Operations also owns the shared history view. Policy owns the release decision. The read-only cross-check at `backend/src/ami/bootstrap/recovery.py:27–44` is appropriately isolated from Stop. I found no direct peer repository writes or cycle.
- **Ports and slices.** The modular monolith has concrete sign-in, selection, projection, Stop, release and worker paths. `backend/src/ami/workflows.py:30–97` composes public contracts. `backend/src/ami/bootstrap/runtime.py:13–71,98–173` binds adapters and injected time. The small protocols and explicit calls suit the present workload. The API is generally thin. Recovery orchestration and transaction finalization in bootstrap need particular care when the next slice adds another writer.
- **Concurrency.** Catalog and target preparation precede the short session lock. Control commands take session, deployment and applicable preview in order. Tentative changes and mandatory evidence share a savepoint, and the outer transaction retains guarded observations on refusal. Read observations bracket unlocked projections. Worker claims serialize job before pulse. Tests include real barriers, races, statement failures, rollback and durable effect counts. I found no need for another service, dispatcher or global lock.
- **Migration and reversal.** Versions 001–005 have owner sections. Version 005 revokes transient sessions, updates the marker and replaces the view in place (`backend/migrations/005_bootstrap_order.sql:1–70`). It requires bootstrap first while retaining sequence gaps and the legacy boundary. The stopped-copy paths from 1, 2, 3 and 4 preserve the source. Failed 3 and 4 migrations exercise transaction rollback. The rollback plan correctly requires a compatible verified latest copy or forward repair with the newer evidence preserved. R5-02 limits what the drill alone can certify.

| Gate | Independent judgment |
| --- | --- |
| ARCH1 | Pass for documented imports, relative and nested examples, cycles, public readers, driver exclusions and assembled wiring. `test_fast.py:15–168,362–414,470–499`. |
| ARCH2 | Pass for mandatory pairs, bounded by R5-06. Pure calculations and dependency direction also inspected directly. |
| ARCH3 | Pass for mandatory pairs, bounded by R5-07. Schema inventory, owner writes, effective runtime grants and upgraded copies checked. `test_fast.py:171–264,417–449,502–520`, `test_integration.py:733–755,1265–1305`. |
| ARCH4 | Pass for v1 compatibility, exact money, missing versus zero, scope and stale versions. R5-04 is a rendering error after a correct response. |
| ARCH5 | Pass within the assembled fixture and observed traffic. The audit hook and browser listener cover the exercised processes and paths. |
| ARCH6 | **Fail** on R5-01–03. Atomic writes, both command orders and progress during catalog waits were demonstrated. |
| ARCH7 | **Fail** on R5-01 and R5-04. Required case accounting worked. Passing case IDs did not ensure correct owner-visible outcomes in these variants. |

## 5. Independent execution record and test quality

**Environment.** Windows x64, Windows PowerShell 5.1.26100.10248 via `powershell.exe`, Google Chrome 159.0.8154.113, uv 0.13.15, Python 3.14.6, pytest 9.2.0, Node 24.22.3, npm 11.6.2, Vite 7.3.8 and PostgreSQL 17.12. The initial host version probe identified a different shell. I launched Windows PowerShell explicitly for fixture work. Chrome was the only browser used.

**Method.** I copied the nonignored source inventory and root instructions into an isolated directory. I verified and extracted the cached npm archive against `scripts/Npm.ps1:8–16`, disabled network acquisition for both package managers and used the production lockfiles. The first setup invocation stopped at a sandbox-denied uv cache lock. The approved retry finished setup without owner initialization. The test sequence below ran against that copy. Times are outer wall seconds including the build, rounded to two decimals.

| Invocation | Mandatory passes | Script exit | Wall seconds |
| --- | ---: | ---: | ---: |
| `.\scripts\Setup.ps1` (offline retry) | Installed 39 Python packages and 24 npm packages, built React, verified PostgreSQL | 0 | Untimed |
| `.\scripts\Check.ps1 -Suite Fast` | 54 / 54 | 0 | 17.76 |
| `.\scripts\Check.ps1 -Suite Integration` | 104 / 104 | 0 | 411.52 |
| `.\scripts\Check.ps1 -Suite Browser` | 11 / 11 | 0 | 104.03 |
| `.\scripts\Check.ps1 -Suite All` · 1 | 169 / 169 | 0 | 433.75 |
| `.\scripts\Check.ps1 -Suite All` · 2 | 169 / 169 | 0 | 439.72 |
| `.\scripts\Check.ps1 -Suite All` · 3 | 169 / 169 | 0 | 521.30 |

I compared the actual passing IDs in all six logs to their mandatory lists. There were zero missing, additional, duplicated, failed, skipped or expected-failure outcomes in the scripted runs. Ruff formatting and lint, mypy on 23 source files, Prettier, TypeScript and the Vite build passed. The final 51-file comparison found zero differences and both recorded hashes were unchanged. No review-created PostgreSQL cluster or process from the review copy remained. These results corroborate the automation claims in `STATUS.md:5–11`. The independent failures in §2 determine acceptance.

The required file contained 169 unique IDs. Its first 150 entries split into 44 Fast, 97 Integration and nine Browser, including both server-expiry delivery cases. Lines 151–169 added ten Fast, seven Integration and two Browser cases. This verifies current composition and coverage of the named branches. The historical Chrome-only input tree was unavailable for a separate proof of identical baseline bodies.

**Negative controls.** In separate pytest runs I deselected, skipped and applied an expected-failure marker to `test_ARCH4_precision`. Each run exited 1 and named the missing or disallowed case. The expected-failure case actually passed its body and was still rejected. The mechanism in `backend/tests/conftest.py:72–106` checks reported outcomes against the selected inventory. The string check at `backend/tests/test_fast.py:273–282` alone would only establish test names. R5-05 shows why assertions about whether fault injection happened must also survive the request boundary.

### Independent recovery and lifecycle observations

| Assurance | Observed result |
| --- | --- |
| Structural integrity | A fresh synthetic source with equal event times, a sequence gap and three control generations passed. A replay returned original receipt 1 with current stopped generation 3. I redirected the Windows profile root for the child process exclusively to a disposable copy. `.\scripts\Owner.ps1 drill` exited 0 and matched the source report. All 11 compared tables matched — schema revision, control, receipts, audit, books, snapshots, holdings, opening identities, worker boundaries, job and pulse. |
| Semantic consistency | Wrong bootstrap deployment and bootstrap last each yielded no online verdict and failed offline verification. A valid sequence gap passed. A consistently missing book across later events failed offline, with online generation 3 still available. Missing controls stayed unavailable, with no reseed. Counts below the forced job history still passed under R5-02. |
| Freshness and authenticity | The known synthetic source and its copy agreed. This says nothing about the newest restriction on an owner installation. An internally coherent old copy can omit later commands. Independent comparison to owner-held evidence remains unrun. |

I separately ran the actual `main.serve` web process, spawned worker, PostgreSQL and Chrome with temporary locations and ports, synthetic initialization and a test-controlled shutdown request. After Stop from B the cold report showed $12,000 and $500, generation 1 stopped and five audit rows. A separate web-only restore accepted a fresh sign-in, showed A and Delayed, and accepted a second Stop. Restarting the original recovered B, then A, at generation 1 with a recorded gap. The original had one receipt and one Stop event. The restore had two of each. Each retained exactly one job attempt.

All three service runs exited 0 and left neither PID nor shutdown marker. Two drains logged a timeout with zero running tasks to cancel. One also logged connection resets after Chrome closed. I observed no lost effect, stuck process or failed cleanup in that rehearsal. This checks the configured shutdown path, with the physical console and power cycle still outstanding. My first supplemental ordering setup tried to assign a generated sequence directly. PostgreSQL rejected that setup. I repeated it using the documented reappend fixture on a new isolated cluster.

## 6. User experience, safety and operations

**Dashboard.** The synthetic origin, paper selection, absence of submission, separate worker and control verification times, Central offset and UTC were clear on the inspected screens. I measured the intact A view at 320, 375, 660, 661, 768, 861, 1024 and 1280 CSS pixels. The page, summary, holdings card and table fit at each width. I verified keyboard Stop and focus return on Cancel. The Chrome tests exercised Escape, tab order, a short viewport, Stop inside the modal, a delayed review, reconnect, and both fall-back offsets. R5-01 and R5-04 undermine confidence in degraded views. Full screen-reader and WCAG conformance remain unverified.

**Access and operational limits.** The inspected fixture uses a single local HTTPS origin, a separate Chrome profile, protected local material, server-managed sessions and distinct database grants. The tests check session lifecycle, authenticated commands, recent confirmation, certificate handling, role privileges and synthetic marker exclusion. The documented browser exception has limited scope. Both local processes share a Windows identity, as the runbook states. Evidence is limited to the reviewed code and fixture tests. No assurance is claimed for a production environment, private accounts, platform-wide traffic or deployment to a different machine.

**Setup and Git.** I inspected the six PowerShell scripts and exercised the cached installation. Python and JavaScript locks contained hashes for the enumerated distributions and integrity entries for all 74 resolved npm packages. PostgreSQL comes from the locked Windows frontend package, so the worker and drill depend on retaining those installed binaries. The ordinary Setup path builds dependencies. Inherited database routing is refused on connection during initialization or startup (`README.md:7`, `scripts/Setup.ps1:15–22`, `backend/src/ami/bootstrap/cluster.py:32–48`). The offline run left uncached network setup unverified. No real initialization was attempted.

The tree contained ignored build, test, environment and local-material directories. I left pre-existing files and older temporary directories intact. The nonignored file inventory showed no fixture logs, keys, installation dumps or browser artifacts. `git diff --check` found no whitespace errors and did issue line-ending warnings. Preserve the working inventory and repeat its hash check when preparing the eventual checkpoint. No untracked implementation can be recovered from the current base commit alone.

## 7. Technical debt and readiness for I02

**The proposed boundaries can support I02. Implementation must wait.** The [I02 prerequisite and impact assessment](../iterations/02%20-%20Kraken%20Integration.md#1-scope-and-prerequisites) at lines 11–38 explicitly requires M0 closure. The following are concrete integration costs to plan for within that assessed scope.

1. **Revision and profile scope.** `backend/migrations/001_foundation.sql:5–17` permits one snapshot per book. `backend/src/ami/modules/portfolio/infrastructure.py:66–74,90–115` reads that single row, and the fixture verifier requires exactly A and B. `backend/src/ami/workflows.py:12–46` fixes paper mode. Adding the planned synthetic observation book requires an explicit profile inventory and versioned read path. Preserve the exact v1 A/B meanings and the opening check for each fixture. A refresh must leave the previous verified revision available until atomic publication.
2. **Work and recovery.** `backend/src/ami/modules/operations/infrastructure.py:53–107` implements a single local verification job and insists on exactly one record in recovery. I02 introduces refresh jobs with ownership and takeover rules. Keep the opening verifier bounded to its own job, validate the enabled inventory by profile, and perform source I/O outside the transaction. Preserve direct Stop availability during paused reads.
3. **Change coupling.** The dashboard still coordinates three polling streams, navigation, commands and modal lifetime in `frontend/src/main.tsx:454–853`. R5-01 shows where independent message lifetimes leak into one another. Keep error ownership explicit before adding observation status. The history view repeats timing rules from Identity and Policy. Compare future revisions with the last accepted view and retain paired timing tests. Git churn statistics would be misleading for untracked source.

The four contexts, simple ports, immutable session and scope values, server-side decimal calculations and explicit workflow composition are proportionate. Keeping one authoritative outcome per concern matters more here than adding classes. The observed issues justify focused changes and regression cases. I found no reason to split services, introduce an event bus, replace the persistence stack or generalize the fixture into a trading engine.

## 8. Final disposition

**FAIL.** Resolve R5-01 through R5-04 on a separately identified candidate, add the failing and valid counterpart cases to the mandatory inventory, then repeat the documented suites and independent review. Keep the original evidence and the latest restriction intact. R5-05 through R5-07 are advisory.

After an independent pass, complete the isolated owner walkthrough, physical shutdown, second-machine isolation, independent restore comparison, reviewed checkpoint and owner acceptance. Keep M0 open and I02 in planning until then. The simulated sender race belongs to I12. No remediation has begun.
