# Iteration 01 — Application Foundation Review 2

**FAIL · M0 remains open · I02 remains in planning**

26 December 2026 · Independent architecture and QA review by Codex · Windows x64 · Synthetic installations only

## 1. Executive summary

**I01 is not ready for owner acceptance.** I verified 10 of the 16 previous findings as resolved and 6 as partially resolved. The prescribed Fast, Integration and Browser commands succeeded. Three consecutive All commands each passed all 65 required cases and exited 0. Independent tests exposed failures outside those cases.

- **Release authority returned after observed expiry.** A release rejected at its deadline succeeded after a half-second UTC rollback, with the same authenticated session, preview and command ID. It cleared the stop. An expired session also regained portfolio access.
- **A book switch can still prevent Stop.** With two real database waits on the book path, Stop timed out while the control row remained available and clear. The original stalled portfolio GET now permits Stop.
- **Inconsistent evidence still passes as verified.** Replacing a stop's audit context version with an earlier, superseded version let the worker run and release proceed. A recovery drill also approved a copy missing its sole owner account.

The ordinary walkthrough worked, including activation from B, a cold restart, the same restriction in A, cancellation, fresh confirmation and another Stop without a worker. A staged revision 1 upgrade preserved the original installation and its restrictions in the synthetic rehearsal. The findings affect local guarantees. No live financial capability, venue adapter, paid request or Discord delivery was present.

### Review basis and scope

I used [AGENTS](../../AGENTS.md), [README](../../README.md), [STATUS](../../STATUS.md), the [owner interview](../AMI%20-%20Requirements%20Interview.md), the [plan](../iterations/00%20-%20Iteration%20Plan.md), [standards](../iterations/00%20-%20Development%20Standards.md), [traceability](../iterations/00%20-%20Requirements%20Traceability.md), the [I01 specification](../iterations/01%20-%20Application%20Foundation.md) and [I02 prerequisites](../iterations/02%20-%20Kraken%20Integration.md). I checked the applicable sections of designs 00–02, 08, 11, 12, 15 and 20–27 against [Review 01](01%20-%20Application%20Foundation%20Review.md) and the [remediation claims](01%20-%20Application%20Foundation%20Remediation.md). The I01 specification sets the extent of each requirement exercised here.

