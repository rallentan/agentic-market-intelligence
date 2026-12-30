# AMI · Development standards

**Development standards 0.9 · 30 December 2026** · [Plan](00%20-%20Iteration%20Plan.md) · [Traceability](00%20-%20Requirements%20Traceability.md) · [System architecture](../design/02%20-%20System%20Architecture.md) · [Security](../design/15%20-%20Security%20and%20Credential%20Management.md)

These conventions apply from I01. Use the [runbook](../../README.md) for installation and the [status record](../../STATUS.md) for the verified scope of the current build.

## 1. Start and finish a change

Read the root `AGENTS.md` when present, the current project status, the iteration specification, the mapped requirements and the linked design sections. Read the [interview](../AMI%20-%20Requirements%20Interview.md) when a design choice could change the owner's intent. Treat proposed defaults, account facts and approved policy as distinct.

Before coding, complete the [architectural impact assessment](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) in the iteration specification. Classify the change as additive, integrative or foundational. Identify the affected owners, callers and data, the existing behavior to protect, and the regression and recovery plan. Revisit the assessment when the work crosses an unexpected boundary.

1. Select an observable behavior and its acceptance case. Record which data and permissions it needs. Reproduce the initial failure or identify the missing capability.
2. Implement the smallest coherent change across the necessary layers. Keep unrelated refactors separate. Use a controlled clock and deterministic input in the regression test.
3. Choose checks under the [verification contract](#6-verification-contract). For an external dependency, test the unavailable path even if a real check succeeds.
4. Have an [independent reviewer](#independent-review-procedure) examine observable behavior, failure handling, permissions, data effects and design consistency. Record the actual review method. If independent review has not occurred, leave it pending.
5. Demonstrate the result. Record known limits, update the [matrix](00%20-%20Requirements%20Traceability.md) and handoff, and identify the reviewed revision. Do not report a command as passed without its observed result.

When a design discrepancy appears, record the conflicting sections, impact and chosen resolution. Resolve engineering details using the agreed architecture. Return owner choices about money, permissions, risk or activation to the owner. Leave the specific unresolved behavior disabled and continue independent work.

### Proportional engineering

Classify each responsibility by the consequence of failure. Apply the stronger rule when telemetry affects eligibility, authorization, safety or money. Keep one owner for each decision. Before adding state or checks, identify the failure, impact and maintenance cost. Prefer removing the cause or reusing an existing guarantee.

| Responsibility | Assurance |
| --- | --- |
| Financial integrity | Strict evidence for balances, fees, fills, reservations and consequential attempts |
| Safety and authority | Strict enforcement of permissions, Stop, expiry and confirmation |
| Data integrity | Strict completeness, value and freshness checks within the declared scope |
| Operational reliability | Explicit lease, outcome, shutdown and recovery guarantees |
| Diagnostic telemetry | Best effort for details with no bearing on a decision, including historical I01 retry totals |
| Development tooling | Bounded automated enforcement with [documented limits](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md#4-architecture-checks) and engineering review |

## 2. Repository and runtime

Use one repository and one application with explicit module boundaries. The proposed layout grows as functionality arrives. Create a directory when it has a purpose.

```text
AGENTS.md                    Stable contributor instructions and safety boundaries
STATUS.md                    Current iteration, actual evidence and next unblocked task
README.md                    Reproducible Windows setup, startup and recovery
docs/                        Requirements interview and project documentation
  design/                    Numbered designs and later decision records
  iterations/                Plan, traceability, standards and delivery specifications
info/                        Research links and permitted reference material
backend/                     Python project, dependency manifest and lock
  src/ami/                   Modular monolith
    bootstrap/               Construct web and worker profiles
    modules/<owner>/         Public contract and the owner's use cases, domain and adapters
    workflows/               Coordinate use cases across public contracts
    shared/                  Domain-neutral identifiers, units and clock contracts
  migrations/                Versioned PostgreSQL migrations
  tests/                     Unit, database, API and adapter contract tests
frontend/                    React and TypeScript client, tests and package lock
tests/                       Cross-process tests, browser tests and synthetic fixtures
scripts/                     Repeatable setup, verification and local operation
```

I01 creates the contributor instructions, status file and setup guide as part of implementation. Keep instructions short. Resolve paths from the repository root. The interview lives in `docs/`, the designs in `docs/design/` and the iteration specifications in `docs/iterations/`. Link the specifications instead of copying mutable policy numbers into multiple places. Use Git for versioned work. Check for an existing repository and working changes first. Scope a checkpoint to reviewed project changes and keep user edits intact. No automatic push, publication or deployment.

**I01 toolchain.** Use the locked Python and TypeScript dependencies. The implementation uses FastAPI, typed validation, psycopg and versioned SQL migrations. React assets are built and served from the same origin. Verification includes Ruff, mypy, pytest, Prettier, the TypeScript compiler and Playwright. Check Windows compatibility before updating the locks and test any later Unix candidate against the same contracts. No local language model is part of this stack.

| Boundary | Owns | Must stay outside |
| --- | --- | --- |
| Domain | Pure calculations, invariants, units and reason codes | HTTP, database connections, secrets and wall clock reads |
| Use cases | Authenticated commands, transaction scope, audit and policy checks | Provider payload details and browser-supplied authority |
| Adapters | PostgreSQL, Kraken reads, evidence, hosted providers and recording transports | Decisions about overriding policy or changing mandate funds |
| API and worker | Authenticate, validate and invoke use cases. Make retries observable. | Independent financial calculations or hidden authorization paths |
| Browser | Display versioned server projections, drafts and explicit controls | Private keys, trusted financial totals and direct broker requests |

Share domain rules between paper and future authorized modes. Keep credentials, routes, data and effects separated. Use distinct interfaces for reading accounts, simulated execution and any later live submission. A general-purpose request relay capable of calling arbitrary venue paths is outside the design.

### Module boundaries

Apply the [architecture principles](../design/23%20-%20Software%20Architecture%20Principles.md), [ownership map](../design/24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md) and [permitted dependency graph](../design/25%20-%20Module%20Dependencies%20and%20Interfaces.md) to each vertical slice.

- Keep business rules in their owning module. Expose narrow typed contracts through `public.py`. A module may consume only permitted peer contracts from its application layer. Reject private imports, indirect re-exports of internals and cycles.
- Keep domain calculations deterministic and independent of FastAPI, SQLAlchemy, SDKs and I/O. Prefer immutable values and composition. Inject time, configuration and external integrations. Keep mutable state scoped to a request, transaction or explicit durable record.
- Coordinate cross-module writes through public operations in one application workflow. Assign each table an owner in the migration record. Other modules use that owner's interface. Map provider data and persistence types at the adapter boundary.
- Keep API handlers and React views thin. Reads cannot silently schedule refreshes, mutate holdings or authorize changes. Bind any confirmation to current server state. Add a port, abstraction or background event only for a concrete use case.

## 3. Data and API contracts

- **Identity.** Use stable internal IDs and preserve native references with their venue, account, product and event type. Apply book-scoped keys from [design 11](../design/11%20-%20Database%20and%20Data%20Structures.md). Treat tickers and short example IDs as labels. Authenticate and authorize each read and command on the server.
- **Money and quantities.** Use finite decimals with units, PostgreSQL numeric columns and decimal strings in JSON. Parse price and quantity before any binary float conversion. Reject invalid signs, unsupported precision, NaN and infinities. Compare full precision before rounding for display. See [PostgreSQL numeric types](https://www.postgresql.org/docs/current/datatype-numeric.html).
- **Time.** Store UTC instants, original offsets, source precision, receipt time and applicable reporting zone. Use America/Chicago for owner displays. Inject a clock. Compare expiry with server time using a strict before-deadline check. Use chronological UTC keys for repeated hourly slots and local date keys for scheduled daily work.
- **Availability.** Keep zero, missing, stale, restricted, disputed and unsupported distinct. Null requires a reason where a value is expected. Every account projection exposes scope, as-of time, source, last verified boundary and material coverage gaps.
- **Requests.** Define typed input, result and sanitized error schemas. Reject unknown command fields. Use a command ID bound to authenticated scope and normalized terms. Return the prior authorized result on an identical retry. Reject different terms under the same ID. Recheck access before returning prior results.
- **Evidence.** Keep the inputs used at decision time, including policy, code, data and model versions, permitted summaries, source links and objections. Correct by linked revision. Preserve original records and distinguish a corrected report from the evidence used to decide.

## 4. Transactions and recovery

For shared state, apply the [concurrency strategy](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md). Record each affected invariant and its competing paths, decision point, lock order, failure outcome and regression case in the iteration impact assessment. Test progress while blockers remain paused and verify committed state after retries.

Use versioned, reviewable migrations. Test fresh installation and upgrade from the previous supported schema. Before destructive change, verify a restorable copy in isolation and document a compatible rollback or forward repair. Check balances, latest restrictions, pending work and audit continuity afterward.

Keep transactions short. Lock consistently, apply uniqueness in PostgreSQL and check cross-row limits inside the transaction. Follow [PostgreSQL locking guidance](https://www.postgresql.org/docs/current/explicit-locking.html) and [the AMI transaction boundaries](../design/11%20-%20Database%20and%20Data%20Structures.md). Do not hold database locks while waiting on an owner, model, webhook or venue response.

Commit a complete staged page and its download cursor together. Publish reconciled state and its boundary atomically. Use bounded retries for safe reads or idempotent database operations. A lost response after possible financial transmission requires reconciliation. A worker lease alone cannot authorize a resend. Restrict credential resolution and external requests to a narrowly scoped adapter. A retry for a read must preserve its query scope. When permission, source identity or query parameters change, discard the incompatible cursor and restart from a verified boundary.

Use [design 26](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) to separate synchronous checks, atomic writes and delayed reactions. Commit mandatory evidence and required outbox work with the business change. A stop uses its own audit sequence to recover missing notices independently of the queue. A repeated event cannot authorize another external operation.

Treat the master stop as a deployment-wide authenticated operation. Commit its state, generation, receipt and audit together before reporting success. Keep it independent of model calls, selected book, webhook delivery and billing. A stop prevents new submissions. An unresolved existing order retains its commitment. Releasing a stop cannot revive old authority. The simulator must prove both dispatch orderings before the project can rely on those guarantees.

## 5. Access, privacy and cost

Implement [owner session controls](../design/15%20-%20Security%20and%20Credential%20Management.md) before displaying private records. Use the documented loopback HTTPS configuration, host allowlist, opaque server-managed sessions, Secure and HttpOnly cookies, a restrictive SameSite policy and CSRF and origin checks on state changes. Follow [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [CSRF guidance](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html). Keep business mutations off GET. A read may record security observations and invalidate expired authority as described in [design 26](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md). Keyboard users must be able to reach the stop from dialogs.

Keep secret values in a runtime credential store. Exclude real account data, private exports, local configuration, passwords, certificates with private keys, browser state, database dumps, logs and raw prompts from the repository and test artifacts. Use synthetic substitutes and redaction tests. Keep public research citations and permitted derived evidence. Do not create a local webpage archive.

Default development and regression tests to no external traffic. Use injected adapters and deny unconfigured outbound calls. Make optional integration tests separately selectable, bounded and explicit about credentials and charges. Require verified permissions before private reads. Check usage rights and reserve the complete planned cost under [design 18](../design/18%20-%20Operating%20Cost%20Management.md) before paid work, including experiments. No model may change credentials, confirm commands or promote a strategy.

## 6. Verification contract

Run the Windows fixture checks in Windows PowerShell 5.1 (powershell.exe) with Google Chrome as the sole browser. Choose the appropriate entry point below. Document any replacement and verify compatibility before retiring a command. Resolve paths relative to the project root. Use full PowerShell command names and propagate a nonzero exit code from a failed check. Never substitute a developer or owner database for a missing isolated test target.

### Verification frequency

- **Documentation only.** Review the edited text. No application setup or test runs.
- **Development and diagnosis.** Run only checks relevant to the change. Use individual suites to isolate a problem. Skip separate suite runs when a full run will cover the same work.
- **Implementation or remediation handoff.** Require one successful `All` run on the final candidate. It includes Fast, Integration and Browser. Do not schedule them individually as prerequisites or repeat a successful run for confidence.
- **Independent review.** Check the build identity, inventory, environment, outcomes and cleanup evidence. Reuse a complete matching `All` result and concentrate independent work on distinct probes. If reliable evidence is missing, run `All` once. Record reused evidence separately from work the reviewer performed.

No fixed repetition counts apply, including for concurrency, clocks, database shutdown or cleanup. Exercise distinct required orderings with controlled inputs. Investigate failures and preserve their evidence. Rerun only for a specific reason, such as checking a correction or replacing an interrupted run. Never retry until green. A change to executable inputs or the mandatory inventory requires fresh handoff evidence. A documentation edit alone does not invalidate matching results.

| Invocation | Evidence expected |
| --- | --- |
| `.\scripts\Setup.ps1` | Validate supported prerequisites, restore locked dependencies and prepare nonsecret local configuration. Explain missing trust or database setup. No silent privilege changes. |
| `.\scripts\Check.ps1 -Suite Fast` | Formatting, lint, static types, unit and component tests. Fixed clock, no paid calls. |
| `.\scripts\Check.ps1 -Suite Integration` | Disposable PostgreSQL, migrations, constraints, API contracts, restart and recovery tests. Reject unsafe database targets. |
| `.\scripts\Check.ps1 -Suite Browser` | Built UI on authenticated test origin. Keyboard access, security failures, stale views and owner-visible outcomes. |
| `.\scripts\Check.ps1 -Suite All` | All three suites, fixture integrity and privacy checks. Report failures, skipped cases and blocked prerequisites individually. |
| `.\scripts\Start.ps1 -Profile Fixture` | Isolated local demonstration. No account credentials, paid network or live route. |

Use configured development infrastructure only for setup. Once installed, routine tests run without external data. Keep test doubles clearly labeled. Loopback traffic to the application and test database is allowed. A separate, explicitly selected observation profile arrives in I02. The fixture profile may host synthetic observation and paper books together for isolation tests. Its transport cannot access real credentials or external services. Real observation uses its own configuration and storage. Never switch a fixture deployment to real account access by changing the selected book.

### Architecture regression checks

Build [ARCH1–ARCH7](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) into the existing suites as the relevant behavior appears. Fast checks enforce import direction, acyclic dependencies, isolated domains, record ownership and pure contracts. Integration checks use disposable PostgreSQL to test grants, migrations, earlier callers, financial invariants and transaction failures. Check excluded capabilities on the assembled server and in the browser. All includes the earlier critical workflows and reports any missing evidence.

Use invalid examples to prove the checks detect violations. Review runtime wiring, database access and the diff as well as the import graph. At review, examine complexity, churn, repeatedly coupled changes, public contract changes and untested paths. Record concrete risks and decisions. A metric alone cannot establish correctness.

### Independent review procedure

Record why the selected scope fits the AMI change. Keep reports in [reviews](../reviews/) and preserve separate owner acceptance gates.

| Scope | When to use it | Required coverage |
| --- | --- | --- |
| Comprehensive independent review | First implementation of an iteration or substantial architecture change | All applicable iteration criteria, architecture, safety, failure behavior, operational readiness and evidence quality |
| Focused remediation review | Default after a failed review | Open blockers, causes, corrections, affected callers, shared guarantees and credible adjacent regressions |
| Regression verification | Localized correction with a clear expected result and limited impact | Original failure, a valid counterpart or boundary and nearby behavior. This can complete the independent follow-up. |

Carry forward unaffected conclusions with references. Expand only where evidence warrants it. Record the trigger and renew affected evidence. Return to comprehensive review if broader conclusions are invalidated by a systemic defect, substantial redesign or material scope expansion. Report material safety, security or integrity issues encountered in any scope. Deferred advisories alone do not restart review.

Apply the steps below within the selected scope.

1. **Identify the baseline.** Use a reviewer separate from the implementer. Record the build or source inventory including untracked inputs, specification revision, mandatory cases, environment, agreed exclusions and deferred owner checks. Use the [decision rules](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md#independent-iteration-review). Review the candidate without changing it.
2. **Examine the evidence.** Apply the [verification frequency rules](#verification-frequency). Compare each in-scope prior finding with the actual correction and an adjacent ordering or valid counterpart. Derive expected results from the governing rule. Separate observed behavior, isolated fault injection, static analysis and unverified assumptions. Capture owner-visible results and durable effects where applicable.
3. **Report findings.** For each ID give severity, basis, blocking decision and rationale, affected requirement or case, relevant source, expected and observed behavior, reproducible evidence, impact and the smallest correction or decision needed. Identify historical limitations. A checker blind spot alone does not establish an application defect.
4. **Resolve scope questions.** Record the proposed interpretation, impact and decision owner. Resolve engineering details against the approved design. Refer changes to owner intent, risk or authority to the owner. Keep an advisory item separate from mandatory work. If scope changes, version the affected criteria and identify evidence requiring renewal. Never remove a failed obligation to obtain a pass.
5. **Issue a disposition.** Map each prior finding to resolved, partial, unresolved or unverified. Report case and architecture outcomes, exclusions, blockers and advisory items separately. Identify the reviewed candidate and the next decision. After correction, independently recheck the affected guarantees on the new candidate and retain the prior report unchanged.

### Evidence and handoff

Each check records the iteration and case IDs, build or Git revision, input fixture version, environment, steps, expected and observed output, disposition and sanitized evidence location. Trace a failure through a correlation ID without including credentials. Preserve blocked and skipped tests. An unexecuted check cannot pass.

For a significant architectural change record the date, problem, alternatives, chosen approach, affected requirements and tests, limitations and reversal path. Update the affected designs or link an explicit superseding decision. Keep the historical interview intact.

At close, append actual impact and evidence to the iteration assessment. Explain unplanned dependencies or contracts and verify the recovery procedure. Update `STATUS.md` with completed scope, verified commands, failing or blocked cases, unresolved decisions, latest reviewed checkpoint and next task. Make the status accurate enough for a new coding session to resume without relying on chat memory. Identify which of the [milestone exits](00%20-%20Iteration%20Plan.md) remain open.

## 7. Rolling planning window checklist

Use this checklist at every iteration boundary, including conditional acceptance. Count forward from the first unfinished iteration in the [iteration plan](00%20-%20Iteration%20Plan.md). After I01, the next five are I02–I06 and the next two are I02–I03. Near the end of the plan, cover only the iterations that remain.

### When closing an iteration

- [ ] **Handoff.** Compare delivered behavior and interfaces with what the next iteration assumes. Carry forward outstanding decisions, deferred work, acceptance conditions and restrictions.
- [ ] **Whole project.** If scope, dependencies or milestones changed, update affected outcomes, prerequisites and demonstrations across the delivery sequence.
- [ ] **Next five.** Advance the near-term work table by one iteration. Add the newly included iteration and confirm entry conditions, included and deferred work, and the handoff for each of the five.

### Before starting the next implementation

- [ ] **Next two.** Prepare the newly required detailed specification and review both against the latest handoff. Confirm mapped requirements, architectural impact, protected behavior, tests with expected results, owner demonstration and completion checklist.
- [ ] **Current iteration.** Confirm prerequisites and order the implementation tasks for the first iteration in the window. Define expected evidence for each task. Keep tasks and evidence current as each independently testable change lands.
- [ ] **Readiness.** Cross-check the plan, specifications, designs and [requirements traceability](00%20-%20Requirements%20Traceability.md). Record the window ranges, remaining gaps, authorized scope and next action in [STATUS.md](../../STATUS.md). If planning is incomplete, identify the missing work before declaring implementation ready.

[Begin I01 · Application foundation](01%20-%20Application%20Foundation.md)
