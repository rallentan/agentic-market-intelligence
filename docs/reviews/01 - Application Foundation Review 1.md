# Iteration 01 — Application Foundation · Review 1

27 December 2026 · Independent review by Codex · Specification 0.6 · Windows fixture · **FAIL**

## Executive summary

Keep M0 open. The two portfolios display the expected balances, ordinary stop and restart work, and the implementation stays within the local demonstration scope. All 103 cases passed across the three individual suites. Independent checks found that the application can accept an expired review, lose access to Stop on reload and report inconsistent recovery evidence as verified. These failures outweigh the passing test count. No financial activity occurred.

This report summarizes observable outcomes and omits sensitive reproduction details. No implementation, status or iteration files were edited. The assessment covers the working tree, including untracked code, at base `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. The 48 implementation, script and test files matched the disposable copy byte for byte. The inventory digest matched the second remediation record at line 71. The base commit alone does not reproduce this build.

## Findings

Severity reflects impact within I01. High findings block acceptance of a core control. Medium findings affect recovery or the reliability of regression evidence. Low findings concern limited operational discrepancies. No Critical finding was established.

### H1 · High · Expiry is inconsistent across operations

`backend/src/ami/bootstrap/runtime.py:58–70`, `backend/src/ami/modules/operations/infrastructure.py:38–48`, `backend/src/ami/modules/policy/infrastructure.py:20–28`, `backend/tests/test_integration.py:439–483`.

Independent clock tests found that an existing review could still clear the stop after the service had already reported its deadline. An analogous session lifetime check also failed. The browser correctly closed the visible review in the ordinary deadline test. The service uses different paths for observing and retaining time during reads. Apply the same durable deadline rules to every authoritative observation. Test the full read lifecycle as well as the existing blocked command cases. Require a new review after expiry and preserve direct Stop for a valid session.

### H2 · High · A catalog outage hides Stop on reload

`frontend/src/main.tsx:810–828`, `backend/src/ami/workflows.py:45–52`, `backend/src/ami/modules/portfolio/infrastructure.py:51–55`, `backend/tests/test_integration.py:502–540`.

Chrome fell back to sign-in with “Local service unavailable” and zero Stop buttons when the book list stalled during reload. The same browser session could still read control status. A separate API check confirmed that Stop could commit during the catalog outage. The entire dashboard waits for book context before rendering. Make the authenticated control area available independently, show the portfolio as unavailable, and retry the catalog separately. Test reload and first render while the dependency remains blocked.

### H3 · High · Recovery can certify contradictory control history

`backend/migrations/003_consistency.sql:29–83`, `backend/src/ami/bootstrap/recovery.py:27–40`, `backend/src/ami/bootstrap/runtime.py:91–96`, `backend/tests/test_integration.py:570–618`.

An isolated history with mutually inconsistent review and activation timing in the same session passed verification. Status reported clear at generation 2 and the worker proceeded. The shared check validates individual time windows and sequence relationships but misses whether the reviewed state could have existed when reviewed. Reconcile the evidence against the applicable generation and session history. Preserve valid repeated timestamps and legacy limits. Require unknown status, withheld dependent work and a failed drill for impossible histories. This was an injected inconsistency, not an observed spontaneous loss of a stop.

### M1 · Medium · Worker history can pass with an impossible completion

`backend/src/ami/modules/operations/infrastructure.py:99–177`, `backend/tests/test_integration.py:621–645`.

The recovery verifier accepted a fresh fixture whose completed job preceded its first recorded worker start. It checks agreement among completion records and checks boundaries separately, without establishing the earliest possible job time. Validate job outcomes against the applicable activity history, accounting explicitly for inherited activity on upgrade. Add negative cases for completion before first activity and within a recorded gap.

### M2 · Medium · Architecture checks miss prohibited examples

`backend/tests/test_fast.py:24–75,121–159,226–254`, `docs/design/25 - Module Dependencies and Interfaces.md:25–34`.

Isolated examples passed for a nested workflow importing a concrete repository, infrastructure depending on presentation, a nondeterministic domain value and a literal cross-owner database write. Existing negative controls rejected ordinary private imports and simple foreign writes. The rules match selected path shapes, names and statement forms. Cover workflow submodules, enforce the complete layer direction and check every supported write form or reject unrecognized writes for review. Pair each negative example with a permitted one. These are defects in the checks. No corresponding cross-owner repository write was found in the current application.

### L1 · Low · First-start worker guidance is inaccurate

`README.md:33` walkthrough step 5, `backend/src/ami/modules/operations/infrastructure.py:38–48`, `backend/tests/test_integration.py:151–169`.

With no heartbeat ever recorded, the service still reported Waiting after one minute. The documented delayed state requires a previous heartbeat. Explain both states in the walkthrough and test both. Waiting is reasonable when no observation exists.

## Compliance matrix

The interview governs intent. The I01 specification at lines 125–163 and 165–185 defines this local exit. Each failed extension below concerns the same required guarantee even where the original scripted example passed. The broader requirements in the traceability register remain open.

| Task | Assessment | Evidence |
| --- | --- | --- |
| I01.1 Workspace | Partial | Offline setup, scripts, locks and ignore rules work. M2 limits enforcement. Reviewed checkpoint pending. |
| I01.2 Storage | Partial | Empty bootstrap, repeat import, scoped keys and rollback passed. H3 and M1 affect validation. |
| I01.3 Owner access | Fail | Ordinary sign-in, rotation and sign-out passed. H1. Physical remote check unrun. |
| I01.4 Projection | Pass locally | Two distinct books, decimal totals, missing values, exact snapshot selection and stale response rejection. |
| I01.5 Controls | Fail | Atomic writes and retry ordering passed. H1–H3. |
| I01.6 Worker and restore | Fail | Normal restart, retry, upgrade and cold copy passed. H3 and M1. |
| I01.7 Handoff | Open | Independent review failed. Owner walkthrough and reviewed revision outstanding. |

| Case | Requirements | Result and evidence |
| --- | --- | --- |
| T01 | OP-01, AU-04 | Pass locally. Empty install, local HTTPS and browser checks passed. Second PC unrun. |
| T02 | AU-04, UX-02 | Fail. Normal rejection cases passed. H1 affects expiry. |
| T03 | PF-01, UX-01, OP-02 | Pass. Opening A retained $3,000 cash plus $9,000 holdings at 09:00 CST. Missing mark left cash visible and totals unavailable. |
| T04 | MD-08, UX-03 | Pass. Delayed A did not replace B at $500. Wrong snapshot rejected and original A retained. |
| T05 | RK-05, OP-03, OP-05 | Fail. Stop survived worker loss and restart. H2 prevents access from a freshly loaded view during degradation. |
| T06 | RK-05, AU-04, UX-03 | Fail. Receipt replay, new generation, both orderings and ordinary release passed. H1 breaks expiry. |
| T07 | OP-01, OP-02, RK-05 | Pass for specified faults. Repeated Central hour and UTC offsets distinguished. Interrupted stop rolled back and recovered without false confirmation. H1 covers a separate clock case. |
| T08 | OP-01, UX-03, RK-05 | Fail. Complete copy retained balances and stop. Missing control refused. H3 and M1 show uncertainty can pass. |
| T09 | PF-02, OP-03, OP-05 | Pass in observed scope. Inspected routes, worker registration, dependencies, browser traffic and synthetic log checks. No excluded financial or external integration found. M2 limits future enforcement. |

The nine documented HTTP operations were exercised through the saved exchanges and negative cases in `backend/tests/contracts-v1.json` and `backend/tests/test_integration.py:51–207,1130–1167`. The fixtures and API preserve monetary strings, missing amounts and scoped identities. No demonstration reset operation was required or exposed. No unrequested account, trading, research, messaging or paid capability was found. Staged upgrades are reasonable support for existing fixture installations.

## Architecture, complexity and I02 readiness

The C / high impact assessment in `docs/iterations/01 - Application Foundation.md:21–73` accurately identifies the four owners, migration scope, bootstrap, UI, compatibility and rollback impact. Its progress and consistency claims need qualification under H1–H3 and M1. The earlier fixes work for the specific cases tested. The expanded checks show why those results cannot establish the full guarantees.

- **ARCH1–3 partially enforced.** The modular monolith keeps the four owners independent. Public protocols, injected clocks, SQL adapters and a composition root support the current vertical slices. The migration owner map and effective grant tests passed. M2 limits the static checks.
- **ARCH4 passed for the stored examples.** Exact previous responses, missing values, scope and precision have meaningful comparisons. Mutable dictionaries still rely on caller discipline. The database protects stored fixture versions.
- **ARCH5 passed for this build.** The assembled application and browser checks corroborate the fixture boundary. They do not establish universal traffic coverage.
- **ARCH6 failed** on H1–H3 and M1 despite real transaction rollback, concurrency barriers and both command orderings passing. **ARCH7 partially met.** Required cases are checked by name and outcome. Their inventory omits the new failure cases.
- **Maintainability.** Explicit SQL and small protocols are proportionate. Business coordination spans bootstrap, workflows and repositories. The dashboard combines polling, navigation, review lifetime and rendering in one component (`frontend/src/main.tsx:361–809`). These divisions make H1 and H2 harder to reason about. Keep one owner for deadline decisions and separate control availability from portfolio loading. No general event framework or service split is warranted.
- **I02 is feasible within these boundaries after M0.** The current single-snapshot key, fixed two-book verifier, paper-only context and one-off worker are intentional constraints (`backend/migrations/001_foundation.sql:5–16`, `backend/src/ami/modules/portfolio/infrastructure.py:66–112`, `backend/src/ami/workflows.py:12–22`, `backend/src/ami/modules/operations/infrastructure.py:50–96`). Plan explicit observation revisions and profile-specific verification. Preserve the paper contracts and keep refresh work independent of Stop. Do not reuse fixture allocation arithmetic for indebted portfolios. I02 line 11 requires M0 closure first.

## Verification record

Windows x64, Windows PowerShell 5.1 and PowerShell 7.6.9, Python 3.14.6, uv 0.13.15, Node 24.22.3, PostgreSQL 17.12, Chrome and Edge 159. Source copied outside the project. Only disposable clusters, synthetic inputs, local browser profiles and controlled clocks were used. No owner setup or credentials. Evidence below is summarized here to keep the report self-contained.

| Command | Shell | Independent result |
| --- | --- | --- |
| `.\scripts\Setup.ps1` | 5.1 | Exit 0 offline with verified cached npm archive and locked packages. Frontend built and PostgreSQL version confirmed. |
| `.\scripts\Check.ps1 -Suite Fast` | 7 | 22 passed, exit 0, 14.31 s including build |
| `.\scripts\Check.ps1 -Suite Integration` | 7 | 74 passed, exit 0, 173.70 s |
| `.\scripts\Check.ps1 -Suite Browser` | 7 | 7 passed, exit 0, 83.36 s |
| `.\scripts\Check.ps1 -Suite All` | 5.1 | 103 passed, exit 0, 230.89 s including teardown |

Initial sandbox attempts blocked the package cache and PostgreSQL startup. The three database-dependent suites exited 1 there. Reruns with normal Windows permissions passed with one pytest cache warning each. Fifteen temporary directories preserved by the failed sandbox launches had no database PID file and reported no running server. They remain outside the project. The combined result independently confirms one successful run. I did not repeat the historical three-run sequence claimed in `STATUS.md:9`. The required inventory counts and original 65-case fingerprint matched. Git whitespace checks passed with line-ending warnings. No tracked generated installation material surfaced. The implementation remains untracked.

The tests make substantive assertions against stored state, real database barriers, rollback and saved responses. The Edge restart test restarts the web process over an existing database. The cold-copy test separately exercises database restart. Browser shutdown tests use a programmatic signal. None establishes a physical console walkthrough. The additional Chrome check at 320 pixels found no horizontal overflow, a visible Stop button in normal operation, timely review dismissal and an unknown state followed by verified recovery after a lost release response. The desktop screenshot clearly separates fixture age, balances and service health. Keyboard navigation, cancel focus and compact dialog checks passed. Screen-reader behavior and full accessibility conformance remain unverified.

## Final disposition

**FAIL.** Reopen T02, T05, T06 and T08 for the findings above. Add regressions for each failure, repeat the documented checks and obtain independent verification before the owner walkthrough. Preserve the latest verified restrictions during any recovery. Physical console shutdown, second-machine isolation, comparison with independent recovery evidence, fresh online installation and owner acceptance remain unverified. Real accounts, production recovery and sender behavior were outside this review. Keep Iteration 02 planned pending M0 closure. No remediation was started.
