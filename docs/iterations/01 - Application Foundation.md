# I01 · Application foundation

**Implementation specification 0.9 · 29 December 2026** · Regression verification 06 passed · [M0 owner decision](../reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) · Conditionally accepted · [Plan](00%20-%20Iteration%20Plan.md) · [Standards](00%20-%20Development%20Standards.md) · [Next · Kraken integration](02%20-%20Kraken%20Integration.md)

**Owner outcome.** On the Windows PC, sign in to AMI, inspect a clearly labeled synthetic account, activate a persistent master stop and verify it after restarting the application. A lost connection must never produce a false success message.

**Exit sought.** M0 in [the roadmap](../design/22%20-%20Development%20Roadmap.md). This iteration establishes the application and its safety boundaries. It exercises parts of PF-01, PF-02, MD-08, AU-04, RK-05, UX-01–UX-03 and OP-01–OP-03, OP-05. Full financial and operational acceptance comes later. Follow [architecture](../design/02%20-%20System%20Architecture.md), [storage](../design/11%20-%20Database%20and%20Data%20Structures.md), [dashboard](../design/12%20-%20Dashboard%20and%20User%20Experience.md), [security](../design/15%20-%20Security%20and%20Credential%20Management.md), [recovery](../design/20%20-%20Deployment%20and%20Infrastructure.md) and the [test specification](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md).

## 1. Scope and entry checks

| Include in I01 | Defer |
| --- | --- |
| One authenticated owner, loopback HTTPS, React dashboard, FastAPI API, PostgreSQL and one background worker | Cloud access, mobile, multiple users and remote tunnels |
| Versioned fixtures, isolated books, stored snapshot lines, display arithmetic, status, timestamps and audit trail | Real account intake in I02, portfolio engine in I03, live marks in I04 and drawdown logic in I05 |
| Deployment-wide stop state, separate release flow, simulated job, restart and isolated restore | Trade approvals, reservations, order adapters, hosted inference, Discord and paid requests |

