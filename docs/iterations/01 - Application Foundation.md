# I01 · Application foundation

**Implementation specification 0.3 · 23 December 2026** · Planned · [Plan](00%20-%20Iteration%20Plan.md) · [Standards](00%20-%20Development%20Standards.md) · [Next · Kraken integration](02%20-%20Kraken%20Integration.md)

**Owner outcome.** On the Windows PC, sign in to AMI, inspect a clearly labeled synthetic account, activate a persistent master stop and verify it after restarting the application. A lost connection must never produce a false success message.

**Exit sought.** M0 in [the roadmap](../design/22%20-%20Development%20Roadmap.md). This iteration establishes the application and its safety boundaries. It exercises parts of PF-01, PF-02, MD-08, AU-04, RK-05, UX-01–UX-03 and OP-01–OP-03, OP-05. Full financial and operational acceptance comes later. Follow [architecture](../design/02%20-%20System%20Architecture.md), [storage](../design/11%20-%20Database%20and%20Data%20Structures.md), [dashboard](../design/12%20-%20Dashboard%20and%20User%20Experience.md), [security](../design/15%20-%20Security%20and%20Credential%20Management.md), [recovery](../design/20%20-%20Deployment%20and%20Infrastructure.md) and the [test specification](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md).

## 1. Scope and entry checks

| Include in I01 | Defer |
| --- | --- |
| One authenticated owner, loopback HTTPS, React dashboard, FastAPI API, PostgreSQL and one background worker | Cloud access, mobile, multiple users and remote tunnels |
| Versioned fixtures, isolated books, stored snapshot lines, display arithmetic, status, timestamps and audit trail | Real account intake in I02, portfolio engine in I03, live marks in I04 and drawdown logic in I05 |
| Deployment-wide stop state, separate release flow, simulated job, restart and isolated restore | Trade approvals, reservations, order adapters, hosted inference, Discord and paid requests |

Inspect the current repository before adding files. Confirm a supported Windows runtime, local PostgreSQL access, a trusted certificate for the chosen loopback name, and an isolated test database are available or document how to provision them. A new installation must not weaken browser trust, open the firewall or reuse a database just because a default connection succeeds.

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

**Actual impact** remains pending implementation and independent review. Record deviations, observed checks, recovery evidence and residual risk here at close.

## 2. First owner experience

On sign-in, show a narrow status strip and a portfolio table. Keep the stop visible at narrow widths and reachable by keyboard even inside the release dialog. Display the latest verified observation and service heartbeat independently. A new heartbeat cannot refresh an old holding.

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

Compute the fixture projection server-side from decimal strings. A has $9,000 invested plus $3,000 cash. A missing mark makes that line and verified total unavailable. Leave known cash and quantities visible. Keep this arithmetic behind the same projection contract I03 will implement for real portfolios.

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

Proposed paths share `/api/v1`. Validate authentication, origin and CSRF for state changes, including local use. Contract tests bind response shapes to the browser. Do not return secret values or raw exceptions.

| Operation | Server behavior |
| --- | --- |
| `POST /session`, `DELETE /session` | Authenticate and rotate the opaque session ID. Sign-out revokes it and invalidates open previews. |
| `GET /context`, `POST /context/book` | Return permitted books, selected book, mode and context version. A valid switch increments that version and invalidates obsolete previews. |
| `GET /portfolio` | Use the authorized book. Return snapshot ID, source, as-of time, context version, lines, decimal totals and missing-data reasons. |
| `GET /health` | Return authenticated component status, server time, last verified worker activity and any gap. Keep account values out of diagnostics. |
| `GET /control` | Return deployment ID, persisted stop state, generation and verification time. An unreadable record yields unavailable status. |
| `POST /control/stop` | Accept a unique command ID through the direct authenticated path. Operate on the deployment regardless of selected book. No second dialog or model call. |
| `POST /control/release-preview` | Prepare a one-use preview bound to the owner session, deployment, current context, stop generation and expiry. Show exactly which restriction would clear. |
| `POST /control/release` | Require recent authentication, explicit confirmation and current preview. Consume it atomically with the audited release. |

**Command identity.** Scope each command ID to the authenticated owner and deployment. Verify the operation and original terms before returning any previous receipt. Reject reuse with different terms, including reuse of a stop ID for release. Validate and consume release previews with the control row locked. If release commits first, a subsequent stop sets the restriction again. If a new stop commits first, the older preview must fail.

**Control ordering.** Lock the authoritative control row. For a new authenticated stop command, set the stop, advance generation and commit the command receipt and audit record together. A distinct stop advances generation even if already stopped, invalidating older release previews. An identical retry returns the historical receipt once authorized. Return the latest control state separately. A successful release clears only the manual stop and advances generation. Reject stale or reused previews except for retrieval of an identical command receipt. Never make stop activation depend on a current portfolio version.

