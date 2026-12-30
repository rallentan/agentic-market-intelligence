# Iteration 01 — Application Foundation Remediation 2

26 December 2026 · Codex implementation session · Synthetic Windows fixtures · M0 open

## 1. Root-cause analysis before implementation

The [independent second review](01%20-%20Application%20Foundation%20Review%202.md) failed. The [iteration concurrency assessment](../iterations/01%20-%20Application%20Foundation.md#second-remediation--pre-implementation-assessment--26-december-2026) records shared resources, permitted ordering, failure outcomes and rollback. These decisions follow [Design 28](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md). No I02 capability or owner access is needed.

| Finding | Invariant and affected paths | Cause and earlier coverage gap | Planned correction and adjacent risks |
| --- | --- | --- | --- |
| R2-01 · High | A session or reviewed authority observed expired stays invalid. Includes sign-in, both GET checks, navigation, sign-out, Stop, review, release and receipt replay. | Only request entry persisted time. Later checks could fail inside a transaction that discarded the observation. The old clock stayed fixed for each request. | Share a credential guard and isolate business writes with a savepoint. Recheck after waits. Commit security observations before translating refusals. Test audit rollback, late read expiry, preview waits and a mid-request reversal. |
| R2-02 · High | Stop remains independent of navigation while logout and rotation remain authoritative. Applies to login, catalog, query, switch, selection audit and control commands. | GET released its session lock, but mutations still waited under it for catalog access, FK validation and response reads. Tests stalled only GET. | Prepare book dependencies before the short authenticated write. Reuse prepared results. Serialize version checks and revocation at publication. Exercise each wait separately and each logout ordering. |
| R2-03 · High | Every verified generation must have a possible authorization history. Applies to migration, startup, worker, status, preview, Stop, release, replay and drill. | The shared view accepted any earlier matching context. A one-use delete did not constrain historical receipt references. Tests corrupted a version to one that never existed. | Strengthen the existing shared view and uniqueness constraint. Test superseded but valid contexts, closed sessions, duplicate evidence, legacy limits and legitimate retry. |
| R2-04 · Medium | A recovery candidate must preserve a usable owner identity and internally consistent worker history. Includes fresh install, both upgrade sources, job success, retry and cold drill. | Checks compared balances, control and selected job fields but ignored the owner and restart log. The old tests omitted missing boundaries, reversed gaps and access after restore. | Validate verifier shape and worker chronology on the isolated copy. Preserve explicit legacy limits. Rehearse restored login with a known synthetic password. |
| R2-05 · Medium | Either trusted server time or elapsed browser time can end a review. Includes health, status, delayed preview delivery and the final click. | The timer used only the initial response. The browser test shortened that response and never advanced later server observations. | Share deadline handling for pending and visible reviews. Check equality, delayed responses and recovery with fresh terms. |
| R2-06 · Medium | Web-only mode must not touch worker credentials, including fallback after inconsistent evidence. | Bootstrap constructed the worker unconditionally. Process tests always provisioned both secrets. | Resolve credentials only inside the worker branch. Test both explicit and automatic web-only paths. |
| R2-07 · Medium | Browser connections must not prevent shutdown from reaching the worker and PostgreSQL. | Uvicorn had no configured graceful deadline. Its wait includes the listener closing after protocol and task counters reach zero. Prior browser tests killed the process and the earlier correction only guarded PostgreSQL. | Bound web draining and stop worker admission on shutdown. Exercise a pending TLS connection and real open and disconnected pages. Preserve uncertain clusters. |
| R2-08 · Low | Domain code must remain pure, presentation cannot import concrete storage, and every write target needs the correct owner. | The AST allowlist omitted built-ins and the presentation direction. The SQL matcher consumed only one truncate target. Earlier negative examples used different layers or single targets. | Extend the focused checks and include aliases, nesting, quoted names, qualifiers and allowed controls. Avoid adding a parser dependency. |

## 2. Reproduction and corrections

The initial assessment above preceded the regression changes. The following is implementation evidence for independent review. Paths below are relative to [backend/src/ami](../../backend/src/ami/) unless specified. Full test names and variants are in the [mandatory inventory](../../backend/tests/required.txt).

**Before correction.** From `backend`, `python -m pytest -p no:cacheprovider --tb=short -q tests/test_integration.py tests/test_fast.py -k R2` produced 27 failures and two passes in 50.76 s. Both sign-out ordering controls already passed. Running `tests/test_browser.py -k R2` produced four failures in 46.24 s. One delayed-response case had an observation error. After fixing the test to read a clone of the unaltered response in the page, `-k R2_05` failed in both browsers in 18.03 s on the stale dialog itself. The revision 2 upgrade rehearsal is positive compatibility evidence. Four further cases from self-review ran before the final follow-up changes, with two failures and two passes. The individual outcomes follow.

### Group 1 · Stop and time

**R2-01 · High · Resolved in local testing.** `test_R2_01_expiry_while_waiting` uses an independent database connection, observed lock waits and a controlled clock. Previously, waiting on control, preview and audit produced respective response pairs 409/200, 503/200 and 200/200 across expiry and rewind. The late private read gave 401/200. `test_R2_01_reversal_inside_command` also allowed later use. During self-review `test_R2_01_login_deadline` returned 200 after issuance had expired.

[Runtime](../../backend/src/ami/bootstrap/runtime.py) holds the session outside the business savepoint. Identity tracks the highest observed time, loss of release authority and session expiry. Policy and operations sample the same guarded clock. Policy checks reviewed terms after consumption waits and before publication. Refusals roll back tentative effects, persist security observations and then propagate. Reads use two short checks. Issuance, rotation and its audit succeed or fail together. At the same barriers release now gives 409/403, the private read 401/401 and late issuance 401 without a cookie or sign-in record. No rejected release changes the stopped generation or adds a receipt. A valid session can still stop. Fresh sign-in and review restore release eligibility. These guarantees cover observed times with a functioning store. They cannot detect an unobserved reversal or guarantee persistence after storage loss. Treat uncertain outcomes as unknown and recheck durable evidence.

**R2-02 · High · Resolved in local testing.** `test_R2_02_blocked_switch` originally saw Stop fail with 503 during catalog work or succeed only once the blocked switch had already ended. Portfolio prepares the catalog and protects the selected key before the final session lock. [Migration 003](../../backend/migrations/003_consistency.sql) confines the key check to one fixed relation with restricted execution. No book write grant was added. Bootstrap repeats the identity check. [Workflows](../../backend/src/ami/workflows.py) conditionally publish the version and selection audit using prepared choices. Stop commits generation 1 while each switch remains blocked. `test_R2_02_logout_order` exercises both winners. `test_R2_02_stale_selection` already passed during follow-up testing and confirms a late switch loses to logout or another selection without leaving false audit evidence. Stop still needs its own valid session, database and audit capacity. No database timeout was increased.

### Group 2 · History and recovery

**R2-03 · High · Resolved in local testing.** `test_R2_03_history` previously returned successful status on all three contradictions. `test_R2_03_unique_preview` found no independent uniqueness barrier. Migration 003 checks each event against its predecessor in session sequence, including unit context advances, closure, identity and time bounds. It enforces one receipt per consumed preview and checks that count even if the index is unavailable. Generation order tolerates audit sequence gaps after rollback. Startup, policy status and commands, tick and recovery share the view. The obsolete A context after A → B → A, closure and duplicate consumption now produce unknown status, rejected review and release, zero job attempts and a failed verifier. Identical retries still return a single receipt. The original T06, T07 and M7 cases cover retries and interrupted writes. Pre-revision-2 receipts remain limited to their recorded generation prefix. Consistency checks cannot authenticate a complete replacement history.

**R2-04 · Medium · Resolved in local testing.** All seven `test_R2_04_recovery` changes initially passed verification. [Recovery](../../backend/src/ami/bootstrap/recovery.py) now calls identity to verify a single structurally valid owner record and operations to reconcile job, outcome, lease, heartbeat, boundary count, starts and gaps. Missing owner, invalid verifier, absent history, reversed gap, inconsistent restart, missing middle boundary and future observation all fail. `test_R2_04_first_heartbeat_race` initially found two incompatible starts. Locking the existing job before the pulse orders even the first two ticks. The result has one job attempt and two linked starts.

`test_R2_04_revision_two_upgrade` stages a populated stopped installation, compares every original file by digest, checks retained generation 1 and cleared transient authority, resumes the worker and signs in with the synthetic password. Stop reaches generation 2. Removing the owner then fails a real cold drill. `test_ARCH3_legacy_upgrade` retains revision 1 snapshots and a previously stopped generation. The [runbook](../../README.md#data-and-recovery) describes rollback. Revision 1 can supply a legacy pulse directly. A revision 2 pulse with no boundary cannot distinguish an inherited observation from missing records and requires offline reconciliation. A migration cannot recover previously lost history. A structural check cannot prove password possession or backup freshness.

### Group 3 · Dashboard and service independence

**R2-05 · Medium · Resolved in local testing.** `test_R2_05_server_expiry` originally counted one dialog instead of zero. [Dashboard](../../frontend/src/main.tsx) tracks the greatest trusted status or health instant for the session alongside elapsed browser time. It checks on response, display and confirmation. Chrome advances 121 seconds while visible. Edge advances exactly 120 seconds during delayed delivery. Both leave generation 1 stopped, dismiss or discard the actual review and allow a fresh confirmation to reach generation 2. Local elapsed expiry and failed polls retain earlier coverage. A suspended browser may update only when execution resumes. Server checks remain authoritative.

**R2-06 · Medium · Resolved in local testing.** Both `test_R2_06_worker_secret` variants failed before the listener. [Startup](../../backend/src/ami/bootstrap/main.py) now constructs a worker only after admission. The test injects a listener exercising real sign-in and Stop. Explicit web-only succeeds. Uncertain history still withholds the worker and returns unknown for Stop. Normal worker operation continues to require its own working configuration.

### Group 4 · Shutdown and architecture

**R2-07 · Medium · Resolved in local testing.** Both `test_R2_07_drain` subprocesses originally remained alive at the ten-second assertion. Startup signals the worker as shutdown begins and sets a four-second web drain budget. Worker join and confirmed database exit remain separate. Chrome and Edge each exercise a connected page and a second launch on the same port after navigation away. A deliberately incomplete connection remains open through exit. Each server must exit zero before closing the browser. This test isolates web exit with a fixture-managed database.

A separate disposable end-to-end rehearsal used `serve` with an actual worker, Chrome, a committed stop, shutdown and a successful cold drill. A second run with inconsistent control history used Edge, withheld the worker and rejected status and drill. Time from graceful request through database exit was 4.33 s and 4.34 s respectively. Both cleared process and shutdown markers and the disposable directory. The deliberately stalled connections produced drain timeout messages and Windows logged a connection reset. No active task cancellation was reported. Programmatic shutdown does not establish physical Ctrl+C behavior. A forced exit still requires the documented recovery checks.

**R2-08 · Low · Resolved in local testing.** [Fast](../../backend/tests/test_fast.py) originally accepted four forbidden layer or built-in examples and two foreign table lists. It also misread a permitted qualified form. `test_R2_08_layers` and `test_R2_08_ownership` now exercise relative and nested imports, direct and aliased file access, and every target in a literal multi-table statement including quoted and qualified names. Permitted controls still pass. These are focused checks for the repository conventions. Dynamic SQL and arbitrary Python still need human review and runtime permissions.

## 3. Reassessment of original partial findings

| Original | Implementation assessment | Evidence retained and extended |
| --- | --- | --- |
| H1 | Resolved locally | Earlier blocked reads plus R2-02 selection waits, stale publication and both logout orders |
| H2 | Resolved locally | Existing clock checks plus R2-01 rollback, late reads, login and reversal |
| H3 | Resolved locally | Existing corruption and replay checks plus R2-03 superseded contexts, closure and one consumption |
| M2 | Resolved locally | Exact manifest comparisons plus R2-04 owner and worker checks, upgrade and restored access |
| M4 | Resolved locally | Earlier stale responses and elapsed timer plus R2-05 current and delayed server expiry |
| M8 | Resolved for reported examples | Required-case and effective grant checks plus R2-08 negative and positive examples |

The same four module owners and v1 HTTP exchanges remain. Design 28 is applied without a new coordination service, dependency or change in transaction isolation. The prepared key check permits retaining a single session row. The stable job row supplies the guard before a pulse exists. Both choices keep synchronization within existing PostgreSQL transactions. SQL 001 and 002 and all three earlier reports retain their original file digests.

## 4. Verification record

**Build.** Uncommitted Windows working tree based on `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. The 48 tracked and nonignored untracked files under `backend`, `frontend` and `scripts` match the isolated suite copy byte for byte. Inventory SHA-256 is `7194DB3845A81FB7F127C3503A3C5A90AED3D9C5DC1FE6A76660228FB8783D53`. Sort repository-relative paths with PowerShell `Sort-Object`, prefix each with its lowercase file SHA-256 and two spaces, use forward slashes and join UTF-8 lines with LF and no trailing newline. Documentation is outside that fingerprint.

**Environment and method.** Windows PowerShell 5.1 and PowerShell 7.6.9, Python 3.14.6, PostgreSQL 17.12, Chrome and Edge. Windows PowerShell ran `.\scripts\Setup.ps1` offline in a separate temporary source copy using locked dependencies and the checked local npm archive. No owner initialization. Test runs used Windows process permissions for disposable local clusters and browser profiles. A separate temporary root per scripted suite allowed inspection after process exit.

**Targeted retests.** Integration subsets for timing, Stop and history passed 32 cases in 51.94 s. Recovery and upgrade subsets passed 20 in 64.70 s. The four follow-up cases improved from two failures and two passes to four passes in 9.41 s. The earlier standalone runs precede those final four additions. All runs below include them.

**Inventory.** The first 65 lines of `backend/tests/required.txt` reproduce the original SHA-256 `60CE6F7796B22FFB1865DA8A35B33FF088167A46181079CED4A4696FEC7D43D9` with terminal LF. The 38 additions bring the total to 22 Fast, 74 Integration and 7 Browser. Separate deliberate omission and skip probes on `test_ARCH1_ARCH2` each returned exit 1 and identified the missing evidence. Neither probe changed source. The combined checks include lint, format, type checks, a production frontend build, required test outcomes and teardown.

Each row uses `.\scripts\Check.ps1 -Suite` with the listed selection. Times are seconds. The outer process time includes startup and exit.

| Selection | Shell | Passed | Pytest | Outer | Exit | Remaining test PostgreSQL / AMI resources |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Fast | Windows PowerShell 5.1 | 22 | 0.13 | 14.96 | 0 | 0 / 0 |
| Browser | PowerShell 7 | 7 | 80.51 | 85.78 | 0 | 0 / 0 |
| Integration | PowerShell 7 | 70 | 135.71 | 141.01 | 0 | 0 / 0 |
| All 1 | Windows PowerShell 5.1 | 103 | 230.61 | 237.52 | 0 | 0 / 0 |
| All 2 | PowerShell 7 | 103 | 230.93 | 239.03 | 0 | 0 / 0 |
| All 3 | PowerShell 7 | 103 | 219.35 | 226.78 | 0 | 0 / 0 |

All three consecutive runs matched every required test name, including the original 65. None skipped or failed. After each process exited, monitoring found no remaining PostgreSQL processes from the test copy, temporary clusters, pending markers, keys or browser profiles. Ordinary tool caches and logs were checked separately.

## 5. Handoff

All eight findings have local implementation evidence. Independent review remains required. M0 stays open. Preserve existing installations offline. After independent verification, follow the [owner checks](01%20-%20Application%20Foundation%20Review%202.md#6-limits-owner-acceptance-and-i02-readiness) on a designated fixture, including physical shutdown, second-machine isolation, Stop through restart and a separately verified restore. No owner profile, real account, network installation, production recovery or live sender was exercised. I02 remains planned. No commit or push.
