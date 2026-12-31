# AMI contributor guide

Read [status](STATUS.md), the [iteration plan](docs/iterations/00%20-%20Iteration%20Plan.md), current specification, [standards](docs/iterations/00%20-%20Development%20Standards.md) and linked design sections. Respect the interview as the record of owner choices.

## Architecture and design principles

Before changing module boundaries, interfaces, data ownership or transaction behavior, review designs 23-28. For each iteration, complete the architectural impact assessment before coding. Identify affected modules, behavior to preserve, regression tests and rollback. Revisit the assessment if scope changes.

- [23 - Software architecture principles](docs/design/23%20-%20Software%20Architecture%20Principles.md). Keep AMI a modular monolith. Use domain-driven design to organize business rules and hexagonal architecture to isolate external systems behind ports and adapters. Deliver independently testable vertical slices. Keep HTTP handlers and React views thin.
- [24 - Domain model and bounded contexts](docs/design/24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md). Give each business rule and table one owner. Keep domain logic deterministic. Separate calculations from I/O and inject time and external dependencies.
- [25 - Module dependencies and interfaces](docs/design/25%20-%20Module%20Dependencies%20and%20Interfaces.md). Allow only documented peer dependencies through public contracts. Reject private imports, cycles and direct writes to another module's tables. Compose adapters in bootstrap. Test compatibility with earlier callers.
- [26 - Event architecture and transaction boundaries](docs/design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md). Coordinate cross-module writes in application workflows. Check authority synchronously. Commit required financial and audit records atomically. Keep the master stop independent of background delivery.
- [27 - Architecture governance and complexity management](docs/design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md). Classify changes as additive, integrative or foundational. Run the applicable architecture checks and compare actual impact with the assessment at handoff.
- [28 - Concurrency and consistency](docs/design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md). Identify competing operations, lock order, decision points and failure outcomes. Verify critical interleavings with controlled clocks and real database barriers.

Apply SOLID, KISS, YAGNI and DRY with judgment. Prefer composition, small interfaces and immutable values. Keep each business rule in one place. Introduce abstractions only when a current use case warrants them.

## Safety and verification

- Keep the I01 and I02 fixture profiles offline. I02 uses recorded synthetic account data only. Respect [M0 exceptions](docs/Backlog.md) and keep I02-T10 blocked until separately cleared. No real credentials, real account access, order transport, paid calls or Discord. Use isolated temporary PostgreSQL clusters in tests.
- Every migration needs an owner map and recovery evidence.
- Use exact decimal values with units. Preserve missing data, versioned book scope and control generations. A stop and its receipt and audit commit together. Never reset an existing installation to clear.
- Use only Windows PowerShell 5.1 (`powershell.exe`) and Google Chrome for Windows fixture verification. Follow the [verification frequency rules](docs/iterations/00%20-%20Development%20Standards.md#verification-frequency). One successful All run covers the final candidate. Avoid duplicate runs and skip application tests for documentation-only edits. Review the working tree for generated or sensitive data. Keep user files intact.
- Record actual architectural impact, verified commands, blockers, reviewer and unverified assumptions in the iteration record and STATUS.md. Do not mark simulated evidence as real account coverage. No automatic publication or push.