If the response is lost, show unknown status and read the persisted state. A release preview must never be confirmed automatically on reconnection. A stale portfolio view must still expose the direct stop control to a valid session. A transport retry uses the same command ID. A fresh press of Stop creates a new command ID. If the database cannot commit the stop, report uncertainty and keep automation unavailable. A displayed stale snapshot must not imply an operational connection. Ignore late portfolio responses from a previous book context.

## 5. Acceptance cases

Use a fresh deployment or explicitly reset test fixtures between independent scenarios. The full suite includes database and browser checks. Run each injected failure from its own known starting state. A single failing subcase fails its case. Record requirement IDs with each result.

| Case | Exercise | Expected observation | Supports |
| --- | --- | --- | --- |
| I01-T01 | Start from an empty database. Test local sign-in, remote access and an untrusted origin. | Authenticated loopback access works over trusted HTTPS. No LAN exposure or cross-origin state change. | OP-01, AU-04 |
| I01-T02 | Expire or revoke a session with an open preview. Attempt a command without CSRF validation. | No mutation or private disclosure. Reauthentication and a fresh preview are required for release. | AU-04, UX-02 |
| I01-T03 | Import A twice. Remove one mark in a distinct fixture. | One opening snapshot for A, $12,000 equity, $3,000 cash, 09:00 CST. Missing mark never becomes $0. | PF-01, UX-01, OP-02 |
| I01-T04 | Switch to B while an A response is delayed. Try a mismatched snapshot reference. | B remains $500. No mixed totals or disclosure. Prior snapshot retained. | MD-08, UX-03 |
| I01-T05 | Interrupt the worker and activate stop from B. Restart services and view A. | One persisted activation. Both views show the deployment stop. No reliance on inference, webhook or worker. | RK-05, OP-03, OP-05 |
| I01-T06 | Lose a stop reply. Retry the same command. Prepare release, then activate a distinct stop from another view. | One receipt for the retry. Newer stop defeats old release. Fresh confirmed release clears only the current manual stop. | RK-05, AU-04, UX-03 |
| I01-T07 | Advance the clock through a worker outage and repeated Central hour. Disconnect storage during a stop. | Gap shown with distinct UTC instants. No false confirmation. Status and controls recover from durable state. | OP-01, OP-02, RK-05 |
| I01-T08 | Restore a copy in isolation with jobs disabled. Test missing control state separately. | Exact fixture balances, audit continuity and retained stop on a complete copy. An uncertain copy cannot resume work. | OP-01, UX-03, RK-05 |
| I01-T09 | Inspect routes, dependencies, outbound requests, logs and browser payloads. | No live submission capability, external calls, embedded keys or leaked synthetic credentials. | PF-02, OP-03, OP-05 |

**Architecture checks.** In Fast, demonstrate rejection of a private import, a cycle and a framework dependency in a domain using isolated examples. In Integration, check the migrated owner map and grants, replay the saved snapshot contract, and interrupt a stop between its state write and audit insert. Verify that the control change, receipt and audit either all commit or all roll back. Extend I01-T09 to inspect worker registrations and credential resolvers as well as routes. In Browser, check that the displayed book and control generation match the persisted result after a restart. Include these checks in All.

I01 proves control persistence and owner interaction. The test for a stop racing an actual sender belongs to I12. The restore here cannot certify a production recovery objective.

**I01-T06 reference trace.** From generation 0, stop S1 commits generation 1. Retrying S1 returns its receipt without advancing the counter. Issue preview P1. Stop S2 commits generation 2. Reject P1, then use a fresh preview to release at generation 3. Replay S1 after release. Its receipt still identifies generation 1 and the latest status is clear at generation 3. Attempt to reuse S1 for release and expect rejection. In a separate run, release P1 before S2 and verify the final state is stopped at generation 3.

## 6. Owner walkthrough and completion

1. Start the fixture profile using the documented local command. Confirm the origin, sign in and identify the mode before reading any balance.
2. Compare A's three holdings and cash with the fixture. Switch to B and confirm the $500 balance.
3. If the deployment is already stopped, inspect the active state first. Press stop from B. Switch to A, restart the application and confirm that the same deployment remains stopped.
4. Pause the fixture worker. Verify the web service can still acknowledge a stop. Separately simulate a lost control response in the test transport. Confirm the dashboard shows uncertainty until it reads the persisted state.
5. Preview release, cancel it and verify that the stop remains active. Confirm a fresh release. Both books still have no submission route.

- [ ] Setup, migrations, fixtures and all nine cases are reproducible on the owner’s Windows configuration.
- [ ] Record commands, observed results, independent review and any unresolved scope in `STATUS.md` and [traceability](00%20-%20Requirements%20Traceability.md).
- [ ] Document how to stop the services, restore a test copy and preserve existing data across upgrades.
- [ ] Compare the implemented module graph, table owners and effects to the assessment. Save the compatibility examples and document actual impact.
- [ ] Hand I02 the authorized context, snapshot projection, worker, clock, control and audit interfaces. Identify the reviewed Git revision.

[Continue to I02 · Kraken integration](02%20-%20Kraken%20Integration.md)