Inspect the current repository before adding files. Confirm a supported Windows runtime, local PostgreSQL access, the documented [local HTTPS configuration](../design/15%20-%20Security%20and%20Credential%20Management.md#3-credential-lifecycle), and an isolated test database are available or document how to provision them. Keep the certificate exception confined to the dedicated profile. Do not change system trust, open the firewall or reuse a database just because a default connection succeeds.

Use deterministic local test inputs. A fixture profile is a testing facility. The product has no offline investment analysis mode. Neither a Kraken key nor a paid service is required.

### Architectural impact assessment

**C · Foundational · High regression risk.** I01 sets the baseline for later changes to authority, record ownership and recovery. Implement only the four [owners](../design/24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md) with an active role in this demonstration. Use the [public contracts](../design/25%20-%20Module%20Dependencies%20and%20Interfaces.md) and [transaction rules](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) as the design reference.

| Field | Expected impact |
| --- | --- |
| New modules | `identity` for the owner and session, `portfolio` for fixture books and snapshots, `policy` for deployment controls, `operations` for jobs, receipts, health and audit. |
| Modified modules | No earlier AMI application. Create the web and worker profiles, dashboard and workflows for selecting a book, activating a stop and confirming a release. |
| Expected unaffected behavior | Establish isolation. Switching books leaves the deployment restriction unchanged. Stopping the worker leaves the stop command available. |
| New interfaces | Authorized context, immutable snapshot reader, control query and commands, append-only audit and worker health. Section 4 defines the HTTP operations and rejection cases. |
| Changed interfaces | None. Save the initial request and response examples for later compatibility tests, including an unavailable valuation and unknown control status. |
| Database migrations | Begin with an empty fixture database. Identity owns sessions and access. Portfolio owns fixture data. Policy owns control state and release previews. Operations owns receipts, job leases and audit. Test scoped keys, unique command identity and atomic rollback. |
| Dependencies | Add only the [standard toolchain](00%20-%20Development%20Standards.md) and needed authentication and testing support. Keep the four owners independent. Compose their public operations in workflows. |
| External effects | Local HTTPS, local database and isolated recovery files. No venue or model traffic, account credentials, messages or paid requests during operation. |
| Regression suite | I01-T01–T09 and the applicable [ARCH1–ARCH7 checks](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md). Preserve a versioned baseline in Fast, Integration and Browser. Run All before close. |
| Rollback | Stop the services, preserve the database and latest control evidence, and isolate a failed installation. Verify a compatible recovery copy before restart. If the latest stop cannot be established, show unknown status and keep dispatch disabled. Never clear controls by reseeding. |

**Actual impact.** The four planned modules were implemented with independent contracts and transaction-bound repositories. PostgreSQL 17 runs locally from the locked Windows package. Migration 001 uses explicit SQL and psycopg. The dedicated owner profile uses Google Chrome with an SPKI exception for the local certificate. Edge was used in browser automation. The owner profile stays outside the repository. No new external data access or order capability was introduced. The cold-copy drill ran with jobs disabled. Its coverage limits are recorded below. [Evidence and remaining review](../../STATUS.md) cover all nine cases and the [runbook](../../README.md) describes rollback. The independent review failed. See the remediation assessment below.

### Remediation impact assessment · 24 December 2026 · before changes

The [independent review](../reviews/01%20-%20Application%20Foundation%20Review.md) failed the first implementation. Reopen M0. The following is a C / High correction across the same four owners. No new domain, financial authority, remote adapter or paid effect is planned.

| Group | Change and protected behavior | Regression evidence required |
| --- | --- | --- |
| H4 M3 M6 | Windows bootstrap and recovery pin the database target, protect credentials and verify process exit. Keep normal processes on runtime roles. | Alternate loopback, DPAPI round trip, shutdown timeout, real cleanup and separate restore |
| H1 H2 H3 M7 | Identity separates read and command validation. Policy checks time and committed control history. Operations retains actor and terms. Keep Stop synchronous and receipt replay atomic. | Paused reads, clock reversal, conflicting evidence, rollback, permissions and command races |
| M1 M2 | Portfolio verifies exact values before presentation. Worker and drill share evidence checks. Preserve nulls, booked scope and original balances. | Invalid precision, altered offsetting amounts, provenance, audit and job state |
| M4 M5 L1 L2 | Dashboard invalidates stale reviews, preserves Stop access and displays clock and worker evidence. Chrome stays isolated. | Delayed and failed replies, reduced height, keyboard, TLS and repeated-hour cases |
| M8 M9 L3 | Fast, integration and browser gates enforce boundaries, typed v1 examples and safe initialization. | Invalid examples, missing tests, schema upgrade, old readers and interrupted first install |

Use a reviewed additive migration with explicit owners. Revoke transient authority on upgrade, keep old control evidence readable and never synthesize a clear state. Use Windows user-scoped protection and existing locked packages. Exercise only disposable installations. For rollback quiesce processes and preserve the complete failed directory and latest verified restrictions. Use a matching verified offline backup and binary only if no later history is lost. Otherwise keep the installation offline for forward repair. Cover I01-T01–T09 and ARCH1–ARCH7 under the current exit criteria. Independent reverification and owner demonstration remain separate.

**Actual remediation impact.** The four owners and direct workflow composition were retained. [Migration 002](../../backend/migrations/002_remediation.sql) adds identity timing and correlation, policy issue times, portfolio identity and scale checks, and operations control evidence and restart history. Reads briefly persist security observations before projecting without a long-held session lock. Deployment writes still commit with their required evidence. Public v1 results are typed and the snapshot reader accepts an optional exact ID. [Compatibility examples](../../backend/tests/contracts-v1.json) protect the original caller. No new dependency, venue, transport or authorization was added. Bootstrap now stages initialization and explicit stopped upgrades with rotated secrets. That earlier browser suite exercised Chrome and Edge. The [first remediation record](../reviews/01%20-%20Application%20Foundation%20Remediation.md) documents the tests and their limits. Keep the installation offline on rollback unless freshness and the latest restriction are established.

### Second remediation · pre-implementation assessment · 26 December 2026

**C / High.** [Review 02](../reviews/01%20-%20Application%20Foundation%20Review%202.md) keeps M0 open. Apply [Design 28](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md) with READ COMMITTED, scoped locks and committed rejection. Keep the four owners, typed v1 examples, receipt retries, isolated A/B, absent transport and independent worker. [Cause analysis](../reviews/01%20-%20Application%20Foundation%20Remediation%202.md) precedes the regression changes.

| Invariant and contenders | Decision and acquisition order | Failure and retry | Required evidence |
| --- | --- | --- | --- |
| R2-01 · reads, commands, expiry and reversal | Short credential observation for reads and preparation, fresh locked check at publication. For commands lock session, then control and applicable preview. Isolate tentative writes. Preserve observed invalidation when rolling them back. | Deny expiry at equality, never lower time. Require fresh authentication after reversal for release. No automatic retry of consent. | Wait at control, preview and portfolio barriers across deadlines, rewind and repeat. Check failures after writes. |
| R2-02 · navigation, rotation, Stop and logout | Prepare the eligible catalog and target key share before credential publication. Revalidate session and expected version. Commit selection with audit. Stop uses session then deployment, never book. Logout serializes on the same credential. | Stale selection or revoked session loses. A committed Stop survives logout. Return unknown on storage uncertainty. | Block listing and FK target separately. Stop before either resumes. Race logout both ways and competing switches. |
| R2-03 · evidence, status, activation, release and replay | Validate committed transitions using generation and the latest applicable session event by audit sequence. Consume a preview once with the receipt and audit. | Refuse inconsistent history everywhere. Only identical receipt retries can replay. | A → B → A, conflicting preview facts, sequence gaps, corrupt startup, worker and restore. |
| R2-04 · restore and upgrade versus worker | Stopped source, private sibling, migration transaction, isolated read-only drill. Check identity, pulse, job, boundaries and original control facts. | Keep the source untouched. Reject contradictions. Do not infer missing legacy history. | Remove owner and boundaries, reverse a gap, upgrade populated revisions and sign in. |
| R2-05 · poll, pending review and confirmation | Browser checks session, generation, request, monotonic elapsed time and trusted server observations. Server revalidates independently. | Dismiss expired terms. Never auto-confirm. | Real preview at equality, delayed reply, both browsers. |
| R2-06 · optional worker and web-only startup | Validate API and control first. Resolve worker secret only on actual worker admission. | Withhold worker on uncertainty. Keep web-only controls independent. | Unreadable worker secret with real API sign-in and Stop. |
| R2-07 · web connections, worker and database stop | End new work, bound TLS drain, join worker, stop database and confirm exit before cleanup. | Retain uncertain storage and diagnostics. | Connected and recently disconnected browsers, stuck connection and clean restart. |
| R2-08 · source and migration writers | Check all literal targets and relevant import and domain boundaries before handoff. | Reject prohibited code and missing test outcomes. | Prove invalid and permitted examples separately. |

Plan migration 003 under portfolio for the book key check, identity for transient session revocation and operations for evidence and recovery metadata. Preserve SQL 001 and 002. Keep the original stopped installation and matching code. Discard a failed candidate only after accounting for its latest evidence. Never downgrade over newer history. The original verification used both shells. See the current [exit criteria](#5-acceptance-cases) for new runs.

**Actual second remediation impact.** The four owners retain their tables and the v1 HTTP examples. Bootstrap coordinates a locked session and a savepoint around tentative changes. Navigation resolves its target before final publication. Identity persists time observations. Policy enforces final deadlines. Portfolio exposes a narrowly scoped book key check. Operations checks audit order and serializes initial heartbeats on the existing job before touching pulse and boundary records. This last guard was added after two concurrent starts produced incompatible history. Failed issuance rolls back rotation and audit together. See [migration 003](../../backend/migrations/003_consistency.sql) and the [second remediation record](../reviews/01%20-%20Application%20Foundation%20Remediation%202.md). No new module, external effect, package or general lock manager. The rollback plan stands. [Review 03](../reviews/01%20-%20Application%20Foundation%20Review%201.md) failed. Owner acceptance remains open.

### Focused repair after Review 03

**27 December 2026 · C / High · Original plan.** The [focused assessment](../reviews/01%20-%20Application%20Foundation%20Architecture%20Assessment.md) recommends retaining the four owners, PostgreSQL READ COMMITTED and short transactions. Repair the read path, initial dashboard load and recovery checks in separate steps. Preserve paper A/B, snapshot arithmetic, existing v1 exchanges, explicit confirmation, atomic receipts and web-only operation. No new module, dependency, sender, external call or owner installation is needed.

| Finding and owner | Change and decision point | Evidence required |
| --- | --- | --- |
| H1 · Identity and Policy | Order authenticated time samples per session. Give projections the final observed UTC sample. Retain its effect on deadlines separately. Policy checks release eligibility after waits. | T02, T06 and ARCH6. Rejection survives rollback and rewind. A valid session can still Stop. |
| H2 · Identity, API and dashboard | Retrieve session information independently. Render Stop before portfolio readiness. Keep activation independent of navigation. | T05 and ARCH4–6. Verify durable acknowledgement during a catalog stall. |
| H3 · Operations and Policy | Check that a preview could exist when issued against the preceding generation and session history. | T06, T08 and ARCH6. Check every consumer against the same valid and impossible histories. |
| M1 · Operations | Check outcomes against worker activity intervals during restore. | T08 and ARCH6. Test interval endpoints, known gaps and upgraded evidence. |
| M2 · Architecture checks | Exercise supported layer, purity and ownership rules with paired examples. | ARCH1–3 and ARCH7. Reject each forbidden case and retain each permitted case. |
| L1 · Walkthrough | Align README step 5 with the [worker display states](../design/12%20-%20Dashboard%20and%20User%20Experience.md#i01-first-render-and-reconnect). | T05 and T07. Distinguish first startup from an interrupted worker. |

**Storage and reversal.** [Revision 004](../../backend/migrations/004_history.sql) implements the [history rules](../design/11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification). Operations owns the view and revision marker. Identity revokes sessions and their previews. Preserve the legacy boundary, recorded restrictions and existing grants. Follow the [staged recovery rehearsal](../design/20%20-%20Deployment%20and%20Infrastructure.md#i01-isolated-fixture). Keep the source offline and intact. Preserve newer evidence for forward repair.

**Pre-implementation check · 27 December.** Codex verified the 48-file Review 03 inventory and traced the read clocks, dashboard startup, shared history view, worker boundaries and test gates. The assessment stands. Use short Identity observations on either side of unlocked fact reads, including failed reads. Recheck scope for book-dependent results only. Keep the existing session → deployment → preview order for commands. Separate session failure from portfolio failure in the browser, bound each polling stream and discard obsolete results. Check activation and context prerequisites per session without imposing a global clock order. Rehearse all three upgrade paths and keep worker-only checks off the Stop path. Preserve the preceding rollback plan. Add paired examples and require actual outcomes for the expanded inventory.

**Actual impact · 27 December.** Codex retained the four owners, existing transaction isolation, earlier v1 responses and both immutable paper fixtures. Identity orders time for every private endpoint. The final observation covers failed reads and denied selection. After an unlocked control read, recheck one deployment row and discard a changed generation. A savepoint keeps this last check from losing an expiry decision on a recoverable database error. The browser obtains the session independently and renders Stop before book and worker results. Revision 004 enforces same-session prerequisites and preserves the legacy boundary. Operations reconciles worker outcomes with activity intervals only during recovery. No new module, runtime package, external effect or change of financial authority. The [remediation record](../reviews/01%20-%20Application%20Foundation%20Remediation%203.md) identifies the build, commands, independent checks still required and limits of the retained evidence. Fresh offline Setup and the individual suites passed. Three consecutive All runs each passed the same 152 mandatory cases across Windows PowerShell 5.1 and PowerShell 7.6.9. [Review 04](../reviews/01%20-%20Application%20Foundation%20Review%204.md) subsequently failed. Owner acceptance remains open.

### Remediation 04 scope

**28 December 2026 · C / High · Implementation scope.** Preserve the four owners, existing HTTP shapes, direct Stop, deployment generations, transaction boundaries and isolated A/B fixtures. Keep the modular monolith and existing dependencies. The [seven acceptance branches](#required-extensions-after-review-04) define the required behavior. See the [Remediation 04 record](../reviews/01%20-%20Application%20Foundation%20Remediation%204.md) for implementation and verification evidence.

- **Dashboard and Identity.** Use one [control reducer](../design/12%20-%20Dashboard%20and%20User%20Experience.md#one-control-state-per-dashboard) and separate [observed time from deadline protection](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence). Preserve the ability to Stop without the catalog or worker. Keep existing deadline denial, revocation, receipt and stale-response guarantees.
- **Operations, Policy and Portfolio.** Apply the [history and completeness rules](../design/11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification). Keep book reconciliation and worker retry checks off the control path. Preserve migrations 001–004. Stage any shared view change under a new Operations-owned revision with Policy review. Follow the [isolated recovery procedure](../design/20%20-%20Deployment%20and%20Infrastructure.md#i01-isolated-fixture). If the transition fails, preserve the offline source and latest evidence. Repair forward if newer activity exists.
- **Architecture checks.** Limit automated checks to [specified examples and supported forms](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md#4-architecture-checks). Document blind spots. No general SQL parser or new runtime component is required.

Before coding, confirm migration and upgrade paths and document competing operations and lock order. Keep credential checks short and acquire the session before deployment for commands. At handoff record the build, actual impact, evidence and unresolved limits.

#### Pre-implementation impact check · 28 December 2026

Confirmed against the 49-file Chrome baseline `0AAD57D09817FEB21E5A0C2A5D86C91D2038F557F267DEE00208C12CC513C3A1`, including untracked files. Foundational, high impact. Replace parallel dashboard status and preview tracking with one reducer. Keep cancellation for transport. Identity supplies the guarded sample separately from its durable maximum to bootstrap readers. Preserve short observation commits on either side of reads, session then deployment locking for competing commands and atomic state, receipt and audit. No new locks for polls, context changes or direct Stop.

Operations owns revision 005 with Policy review required for the shared control verdict. Preserve 001–004, apply in order on fresh installs or stopped sibling copies of 1–4, invalidate transient authority and check the candidate before activation. Preserve the offline source on failure and repair forward after new activity. Recovery alone compares session references to Portfolio identities and bounds retries using existing worker intervals. Preserve job then pulse locking and the existing lease. Reuse Portfolio fixture definitions on reads and constrain Fast checks to documented examples. Verify the seven paired branches, v1 contracts, all prior required cases, cold drills and staged paths before handoff.

#### Actual impact · Remediation 04 · 29 December 2026

Codex implemented the planned changes for the four owners and assembled them in bootstrap. The status reducer, guarded observations, Operations-owned revision 005, isolated book and retry checks, Portfolio membership check and bounded architecture checks use existing contracts. No new table, runtime dependency, owner edge or lock order. The worker claim and direct Stop path are unchanged. The shared view now requires bootstrap first in sequence. Stage stopped revisions 1–4 on a copy and preserve the original. Recovery alone performs the book join.

The 51 implementation inputs hash to `ED95D996B8DBDDD0BB82C6F25B350B000E7E7AF2DB20C40D436C912C4B4F2038`. The 169 mandatory cases retain the Chrome baseline and add ten Fast, seven Integration and two Browser regressions. Setup, Fast (54), Integration (104), Chrome Browser (11) and three consecutive All runs (169 each) passed on that fingerprint. The owner-requested pause between runs 1 and 2 did not change the candidate. See [execution and open gates](../reviews/01%20-%20Application%20Foundation%20Remediation%204.md#9-verification-record). [Review 05](../reviews/01%20-%20Application%20Foundation%20Review%205.md) subsequently failed. Owner acceptance remains open.

### Remediation 05 · pre-implementation assessment · 29 December 2026

**C · High.** Codex confirmed the preceding fingerprint and 169 mandatory IDs including the untracked implementation. Keep the four owners, ports, READ COMMITTED and v1 JSON exchanges. Separate dashboard feedback by responsibility and derive holdings presentation from existing Portfolio evidence. Preserve cancelation, generation ordering, independent signed-in Stop and session revocation. Bootstrap must publish Identity’s final guarded sample after Policy checks, with the original preview issue time available separately to the browser. No extra clock, storage, client library or module edge.

Preserve session → deployment → preview locking, tentative command effects and atomic Operations receipt and audit. Test a blocked preview, reversal, replay and a witnessed disconnect. Exercise a real health timeout with Stop still available. Retain job → pulse locking and lease boundaries. Remove retry capacity arithmetic from isolated recovery. Verify failed and completed outcomes, gap evidence, direct Stop, cold restore and upgrades 1–4 to 005. No migration change. Roll back code and UI together on a stopped copy, retaining the latest data and restrictions. If earlier verification disagrees, preserve the source offline for forward repair. Use one final All run and independent review before acceptance.

**Actual impact · 29 December.** Codex implemented the planned separation of dashboard state, final observation and time handling, holdings labels, worker scope revision and disconnect proof. The private bootstrap helper returns guarded results. The additive preview header preserves v1 bodies. Saturating the diagnostic counter prevents overflow from stopping resumption. No new dependency, schema, lock or owner edge. Stopped upgrades 1–4 and cold drills passed. The 55-file candidate hashes to `C9FE9F39AF313A166288BA652513F244B59E84D78516BF5C2F7D7975B1E45CE0`. One `.\scripts\Check.ps1 -Suite All` run passed all 175 mandatory cases in 377.75 s (385.58 s wall time). Fast 54, Integration 107 and Chrome 14. Exit 0, zero missing, skipped or failed cases. Shutdown and temporary cleanup passed. See [Remediation 05](../reviews/01%20-%20Application%20Foundation%20Remediation%205.md) for focused evidence and limits. No unresolved automated blocker. Independent Review 06, physical checks and owner acceptance remain open.

### Remediation 06 · R6-01 impact assessment · 30 December 2026

**Localized correction within the existing foundation · Regression verification.** Operations checks the pending opening lease in direct verification and the stopped-copy drill (T08, ARCH6). A committed tick at the deadline must renew the lease or finish the job. Compare recorded times only. Preserve the job → pulse transaction, inherited evidence limits, completed work, diagnostic scope and independent Stop. Exercise +29, renewal at +30, the obsolete pair, +31 and +60. No schema or interface change. On rollback preserve the latest evidence offline and withhold any disputed copy pending forward repair.

**Actual impact · [Remediation 06](../reviews/01%20-%20Application%20Foundation%20Remediation%206.md).** Codex changed only the pending-job check in Operations and added one mandatory integration case. The focused case failed before the change and passed afterward, including direct and cold rejection, valid renewal, completion once and independent Stop. No scheduling, transaction, interface, migration or diagnostic scope change. One `.\scripts\Check.ps1 -Suite All` run passed all 176 mandatory cases in 431.63 s (441.60 s wall time). Fast 54, Integration 108 and Chrome 14. Exit 0, zero missing, failed or skipped cases. PostgreSQL shutdown and temporary cleanup passed. Independent verification subsequently passed. See section 6 for owner exceptions.

## 2. First owner experience

On sign-in, show a narrow status strip and a portfolio table. On initial load, reload or reconnect with an existing session, [render the controls independently](../design/12%20-%20Dashboard%20and%20User%20Experience.md#i01-first-render-and-reconnect) while portfolio information loads. Keep the stop visible at narrow widths and reachable by keyboard even inside the release dialog. Display the latest verified observation and service heartbeat independently. A new heartbeat cannot refresh an old holding.

```text
AMI     FIXTURE · Paper A                No submission adapter     [Stop automation]
Automation stopped                     Deployment · Local test      [Review release]

Portfolio overview                      As of 22 Dec 2026 · 09:00 CST (UTC−06:00)
Equity       $12,000.00                 Cash        $3,000.00
Holdings      $9,000.00                 Commitments      $0.00

Instrument                Type          Units          Mark          Value
Example Semiconductor     Stock            10       $300.00      $3,000.00
Example Technology Fund   ETF              20       $150.00      $3,000.00
Example Coin              Crypto           60        $50.00      $3,000.00

System health     Database · Connected    Worker · Current    External calls · Disabled
```

The mockup shows the state after activation. Use distinct messages for “Manual stop clear,” “Automation stopped” and “Stop status unknown.” Keep “No submission adapter” visible in every state. Explain that the fixture does not represent actual holdings. Do not show an invented gain, risk score or recommendation. Display a reason for unavailable metrics. Avoid navigation to empty future modules.

### Fixture contract

Seed version `opening-v1` as of `2026-12-22T15:00:00Z`. Give each book its own durable ID. Use a fixed clock in automated cases. For a demonstration on another date, show the actual fixture timestamp and its age.

```json
{
  "fixture": "opening-v1",
  "as_of": "2026-12-22T15:00:00Z",
  "currency": "USD",
  "cash": "3000.00",
  "debt": "0.00",
  "committed": "0.00",
  "holdings": [
    {"instrument": "fixture:protected-share", "kind": "stock", "units": "10", "mark": "300.00"},
    {"instrument": "fixture:tech-fund", "kind": "etf", "units": "20", "mark": "150.00"},
    {"instrument": "fixture:large-coin", "kind": "crypto", "units": "60", "mark": "50.00"}
  ]
}
```

Initialize an isolated test deployment with paper books A and B. A uses the opening fixture. B uses a separate $500 cash-only fixture. Neither book has spending authority. The fixture label `protected-share` identifies a future test instrument. Only an active policy can establish protection. Never add A and B together. Repeating an identical seed in the same book reuses the stored version. Conflicting data under the same fixture identity fails validation. Resetting a demonstration creates a new book with provenance.

Compute the fixture projection server-side from decimal strings. A has $9,000 invested plus $3,000 cash. A missing mark makes that line and verified total unavailable. Check instrument membership against the [known fixture revision](../design/11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification) on every read, even after successful verification. An incomplete set also suppresses verified invested value and equity. State the reason and leave known cash and quantities visible. Keep this arithmetic behind the same projection contract I03 will implement for real portfolios.

## 3. Implementation sequence

Work in order. End each task with a runnable check. Use the paths and test suites in [development standards](00%20-%20Development%20Standards.md).

| Task | Implementation work | Completion evidence |
| --- | --- | --- |
| I01.1 · Establish the workspace | Inspect existing Git state. Initialize a project repository only if needed at implementation time. Add ignore rules, `AGENTS.md`, `STATUS.md`, `README.md`, manifests, dependency locks and scripts. Set up the module import checks and isolated invalid examples. | Clean setup instructions identify the exact versions, test isolation, private file locations and recovery steps. No credential or generated data tracked. |
| I01.2 · Create storage | Add migrations and a table owner map for the records below, application roles, constraints, transaction handling, injected clock and fixture importer. | Install on an empty isolated database, rerun without duplicating seeds and demonstrate rollback of a failed write. |
| I01.3 · Authenticate one owner | Serve the built client and API on one local HTTPS origin. Bootstrap a single owner through a local interactive setup command. Establish, renew, revoke and expire server sessions. | Anonymous access cannot reveal holdings. Another machine cannot connect. A revoked session fails even from loopback. |
| I01.4 · Project a snapshot | Build authorized book selection, immutable snapshot retrieval, valuation projection, accessible portfolio table and time formatting. | A and B display distinct totals. Missing values, stale reads and wrong-context responses are handled explicitly. |
| I01.5 · Implement controls | Add a direct stop command, durable control generation, audit event, status query and separately confirmed release. Serialize changes on one deployment record. | Repeated commands, lost acknowledgements and overlapping stop and release requests pass the ordering tests below. |
| I01.6 · Run and recover the worker | Add a bounded database-backed heartbeat and an idempotent fixture check job. Record start, last success, failure and restart gaps. Exercise an isolated restore. | Terminating the worker leaves the authenticated stop reachable. Recovery preserves control state and avoids replaying completed jobs. |
| I01.7 · Verify and hand off | Run all local suites, inspect logs for synthetic secret markers, independently review the change, demonstrate it and record the result. | Reproducible evidence for every I01 test and a documented interface for I02. |

### Proposed records

Implement only the portions of [design 11](../design/11%20-%20Database%20and%20Data%20Structures.md) needed here.

- Keep the deployment identity and control generation separate from the selected book. Only the one-time bootstrap of an empty fixture installation creates an initial control row. Set generation 0 and manual stop clear explicitly. Record the bootstrap and keep the submission adapter absent. A missing row on an existing installation is an error. Never recreate it as clear on restart.
- Store owner, session, expiry, current context, release preview and command receipt. Use a maintained authentication library with a salted password verifier following [OWASP password storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). Keep the input hidden and out of command arguments, logs and seed data. No default credentials or public registration.
- Store book, fixture instrument references, immutable snapshot, snapshot lines, fixture import identity and provenance. Keep instrument IDs opaque in I01. I02 introduces the product catalog without reinterpreting a fixture symbol. Apply book-scoped keys and server-authorized context. Reject a request that supplies a book ID inconsistent with the session.
- Store job, lease, heartbeat, append-only audit event and the accepted result of each control command. Preserve event sequence and UTC time. A log line cannot substitute for a durable command result.

## 4. Application contract

Proposed paths share `/api/v1`. Validate authentication, origin and CSRF for state changes, including local use. Preserve the ten original method and path combinations. Session retrieval brings the total to eleven operations on nine paths. Test its shape separately and extend the exact route inventory. Keep the original v1 examples unchanged. Do not return secret values or raw exceptions.

| Operation | Server behavior |
| --- | --- |
| `POST /session`, `DELETE /session` | Authenticate and rotate the opaque session ID. Sign-out revokes it and invalidates open previews. |
| `GET /session` | Validate the existing opaque session without reading the catalog, holdings, worker or control history. Return only `{"csrf": "<session CSRF token>"}` with `Cache-Control: no-store`. Never return the session cookie value. |
| `GET /context`, `POST /context/book` | Return permitted books, selected book, mode and context version. A valid switch increments that version and invalidates obsolete previews. |
| `GET /portfolio` | Use the authorized book. Return snapshot ID, source, as-of time, context version, lines, decimal totals and missing-data reasons. |
| `GET /health` | Return authenticated component status, server time, last verified worker activity and any gap. Keep account values out of diagnostics. |
| `GET /control` | Return deployment ID, persisted stop state, generation and verification time. An unreadable record yields unavailable status. |
| `POST /control/stop` | Accept a unique command ID through the direct authenticated path. Operate on the deployment regardless of selected book. No second dialog or model call. |
| `POST /control/release-preview` | Prepare a one-use preview bound to the owner session, deployment, current context, stop generation and expiry. Include the issue time as `X-AMI-Preview-Issued` and the final guarded observation as `verified_at`. Show exactly which restriction would clear. |
| `POST /control/release` | Require recent authentication, explicit confirmation and current preview. Consume it atomically with the audited release. |

**Session retrieval.** Use the existing HTTPS origin and cookie. Keep the CSRF value in memory. This query neither signs in nor rotates credentials. Return 401 for an absent or invalid session and 503 for an unavailable service. An existing session can submit Stop while the portfolio is unavailable. New sign-in still requires a default book. Preserve authenticated origin and CSRF checks on commands.

**Time.** Follow [design 28 §4](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence). Commit the session maximum and any invalidation before returning private data. Use actual final guarded UTC for health and verification time. Preserve observation time and generation separately from response time. Require verified current context and control state for release.

**Command identity.** Scope each command ID to the authenticated owner and deployment. Verify the operation and original terms before returning any previous receipt. Reject reuse with different terms, including reuse of a stop ID for release. Validate and consume release previews with the control row locked.

### Control transitions

For Stop and release, lock the session before the deployment control row. Keep catalog waits outside these locks. The following outcomes apply to a verified session and deployment. Let `g` denote the current generation.

| Input | Required outcome |
| --- | --- |
| Successful book switch | Advance the context version once with its audit. Old previews become invalid. Preserve `g` and deployment state. |
| Distinct Stop from either book | Set stopped at `g + 1`, even when already stopped. Invalidate earlier previews. No portfolio version is required. |
| Prepare review while stopped | Keep `g` stopped. Bind a one-use preview to the session, deployment, book, context version, generation and deadline. |
| Confirm a valid review | Consume once and clear only the manual stop at `g + 1`. A newer Stop defeats an earlier preview. A Stop committed after release sets the restriction again. |
| Identical authorized retry | Return the original receipt and current verified state separately. No additional audit, generation change or preview consumption. Reject changed terms. |
| Expiry or revocation | Deny stale authority, retain invalidation and roll back tentative effects. A reversal within session validity blocks release while preserving Stop. |
| Unverified history or uncertain commit | Show unknown and withhold dependent work. Reconcile the command before retrying. Never recreate missing state as clear. |

Commit each new activation or release with its generation, receipt and audit in one transaction. Acknowledge only after commit.

If the response is lost, show unknown status and read the persisted state. A release preview must never be confirmed automatically on reconnection. A stale portfolio view must still expose the direct stop control to a valid session. A transport retry uses the same command ID. A fresh press of Stop creates a new command ID. If the database cannot commit the stop, report uncertainty and keep automation unavailable. A displayed stale snapshot must not imply an operational connection. Ignore late portfolio responses from a previous book context.

The [dashboard control state](../design/12%20-%20Dashboard%20and%20User%20Experience.md#one-control-state-per-dashboard) governs every control message and action. Contradictory or unverifiable preview feedback immediately invalidates the current display. Disable release, preserve direct Stop for a valid session and reread persisted state. A successful newer verification must retire stale control errors.

## 5. Acceptance cases

Use a fresh deployment or explicitly reset test fixtures between independent scenarios. The full suite includes database and browser checks. Run each injected failure from its own known starting state. A failing mandatory branch fails its case. Classify additional findings under [design 21](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md#independent-iteration-review). Record requirement IDs with each result.

| Case | Exercise | Expected observation | Supports |
| --- | --- | --- | --- |
| I01-T01 | Start from an empty database. Test local sign-in, remote access and an untrusted origin. | Authenticated loopback HTTPS works with the documented certificate checks. No LAN exposure or cross-origin state change. | OP-01, AU-04 |
| I01-T02 | Expire or revoke a session with an open preview. Attempt a command without CSRF validation. | No mutation or private disclosure. Reauthentication and a fresh preview are required for release. | AU-04, UX-02 |
| I01-T03 | Import A twice. Remove one mark in a distinct fixture. | One opening snapshot for A, $12,000 equity, $3,000 cash, 09:00 CST. Missing mark never becomes $0. | PF-01, UX-01, OP-02 |
| I01-T04 | Switch to B while an A response is delayed. Try a mismatched snapshot reference. | B remains $500. No mixed totals or disclosure. Prior snapshot retained. | MD-08, UX-03 |
| I01-T05 | Interrupt the worker and activate stop from B. Restart services and view A. | One persisted activation. Both views show the deployment stop. No reliance on inference, webhook or worker. | RK-05, OP-03, OP-05 |
| I01-T06 | Lose a stop reply. Retry the same command. Prepare release, then activate a distinct stop from another view. | One receipt for the retry. Newer stop defeats old release. Fresh confirmed release clears only the current manual stop. | RK-05, AU-04, UX-03 |
| I01-T07 | Advance the clock through a worker outage and repeated Central hour. Disconnect storage during a stop. | Gap shown with distinct UTC instants. No false confirmation. Status and controls recover from durable state. | OP-01, OP-02, RK-05 |
| I01-T08 | Restore a copy in isolation with jobs disabled. Test missing control state separately. | Exact fixture balances, audit continuity and retained stop on a complete copy. An uncertain copy cannot resume work. | OP-01, UX-03, RK-05 |
| I01-T09 | Inspect routes, dependencies, outbound requests, logs and browser payloads. | No live submission capability, external calls, embedded keys or leaked synthetic credentials. | PF-02, OP-03, OP-05 |

### Required extensions after Review 03

These are additional branches of the existing cases. Use independent expected outcomes, controlled clocks and observable database barriers. Record the original failure plus another ordering or entry point. Check stored effects and the owner-visible result.

- **T02 and T06 · H1.** Exercise health and control reads, preview, confirmation and retries immediately before, at and after their applicable deadlines. Rewind after an observed expiry, including when time changes within a read. Check the stored session and command records. Expired authority stays invalid, an expired session receives no private data and a refused release creates no receipt. Reverse the delivery order of two valid reads. A still-valid session retains Stop after an in-session reversal.
- **T05 · H2.** Hold the catalog unavailable through authenticated first render, reload and reconnect. Activate Stop by keyboard and confirm the stored generation, receipt, audit and visible acknowledgement before unblocking. Exercise web-only mode, modal access, pending polls, 401, service failure and a lost response. Retain both logout orderings.
- **T06 and T08 · H3.** Compare a preview predating its same-session activation or context with valid equal timestamps, different sessions and audit gaps. Check startup, status, preview, commands, replay, worker admission and restore. Contradictions must yield unknown status, no release, no dependent work and a failed drill.
- **T08 · M1.** Reject a job completion before first activity on fresh storage and a success or failure inside a known gap. Accept valid interval endpoints and documented legacy evidence. Worker-only damage must leave direct Stop available. Test fresh initialization and populated upgrades from 1, 2 and 3 in isolation.
- **T05 and T07 · L1.** Without a first heartbeat expect Waiting even after a minute. After a valid pulse expect Current until the 15-second threshold, then Delayed. Check unresolved failure precedence and continued access to Stop.

### Required extensions after Review 04

Retain these seven branches with R4-05 revised below. R4-07 is a required ARCH3 example because this revision explicitly requires the checker to accept ordinary prose. Retain T01–T09 and the earlier extensions. Add each regression and its permitted counterpart to the required inventory. Keep deliberately damaged data confined to disposable fixtures. Include the [migration and recovery rehearsal](../design/20%20-%20Deployment%20and%20Infrastructure.md#i01-isolated-fixture) in T08.

| Review finding and scope | Exercise | Required result |
| --- | --- | --- |
| R4-01 · High · T06, ARCH6–7 | Hold polling at stopped generation 1. Release in another session to clear generation 2. Request a preview in the first view. Separately force an unavailable preview. Resume verification, then Stop at generation 3 and deliver an older reply. | On contradictory 409 or unverifiable 503 show only unknown as current, hide release and start a fresh read. Verify clear 2 then stopped 3 on the same page. Repeat with a lost command response and recheck without navigation. No contradictory message, stale action or older result survives. Preserve unrelated errors and direct Stop. |
| R4-02 · High · T06, T08, ARCH6 | Keep counts and timestamps intact while placing bootstrap after a dependent event. Separately reference an absent book consistently throughout a modern session. Compare with valid gaps, equal times and a legacy prefix. | Bad bootstrap order yields unknown status, denied preview, commands and replay, a withheld worker at startup and on the next tick, and a failed cold drill. The absent book fails isolated recovery. Valid counterparts pass. Demonstrate Stop during an unrelated catalog stall. |
| R4-03 · Medium · T07, ARCH6 | Sign in both clients before 15:01 UTC. Record a 15:05 pulse and let only one client read it. Rewind to 15:01. Have both read at 15:01, 15:03 and catch-up without a new pulse. | With no unresolved failure, both show Delayed while the pulse is in the future. A Stop commits at 15:03 and verification reports actual UTC. Both show Current at 15:05:00 and Delayed at 15:05:15. Retain the session maximum, reversal block and T02 expiry protections. |
| R4-04 · Medium · T03, ARCH6 | After opening verification succeeds, reopen A with the ETF line missing. Compare with a missing mark, intact A and cash-only B. | API and dashboard explain the incomplete snapshot and withhold verified totals. Retain known cash and lines. Never present $9,000 as complete equity. Intact A remains $12,000 and B remains $500. The incomplete copy fails the drill. Preserve Stop and the completed job. |
| R4-05 · revised by R5-02 · T08, ARCH6 | Exercise real failures, retries at +29 and +30 seconds, recorded gaps, inherited evidence and a distorted diagnostic total. | No early retry. Permit retry at equality. Verify current job, outcome, lease, intervals and audit on recovery. Completed work stays complete. Worker-only uncertainty never gates Stop. Retire historical retry-count reconstruction and capacity checks only for this synthetic job. |
| R4-06 · Medium · ARCH1–2 | Pair workflow SQL reads and presentation database-driver use with approved public readers and presentation imports. Compare implicit host-zone conversion with an explicitly supplied zone. | Reject each prohibited example and accept its permitted counterpart. Report enforcement limits separately from application behavior. |
| R4-07 · Low · ARCH3 | Compare the message “Please update your records” with a real cross-owner write and a valid owner write in database-call contexts. | Ordinary prose and authorized writes pass. Reject the foreign write and flag unsupported writes for review. |

### Required extensions after Review 05

| Finding | Additional acceptance evidence |
| --- | --- |
| R5-01 · T06–07, ARCH6–7 | Inspect the whole dashboard during a real health timeout while clear and stopped. Verify direct Stop before unblocking, health recovery, genuine control failure and fresh verification, independent portfolio errors and superseded replies. Only control state supplies the verdict. |
| R5-02 · T08, ARCH6 | Apply revised R4-05 and [design 11](../design/11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification). Reject an invalid lease even when the diagnostic count is plausible. No exception for financial attempts or audit. |
| R5-03 · T06–07, ARCH6 | Compare Stop, replay, preview and release with the final guarded UTC sample under fixed and advancing time, a PostgreSQL wait and reversal. Preserve deadlines, event times and receipt identity. Count elapsed delays once. |
| R5-04 · T03, ARCH7 | Move between intact A, missing lines, missing marks, all lines unavailable and cash-only B. Preserve reliable facts and show neither zero exposure nor a definitive count for incomplete holdings. |
| R5-05 · T07, ARCH6–7 | Witness the tentative control write and actual disconnect outside handler assertions. Require failure, no partial commit and safe same-ID recovery. |

R5-06 and R5-07 are [bounded tooling advisories](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md#4-architecture-checks). Preserve the existing checks. For Review 06 apply the [independent review procedure](00%20-%20Development%20Standards.md#independent-review-procedure) to specification 0.9, T01–T09, ARCH1–7 and these extensions. Reuse matching handoff evidence. Owner-only checks remain required.

**Architecture checks.** Apply [ARCH1–7](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md#4-architecture-checks), including paired M2 examples for nested workflows, layer direction, nondeterminism and SQL targets. In Fast, demonstrate rejection of a private import, a cycle and a framework dependency in a domain using isolated examples. In Integration, check the migrated owner map and grants, replay the saved snapshot contract, and interrupt a stop between its state write and audit insert. Verify that the control change, receipt and audit either all commit or all roll back. Extend I01-T09 to inspect worker registrations and credential resolvers as well as routes. In Browser, check that the displayed book and control generation match the persisted result after a restart. Include these checks in All.

**Exit evidence.** Use Windows PowerShell 5.1 and Google Chrome only. Require one successful All run on the final candidate under the [verification frequency rules](00%20-%20Development%20Standards.md#verification-frequency). Retain the 150-case Chrome baseline in the [expanded inventory](../../backend/tests/required.txt) while preserving its functional scenarios, including immediate and delayed expiry. Historical dual-browser and dual-shell results do not set current requirements. Verify zero missing, skipped or failed mandatory cases, successful shutdown and cleanup. Require an independent pass for the automated and inspectable portions of T01–T09 and ARCH1–7 on the same build before the walkthrough. Record the physical T01 access check and independent T08 restore comparison as separate owner gates.

I01 proves control persistence and owner interaction. The test for a stop racing an actual sender belongs to I12. The restore here cannot certify a production recovery objective.

**I01-T06 reference trace.** From generation 0, stop S1 commits generation 1. Retrying S1 returns its receipt without advancing the counter. Issue preview P1. Stop S2 commits generation 2. Reject P1, then use a fresh preview to release at generation 3. Replay S1 after release. Its receipt still identifies generation 1 and the latest status is clear at generation 3. Attempt to reuse S1 for release and expect rejection. In a separate run, release P1 before S2 and verify the final state is stopped at generation 3.

## 6. Owner walkthrough and completion

[M0 owner decision](../reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) closes M0 for restricted I02 development. Unchecked evidence and checkpoint items carry forward in the [backlog](../Backlog.md). The procedure below remains the full acceptance standard.

After independent verification succeeds, use a designated isolated fixture on the reviewed build. Preserve existing installations offline. Include the [Review 02 owner checks](../reviews/01%20-%20Application%20Foundation%20Review%202.md#6-limits-owner-acceptance-and-i02-readiness), including the second-machine check and isolated restore comparison. Record any unverified steps separately.

1. Start the fixture profile using the documented local command. Confirm the origin, sign in and identify the mode before reading any balance.
2. Compare A's three holdings and cash with the fixture. Switch to B and confirm the $500 balance.
3. If the deployment is already stopped, inspect the active state first. Press stop from B. Switch to A, restart the application and confirm that the same deployment remains stopped.
4. Use a separate fresh web-only fixture to verify Waiting before any heartbeat. On the main fixture pause a previously active worker and confirm Delayed after 15 seconds. Verify Stop still works. Separately simulate a lost response and confirm uncertainty until the dashboard reads the stored result.
5. Preview release, cancel it and verify that the stop remains active. Confirm a fresh release. Both books still have no submission route.

- [ ] Setup, migrations, fixtures and all nine cases are reproducible on the owner’s Windows configuration.
- [x] Record the Remediation 04 commands, results, independent review and remaining limits in `STATUS.md` and [traceability](00%20-%20Requirements%20Traceability.md).
- [x] Verify worker guidance and document the tested upgrade and restore path for revision 004.
- [x] Verify revision 005 on fresh and staged installations, including stopped revisions 1–4 and isolated cold drills.
- [x] Compare Remediation 04 with its impact assessment, verify earlier callers and record the candidate fingerprint and residual limitations.
- [x] Record the independently reviewed build and limitations from Review 05.
- [x] Record [Review 06](../reviews/01%20-%20Application%20Foundation%20Review%206.md) on Remediation 05 and the R6-01 correction.
- [x] Obtain independent regression verification of R6-01 on Remediation 06 and record the owner’s decision.
- [x] Hand I02 the authorized context, snapshot projection, worker, clock, control and audit interfaces at reviewed I01 checkpoint `cbd8f68dc92186c666e2da59de37f1ce565e3d9b`. The restrictions in the owner decision still apply.

**Planning handoff.** The [I01 checklist record](../../STATUS.md#i01-planning-handoff) covers I02–I06. Carry all [owner exceptions](../Backlog.md) forward.

[Continue to I02 · Kraken integration](02%20-%20Kraken%20Integration.md)
