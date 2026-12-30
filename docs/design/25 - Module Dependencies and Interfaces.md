# 25 · Module dependencies and interfaces

**AMI** · Design draft 0.2 · 28 December 2026 · [Domain model](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md) · [Development standards](../iterations/00%20-%20Development%20Standards.md) · [Next · Transactions](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md)

Use one public contract per module. Consumers depend on the facts and operations that the owner explicitly exports. The implementation can change behind that boundary. A change to a contract's meaning requires review even when its Python type stays the same.

## 1. Source layout and import direction

```text
backend/src/ami/
  bootstrap/                    Build the application and worker for one profile
  workflows/                    Coordinate operations involving several owners
  shared/                       Stable identifiers, units and clock contracts
  modules/
    portfolio/
      public.py                 Published value types, result types and protocols
      domain/                   Inventory, availability and valuation rules
      application/              Commands, queries and ports needed by these cases
      infrastructure/           Persistence and source adapters
      presentation/             Optional handlers for this module
```

This is a growth pattern. Start a small layer as one file and split it when cases diverge. Keep a case's validation, orchestration and tests easy to locate by name, such as `publish_observation`. No package is required solely to mirror the diagram.

| Importing code | Allowed direction | Reject |
| --- | --- | --- |
| `shared` | Standard library and stable, domain-neutral values | Any module, workflow, framework, venue type or mutable policy |
| Module `public.py` | Shared values and standard typing or value definitions | Private implementations, other modules, application construction and import-time I/O |
| Module domain | Own pure domain code and shared values | Other modules, API, ORM, SDKs, storage, network, environment, real-time clocks and implicit host time zones |
| Module application | Own domain and contracts, shared values, approved peer public contracts below | Concrete infrastructure, presentation, bootstrap and any private peer |
| Module infrastructure | Own contracts, domain and application ports, approved libraries and shared values | Another module's repository, ORM mapping, private package or table writes |
| Module presentation | Own public or application interface and presentation tools | Repositories, database drivers, direct SQL, financial calculations and direct venue access |
| `workflows` | Public contracts of participating modules and shared values | Private imports, database drivers, direct SQL reads or writes, provider payloads and direct construction of adapters |
| `bootstrap` | Concrete factories, configuration and registration for the chosen runtime | Business rules, bypass commands and live sender imports in the pilot |

Keep shared types small. A typed book ID or exact asset quantity may belong in `shared`. A portfolio snapshot, fee allocation rule, approved instrument set and drawdown formula each have a domain owner. Keep pure modules free of framework annotations. Translate API schemas, database models and provider payloads at their boundaries.

A multi-owner endpoint binds to a workflow through the composition root. Its thin request handler can live at the application entry point. A module cannot import a workflow that coordinates that module. The root wires a particular profile once. Avoid runtime service lookups and dynamic imports that evade the dependency rules.

## 2. Allowed direct peer imports

Read each row as **consumer → allowed provider**. Every listed edge ends at the provider's `public.py`. This table bounds future dependencies and does not require creating them. Only module application code may use these direct peer imports. A workflow may compose several independent owners through their public interfaces without adding peer imports.

| Consumer | Allowed provider modules | Reason |
| --- | --- | --- |
| `identity` | None | Validate owner and context. Receive authorized book IDs from the calling workflow. |
| `market_data` | None | Resolve instruments and data capabilities. |
| `operations` | None | Persist validated audit facts and service state without reaching into business modules. |
| `costs` | None | Account for project usage from supplied evidence. |
| `portfolio` | `market_data` | Resolve an instrument or request marks for exact holdings. |
| `research` | `market_data` | Bind permitted evidence to instruments and feature revisions. |
| `risk` | `portfolio`, `market_data` | Evaluate supplied positions and marks under explicit policy inputs. |
| `policy` | `portfolio`, `risk` | Compare available funding, verified equity and independent restrictions with current rules. |
| `agents` | `portfolio`, `research`, `risk` | Use frozen evidence and exposure in a recommendation. |
| `execution` | `market_data`, `portfolio`, `policy`, `risk` | Validate route, bounds, authority and current restrictions at the sender. |
| `simulation` | `execution`, `market_data`, `portfolio` | Supply a simulated venue and consume dated book and market facts. |
| `performance` | `agents`, `execution`, `portfolio`, `costs` | Relate forecasts to outcomes and costs. |
| `accounting` | `portfolio`, `costs` | Assemble reports from authoritative postings and operating expenses. |

The approved graph must stay acyclic. A public interface cannot re-export a peer's private types. For example, a risk result references snapshot IDs and its own immutable measurements. The application maps those into policy input. A workflow passes versioned limits into risk so risk never imports policy back. A scoring workflow proposes a weight change through the existing policy path. Agents cannot read mutable performance state to alter their own votes.

```python
# Within risk/application, when that consumer exists
from ami.modules.portfolio.public import PortfolioSnapshot

# Forbidden in a peer, including in a type-only import
from ami.modules.portfolio.infrastructure.repositories import PortfolioRepository
```

Enforce the same rule for fully qualified names, relative imports, package re-exports and aliases. Public types describe capabilities. Possession of an ID or an import does not confer permission. The composition root supplies the narrowly scoped object appropriate to the caller and mode.

