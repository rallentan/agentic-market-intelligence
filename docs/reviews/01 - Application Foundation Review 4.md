# Iteration 01 — Application Foundation · Independent Review 04

28 December 2026 · Reviewer — Codex, independent architecture and QA review · [I01 specification 0.7](../iterations/01%20-%20Application%20Foundation.md) · [Remediation 03](01%20-%20Application%20Foundation%20Remediation%203.md)

## 1. Executive summary

**FAIL. Keep M0 open and defer I02 implementation.** The most urgent problem is visible to the owner. Chrome and Edge both continued to say **Automation stopped** after the service reported that the manual stop was clear. One window could display conflicting answers even after a successful refresh. Separately, the recovery drill accepted a synthetic history in which the installation was initialized after its stop and release.

The documented suites passed, including **three consecutive All runs with 152 cases each**. The new tests exercise the original Review 03 failure cases. Independent checks established **two High, four Medium and one Low** findings beyond that inventory. No Critical finding was established. I observed no unauthorized financial action, spontaneous loss of a stop, or duplicate effect from an identical retry. The application remains a local fixture with no order path.

**Decision basis.** I01 lines 5, 181–205 and 219–233 require trustworthy feedback, consistent recovery evidence and a passing result for each applicable branch. The observed failures have priority over the automated count. A separate owner walkthrough and the other outstanding acceptance steps remain pending.

### Candidate and scope

