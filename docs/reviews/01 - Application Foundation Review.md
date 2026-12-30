# Iteration 01 — Application Foundation Review

**Disposition — FAIL** · **M0 remains open** · **Keep Iteration 02 in planning**

24 December 2026 · Independent architecture and QA review by Codex · Windows x64 · Fixture profile only

## 1. Executive summary

The owner can sign in, distinguish two synthetic books, stop from B and see the same restriction in A after restart. The stop transaction, receipt and audit survived ordinary retries and rolled back together on injected audit failure. I found no exchange adapter, order transport, paid call, hosted inference, Discord delivery or other out-of-scope financial capability.

Four findings block acceptance. A stalled portfolio read prevented an authenticated stop. A backward clock change let an expired session release a stop with a previously rejected preview. Inconsistent control records were reported as verified and allowed work. The database connection also accepted an ambient address override despite the fixture's loopback restriction. These are failures within I01's intended boundaries. No real money, account data or owner credentials were involved.

The independent checks also found incomplete recovery comparisons, decimal validation gaps, stale release dialogs and gaps in the architecture tests. All 18 supplied test bodies passed together, but the combined command had repeatable teardown failures. [Run results](#5-verification-record) separate assertion outcomes from process exit status.

**Review basis.** I read the contributor guide, README, STATUS, interview, designs 00–02 and 21–27, all five iteration documents and the relevant sections of designs 11, 12, 15 and 20. I used the [I01 specification](../iterations/01%20-%20Application%20Foundation.md) for scope and the [interview](../AMI%20-%20Requirements%20Interview.md) for owner intent. References below use repository-relative paths and line numbers from the reviewed working tree. In shortened references, `bootstrap/` and `modules/` are under `backend/src/ami/`, test filenames are under `backend/tests/` and the SQL migration is under `backend/migrations/`.

**Revision.** HEAD was `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. Four tracked files were modified and 43 files untracked before this review, including all 40 files under `backend/`, `frontend/` and `scripts/` in the source inventory. I inspected those files, the three untracked root documents, the tracked changes and the inventory of ignored products. I verified the 40 copied source, test, migration, script and dependency files against the originals. A checkout of HEAD alone cannot reproduce this review. No implementation, status, traceability or iteration record was edited. The reviewed implementation inventory digest was `417f096c9d330ef657a2224b0f86a4110245f60e05057512df595f36f27d11e9`. To reproduce it, sort the 40 paths as Python `WindowsPath` values, concatenate each UTF-8 repository-relative path with forward slashes, one NUL byte and its raw SHA-256 file digest, then SHA-256 the result.

## 2. Findings

Severity reflects consequences for this fixture and the guarantees it is meant to establish. Critical would indicate immediate severe exposure or live financial harm. High blocks a required safety or isolation guarantee. Medium identifies a correctness, operational or verification defect with bounded impact. Low covers narrower gaps. **0 Critical · 4 High · 9 Medium · 3 Low.** Each entry gives the cause, observed or inferred consequence and a proposed acceptance check for remediation.

### High

#### H1. An ordinary read can prevent the owner from stopping

`backend/src/ami/modules/identity/infrastructure.py:36–44` · `backend/src/ami/bootstrap/api.py:85–88,133–153` · `backend/src/ami/bootstrap/runtime.py:13–21` · `backend/src/ami/bootstrap/cluster.py:39–43`

Every authenticated request takes an exclusive `FOR UPDATE` lock on the session until its entire transaction ends. The portfolio, health and control reads therefore serialize with Stop in the same browser session. [PostgreSQL row locks](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-ROWS) explain the conflict.

I paused the portfolio repository after authentication with an in-memory barrier, issued Stop using the same session and released the barrier after the reply. Stop returned 503 in 2.07 seconds. The portfolio returned 200 and the control remained at generation 0. A fresh stop succeeded. The existing delayed-response test (`backend/tests/test_browser.py:87–112`) pauses JavaScript after the server has finished, so it cannot exercise this lock.

**Remediation.** Keep the locking validation needed for revocation, switches and commands. Remove the exclusive lock from ordinary reads and verify the scoped context before returning a projection. Require Stop to commit while the read remains paused. Recheck concurrent logout and context changes.

#### H2. A clock rollback revives release authority

`backend/src/ami/modules/identity/infrastructure.py:28–44` · `backend/src/ami/modules/policy/infrastructure.py:20–34,55–75` · `backend/migrations/001_foundation.sql:20–24,30–34` · `backend/tests/test_integration.py:147–161`

The server only checks upper time bounds. Expired rows remain usable if the clock goes backward. The preview has no issue time. I obtained a preview at the fixture instant, received 409 at exactly 120 seconds and 401 for context after the eight-hour lifetime. Setting the injected UTC clock to a day before sign-in then returned 200 for context and 200 for the same release, clearing the stop. No reauthentication occurred. The supplied fall-back test itself authenticates in December and then uses that session in November. A daylight-saving transition does not reverse UTC.

**Remediation.** Reject impossible issuance order and invalidate stale authority durably when expiry or clock reversal is observed. Use a trusted time boundary for release and require fresh authentication and preview after a discontinuity. Preserve the direct stop path for valid sessions. Cover rollback both before and after issuance and keep the DST test chronological.

#### H3. A contradictory control row passes runtime verification

`backend/src/ami/bootstrap/main.py:39–49` · `backend/src/ami/modules/policy/infrastructure.py:13–18` · `backend/src/ami/bootstrap/runtime.py:24–34` · `backend/src/ami/bootstrap/recovery.py:24–39`

Startup checks for revision 1. Runtime status checks that a control row joins to a deployment. Only the offline drill compares receipts and audit history. In a disposable database I retained a committed generation-1 stop and its evidence but changed just the stored flag to clear. GET control returned 200, clear, generation 1, with a verification time. The worker completed its job. In a separate copy with the stop audit missing, status also returned 200 and worker health became Current. These tests simulate inconsistent storage using the test administrator. I found no ordinary dashboard command that creates the inconsistency.

**Remediation.** Share control consistency checks between recovery and startup, verify the current generation against committed evidence at use, and withhold work and release on contradiction. Show unknown and allow safe restriction or recovery without reseeding. Test divergent flags, missing receipts, missing audit and unsupported schema. External evidence is still needed to establish whether a consistent backup is the latest.

#### H4. The local database target can be overridden outside the fixture

`backend/src/ami/bootstrap/cluster.py:14–16,32–45,77–94` · `backend/tests/conftest.py:21–49` · `scripts/Check.ps1:4–21`

The server binds to loopback, but the client sets only `host`. [libpq environment defaults](https://www.postgresql.org/docs/17/libpq-envars.html) include a separate address, and [libpq gives that address precedence](https://www.postgresql.org/docs/17/libpq-connect.html#LIBPQ-CONNECT-HOSTADDR). Setting only `PGHOSTADDR` to the alternate loopback address `127.0.0.2` produced a connection attempt to that address. No external host was contacted. A workstation setting could direct application or test connections away from the disposable cluster. Explicit credentials and SCRAM reduce the likelihood of a successful unintended connection.

**Remediation.** Pin the effective numeric address as well as the host, reject conflicting service or routing configuration, and verify the intended cluster before privileged operations. Add a loopback-only negative test for inherited settings. A URL allowlist alone does not cover this path.

### Medium

#### M1. Fixture identity is compared after rounding and non-finite values pass

`backend/src/ami/modules/portfolio/infrastructure.py:16–46` · `backend/src/ami/modules/portfolio/domain.py:10–24,35–47` · `backend/migrations/001_foundation.sql:6–16` · `frontend/src/main.tsx:102–105,234–260`

The importer compares display projections. Reimporting A with cash `3000.004`, or separately with a share mark of `300.0001`, reused the original instead of rejecting changed terms or unsupported precision. Separate synthetic cash fixtures with `NaN` and `Infinity` produced HTTP 200 with those strings for cash and equity and no missing-value reason. Unsized numeric columns and sign checks permit these [PostgreSQL special values](https://www.postgresql.org/docs/17/datatype-numeric.html). The frontend also converts money to binary numbers. This did not distort the two supplied books.

**Remediation.** Define supported scales and bounds, reject non-finite values in both layers, and compare exact normalized source values and units before formatting. Preserve precise strings through display and test sub-cent differences, non-finite values, scale limits, zero and null.

#### M2. The drill accepts altered balances and incomplete history

`backend/src/ami/bootstrap/recovery.py:22–49` · `backend/src/ami/bootstrap/runtime.py:24–34` · `backend/tests/test_integration.py:226–250,335–339` · `README.md:39–47`

The drill checks rounded equity by label, the stop receipt sequence and a count of all audit rows. Adding $100 to both A cash and debt passed with $12,000 equity. After restoring the values, deleting the bootstrap event also passed, with the count dropping from three to two. Separately removing the stop audit correctly failed. The worker duplicates the equity-only check. The same-cluster clone test compares more tables than the actual recovery command.

**Remediation.** Use one exact fixture verifier for both paths. Compare IDs, source, timestamp, quantities, marks, individual balances, job state and expected audit links with a trusted baseline. Distinguish structural consistency from the operator's independent latest-generation check. Reject equal-equity substitutions and missing bootstrap evidence. Do not require consecutive database sequence numbers across rolled-back transactions.

#### M3. Teardown starts deleting the cluster before shutdown is confirmed

`backend/src/ami/bootstrap/cluster.py:77–96` · `backend/tests/conftest.py:21–38` · `backend/src/ami/bootstrap/recovery.py:16–23` · `scripts/Check.ps1:19–25`

Both start and stop use a fixed 25-second wait. On timeout the context exits and temporary-directory cleanup runs even though PostgreSQL can still hold the directory. All three runs with normal permissions reported `pg_ctl: server does not shut down`, then Windows error 32 on the data directory. Pytest attributed the session teardown error to the last test. Its race assertions passed. The [PostgreSQL wait contract](https://www.postgresql.org/docs/17/app-pg-ctl.html) allows the operation to continue after timeout. The owner installation is persistent, so the directory deletion risk applies to tests and drill copies. A failed stop can also leave normal restart blocked.

**Remediation.** Verify process exit before cleanup, give shutdown its own measured bound and preserve diagnostics and the isolated directory on uncertainty. Document recovery for an interrupted start or surviving local server without deleting lock files. Exercise slow shutdown and restart repeatedly.

#### M4. A late preview can contradict the latest Stop

`frontend/src/main.tsx:412–428,451–477,478–515,653–680` · `backend/src/ami/modules/policy/infrastructure.py:55–75`

The preview callback checks only book and context version. Holding a generation-1 preview response, committing another stop, then delivering the response opened “Clear generation 1” while the page showed generation 2. Independently, a 503 on the control poll left the modal open with confirmation enabled while status was unknown. It stayed enabled after preview expiry. Server validation rejected stale confirmation. I observed no erroneous release from the UI race.

**Remediation.** Invalidate pending previews on a newer command, failed verification, cancellation or context change. Compare deployment, session, generation and expiry before displaying or enabling confirmation. Keep final validation on the server. Add delayed-preview and failed-poll browser cases.

#### M5. Stop is clipped in a short release dialog

`frontend/src/styles.css:173–183,402–419,438–473` · `frontend/src/main.tsx:653–680` · `backend/tests/test_browser.py:119–130`

The modal inherits `overflow: hidden` and puts Stop last while the page behind it is inert. At 568 × 260 CSS pixels Chrome measured 327 pixels of content in a 224-pixel dialog, with Stop starting at viewport y=280. It was outside the visible area with no ordinary scroll affordance. At 375 × 760 and 320 × 480 it was visible. Keyboard focus and dismissal worked at normal height. The existing test targets a locator directly and checks only document width.

**Remediation.** Keep Stop visible at reduced height and zoom, provide scrolling for longer terms and test actual visible bounds, pointer activation and keyboard traversal.

#### M6. Plaintext service credentials and administrator access exceed the intended boundary

`backend/src/ami/bootstrap/cluster.py:48–66,73–75,93–109` · `backend/src/ami/bootstrap/main.py:28–49` · `backend/src/ami/bootstrap/tls.py:33–36` · `docs/design/15 - Security and Credential Management.md:22,44–46`

The installation ACL is restricted, but all three reusable database passwords and the unencrypted TLS key are files in the same profile. Normal web startup reads the PostgreSQL superuser secret for a schema query even though the API role can read the revision. Both processes share the Windows identity. Files copied with a backup carry reusable secrets. This is a design deviation, with no evidence of credential disclosure to another user. The owner's password is handled separately with Argon2.

**Remediation.** Use the API role for runtime checks, confine administrative access to installation and explicit recovery, and use the planned Windows credential protection for reusable secrets. Rehearse rotation and recovery under the intended identity. [User-scoped DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) can protect copied data but does not separate two processes running as the same user.

#### M7. The audit trail cannot fully establish who confirmed which terms

`backend/migrations/001_foundation.sql:30–45,55–63` · `backend/src/ami/modules/operations/infrastructure.py:8–22,66–70` · `backend/src/ami/modules/policy/infrastructure.py:60–75` · `backend/tests/test_integration.py:254–274`

The release transaction deletes its preview. The receipt retains a preview ID with no remaining record of the reviewed context, expiry or authentication basis. Selection events reference only a book. Two sessions cannot be distinguished in a reconstruction. The worker legitimately appends verification events, but PostgreSQL also confirmed its unrestricted insert privilege on audit, including the actor field, whose default is owner. It cannot update the stop or read sessions.

**Remediation.** Persist the minimum nonsecret confirmation evidence, context revision and correlation reference with the receipt. Constrain event and actor by runtime role. Test that the worker can record its verification and cannot originate owner control evidence. Preserve atomic rollback and avoid storing bearer tokens.

#### M8. Architecture and critical-case checks give false assurance

`backend/tests/test_fast.py:15–102` · `backend/tests/test_integration.py:75–102,254–274` · `backend/tests/test_browser.py:60–64,134–136` · `scripts/Check.ps1:9–22`

The checks reason about selected import strings, uppercase SQL text and test names. They miss real disallowed constructs and cannot prove execution. A forced skip of the import check in an isolated pytest run yielded three passes, one reported skip and exit code 0. The script tests only that code. The detailed [architecture matrix](#4-architecture-and-complexity) identifies the blind spots.

**Remediation.** Add invalid samples for each observed escape, check actual collected outcomes against required cases, and fail the acceptance gate on missing or skipped mandatory evidence. Keep real grant tests and verify assembled capabilities independently of UI visibility.

#### M9. The snapshot and API compatibility baseline is incomplete

`backend/src/ami/modules/portfolio/public.py:5–7` · `backend/src/ami/modules/portfolio/infrastructure.py:53–66` · `backend/src/ami/workflows.py:18–39` · `backend/src/ami/bootstrap/api.py:22–45,113–163` · `backend/tests/contracts.json:1–21` · `backend/migrations/001_foundation.sql:5–11`

A snapshot is selected solely by book. The workflow compares a supplied ID after reading the single row. This works for fixed A and B, but cannot retrieve an earlier published revision. Public dictionaries have no typed field contract. Saved examples cover selected totals, a missing mark and one error. They omit requests, line units, identity, timestamps, context, health, previews and receipts. An unexpected field on the preview POST returned 200 because the endpoint declares no request body. The value was ignored and conferred no authority.

**Remediation.** Capture complete versioned request, result and rejection examples now, use narrow typed results and reject unrecognized command fields. In I02, migrate the scoped snapshot key and reader to support exact revisions without changing I01 callers. Historical observation storage belongs to I02.

### Low

#### L1. The launcher and certificate claims disagree

`scripts/Open.ps1:3–11` · `backend/src/ami/bootstrap/tls.py:16–44` · `backend/tests/test_browser.py:55–57,69–73` · `STATUS.md:17,30` · `docs/iterations/01 - Application Foundation.md:38` · `README.md:7,25`

The owner launcher uses a dedicated Chrome profile. The automated suite uses headless Edge. STATUS and the impact record describe Edge as the installed profile. The [Chromium switch](https://chromium.googlesource.com/chromium/src/+/main/services/network/public/cpp/network_switches.cc) exempts matching key chains from certificate errors within that process. It does not require every otherwise trusted chain for the origin to match the key. The backend checks dates on startup and pin retrieval. No global trust change was found.

**Remediation.** Correct the browser and trust description. Exercise the real launcher with a disposable home and include wrong-key, expired-certificate, renewed-profile and ordinary-profile negative checks.

#### L2. Time and worker evidence is only partly visible

`frontend/src/main.tsx:106–127,621–650` · `backend/src/ami/modules/operations/infrastructure.py:24–49` · `docs/design/12 - Dashboard and User Experience.md:95–101`

The UI correctly distinguishes 01:30 CDT from 01:30 CST but exposes neither the UTC instant nor numeric offset. It omits control verification time and last job success or failure. Only the latest gap survives in the singleton pulse, and restarts under 15 seconds overwrite the previous start without a gap record. This limits reconstruction of monitoring coverage.

**Remediation.** Expose UTC and offset alongside Central time on demand, show last verified control and job result, and preserve the restart boundary separately from the delayed-heartbeat threshold. Test short restarts and repeated gaps.

#### L3. An interrupted first setup has no documented retry path

`backend/src/ami/bootstrap/main.py:22–36` · `backend/src/ami/bootstrap/cluster.py:48–70` · `scripts/Setup.ps1:5–13` · `README.md:7–17,39–47`

The final profile directory is created before ACL changes, database creation, TLS issuance and migration. A failure leaves an existing directory, so retry is refused. Refusal is correct for a real installation. The runbook only describes recovery with a known good copy. Setup checks tool presence but omits an explicit supported Node version check and an Edge prerequisite for Browser.

**Remediation.** Document safe isolation and diagnosis of an incomplete first install, demonstrate retry after an injected initialization failure, and validate prerequisites before initialization. Retain the refusal to overwrite existing state.

## 3. Requirements and acceptance matrix

[Specification lines 86–148](../iterations/01%20-%20Application%20Foundation.md) govern the work and tests. A failed mandatory subcase fails the case. “Passed” is limited to the stated fixture behavior. “Partial” denotes incomplete implementation or evidence. Broader requirements remain open under the [traceability register](../iterations/00%20-%20Requirements%20Traceability.md).

| Work item | Assessment | Evidence and outstanding obligation |
| --- | --- | --- |
| I01.1 workspace | Partial | Scripts, locks, guides and ignore rules present. M3, M8 and L1–L3 limit reproducibility. No reviewed implementation commit. |
| I01.2 storage | Failed | Fresh migration, scoped holding key, owner map, repeat install check and rollback demonstrated. M1 violates exact import identity. H3 and M2 affect verification. |
| I01.3 authentication | Failed | Interactive setup code, Argon2, HTTPS, renewal, revocation and CSRF work in nominal cases. H2 breaks expiry. M6 covers secret handling. |
| I01.4 portfolio | Partial | Correct A, B, nulls, scoped reads, stale response rejection and age. M1, M9 and L2 limit the contract. |
| I01.5 controls | Failed | Receipt replay, explicit confirmation and serialized generations work normally. H1–H3, M4 and M5 affect required controls. |
| I01.6 worker and restore | Failed | Job, lease, heartbeat, retry, restart and isolated drill present. H3, M2, M3 and L2 prevent full acceptance. |
| I01.7 handoff | Incomplete | Independent review delivered here. Combined verification failed. Owner walkthrough, reviewed checkpoint and accepted I02 handoff remain open. |

| Case and supported IDs | Result | Evidence against expected outcome |
| --- | --- | --- |
| I01-T01 · OP-01, AU-04 | Passed locally | Fresh TLS service, exact loopback socket binding, host/origin denials, invalid password and anonymous read denials. Physical second-PC attempt unrun. See L1. |
| I01-T02 · AU-04, UX-02 | Failed | Revocation and ordinary expiration return 401. Missing/wrong CSRF denied. H2 reproduced access and release after expiry. |
| I01-T03 · PF-01, UX-01, OP-02 | Failed | A shows 10 × $300, 20 × $150, 60 × $50, $9,000 invested, $3,000 cash, zero debt and commitments, $12,000 equity at 09:00 CST. Exact replay and missing-mark behavior passed. Conflicting precision and non-finite branches failed M1. |
| I01-T04 · MD-08, UX-03 | Passed | Delayed A response left B at $500 cash only. A book and snapshot IDs returned 409 under B. Switching back retained A's snapshot. Old preview rejected. |
| I01-T05 · RK-05, OP-03, OP-05 | Failed | Stop from B persisted across restart and worker outage. Independent stalled-read subcase failed H1. No model, notification or budget dependency. |
| I01-T06 · RK-05, AU-04, UX-03 | Failed | Both nominal orderings, generation 1 replay after release at 3, ID conflict, duplicate and two-session checks passed. Lost reply showed unknown. H2 violates fresh confirmation and M4 shows obsolete terms. |
| I01-T07 · OP-01, OP-02, RK-05 | Passed for specified failures | Database denial and failed audit insert produced no committed stop. Recheck and retry worked. Chrome showed both repeated times. The supplied clock test has an impossible session chronology. See H2 and L2. |
| I01-T08 · OP-01, UX-03, RK-05 | Failed | Complete clone, cold restore and missing-control refusal passed. Inconsistent copies and incomplete evidence failed H3 and M2. |
| I01-T09 · PF-02, OP-03, OP-05 | Failed | No prohibited financial or paid capability found. Observed page traffic stayed local and the tested password was absent from the DB log. H4 defeats guaranteed destination isolation. M6 and M8 limit assurance. |

The literal fixture exercises for T03, T05 and T06 passed. Their failed ratings include the additional mandatory guarantees in I01 lines 42, 82–84, 94–98 and 115–132. The matrix does not require real Kraken access, strategy performance, cloud continuity, actual order races, a production recovery objective or future dashboard modules. The I12 sender test remains deferred.

### HTTP contract review

All paths share `/api/v1`. See `backend/src/ami/bootstrap/api.py:48–165` and I01 lines 109–128.

| Operations | Verified behavior and exceptions |
| --- | --- |
| POST and DELETE session | Exact HTTPS host, origin and mutation header checks. Rate-limited local sign-in, random session token stored as a digest, Secure, HttpOnly and Strict cookie, CSRF checks and cascading preview deletion. H2 affects expiry. Session management is custom despite the maintained-library preference in design 15 line 30. Document that choice and test replay of the replaced cookie. |
| GET context and POST context/book | Returns book, mode, version and choices. Checks current version and membership, increments version and audits the switch. Membership currently means every fixture book for the sole owner. |
| GET portfolio and GET health | Reads the selected snapshot without refreshing it. Rejects foreign IDs. Health returns server time, independent worker status and pulse with no balances. See H1, M1, M9 and L2. |
| GET control and POST control/stop | Reads deployment, state, generation and verification time. Missing row returns 503. Stop has no portfolio precondition or second confirmation. H1 and H3 limit availability and trust. |
| POST control/release-preview and POST control/release | Session, deployment, context, generation, expiry and literal confirmation are enforced under ordinary clocks. One-use deletion and receipts share the control transaction. See H2, M4, M7 and M9. |

**Completion checklist, I01 lines 152–164.** Synthetic equivalents of the owner steps were exercised across API, browser and service runs. The owner demonstration is unrun. The checked claim that all nine cases are reproducible is unsupported. The recovery instructions exist, with the limitations above. The architecture comparison and saved examples are partial. Status, traceability and handoff remain pending under the report-only instruction.

## 4. Architecture and complexity

**Assessment — partially compliant.** The C / High classification in I01 lines 21–38 was accurate. The four owners, single database, React/FastAPI entry points, separate worker and synchronous controls match the forecast. Explicit SQL with psycopg is a reasonable documented choice for one migration. No earlier application schema exists to upgrade. The actual-impact paragraph overstates the strength of the public contracts, recovery proof and browser evidence.

| Design question | Assessment and implications |
| --- | --- |
| Domain ownership and modularity | Identity owns sessions, portfolio owns books and valuation, policy owns the latch, and operations owns jobs, receipts and audit. The migration maps all 12 tables. No direct Python peer imports or cycles were found. The policy adapter reads operations' revision table, and the identity delete cascades into policy previews. The latter preserves revocation but is an implicit cross-owner write worth recording. See `001_foundation.sql:18–54` and `modules/policy/infrastructure.py:13–18`. |
| Ports, adapters and dependencies | `backend/src/ami/workflows.py:1–60` imports public contracts and shared values. `bootstrap/runtime.py:13–21` injects the clock and binds all writers to one connection. The pure portfolio projection is independently callable. Session lifetime and release eligibility reside in SQL adapters at `modules/identity/infrastructure.py:21–44` and `modules/policy/infrastructure.py:20–75`. Move the time rules into small deterministic owner functions when correcting H2. A database adapter should enforce the resulting atomic conditions. |
| Transaction boundaries | Switching context and auditing share a transaction. Stop locks the deployment before checking prior terms. Preview consumption, latch, generation, receipt and audit commit together. The separate latest state is returned on replay. No job or outbox is needed for activation. H1 shows the unplanned session-lock dependency. Sign-in and sign-out coordination lives in `bootstrap/api.py:90–120` and fixture checks in `bootstrap/runtime.py:24–34`, beyond pure wiring. |
| Vertical slices and complexity | The slices are small and traceable. Login, selection, projections and controls have real DB and browser coverage. The `Dashboard` in `frontend/src/main.tsx:337–684` combines rendering, polling, multiple counters, offline handling, commands and dialog state. M4 shows why state transitions need a focused testable owner. Centralize the duplicated fixture checks in M2. Keep direct calls and the existing process boundary. No generic repository, event bus or service split is warranted. |

The principal SOLID concern is the mixed responsibilities of adapters and dashboard state. The protocols are small but weakly typed. The two definitions of fixture integrity already diverge. Composition, a single transaction and minimal dependencies generally serve KISS and YAGNI. No churn history exists for the untracked application, so repeated change coupling cannot yet be measured.

### Architecture regression checks

The reference is [design 27, lines 73–91](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md). Results distinguish present implementation from the check's ability to prevent regression.

| Check | Result | Independent observation and missing test |
| --- | --- | --- |
| ARCH1 import direction | Partial | `backend/tests/test_fast.py:15–71` rejects its private import and peer cycle. In-memory invalid samples allowed an application importing its own concrete infrastructure and a module importing the modules package. Resolve package exports and enforce the layer as well as peer direction. |
| ARCH2 domain isolation | Failed | The flat FastAPI negative is meaningful. The same checker accepted a nested `domain.rules` importing FastAPI, direct `datetime.now()` and `ami.shared.utcnow()` in domain code. Check subpackages and forbidden calls. |
| ARCH3 ownership | Partial | `test_fast.py:74–84` and `test_integration.py:254–274` cover migrated table names and four actual privilege denials. The write regex missed lowercase and multiline updates in isolated samples. It scans only module files and one migration. Exercise all role and column grants, scoped foreign keys and real write paths, including M7. |
| ARCH4 compatibility | Failed | `test_fast.py:87–90` checks only formatted 3000, zero and None. `test_integration.py:120–144,247–251` compares response subsets. Missing precision, timestamp, unit, prior-client and stale-version cases matter given M1 and M9. |
| ARCH5 capability exclusion | Failed | `test_integration.py:79–102` checks route paths, one job row, login text and one DB log. `test_browser.py:60–64,134–136` observes page URLs. No method inventory, worker dispatch or resolver assertion, backend egress denial or comprehensive redaction check. H4 demonstrates the gap. |
| ARCH6 invariants and recovery | Failed | `test_integration.py:168–251,342–374` meaningfully exercises rollback, retry, both sequential orderings and concurrent callers. The two-session race accepts either ordering without forcing both at a barrier. The database denial happens before connection. Add H1–H3, M1–M3, release rollback and concurrent identical command IDs with exact audit counts. |
| ARCH7 workflow coverage | Failed | `test_fast.py:93–102` collects name fragments from source files. Removing one duplicated branch or skipping a case can leave all labels present. `scripts/Check.ps1:19–22` does not gate required test outcomes. The browser restart checks displayed B and generation 1 without comparing to the database in that test. |

## 5. Verification record

**Environment.** PowerShell 7.6.9, uv 0.13.15, Python 3.14.6, Node 24.22.3, npm 11.6.2, PostgreSQL 17.12, Edge 159.0.4402.78 and Chrome 159.0.8154.108. All tests used new temporary installations, random credentials, `opening-v1`, `cash-v1` and synthetic variants. I inspected the built Edge dashboard and exercised Chrome with a separate temporary profile. Findings include concise reproduction steps because the review report is the only retained project artifact.

| Run | Command or exercise | Observed result |
| --- | --- | --- |
| S1 | `.\scripts\Setup.ps1` | Passed offline in a new copy after allowing normal local cache access. Verified the existing npm archive against the script's SHA-512 value and unpacked it before running Setup. Locked uv sync, clean npm install, strict TS build and PostgreSQL version check passed. Fresh network acquisition was unrun. |
| A0 | `.\scripts\Check.ps1 -Suite All` in restricted sandbox | Blocked by Windows restricted-token creation error 87 at PostgreSQL startup. Four passes, one failure and 13 setup errors. Excluded from product conclusions. |
| A1 | `.\scripts\Check.ps1 -Suite All` with normal process permissions | Exit 1. 18 passed, no skips, one teardown error, two pytest cache warnings, 82.72 s. |
| F1 | `.\scripts\Check.ps1 -Suite Fast` | Exit 0. Four tests passed in 0.04 s. Ruff formatting/lint, mypy, Prettier, TypeScript and Vite passed. No standalone frontend component tests or frontend lint were run. |
| I1 | `.\scripts\Check.ps1 -Suite Integration` | Exit 0. 13 passed in 65.86 s. |
| B1 | `.\scripts\Check.ps1 -Suite Browser` | Exit 0. One Edge walkthrough passed in 18.83 s. |
| A2 | `.\scripts\Check.ps1 -Suite All` | Exit 1. 18 passed, no skips, one teardown error in 73.72 s. |
| A3 | Same All command with dedicated temp directory and shutdown log observer | Exit 1. 18 passed, no skips, one teardown error in 73.71 s. Fast shutdown received 13:05:19.774 CST, shutdown checkpoint started 13:05:19.782. No completion seen before cleanup. |
| Q1 | Independent API, SQL, concurrency and time probes | Reproduced H1–H4 and M1–M2. A forced release audit failure returned 503, kept the stop and rolled back preview consumption. The same preview then succeeded after removal of the injected failure. |
| Q2 | Headless Chrome, temporary certificate and real HTTPS server | Verified known cash and units under missing marks, distinct gap times, failed stop audit shown as unknown, durable generation unchanged and Recheck recovery. No off-origin page requests observed. Reproduced M4–M5. |
| Q3 | Disposable startup and shutdown | Used synthetic prompt input, a free loopback port and programmatic graceful Uvicorn shutdown. Reinitialization refused. `Owner.ps1 pin`, `renew` and `drill` succeeded. Normal startup showed Current, B showed $500, Stop succeeded, web-only restart showed generation 1 stopped, A at $12,000 and worker Delayed. Each graceful shutdown removed the PID file. |

Times are pytest elapsed times. From F1 onward I selected a different pytest cache directory to avoid the sandbox cache permissions. No test cases were changed in the documented suites. The separate skip demonstration and in-memory fault injections were review probes only. The first Chrome probe hit the page's restriction on string evaluation in a test wait. I reran it using ordinary polling without weakening CSP. The observed failure was the fixed wait expiring before confirmed shutdown. The underlying reason the checkpoint took so long remains unverified. After confirming process exit, I removed the disposable review copy and residual synthetic cluster directories.

### Evidence quality, UX and operational limits

- **STATUS reconciliation.** `STATUS.md:8–25` describes a historical passing run. The ignored historical summary also says 18 passed. I reproduced the assertion count but no successful All exit. The T03 conflict claim is narrower than stated, T05–T07 combine distinct tests, and T08 checks a missing row more thoroughly than a contradictory one. T09 establishes the observed application surface only. The rotation assertion at `test_integration.py:82–87` compares cookie values without retrying the previous token. The interactive prompt in `test_integration.py:299–304` is stubbed.
- **Owner experience.** Clear fixture labels, an explicit no-adapter message, prominent sticky Stop, real table headers, visually distinct unknown status, informative empty and missing states and a direct Recheck are strengths. In Chrome focus moved from Cancel to Confirm release to Stop, and Escape returned focus to Review release. No full screen-reader or accessibility conformance claim is made. M4, M5 and L2 qualify the result.
- **Dependency and Git hygiene.** Both lockfiles were present. All 74 resolved npm entries had integrity metadata and 364 Python distribution URLs had hashes. npm installation disables lifecycle scripts. `scripts/Npm.ps1:2–15` verifies a new download but reuses an existing extracted CLI. The database binaries live under frontend development dependencies, so a frontend clean install can replace the running backend's tools. The README correctly warns against setup during operation. No sensitive runtime files were found in the tracked or proposed source inventory. An existing ignored `.tools/test-*/AMI/fixture-v1/` contained certificate and private-key filenames. I did not read their contents or change them. Keep ignored runtime material out of review bundles.
- **Unverified scope.** No physical second PC, Windows PowerShell 5.1, literal owner terminal entry, interactive Chrome launcher, physical Ctrl+C, abrupt loss of the full parent process, production restore, external service or account was tested. The browser test terminates a web subprocess while its test database stays available. The cold-copy case shuts down a real worker cooperatively. Neither proves recovery from a surviving orphan process. The owner walkthrough and a reviewed Git checkpoint remain pending.

## 6. Readiness for Iteration 02

The planned split between portfolio intake, market data identity and operations is feasible. Preserve the four owners and keep read-only acquisition outside a database transaction. The current code is a fixture implementation with these concrete integration constraints.

1. `backend/src/ami/workflows.py:18–39` lists every book and hardcodes paper mode. `frontend/src/main.tsx:25–62,600–610,660–668` assumes paper books. Derive authorized scope and mode from the server before introducing the synthetic observation book. Keep stop deployment-wide. A changed session or control guarantee requires reassessment as foundational.
2. `backend/migrations/001_foundation.sql:5–17` and `modules/portfolio/domain.py:3–8,25–40` assume a single snapshot, three fixture names and USD. Extend the scoped revision, product identity and coverage contracts during I02 migration. Preserve both fixture IDs, earlier evidence, cash meaning, missing marks and control generations. Verify the old client against the upgraded database.
3. `modules/operations/infrastructure.py:40–70` runs verification and claim in one transaction. The current lease handles a failed local check. It has no claimant identity or stale-publisher check. I02's staged reads need durable claims and a final lease and revision check at publication. Do not carry the current transaction across network I/O.

These changes fit [I02 lines 11–37 and 187–189](../iterations/02%20-%20Kraken%20Integration.md) if I01's safety and compatibility baseline is corrected first. Private credentials and actual observation still require their separate high-risk review.

## 7. Final disposition

**FAIL.** The mandatory stop, release, isolation and recovery guarantees failed independent checks. The combined suite also failed at shutdown. Resolve H1–H4, close the linked mandatory acceptance and architecture gaps, demonstrate clean repeated All exits and record the owner walkthrough against an identifiable revision before closing M0. Retain the existing fixture-only boundary. No remediation, commit or push was performed.
