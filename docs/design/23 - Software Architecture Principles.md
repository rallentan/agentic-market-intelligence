# 23 · Software architecture principles

**AMI** · Design draft 0.2 · 26 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [System architecture](02%20-%20System%20Architecture.md) · [Next · Domain model](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md)

An AMI iteration should deliver one observable improvement while leaving unrelated behavior intact. For instance, after I02 the owner can inspect Kraken observations. An I01 paper book must still open with its original balances, and the same master stop must still work when Kraken is unreachable.

Use **a modular monolith with domain boundaries and ports and adapters**. Organize work around user-visible operations. The application, worker and database can evolve together. The owner should be able to trace a financial change to one workflow, its business rules and the records committed by each participant.

## 1. Where to make a change

| Question | Source of truth |
| --- | --- |
| What behavior did the owner choose? | [Interview](../AMI%20-%20Requirements%20Interview.md) and [requirements](01%20-%20Software%20Requirements%20Specification.md) |
| Which runtime components participate? | [System architecture](02%20-%20System%20Architecture.md) and [deployment](20%20-%20Deployment%20and%20Infrastructure.md) |
| Who owns a concept, rule or record? | [24 · Domain model and bounded contexts](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md) |
| Which code may depend on which modules? | [25 · Module dependencies and interfaces](25%20-%20Module%20Dependencies%20and%20Interfaces.md) |
| What must succeed together, and what can wait? | [26 · Events and transactions](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) and [database design](11%20-%20Database%20and%20Data%20Structures.md) |
| What evidence justifies the change? | [27 · Governance](27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md), [acceptance](21%20-%20Testing%20and%20Acceptance%20Criteria.md) and [development standards](../iterations/00%20-%20Development%20Standards.md) |
| Which operations can run concurrently, and which must wait? | [28 · Concurrency and consistency](28%20-%20Concurrency%20and%20Consistency%20Strategy.md) |

Designs 23–28 guide implementation across I01–I23. Design numbers and iteration numbers are independent. These decisions preserve the owner's policies, the acceptance boundaries D1–D5 and the existing restrictions on live access.

## 2. Decisions and their limits

| Approach | How AMI uses it | Limit |
| --- | --- | --- |
| Domain-driven design (DDD) | Give each business concept an owner. Name operations in the language of the task, such as reserve principal, publish a snapshot or release a stop. | Use a plain type and a function when that captures the rule. Introduce an aggregate only for state that must obey a common invariant. |
| Modular monolith | Keep one versioned application and one PostgreSQL database with explicit ownership. Expose small module APIs. | Run the web application and worker separately. Preserve distinct identities and process isolation wherever credentials or availability require them. |
| Hexagonal architecture | An application use case defines what it needs from the outside world through a port. An adapter translates a Kraken response, database operation or model reply into that contract. | Define a port at an actual boundary or point of variation. A local deterministic calculation usually needs no interface. |
| Clean Architecture | Dependencies point inward toward business rules. Construct concrete implementations at startup. | Avoid a fixed number of layers, duplicated data types and pass-through classes for trivial operations. |
| Vertical slices | Deliver a use case with its command or query, validation, storage, UI and tests. A slice can cross several modules through their public interfaces. | Keep shared financial rules in their owning domain. A new feature cannot introduce an alternate authorization path. |
| Model–view–controller (MVC) | The React view renders a server projection. Thin FastAPI handlers translate a request and invoke a use case. | The client never establishes available funds, authority, current stop state or the final result of a command. |
| Lightweight command/query separation (CQRS) | Name reads separately from commands and return purpose-built views. The command side rechecks current state. | Use the same database. Add a stored projection only for a demonstrated need and expose its freshness. |
| Domain events | Publish completed facts for secondary work, including evaluation, reports and notifications. | Synchronous checks govern authority. Mandatory financial and audit writes remain inside the transaction. |