- Base commit `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. All 49 implementation, script, manifest, lock, migration and test files under `backend`, `frontend` and `scripts` were untracked. Their combined SHA-256 was `FDB786FB10DA3CAFEEF35AC3B913807EFA8A8FB4A4173AE7097751D5F4CBF1C5`, using [the recorded inventory procedure](01%20-%20Application%20Foundation%20Remediation%203.md#2-build-and-baseline). The isolated copy matched. The base commit alone cannot reproduce this candidate.
- Reviewed the contributor guide, runbook, status, interview, designs 00–02 and 21–28, all five iteration documents, relevant sections of designs 11, 12, 15 and 20, the previous findings and the actual code, contracts, test assertions, migrations, setup and runtime scripts. Owner decisions and the limited I01 scope govern the assessment.
- Used a fresh temporary source copy, disposable loopback PostgreSQL clusters, controlled clocks, synthetic records and temporary browser profiles. Separate probes ran outside the project files. I made no use of any owner installation, account, real credential or external integration. I did not edit implementation files, commit or publish changes. This report is the only project change.

## 2. Findings

Severity reflects consequences for the current local demonstration. High findings compromise the owner’s ability to trust a core control. Medium findings affect data accuracy, recovery or required regression checks. The Low finding affects maintainability. The recovery fault injections below describe intentionally inconsistent test data.

### R4-01 · High · The dashboard presents mutually exclusive stop states

`frontend/src/main.tsx:436–459,527–555,618–621,721–752,779–793` · `backend/src/ami/modules/policy/infrastructure.py:39–46` · `backend/tests/test_browser.py:207–247,527–574` · Design 12 lines 80–108.

**Observed.** A browser displayed stopped generation 1. A second synthetic owner client completed a valid release. Before the next poll, the first browser requested a review. The server refused with HTTP 409 and reported clear. The browser simultaneously displayed “Automation stopped”, “Generation 1”, “Review release” and “Manual stop is clear”. Durable state was clear at generation 2. Both Chrome and Edge reproduced this. In Edge, a new Stop and a successful refresh advanced the strip to generation 3 while the old clear message remained. Separately, when preview verification returned 503, both browsers retained the stopped strip and review button beside “Stop status unknown”.

**Cause and consequence.** A failed status poll invalidates the strip. A failed preview only dismisses the dialog and sets a general error. Successful status reads do not retire obsolete control errors. The owner cannot tell which state is authoritative. The server refused the obsolete review correctly.

**Recommended correction.** Invalidate the displayed state immediately on a contradictory or unverifiable review result, suppress release and recheck the persisted generation. Tie control feedback to the relevant request and retire it on a superseding verified result. Preserve direct Stop and unrelated portfolio errors. Test all three transitions with the poll held, then resumed, in both browsers.

### R4-02 · High · Recovery accepts an impossible control history

`backend/src/ami/bootstrap/migrate.py:12–24` · `backend/migrations/004_history.sql:11–69` · `backend/src/ami/bootstrap/recovery.py:27–40` · `backend/src/ami/bootstrap/runtime.py:134–136,157–162` · `backend/tests/test_integration.py:975–997,1563–1614` · I01 lines 158, 197 and 216.

**Observed.** An intact fixture had five ordered events, bootstrap, sign-in, worker verification, Stop and release. The drill reported clear generation 2, five audit entries and the correct balances. On an isolated copy I preserved all five events and their times but moved bootstrap to the last sequence position. The stopped-copy drill reported the same successful result. Status returned HTTP 200 and a worker tick advanced the pulse. Missing bootstrap was correctly refused and an unused sequence number was correctly accepted. In a separate rollback-only check, a consistent modern session history referencing a book absent from both fixed fixtures also passed recovery.

**Cause and consequence.** The shared view checks the existence, count and deployment of bootstrap without requiring it to precede the events it made possible. It compares book references within a session. The drill verifies the two opening identities separately without reconciling modern audit references to them. Counts, balances and generation can therefore agree while the evidence cannot describe this installation. This is an internal contradiction that a drill can detect without an external freshness record.

**Recommended correction.** Require bootstrap to precede dependent audit entries by sequence in the shared check. Permit gaps and tied wall times. During isolated recovery, reconcile recorded modern book references against retained identities, respecting legacy limits. Keep catalog access off the Stop path. Test the ordering through status, commands, replay, startup, worker admission and the cold drill, alongside a valid gapped sequence.

### R4-03 · Medium · A clock adjustment can make a stalled worker look current

`backend/src/ami/modules/identity/infrastructure.py:93–117` · `backend/src/ami/bootstrap/runtime.py:74–95,106–136` · `backend/src/ami/modules/operations/infrastructure.py:11–19,59–65` · `backend/tests/test_integration.py:1421–1471,1721–1733` · Design 28 lines 59–66.

**Observed.** With two signed-in clients and the same pulse at 15:05 UTC, I moved the injected clock back to 15:01. The worker rejected its next tick. One view kept reporting 15:05 and Current. The other correctly reported 15:01 and Delayed. The disagreement persisted at 15:03 without a new heartbeat. A Stop then committed at 15:03. The first client’s subsequent status read showed verification at 15:05. Both reported Delayed at 15:05:15.

**Cause and consequence.** Reads reuse the greatest time seen by each session as the actual observation time. This can freeze apparent heartbeat age at zero and put verification in the future. The durable time used for deadline protection remains necessary.

**Recommended correction.** Retain the monotonic deadline record and expose the actual final guarded observation or explicit clock uncertainty to the health and status projections. Avoid a second independent clock sample. Test two views across rewind, catch-up and the 15-second boundary. Preserve all deadline, refusal and Stop checks.

### R4-04 · Medium · A missing holding can silently reduce displayed equity

`backend/src/ami/modules/portfolio/infrastructure.py:66–112` · `backend/src/ami/modules/portfolio/domain.py:32–66` · `backend/src/ami/modules/operations/infrastructure.py:80–96` · `backend/tests/test_integration.py:120–147,1067–1090` · I01 lines 116–138.

**Observed.** In a disposable fixture after the opening job had succeeded, I modeled loss of the ETF row across a restart. The drill correctly refused the incomplete fixture. In a separate probe of the API and worker tick on that reopened test cluster, the API returned HTTP 200, two lines, $9,000 equity, no missing-data reason and a Current worker. The original was $12,000. Stop was still usable. Ordinary runtime roles cannot remove holdings.

**Cause and consequence.** The arithmetic detects a missing mark on a returned row. It assumes the result set includes all expected instruments. The verification job correctly avoids repeating completed work, so later reads can present an incomplete immutable version as complete. This is a data-quality gap under simulated storage damage. The specified null-mark case passes.

**Recommended correction.** Have Portfolio check completeness for known fixture versions before presenting a verified total, using the existing fixture definitions. Preserve known facts and explain the gap. Keep controls independent and do not rerun a completed job just to validate a read. Cover a lost line after success, a null mark and the legitimate cash-only book.

### R4-05 · Medium · The drill accepts more worker attempts than the lease permits

`backend/src/ami/modules/operations/infrastructure.py:3–4,53–101,104–145,148–197` · `backend/tests/test_integration.py:819–831,1668–1718` · Design 11 lines 150–162.

**Observed.** A first failed attempt at 15:00:00 on a fresh fixture left a lease until 15:00:30. With first and last activity at 15:00:00, changing only the recorded attempt count from one to two still passed direct verification and the stopped-copy drill. In the control run the actual worker retained one attempt at +29 seconds and completed attempt two at +30 seconds.

**Cause and consequence.** The unfinished-job branch checks the last failure and lease. It never checks whether the attempt count fits the time available since the first activity. An inconsistent retry history can be certified even with a known starting boundary. This does not demonstrate duplicate execution.

**Recommended correction.** Reject counts that cannot fit the known activity and minimum retry spacing. Use only provable bounds for inherited history. Add the zero-elapsed case, equality at lease expiry and a valid repeated failure to recovery tests. Keep worker-only checks independent of Stop.

### R4-06 · Medium · Architecture checks accept prohibited direct reads and host-dependent domain time

`backend/tests/test_fast.py:24–102,148–205,302–354` · Design 25 lines 27–34 and design 27 lines 80–92.

**Observed.** I passed isolated source examples through both the import and SQL checks. A workflow executing a literal control-table SELECT and a presentation module importing the database driver and performing that read both passed. A domain converting an instant with no supplied time zone also passed, as did the expected explicit-zone version. The checks correctly rejected a private workflow import, a generated public ID and a cross-owner update.

**Cause and consequence.** The layer rules principally inspect internal imports. SQL validation focuses on writes and nondeterminism checks focus on selected names. These simple examples can couple a handler to storage or make a calculation depend on the host. I found no matching foreign write or forbidden direct read in the current application.

**Recommended correction.** Pair a workflow calling the public reader with a direct literal read, and a presentation-only import with a driver import. Reject implicit host time-zone conversion in pure code while permitting explicit input. Document the supported forms and keep runtime review. No new framework is needed.

### R4-07 · Low · The ownership check treats ordinary prose as a database write

`backend/tests/test_fast.py:148–168,171–198,201–204`.

**Observed.** A pure module containing only the message “Please update your records” failed the ownership check. The diagnostic identified `your` as a table. Every string literal is scanned for write verbs, even when unrelated to SQL. This creates false failures for valid UI or domain messages. Restrict scanning to recognized SQL and database-call contexts, retain explicit review of unsupported writes and add this harmless message beside a real owner violation.

## 3. Requirements and acceptance matrix

The [specification](../iterations/01%20-%20Application%20Foundation.md#5-acceptance-cases) says a failing branch fails its case. The “specified tests” column records the named scenarios, including the Review 03 extensions. The independent verdict also considers the corresponding I01 invariant under the additional checks. Full requirements in [traceability](../iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence) remain open.

| I01 case | Supporting IDs | Specified tests | Independent verdict and evidence |
| --- | --- | --- | --- |
| T01 · Local access | OP-01, AU-04 | Passed locally | **Pass in tested scope.** Fresh schema, HTTPS, local binding, origin and certificate checks and browser launcher. Physical second PC remains unverified. |
| T02 · Session lifetime | AU-04, UX-02 | Passed | **Pass.** Expiry, revocation, request validation, denied navigation and failed reads, waiting across deadlines and rewind. Durable refusals, no new release receipt. R4-03 concerns displayed time. |
| T03 · Opening values | PF-01, UX-01, OP-02 | Passed | **Fail on additional completeness check, R4-04.** Reimport preserves A, $3,000 cash plus $9,000 holdings at 09:00 CST. The explicit missing mark keeps the total unavailable. Losing a whole line silently changed it. |
| T04 · Book isolation | MD-08, UX-03 | Passed | **Pass.** Delayed A response did not replace B’s $500. Activity stayed scoped, stale versions and mismatched IDs were refused, and A’s ID was retained. |
| T05 · Direct Stop | RK-05, OP-03, OP-05 | Passed | **Pass for activation and persistence.** Stop was reachable under both book barriers, in a dialog, on first authenticated render, reload and reconnect. The database and UI agreed on three successive activations per browser. Worker absence did not block the command. |
| T06 · Command order and release | RK-05, AU-04, UX-03 | Passed | **Fail, R4-01 and R4-02.** The reference trace, receipt replay, both orderings, exact deadlines, crossed replies and same-session prerequisites passed. Review failure feedback and impossible history remain unreliable. |
| T07 · Outage and time | OP-01, OP-02, RK-05 | Passed | **Fail, R4-03.** Repeated Central hour, gaps, storage disconnect, write rollback and normal heartbeat thresholds passed. Future pulse after clock reversal was inconsistently classified. |
| T08 · Restore | OP-01, UX-03, RK-05 | Passed | **Fail, R4-02 and R4-05.** Valid cold restore, missing control refusal, upgrades and interval checks passed. Extra impossible histories were accepted. The drill correctly caught R4-04’s missing holding. |
| T09 · Capability exclusion | PF-02, OP-03, OP-05 | Passed | **Pass in observed scope.** Inspected assembled routes, worker job, role inventory, dependencies, local traffic, payloads and synthetic log assertions. No venue, sender, paid inference or notification capability was identified. Static coverage is qualified below. |

### Coverage of the implementation specification

| Scope | Assessment |
| --- | --- |
| I01.1 · Workspace, lines 9–19 and 146 | Locked offline setup and checks work. A source checkpoint and complete architecture enforcement are pending. |
| I01.2 · Storage, lines 147 and 154–161 | Four numbered migrations, owner map, scope keys, one-time bootstrap, explicit generation zero, exact seed replay, transaction rollback and no reset on missing control. Partial under R4-02 and R4-05. |
| I01.3 · Owner, lines 148, 159 and 165–171 | Local setup, sign-in, rotation, sign-out and expiry verified with synthetic credentials. Console password entry was simulated. Physical isolation remains an owner check. |
| I01.4 · Snapshot and experience, lines 94–138 and 149 | A/B identity, prices, units, missing mark, age, mode, fixed time, stale-response handling and narrow layout demonstrated. Partial under R4-04. |
| I01.5 · Controls, lines 150 and 174–201 | Durable activation, explicit review and confirmation, command identity, versioning, ordering and rollback demonstrated. Partial under R4-01 and R4-02. |
| I01.6 · Worker, lines 151 and 161 | One bounded verification job, retries, heartbeat, reported interruptions, restart and isolated drill demonstrated. Partial under R4-03 and R4-05. |
| I01.7 · Handoff, lines 152 and 229–251 | Automated evidence and independent review recorded here. Acceptance, owner walkthrough, status update and reviewed checkpoint remain open. |
| Exclusions, lines 11–19 and 233 | No out-of-scope product capability found. Staging, upgrade, profile isolation and web-only operation support this iteration. Sender races, actual integrations, the full valuation engine, scheduling, cloud handover and production recovery are later work. |

### Application contract and previous findings

The server implements all **11 method/path combinations on nine distinct paths** listed in I01 lines 165–179. Line 165’s count of nine existing contracts describes distinct paths. The saved baseline actually contains ten method/path pairs and retrieval adds one method to the existing session path. Session creation, retrieval and deletion, context retrieval and switching, portfolio, health, control status, Stop, preview and confirmation were exercised. The route comparison in `backend/tests/test_integration.py:1304–1321` checks actual methods against the saved exchanges plus GET session. The 19 exchanges and separate missing projection in `backend/tests/contracts-v1.json:1–393` preserve the prior fields, nulls, status codes and monetary strings. The new query has a separate shape and independence check at `backend/tests/test_integration.py:1553–1560`.

| Review 03 | Independent assessment on the corrected build |
| --- | --- |
| H1 · Read-time expiry | Original defect covered by clock and persistence cases, including statement failure and failed navigation. The remaining display issue is R4-03. |
| H2 · Catalog stalls | Corrected for the specified first load, reload, reconnect and retry paths. Stop committed while the actual database barrier remained. |
| H3 · Release history | Corrected for prior same-session activation, context and reversal, with equal instants and different sessions accepted. Broader history assurance is incomplete under R4-02. |
| M1 · Worker intervals | Earlier and between-interval outcomes rejected. The attempt-count contradiction in R4-05 is separate. |
| M2 · Architecture | New paired cases pass. The layer and purity claims still need qualification under R4-06 and R4-07. |
| L1 · Walkthrough | README lines 29–35 now distinguish Waiting, Current, Delayed and Failed correctly for the ordinary monotonic timeline. |

## 4. Architectural compliance and impact

**The four-owner modular monolith is appropriate.** Identity owns owner and context, Portfolio owns books and snapshots, Policy owns control and review, Operations owns receipts, audit and worker history. The map accounts for all 13 migrated application tables. The shared verification view belongs to Operations. No direct peer import, dependency cycle or current cross-owner repository write surfaced. The migration and bootstrap exceptions have clear purposes.

- **Direction and slices.** `backend/src/ami/workflows.py:30–97` coordinates typed public operations. `backend/src/ami/bootstrap/runtime.py:13–71,98–172` supplies transaction-bound adapters and clocks. HTTP handlers in `backend/src/ami/bootstrap/api.py:106–178` translate the requests. The scope supports independent selection, portfolio, Stop, release and worker tests. Concrete persistence coordination in bootstrap has grown beyond wiring, particularly for query finalization. Keep the next use case’s business rules with the owning module.
- **Atomicity and progress.** Selection prepares the catalog and target before final session publication. Stop orders session before deployment and takes no book lock. Release also consumes the matching preview. A new restriction, receipt and audit share the committing transaction. Rejection rolls back tentative effects while preserving the final observation. Controlled waits, rollback and replay tests support this design. No sender exists to test transmission ordering.
- **Design trade-offs.** Pure decimal projection, small protocols and explicit composition demonstrate useful separation and restraint. Exact v1 exchanges give evidence for substitutability. Some public results are mutable dictionaries. Immutability of stored snapshots relies on roles and schema. The release deadlines appear in both Policy and the history validator, so examples must continue to test agreement. A new bus, base repository, general lock service or additional process would not address these findings.
- **Impact assessment.** The C / High classification and identified owners, query addition, migration 004, original contracts, concurrency boundaries and rollback in I01 lines 21–38 and 75–92 agree with inspection. The effects on browser message lifetime, time display and relationships between separately verified records were underestimated. The claim of complete closure in Remediation 03 lines 7–34 and `STATUS.md:5–11` holds only for the named reproductions. A historical before/after source comparison is limited by the untracked implementation.

| Gate | Result | Evidence and limits |
| --- | --- | --- |
| ARCH1 | Partial | Direct peer, private, nested and cycle examples work. R4-06 identifies an unchecked presentation dependency and workflow SQL. |
| ARCH2 | Partial | Clock and generated identifier examples pass. Host-dependent time conversion remains unchecked. |
| ARCH3 | Partial | Owner inventory, runtime role checks, column permissions and negative writes passed, including the staged profiles. Static checking also misclassifies unrelated prose. See R4-07. |
| ARCH4 | Pass for v1 fixtures | Exact responses, null and zero, precision bounds, wrong scope, prior IDs and rejection bodies compared. No claim about an I02 reader. |
| ARCH5 | Pass for the assembled fixture | Exact method inventory, static mount, resolver scope, job selection, browser requests and local-only checks corroborate the boundary. |
| ARCH6 | Fail | Meaningful concurrency barriers are present. R4-01 through R4-05 demonstrate missing failure orderings or recovery relationships. |
| ARCH7 | Partial | Required outcomes enforced. The dashboard can still disagree with durable state despite green tests. A test name alone cannot establish the intended behavior. |

## 5. Independent test record

**Environment.** Windows x64, Windows PowerShell 5.1, PowerShell 7.6.9, uv 0.13.15, Python 3.14.6, pytest 9.2.0, Node 24.22.3, npm 11.6.2, PostgreSQL 17.12, Chrome 159.0.8154.113 and Edge 159.0.4402.78. Fixtures were `opening-v1` and `cash-v1` with separate disposable variants for negative tests. Start times are local Central time on 28 December, UTC−06:00. Elapsed time includes the script build and teardown.

| Run | Invocation | Shell | Start | Elapsed | Result | Exit |
| --- | --- | --- | --- | ---: | --- | ---: |
| S | `.\scripts\Setup.ps1` | 5.1 | Offline | — | Locked dependencies, production build and PostgreSQL version passed | 0 |
| F | `.\scripts\Check.ps1 -Suite Fast` | 7.6.9 | 14:05:55 | 15.22 s | 44 passed | 0 |
| I | `.\scripts\Check.ps1 -Suite Integration` | 5.1 | 14:06:10 | 254.14 s | 97 passed | 0 |
| B | `.\scripts\Check.ps1 -Suite Browser` | 7.6.9 | 14:10:24 | 121.18 s | 11 passed | 0 |
| A1 | `.\scripts\Check.ps1 -Suite All` | 5.1 | 14:12:36 | 298.72 s | 152 passed | 0 |
| A2 | `.\scripts\Check.ps1 -Suite All` | 7.6.9 | 14:17:34 | 290.83 s | 152 passed | 0 |
| A3 | `.\scripts\Check.ps1 -Suite All` | 7.6.9 | 14:22:25 | 306.92 s | 152 passed | 0 |

**Independent clean-restore comparison.** I recorded the stopped synthetic source after a Stop from B and sign-out. The documented drill command (`.\scripts\Owner.ps1 drill`) ran with the profile root redirected to a disposable restore and exited 0. The deployment, generation 1, stopped state, audit count of six, and $12,000 / $500 balances agreed. On a separate rehearsal copy, I compared twelve retained tables before signing in, verified both books and the stop through the application, then restarted the worker tick. Attempts stayed at one. The offline source and comparison copy remained byte-identical. This confirms the intact branch alongside the failed contradiction tests. Independent comparison with owner-held evidence remains outstanding.

**Verification details.** Ruff formatting and lint, mypy on 23 sources, Prettier, TypeScript and the Vite production build passed. The first sandboxed setup attempt stopped at a denied uv cache lock. The approved retry used a fresh isolated environment with cached packages, the checked npm archive extracted locally and network acquisition disabled. Tests requiring local processes ran outside the restricted shell. An early supplemental Edge keyboard measurement failed in the test helper. Direct measurement in the repeat passed with the application unchanged. These are distinct from the six scripted checks.

- I matched the actual passing IDs in all six logs to the expected suite subsets. There were no missing, duplicated, skipped, unexpected or failed cases. The required inventory digest matched `B51FC4A6F5FC527B957570CB67111526756107711B508AED5A94947EF75E2CA5`. The original 65-case prefix matched its published digest. The first 103 IDs have the earlier 22/74/7 suite counts. All 49 following IDs are R3 cases. No separate pre-repair checkout was available to prove every historical byte.
- Independently omitting, skipping and marking the passing `test_ARCH1_ARCH2` case as an expected failure each returned pytest code 1 and named the affected case. These were intentional in-memory negative controls. See `backend/tests/conftest.py:75–106` and `backend/tests/gates.py:13–16`.
- All six scripted runs finished with no remaining test cluster. The final check found no shutdown markers, test profiles, cluster keys or processes running from the temporary copy. Both source hashes matched at the end. I removed the disposable review tree. This report retains the sanitized run results and observations. No test database, browser state, screenshots or diagnostic logs were added to the repository.

### Assertion quality and remaining gaps

| Area | Meaningful evidence | Limit |
| --- | --- | --- |
| Transactions and deadlines | `backend/tests/test_integration.py:410–621,1353–1511,1529–1665` uses independent backend waits, controlled instants, state and receipt counts, replay and recovery. | The forced-order test signals the competitor before its SQL call. Other barrier tests observe actual database waits. Deadline edges mainly use one time source progressing normally. |
| Recovery | `backend/tests/test_integration.py:291–407,675–727,762–816,1139–1210,1668–1718` checks retained data, migration rollback, shutdown, history, same-user sign-in and grants. | The template clone in T08 alone is insufficient. The separate cold drill supplies additional evidence. The interval endpoint tests move the recorded completion without reconstructing the full attempt history. Add independent scheduling checks. |
| UI | `backend/tests/test_browser.py:63–163,166–265,321–380,447–574` checks focus, restart, actual server expiry, lost replies, catalog waits, reverse delivery and persisted effects. | The lost-reply test navigates away before the same page reconciles. The real restart in the first case replaces the web process while the database stays up. Add same-page recovery and the multi-client sequence from R4-01. |
| Controls and exclusions | `backend/tests/test_integration.py:51–118,729–751,1253–1345,1553–1560` checks actual grants, request denials, log markers, routes, resolver scope and worker selection. | Log and network observations cover selected paths. The local Python audit hook and page request list cannot establish machine-wide traffic absence. |

## 6. User experience, safety and operations

**Decimal and time contracts.** `backend/src/ami/modules/portfolio/domain.py:13–66` validates plain strings and uses decimal multiplication and summation before monetary display rounding. Migration 002 lines 80–88 checks original scale. Browser formatting uses integer cents for the fixed two-place USD strings. The holdings sum to $9,000, with zero commitments and debt. A’s allocation is 75% invested and B’s is 0%. Neither book is added to the other. The fixture timestamp is 15:00 UTC on 22 December, distinct from the worker heartbeat. Browser tests display the repeated 01:30 with UTC−05:00 and UTC−06:00. Production valuation, liability-aware allocation percentages and scheduled DST slots are outside I01.

**Dashboard.** The desktop fixture clearly distinguishes the mode, disabled submission, books, components and timestamps. I checked Paper A at widths 320, 375, 660, 661, 762, 860, 861 and 1024 pixels in Chrome and Edge. No horizontal page overflow occurred. At 320 × 256 the release actions and Stop stayed in view. In Edge I reached the terms and scrolled them by keyboard. Cancel received initial focus and Escape restored the review trigger. The standard cases also exercise Stop inside the modal and the repeated Central hour. R4-01 and R4-03 affect feedback accuracy. This was a targeted accessibility review. Screen-reader behavior and full WCAG conformance remain unverified.

**Local safety.** The reviewed paths support single-owner authentication and server-side authorization, local HTTPS, separate browser state, protected local secrets, distinct application and worker grants, and explicit release confirmation. See `backend/src/ami/bootstrap/` (API, cluster, entry point, local storage and TLS), `scripts/Open.ps1:1–22` and migrations 001–004. Synthetic checks and source review support those conclusions for the fixture. The same Windows identity remains a documented boundary. No broader assurance or account coverage is claimed.

**Setup and Git hygiene.** The locked install succeeded with 41 Python lock entries, 74 non-root npm entries with integrity metadata and a locally runnable PostgreSQL binary. The setup and verification scripts resolve the repository path and propagate failures. The runbook covers stopped-copy recovery and preserving uncertain installations. Never treat internal consistency alone as proof that a backup is the latest. The review did not exercise online package acquisition, the manual Start/Open sequence, physical console interruption, a second PC or restoration against independently retained owner evidence. The automated launcher and instrumented shutdown tests cover only parts of those procedures. Local caches, package trees, generated builds and prior scratch files are ignored. No generated binary, dump, key or log appeared in the nonignored candidate inventory. The release checkpoint is still missing.

## 7. Technical debt and Iteration 02 readiness

The highest change risk is concentrated in three places.

1. `frontend/src/main.tsx:465–910` coordinates eight state values, fourteen refs and three poll streams in the dashboard. Control facts and error messages have different lifetimes. R4-01 gives a specific reason to manage these transitions together before adding observation feedback.
2. `backend/src/ami/modules/operations/infrastructure.py:53–197` combines persistence, job timing and recovery predicates. By a syntax-tree count, the boundary checker alone contains 11 branches or loops and 24 Boolean joins, including its local helper. Small deterministic checks for retry feasibility can share constants with the worker while keeping expected outcomes independent in tests.
3. `backend/migrations/004_history.sql:11–69` verifies the entire relevant history on the control path. Evidence covers fixture volumes only. Preserve the common check and measure it against representative retained history before optimizing. Reliable code-churn comparisons require a versioned implementation baseline.

**I02 is architecturally feasible but blocked by M0** under [I02 lines 11 and 24–38](../iterations/02%20-%20Kraken%20Integration.md#1-scope-and-prerequisites). The current schema has one snapshot per book (`backend/migrations/001_foundation.sql:5–17`). The reader assumes that cardinality, the verifier expects exactly A and B, the context is paper-only and the worker completes one opening job. These are sensible I01 limits. Introduce observation revisions and profile-specific verification through the planned migrations and public contracts. Keep prior paper results, time semantics and the Stop path independent of intake. The one-shot worker does not prove replacement-worker publication safety. Require the I02 takeover and partial-refresh cases before relying on that behavior.

## 8. Final disposition

**FAIL.** Resolve the two High findings and the remaining failed cases, add the independent examples to mandatory evidence, repeat the suite sequence on one identified candidate and obtain a fresh independent decision. Preserve the latest restriction and audit evidence through any repair. Complete the isolated walkthrough, physical shutdown, second-machine check, independent restore comparison, reviewed checkpoint and owner decision before M0 closure. No remediation was started.