## 3. Concrete interface examples

### Read an existing snapshot

The owner of a port is the code that needs the operation. A published portfolio query can be consumed by the dashboard or risk service. A private Kraken reader supplies source observations to portfolio intake. The two responsibilities have different side effects.

```python
# modules/portfolio/public.py, illustrative contract excerpt
from typing import Protocol

from ami.shared.identifiers import BookId, SnapshotId


class PortfolioReader(Protocol):
    def get_snapshot(
        self, *, book_id: BookId, snapshot_id: SnapshotId
    ) -> "PortfolioSnapshot": ...
```

The example assumes a reader already bound to an authorized scope. Define `PortfolioSnapshot` alongside the contract as an immutable result. An explicit snapshot ID makes repeat observations reproducible. Resolve the latest published ID in the authorized query workflow. A missing version returns a typed error without substituting the current version or disclosing another book.

| Contract part | Required meaning |
| --- | --- |
| Scope | Book, account alias, mode, source kind and immutable revision. Reject inconsistent combinations. |
| Time and evidence | UTC as-of instant, observation and verification times, input IDs, scope-specific coverage and gaps |
| Lines | Stable instrument ID, decimal units, commitments, valuation inputs when available and missing-value reasons |
| Totals | Explicit currency, verified amount or unknown with reason. Preserve source quantities when valuations are incomplete. |
| Limitations | Data quality and eligibility facts. No implicit authority, credentials, ORM object, transaction handle or provider response. |

A snapshot read never starts a refresh. A scheduled or owner-requested refresh is a separate command. I01 reads fixed versions. I02 adds published observation versions. I12 and I17 read isolated paper versions. All readers must preserve the scope and freshness contract. An I02 balance with no verified mark cannot inherit the price from a fixture.

### Supply a new observation

Keep `AccountObservationReader` in the portfolio application layer. The Kraken adapter implements its narrow reads. A statement parser implements a separate import path because it has different dates, evidence and owner confirmation. Both normalize to candidate observations with source identity. Neither can write a verified snapshot directly.

| Caller and operation | Inputs | Result and failure behavior |
| --- | --- | --- |
| I01 owner context | Authenticated session and requested book | Identity validates access and returns the new context version. Old previews become ineligible. |
| I01 stop workflow | Authenticated owner, deployment and command ID | Policy returns a receipt and current generation. Operations records the audit atomically. No dependency on the displayed book. |
| I02 source inspection | Bound observation book, product and opaque credential reference | Report supported reads and verified scope. Refuse excessive or unknown permissions. |
| I02 refresh workflow | Fixed observation scope, job, expected revision, lease and bounded query | Stage normalized pages. Publish once through portfolio after reconciliation. Preserve prior state on interruption. |
| I02 import confirmation | Exact preview, session context, file revision, scope and expected book revision | Publish confirmed normalized holdings once or reject stale terms. No market order is implied. |

To reuse the simulated venue, place the submission protocol in `execution.public` when I12 needs it. Simulation implements that protocol. Bootstrap injects the simulator into the execution application. Runtime calls can flow toward simulation while the import arrow points toward execution. A paper command cannot switch to a real route by changing an argument.

## 4. Cross-module workflows

Use an application workflow when a change needs several owners. For example, an I02 publication combines a current lease from operations, a verified product mapping from market data and the portfolio's expected revision. Bind the participants to one database transaction as described in [26](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md). The workflow cannot edit their tables directly.

| Workflow | Coordination | Avoided dependency |
| --- | --- | --- |
| Open portfolio | Check owner context, obtain authorized snapshot and attach separately read service status. | Portfolio never queries the session store. |
| Record a decision | Check data rights, reserve real cost, call bounded analyst adapters outside the transaction and retain results through agents. | Cost management never imports a model provider. |
| Prepare a submission | Fetch current risk and policy, then use portfolio and execution operations in the same transaction. | Portfolio never asks execution to approve a balance change. |
| Deliver a notice | Project minimal fields through an authorized workflow. The worker receives only delivery data and its own credential. | Operations never scans account tables or calls a trading adapter. |

### Compatibility and change review

A new optional field is compatible only if old readers can ignore it without changing a decision. Test the prior caller against the new provider and the new caller against missing optional data. A changed unit, scope, sign, time meaning, required permission, default or null interpretation is a contract change. Introduce a distinct revision, migrate callers and stored examples, keep old evidence readable and retire the old writer after checking for remaining consumers.

For example, adding `available_cash` beside `settled_cash` can preserve history. Redefining the existing field to deduct holds would let an old client deduct them a second time. Test $3,000 with $200 held. A compatible reader displays $3,000 settled and $2,800 available. Neither $2,600 nor a fabricated zero is acceptable.

Apply the same discipline to the browser. Feature views use typed API clients and a small set of shared display components. Keep privileged actions behind explicit server commands. Changes to displayed mode, confirmation terms, stale-state behavior or keyboard access need browser regression cases even when the backend signature is unchanged.

[Continue to 26 · Event architecture and transaction boundaries](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md)
