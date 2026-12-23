# AMI · Development standards

**Planning draft 0.3 · 23 December 2026** · [Plan](00%20-%20Iteration%20Plan.md) · [Traceability](00%20-%20Requirements%20Traceability.md) · [System architecture](../design/02%20-%20System%20Architecture.md) · [Security](../design/15%20-%20Security%20and%20Credential%20Management.md)

These conventions guide implementation from I01. Proposed paths and commands describe deliverables to create. This document installs no tools, creates no accounts and enables no services.

## 1. Start and finish a change

Read the root `AGENTS.md` when present, the current project status, the iteration specification, the mapped requirements and the linked design sections. Read the [interview](../AMI%20-%20Requirements%20Interview.md) when a design choice could change the owner's intent. Treat proposed defaults, account facts and approved policy as distinct.

Before coding, complete the [architectural impact assessment](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) in the iteration specification. Classify the change as additive, integrative or foundational. Identify the affected owners, callers and data, the existing behavior to protect, and the regression and recovery plan. Revisit the assessment when the work crosses an unexpected boundary.

1. Select an observable behavior and its acceptance case. Record which data and permissions it needs. Reproduce the initial failure or identify the missing capability.
2. Implement the smallest coherent change across the necessary layers. Keep unrelated refactors separate. Use a controlled clock and deterministic input in the regression test.
3. Run the relevant checks and the existing regression suite. For an external dependency, test the unavailable path even if a real check succeeds.
4. Have a separate review examine observable behavior, failure handling, permissions, data effects and design consistency. Record the actual review method. If independent review has not occurred, leave it pending.
5. Demonstrate the result. Record known limits, update the [matrix](00%20-%20Requirements%20Traceability.md) and handoff, and identify the reviewed revision. Do not report a command as passed without its observed result.

When a design discrepancy appears, record the conflicting sections, impact and chosen resolution. Resolve engineering details using the agreed architecture. Return owner choices about money, permissions, risk or activation to the owner. Leave the specific unresolved behavior disabled and continue independent work.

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

**Proposed toolchain.** Use a supported Python release, FastAPI, typed validation, SQLAlchemy with a PostgreSQL driver and Alembic migrations. Use strict TypeScript, React and a production asset build served from the same application origin. Suggested verification tools are Ruff, a Python type checker, pytest, ESLint, the TypeScript compiler, component tests and Playwright. In I01, verify compatibility on Windows, record the selected versions and lock dependencies. Test the Unix candidate against the same contracts. No local language model is part of this stack.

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

Use versioned, reviewable migrations. Test fresh installation and upgrade from the previous supported schema. Before destructive change, verify a restorable copy in isolation and document a compatible rollback or forward repair. Check balances, latest restrictions, pending work and audit continuity afterward.

Keep transactions short. Lock consistently, apply uniqueness in PostgreSQL and check cross-row limits inside the transaction. Follow [PostgreSQL locking guidance](https://www.postgresql.org/docs/current/explicit-locking.html) and [the AMI transaction boundaries](../design/11%20-%20Database%20and%20Data%20Structures.md). Do not hold database locks while waiting on an owner, model, webhook or venue response.

Commit a complete staged page and its download cursor together. Publish reconciled state and its boundary atomically. Use bounded retries for safe reads or idempotent database operations. A lost response after possible financial transmission requires reconciliation. A worker lease alone cannot authorize a resend. Restrict credential resolution and external requests to a narrowly scoped adapter. A retry for a read must preserve its query scope. When permission, source identity or query parameters change, discard the incompatible cursor and restart from a verified boundary.

Use [design 26](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) to separate synchronous checks, atomic writes and delayed reactions. Commit mandatory evidence and required outbox work with the business change. A stop uses its own audit sequence to recover missing notices independently of the queue. A repeated event cannot authorize another external operation.

Treat the master stop as a deployment-wide authenticated operation. Commit its state, generation and audit before reporting success. Keep it independent of model calls, selected book, webhook delivery and billing. A stop prevents new submissions. An unresolved existing order retains its commitment. Releasing a stop cannot revive old authority. The simulator must prove both dispatch orderings before the project can rely on those guarantees.

## 5. Access, privacy and cost

Implement [owner session controls](../design/15%20-%20Security%20and%20Credential%20Management.md) before displaying private records. Use a trusted local HTTPS origin, host allowlist, opaque server-managed sessions, Secure and HttpOnly cookies, a restrictive SameSite policy and CSRF and origin checks on state changes. Follow [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [CSRF guidance](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html). Keep state changes off GET. Keyboard users must be able to reach the stop from dialogs.

Keep secret values in a runtime credential store. Exclude real account data, private exports, local configuration, passwords, certificates with private keys, browser state, database dumps, logs and raw prompts from the repository and test artifacts. Use synthetic substitutes and redaction tests. Keep public research citations and permitted derived evidence. Do not create a local webpage archive.

Default development and regression tests to no external traffic. Use injected adapters and deny unconfigured outbound calls. Make optional integration tests separately selectable, bounded and explicit about credentials and charges. Require verified permissions before private reads. Check usage rights and reserve the complete planned cost under [design 18](../design/18%20-%20Operating%20Cost%20Management.md) before paid work, including experiments. No model may change credentials, confirm commands or promote a strategy.

## 6. Verification contract

I01 must supply these PowerShell entry points or document an equivalent reviewed interface. They are proposed names. Resolve paths relative to the project root. Use full PowerShell command names and propagate a nonzero exit code from a failed check. Never substitute a developer or owner database for a missing isolated test target.

| Proposed invocation | Evidence expected |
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

### Evidence and handoff

Each check records the iteration and case IDs, build or Git revision, input fixture version, environment, steps, expected and observed output, disposition and sanitized evidence location. Trace a failure through a correlation ID without including credentials. Preserve blocked and skipped tests. An unexecuted check cannot pass.

For a significant architectural change record the date, problem, alternatives, chosen approach, affected requirements and tests, limitations and reversal path. Update the affected designs or link an explicit superseding decision. Keep the historical interview intact.

At close, append actual impact and evidence to the iteration assessment. Explain unplanned dependencies or contracts and verify the recovery procedure. Update `STATUS.md` with completed scope, verified commands, failing or blocked cases, unresolved decisions, latest reviewed checkpoint and next task. Make the status accurate enough for a new coding session to resume without relying on chat memory. Identify which of the [milestone exits](00%20-%20Iteration%20Plan.md) remain open.

[Begin I01 · Application foundation](01%20-%20Application%20Foundation.md)