HEAD was `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. Before this report the tree had seven tracked modifications and 52 untracked files, including all 47 implementation, migration, dependency, script and test files. I reviewed tracked changes, untracked sources and documents, lockfiles and the inventory of ignored tools, caches, builds and local material. I excluded private runtime contents. The 47-file SHA-256 fingerprint using the remediation report's algorithm was `B5C5520AA79F5C325404C1461AE16319179FF7DB309D3F7EBD72F6874731551D` before and after testing. The temporary suite copy matched file by file. HEAD alone cannot reproduce this build.

References below use the reviewed line numbers. `bootstrap/`, `modules/` and `workflows.py` are under `backend/src/ami/`. Test files are under `backend/tests/`. SQL 001 and 002 are under `backend/migrations/`. UI references are under `frontend/src/`. R2 numbers identify findings in section 3.

## 2. Review 01 resolution matrix

Each rating covers the reported defect and its required behavior. A passing original reproduction can coexist with a failing variant. Separate defects are identified explicitly.

| Prior finding | Resolution | Correction, regression quality and independent evidence |
| --- | --- | --- |
| H1 · Read blocks Stop | **Partially Resolved** | Short observation, unlocked GET and final context check replace the long session lock. `test_integration.py:442–475` pauses the repository and tests Stop, switch and logout. With `holding` locked in PostgreSQL, Stop committed in 41 ms before the read returned 200. A switch still holds the same session lock across book reads. See R2-02. |
| H2 · Clock revives authority | **Partially Resolved** | Session observation, issuance bounds and the release block fix the original between-request rewind. I observed 409 at +120 s, 403 after rewind, 200 for Stop and durable 401 after session expiry. `test_integration.py:478–500` keeps time constant inside each call. Later observed expiries are lost in R2-01. |
| H3 · Contradictory control verified | **Partially Resolved** | SQL 002:40–78 compares derived history with the live flag and generation. My false clear and missing stop event each gave 503 and failed recovery. Seven corruption cases at `test_integration.py:503–525` check release and worker denial. An earlier valid context and conflicting preview evidence escape that check in R2-03. |
| H4 · Inherited database routing | **Resolved** | `bootstrap/cluster.py:37–77,130–148` rejects all five routing overrides, sets both addresses, checks effective destination and verifies the admin data directory. I repeated all five denials. The server reported `127.0.0.1/32` and listened on `127.0.0.1`. Tests at 383–394 and 843–846 cover pre-connect rejection and a real wrong directory. |
| M1 · Rounded identity and special values | **Resolved** | `modules/portfolio/domain.py:13–65`, `infrastructure.py:20–43,64–92`, SQL 002:80–94 and `main.tsx:103–114` validate before display and preserve exact cents. Tests at 121–147 and 564–592 exercise replay, precision, SQL constraints and missing marks. My sub-cent, NaN and infinity imports failed. Equivalent cash and minimum positive units with a zero mark succeeded. |
| M2 · Weak restore comparison | **Partially Resolved** | The worker and drill share exact manifest and source comparisons. Tests at 595–617 inject nine alterations. I confirmed equal-equity substitutions and missing bootstrap fail. Missing restart evidence and contradictory gap times still pass. See R2-04. |
| M3 · Cleanup before confirmed shutdown | **Resolved** | `bootstrap/cluster.py:116–158` uses a pending marker, a 120-second database stop, controller status and PID checks. Tests at 413–439 exercise controller failure and marker preservation. I also simulated a successful stop command followed by still-running status. Cleanup refused and preserved the directory. All six suites released their clusters. R2-07 is a separate wait before database teardown. |
| M4 · Stale release dialog | **Partially Resolved** | `main.tsx:385–407,524–600` invalidates late tickets, changed generations and failed polls. `test_browser.py:199–257` exercises those paths and a shortened client timer. A newer verified server time beyond expiry still leaves Confirm enabled. See R2-05. |
| M5 · Clipped Stop | **Resolved** | `styles.css:546–566` provides scrollable terms and separate actions. `test_browser.py:137–149,171–198` covers focus, Escape, hit testing, keyboard and pointer activation. In my 568 × 260 Chrome view Stop occupied y=202–241, entirely visible. |
| M6 · Plaintext service secrets and runtime admin | **Resolved** | `bootstrap/secrets_store.py:14–47`, `tls.py:34–41` and `main.py:84–110` use user-scoped DPAPI, an encrypted key and the API role for startup. Tests at 397–410, 667–710 and 800–840 check files, roles and logs. I observed four protected files, encrypted PKCS#8, no admin resolution during serving and rotation of all three roles. The separate web-only dependency is R2-06. |
| M7 · Missing confirmation facts and actor scope | **Resolved** | `workflows.py:37–60,79–96`, `modules/operations/infrastructure.py:8–33` and SQL 002:17–38 retain non-bearer session, book, version, sign-in, preview times and receipt linkage. Tests at 528–552 and 753–797 deny worker impersonation, roll back a failed release audit, retry and inspect evidence after logout. Verification of damaged evidence remains under H3. Legacy facts cannot be reconstructed. |
| M8 · False assurance from gates | **Partially Resolved** | The original import, clock and multiline SQL examples now fail. Runtime grants, command races and the required-case gate materially improved. I independently skipped and deselected the mandatory import test. Both exited 1 and named it. Static checks still accept specific prohibited examples in R2-08. |
| M9 · Incomplete v1 baseline | **Resolved** | `contracts-v1.json` and tests at 660–664, 713–750 and 814–817 cover all ten method/path pairs, full examples, old and exact-ID reads, rejection and replay. I received 422 for extra preview and logout fields and retained access. `modules/portfolio/infrastructure.py:94–100` checks the sole snapshot. Historical retrieval belongs to I02. |
| L1 · Browser and trust claims | **Resolved** | `README.md:7–25` and `scripts/Open.ps1` describe a dedicated Chrome key exception. `test_browser.py:260–310` uses normal and wrong-key negative cases, expiry, renewal and the real headless launcher. I renewed a synthetic key and signed in through Chrome. The launcher assertion alone also matches the static title, so the separate interactive DOM assertions matter. |
| L2 · Time and worker history | **Resolved** | `main.tsx:115–140,730–760` exposes Central, offset, UTC and control and job times. `modules/operations/infrastructure.py:51–66` appends boundaries. Tests at 150–169, 620–629 and `test_browser.py:234–239` cover the repeated hour, a four-second restart and two gaps. I saw Current then Delayed across service runs. Recovery validation remains under M2. |
| L3 · Interrupted initialization | **Resolved** | `bootstrap/main.py:27–51` publishes only a stopped stage. `scripts/Setup.ps1:4–16` checks prerequisites. Test 632–657 interrupts early. I interrupted TLS issuance after initdb, found the preserved stage and no final home, successfully retried and verified another initialization was refused. |

## 3. New and residual findings

**3 High · 4 Medium · 1 Low.** High findings defeat a required safety or integrity guarantee. Medium findings affect recovery, availability or the owner's ability to interpret state. The Low finding limits regression assurance. The test installations had no external authority. Deliberate storage damage below used a disposable database administrator. It does not demonstrate a dashboard path to alter historical records.

### R2-01 · High · Expiry observed inside a request can be reversed

`bootstrap/runtime.py:13–25` · `modules/identity/infrastructure.py:36–65` · `bootstrap/api.py:97–109` · `modules/policy/infrastructure.py:52–78` · design 26:44–48

Only the initial `observe_time` transaction commits its observation independently. Subsequent authentication, final GET validation and policy checks sample the clock again. A refusal at a later sample leaves the earlier watermark intact. This matters even when the service positively identified the expiry.

1. Sign in, stop and obtain a preview at `2026-12-22T15:00:00Z`. Hold the deployment row in an independent transaction. Submit release at +119 s and confirm the API is waiting for the control lock in `pg_stat_activity`.
2. Advance the injected clock to +120 s and release the lock. The response was 409, “Release preview is stale. Review again.” The session still held +119 s and `release_blocked=false`.
3. Return UTC to +119.500 s. The identical command ID, preview and cookie returned 200. Generation 2 was clear.
4. In a fresh database, pause a portfolio GET on `holding` one second before eight hours. Release it at exactly eight hours. The final check returned 401. Rewind half a second and the same cookie returned a private portfolio with 200.

**Acceptance evidence needed.** Both refusals must survive rollback and repeated calls. Record the expiry or invalidation observed at the authoritative check even if the protected action rolls back. Verify fresh authentication and review restore release eligibility and that a valid session can still stop. No external time service is needed to demonstrate these cases.

### R2-02 · High · A stalled book switch can still deny Stop

`bootstrap/api.py:97–109,147–151,168–171` · `workflows.py:45–60` · `modules/identity/infrastructure.py:36–41,56–71` · `bootstrap/cluster.py:53` · design 26:38

The switch takes a session write lock before reading books and retains it through the context update, audit and response construction. Stop first needs that session row, even though it targets the deployment. Pausing `Repository.list` inside a switch gave 503 after 2.05 s. I confirmed the dependency with real PostgreSQL locks and unchanged application code.

- Hold an exclusive table lock on `book`, queue a locking read of B in another transaction, then start the same-session A → B switch. Confirm its list query is waiting. Start Stop and confirm its session wait.
- Release the table lock after approximately 1.1 s. The B row lock now delays the switch's foreign-key check. Each individual book wait can complete within two seconds. The combined session wait exceeded the configured lock timeout.
- Stop returned 503 after 2.035 s, with generation 0 still clear. Releasing B let the switch finish with 200. A fresh Stop succeeded. The database and control record were available throughout.

**Acceptance evidence needed.** Stop must commit while the unrelated book operation is paused. Retain synchronous authentication, CSRF, revocation and atomic switch evidence. Test a blocked switch as well as the already-covered GET. Extending the timeout alone would preserve the dependency.

### R2-03 · High · Contradictory authorization history passes verification

SQL 001:37–45 · SQL 002:40–78 · `modules/policy/infrastructure.py:12–20` · `bootstrap/runtime.py:28–33` · `bootstrap/recovery.py:25–31`

The history view searches for **any** earlier matching sign-in or selection. It does not establish the context current at the command's audit sequence. The receipt check also permits two different release generations to identify the same one-use preview.

- Sign in on A version 1, select B version 2, return to A version 3, stop and prepare a release. Change only the stop event's context version from 3 to 1. The same session had previously used A version 1. GET control returned 200, recovery accepted generation 1, the worker made one successful attempt and release returned 200. Changing to a nonexistent version, as the supplied test does, correctly fails.
- In a second deployment, complete two ordinary stop/release cycles. Substitute the generation 2 preview reference in the generation 4 receipt. Two releases now referenced one preview. Status still returned 200 and verification accepted the clear generation 4. Normal preview consumption rejected actual double use.

**Acceptance evidence needed.** For post-migration facts, reject contradictions against the latest applicable session event in sequence and duplicate consumption evidence. Exercise startup, status, worker, release and drill against the same damaged history. Preserve legitimate retries, rolled-back sequence gaps and the explicitly limited legacy evidence.

### R2-04 · Medium · A successful drill can leave the owner locked out or conceal broken history

`bootstrap/recovery.py:11–66` · `modules/identity/infrastructure.py:21–26` · `modules/operations/infrastructure.py:51–66` · `README.md:39–47`

The verifier checks control history, fixture identity, a job and selected pulse fields. It never checks the sole owner record or reconciles restart boundaries. After a real sign-out, I removed only `owner_account` in a synthetic installation and stopped PostgreSQL. The actual cold-copy drill returned generation 4 stopped, $12,000 and $500, and ten audit events. Sign-in with the previously valid synthetic password then returned 503. The reported comparison values alone could not identify the loss.

Separately, after a completed job, `verify` accepted deleting all worker boundaries and, in a different rollback-only transaction, a gap ending a day before its start. These are internal inconsistencies independent of backup freshness.

**Acceptance evidence needed.** Reject missing owner identity and inconsistent post-migration heartbeat evidence. Include a sign-in rehearsal against an isolated recoverable installation. A legacy copy can legitimately lack pre-migration boundary records. Continue to require an independent latest-stop comparison.

### R2-05 · Medium · A verified server time beyond expiry leaves Confirm enabled

`main.tsx:390–407,464–478,524–548,574–595` · `test_browser.py:241–257`

The UI derives a local elapsed-time deadline from the preview. Later polls compare deployment, generation, state and the local timer but ignore newer server time when determining expiry. In Chrome, I advanced only the injected server clock by 121 seconds. The footer showed verification at `19:53:14.669644Z` while the modal still offered Confirm for terms expiring at `19:53:13.669644Z`. The button was enabled. The server rejected the click as stale and generation 2 remained stopped. A fresh review then worked.

**Acceptance evidence needed.** Dismiss or disable the review as soon as a trusted response proves expiry. Keep the elapsed timer and the server's final check. Test a server jump with the actual preview unchanged.

### R2-06 · Medium · Web-only startup depends on the disabled worker's secret

`bootstrap/main.py:84–111` · `bootstrap/cluster.py:109–112` · `bootstrap/secrets_store.py:46–47` · `README.md:33`

`serve(True)` resolves `ami_worker` while constructing a process before checking whether it will start one. I observed both role resolutions during the web-only walkthrough. With only the disposable worker DPAPI file unreadable, web-only startup raised `OSError` before reaching the listener. The isolated drill still passed. Restoring just that file let startup reach the listener. Both database shutdowns were clean. This probe replaced the listener with a call recorder, leaving the real startup checks in place.

**Acceptance evidence needed.** With valid API, TLS and control state, the documented web-only path must authenticate and stop without resolving worker credentials. Continue to withhold the worker if its credentials are unavailable.

### R2-07 · Medium · Web shutdown can stall before PostgreSQL cleanup starts

`bootstrap/main.py:84–117` · `test_browser.py:40–52` · `README.md:31,49–59` · locked Uvicorn 0.58.0 `server.py:280–343`

I navigated the authenticated Chrome page to a blank page, kept Chrome open and requested graceful exit through Uvicorn's `should_exit`. The application logged a wait for connections. After 140 seconds the web thread, worker and synthetic PostgreSQL instance remained. The database shutdown timeout had not begun. The guard correctly preserved the directory. Two further isolated server probes with Chrome open also failed to exit within the observation windows. Closing Chrome first succeeded in the comparison run and both full walkthrough shutdowns.

The harness used programmatic shutdown in a thread. Windows logged connection resets. I did not establish the underlying cause or reproduce a physical console interrupt. The packaged browser test terminates its web process, so its passing result cannot establish graceful exit. Follow the documented browser-first sequence. Verify bounded graceful shutdown and operator recovery with a connected or recently disconnected browser before relying on other sequences. This is separate from the resolved M3 database deletion fault.

### R2-08 · Low · Some prohibited layer and ownership examples still pass Fast

`test_fast.py:13–73,100–138,150–211` · designs 25:24–38 and 27:75–90

I fed isolated strings to the actual checkers without executing the samples. The own-application infrastructure import, nested FastAPI import and multiline foreign update failed correctly. A presentation module importing its own concrete repository, a domain calling built-in `open` and a two-table `TRUNCATE job, control` in operations were accepted. The SQL matcher examines only the first target. The real roles lack truncate privileges and I found no such writes in the application. These examples qualify the enforcement claim. Cover the concrete omissions with small negative samples and continue reviewing grants and wiring. A general SQL parser is unnecessary for this fixture.

## 4. Architecture and requirements compliance

**Partially compliant with the foundational C / High assessment.** The actual scope matches the four planned owners, web client, worker, one PostgreSQL database, explicit SQL migrations and local effects. Identity owns session lifetime, portfolio owns the exact fixtures, policy owns deployment state, and operations owns receipts, job history and audit. I found no direct peer implementation import, module cycle, cross-owner repository write or speculative transport. Bootstrap composes the adapters. The stop update, receipt and audit share one transaction, as do preview consumption and release. Review 2 changed no runtime boundary or migration.

| Architecture check | Assessment |
| --- | --- |
| ARCH1–ARCH2 · Dependencies and domain isolation | Current paths follow the public dependency graph. The invalid private import, cycle and nested framework probes work. R2-08 limits future enforcement. |
| ARCH3 · Ownership | Both migrations identify owners. Migrated inventories, role and column privileges, cross-book foreign keys and actual denial tests passed. The view and revocation cascade are explicit database dependencies. A shared API role still relies on application boundaries. |
| ARCH4 · Compatibility | The full v1 exchanges, previous subsets, scoped IDs, nulls, replays and errors passed. The minimum quantity `0.00000001` projects as `1E-8`, numerically exact. No general projection-to-import round trip is promised. |
| ARCH5 · Capabilities | The ten API method/path pairs, one static mount, single claimed job and fixture-only secret resolver match I01. Unknown work was ignored. Browser and Python observations support local-only operation within their measured scope. R2-06 limits least privilege. |
| ARCH6 · Invariants and recovery | Ordered stop/release tests, identical command races, audit faults and a disconnect between control write and receipt all passed. R2-01–04 defeat full acceptance. |
| ARCH7 · Required evidence | The runner compared actual outcomes with the inventory and my negative probes failed as intended. Matching case IDs cannot establish coverage inside each body. My independent probes found missing branches. |

**Complexity and coupling.** The protocols, direct workflows and two migrations are proportionate for the demonstration. The principal risk is duplicated authority logic. The operations view repeats the two- and ten-minute bounds from `modules/policy/domain.py:6–12`. A later policy change must preserve the historical rule applicable to old receipts. The view also checks all history on each control read, worker tick and command. I have no measured large-history failure. Treat performance as a measurement question. `Dashboard` combines polling, context, commands and modal lifetime in `main.tsx:361–790`. The expiry inconsistency warrants a focused test of those decisions. I see no present need for a generic event bus, service split or additional persistence framework.

### I01 acceptance cases

Results apply to [I01 sections 3–6](../iterations/01%20-%20Application%20Foundation.md#5-acceptance-cases) only. Failed ratings include required guarantees from the application contract alongside the literal walkthrough. The synthetic result does not close the full design 21 requirement.

| Case and requirement IDs | Result | Evidence and limits |
| --- | --- | --- |
| T01 · OP-01, AU-04 | Passed locally | Fresh TLS sign-in, listener socket bound to loopback, host and origin rejection, anonymous denials and negative certificate checks. A physical second-machine attempt is unrun. |
| T02 · AU-04, UX-02 | **Failed** | Rotation, old-cookie replay denial, logout and CSRF checks passed. R2-01 recovered a private read and release after observed expiry. |
| T03 · PF-01, UX-01, OP-02 | Passed | A retained one snapshot, three $3,000 lines, $3,000 cash, zero debt and commitments and $12,000 equity at 09:00 CST. The missing-mark example retained units and cash with null value and equity and a reason. |
| T04 · MD-08, UX-03 | Passed | Held A response could not replace B's $500. Mismatched book and snapshot IDs failed. Switching back preserved the snapshot. R2-02 concerns Stop availability during switching. |
| T05 · RK-05, OP-03, OP-05 | **Failed** | Nominal worker outage and durable cross-book Stop passed. Same-session contention prevented activation and web-only startup required a worker secret. R2-02 and R2-06. |
| T06 · RK-05, AU-04, UX-03 | **Failed** | Lost response displayed unknown. Original receipt replay, ID conflict and both forced orderings passed. R2-01 cleared with expired terms and R2-05 displayed a known-expired review. |
| T07 · OP-01, OP-02, RK-05 | Passed for specified faults | Repeated Central hour, distinct UTC instants, worker gap, disconnect rollback, no false acknowledgement and subsequent retry passed. R2-01 addresses a separate UTC reversal. |
| T08 · OP-01, UX-03, RK-05 | **Failed** | Complete cold copy, preserved stop and missing-row denial passed. R2-03 and R2-04 accepted contradictory or incomplete copies. |
| T09 · PF-02, OP-03, OP-05 | Passed in observed scope | No submission route, external application request, embedded private key or exposed synthetic password identified. Browser request monitoring and Python socket guards do not measure every native process. |

**Work items.** I01.1 has a reproducible offline setup with a local script-policy prerequisite. I01.2 has working migration and rollback tests with the integrity limits above. I01.3 and I01.5 fail mandatory authority and availability checks. I01.4 passes the fixture projection contract. I01.6 has working heartbeat, job retry and cold restoration with open recovery and exit issues. I01.7 remains incomplete pending correction, verification, owner demonstration and a reviewed checkpoint.

## 5. Execution record

**Environment.** Windows x64, Windows PowerShell 5.1 and PowerShell 7.6.9, uv 0.13.15, Python 3.14.6, Node 24.22.3, npm 11.6.2, PostgreSQL 17.12, Chrome 159.0.8154.113 and Edge 159.0.4402.78. All database and browser profiles were disposable. Independent timing tests moved only injected clocks.

I copied the 47 files to a new temporary tree and verified the bundled npm archive against the SHA-512 in `scripts/Npm.ps1` before unpacking it there. The initial Windows PowerShell launch refused local scripts before setup began. I used process-only `-ExecutionPolicy RemoteSigned` with `-NoProfile` and normal local process permissions. No persistent policy changed. With uv and npm offline, `.\scripts\Setup.ps1` completed under Windows PowerShell 5.1 with both locks, frontend build and the PostgreSQL version check. No owner initialization command ran. The npm lock contained 74 resolved entries with integrity metadata and the uv lock contained 364 hashed distribution URLs.

The six commands ran serially in fresh shells with distinct TEMP and TMP directories. Each used `-File .\scripts\Check.ps1 -Suite <suite>`. Times are seconds. The last three rows were consecutive, with identical source and required inventory. Additional diagnostic probes used a separate copy, ports and directories.

| Suite | Shell | Passed / required | Skipped | Pytest | Whole command | Exit | Surviving suite PostgreSQL processes / AMI directories |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fast | 7.6.9 | 15 / 15 | 0 | 0.13 | 18.87 | 0 | 0 / 0 |
| Integration | 7.6.9 | 47 / 47 | 0 | 98.38 | 103.42 | 0 | 0 / 0 |
| Browser | 7.6.9 | 3 / 3 | 0 | 40.33 | 50.44 | 0 | 0 / 0 |
| All 1 | 5.1 | 65 / 65 | 0 | 114.38 | 120.19 | 0 | 0 / 0 |
| All 2 | 7.6.9 | 65 / 65 | 0 | 111.65 | 118.00 | 0 | 0 / 0 |
| All 3 | 7.6.9 | 65 / 65 | 0 | 107.54 | 113.33 | 0 | 0 / 0 |

**Process and resource checks.** I waited for each shell's exit, monitored PostgreSQL processes by the suite binary path and inventoried each temporary directory. No suite retained a cluster, postmaster PID, pending marker, protected secret, AMI browser profile or Playwright profile. The directories did contain ordinary Node compile caches. Browser and All also left a small debug log and a Chrome scratch directory. These were removed with the temporary workspace.

In the separate R2-07 stalled run, I verified the test-only process tree and database path, ended the hung synthetic worker and harness, then used the bundled `pg_ctl` fast stop. Status returned 3, the PID file was absent and the log confirmed shutdown. I archived the synthetic marker and ran the drill. It returned stopped generation 1, six events and both exact balances. I verified zero remaining review processes and removed the isolated review workspace. No database lock files were deleted to force recovery.

**Test quality.** I compared each run's passed node IDs with `required.txt` and found zero differences, skips, expected failures or unexpected passes. In separate negative Fast probes with `AMI_CHECK_SUITE=Fast`, deselecting and forcibly skipping `test_ARCH1_ARCH2` each named the missing case and exited 1. The latter produced 14 passes and one intentional skip. These probes are outside the six commands. Ruff format and lint, mypy, Prettier, TypeScript and Vite passed in Fast and All. There is no separate frontend component test or frontend linter in the command. The browser restart test checks persisted state but kills a web subprocess while PostgreSQL stays up. The independent service walkthrough exercised real database shutdown and restart, using synthetic prompt input, a loopback test port and programmatic Uvicorn shutdown.

**Migration and preservation.** I built a separate revision 1 installation from SQL 001 with two books, a completed job, three generations (stop, release, stop), an active session and an outstanding preview. The real `stage_upgrade` path retained the control, receipts, historical audit columns, account verifier, snapshots, holdings, books, job and pulse. It set `legacy_through=3`, revoked all sessions and previews, and rotated all three role passwords. Migration rerun preserved the retained rows. The original password worked on the upgraded copy, a new Stop reached generation 4 and the drill confirmed it. Relative paths and content hashes for all 1,024 original files matched before and after. This was constructed legacy evidence, with no access to an owner installation.

## 6. Limits, owner acceptance and I02 readiness

**Remaining limits.** No fresh network acquisition, physical second PC, actual owner terminal entry, physical Ctrl+C, interactive dedicated owner profile, cross-user DPAPI recovery, production restore, exhaustive accessibility assessment or system-wide packet capture was performed. A consistent older copy cannot establish the latest stop. This iteration has no live sender to race. Real account coverage, the I02 observation adapter, I12 sender ordering and production recovery objectives fall outside I01.

**Required owner checks after independent retest.** Use a designated isolated fixture and an identifiable reviewed build. Preserve any existing installation offline. Never reseed or clear an installation to make a demonstration pass.

1. Confirm trusted loopback HTTPS in the dedicated Chrome profile, sign-in, fixture and no-submission labels, and denial from another machine. Match A's three holdings, timestamp and totals, then B's $500.
2. Activate from B, switch to A and confirm the same deployment and generation after documented shutdown and restart. Verify web-only Stop with delayed heartbeat and direct keyboard and pointer access inside review.
3. Demonstrate a lost reply, unknown status, persisted result and identical retry. Verify a newer stop invalidates a review. Cancel once, confirm a fresh review and verify that only the manual restriction clears. Sign out and verify stale access is denied.
4. Compare a stopped isolated restore with independent deployment, generation, restriction, balance, audit and worker records. Check sign-in on the verified test copy. Keep services offline if freshness is uncertain. Record the walkthrough, residual issues and reviewed revision in the normal handoff records.

**I02 remains in planning.** Authentication, authority, stop availability and recovery are prerequisites. Preserve the four owners, v1 caller and two fixture identities. The single-snapshot reader, all-books paper context and local one-job transaction are sufficient for I01. Exact historical revisions, authorized observation scope and bounded staged acquisition with publication checks belong to I02. Keep external reads outside database locks. A change in authority or stop semantics requires renewed foundational assessment.

**Final disposition — FAIL.** Correct and independently retest the blocking paths, repeat the prescribed suites including three clean All exits, and complete the owner checks before closing M0. This review adds only this report. Both previous reports, implementation, iteration record, status and traceability remain unchanged. No remediation, commit, push or publication was performed.