Defer microservices, internal HTTP between local modules, distributed transactions, event sourcing, a generic event bus and separate read databases. The journal and audit trail preserve evidence. Operational recovery uses verified state, checkpoints and reconciliation. Replaying audit records cannot recreate permission to act.

### Runtime boundary

The shared codebase simplifies deployment and transactional work. A Python package boundary supplies no credential isolation. Follow [design 15](15%20-%20Security%20and%20Credential%20Management.md) for service identities. The pilot excludes live submission capability. In a later authorized deployment, the sole sender and the independent risk monitor must retain the process and credential boundaries in [design 20](20%20-%20Deployment%20and%20Infrastructure.md). Splitting a process for safety does not require splitting the domain into network services.

## 3. What an iteration owns

An **iteration** owns delivery and acceptance evidence. A **module** owns a business responsibility across releases. A **workflow** coordinates a specific operation among owners. A **book** bounds financial data by account and mode. None of these divisions implies that the others must line up one to one.

Consider the question “How much cash is available?” over several iterations.

| Iteration | Change | Behavior to preserve |
| --- | --- | --- |
| I01 | Read a stored fixture through an authorized portfolio query. | Paper A and B have independent identities. A missing amount is visible. |
| I02 | Add account observation and publish verified quantities into an observation book. | A failed refresh cannot replace a valid snapshot or update paper A. An observed hold is counted once. |
| I03 | Compute availability and valuation using the verified snapshot and marks. | Cash, holdings, debt and unavailable amounts remain distinct. Basis gaps do not erase market value. |
| I12 | Reserve funds and post simulated fills through a coordinated write. | A pending approval holds no cash. One fill changes cash once. |
| I17 | Run an experiment from a verified opening snapshot. | The experiment owns separate books and credentials never travel with the snapshot. Real paid calls still consume the project budget. |

The stable behavior is the meaning of the query, its scope and its failure states. Expect some changes to implementation and tests. If I02 requires a change to session expiry or stop generation, the author must explain why and expand the impact assessment before landing it.

## 4. Engineering choices

Apply SOLID as a review aid. Keep one reason for a component to change. Extend behavior by supplying an adapter when a contract already fits. Run the same contract tests on substitutes. Keep reader, simulator and sender capabilities separate. Inject clocks, source readers and persistence dependencies from the composition root.

- **Keep it simple (KISS).** Start with explicit calls and local data. Prefer a typed function to a hierarchy. A simple query may be one handler calling an authorized reader.
- **Build for present needs (YAGNI).** I01 needs a working fixture and stop. A future venue interface, simulator and model provider do not justify empty packages today.
- **Keep one owner for each rule (DRY).** The 1% threshold belongs to policy. Portfolio supplies verified equity and available capital. Execution supplies parent bounds. A browser may explain the result using the same inputs. It cannot independently approve the order.
- **Prefer composition and immutable evidence.** Pass identifiers, values and revisions. Keep clocks explicit. A changed filing, mark or approval is a new input with provenance. Avoid mutable module globals.
- **Design for failure.** State what stays visible, what becomes unavailable and which effects may already have occurred. A timeout on a read and a timeout after transmission need different recovery paths.

Avoid speculative factories, a repository base class for every table, one interface per class, large inheritance trees, service locators and wrappers that only rename another call. If an abstraction removes a real conflict, record the consumers it serves and the simpler alternative considered.

## 5. Scope change test

Before changing a public boundary, try to express the new behavior through the current contract. For a new source of quotes, ask whether it can supply the existing identity, units, time and freshness guarantees. If so, add an adapter and contract tests. If the source supplies delayed bars only, expose the limitation. Passing those bars off as current executable quotes would change a financial rule.

When a real contract change is necessary, identify consumers, choose a compatible transition and add evidence for the old and new cases. For a change to the meaning of equity, include valuation, risk, authority, reporting and recovery even if the code edit touches a single line. [Design 27](27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) specifies the review and rollback record for every iteration.

[Continue to 24 · Domain model and bounded contexts](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md)
