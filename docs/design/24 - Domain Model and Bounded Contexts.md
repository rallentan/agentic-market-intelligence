# 24 · Domain model and bounded contexts

**AMI** · Design draft 0.1 · 23 December 2026 · [Principles](23%20-%20Software%20Architecture%20Principles.md) · [Data structures](11%20-%20Database%20and%20Data%20Structures.md) · [Next · Interfaces](25%20-%20Module%20Dependencies%20and%20Interfaces.md)

A bounded context gives a term a precise meaning inside one part of AMI. Portfolio can know that the owner holds 70 units while accounting still lacks their cost basis. Risk can withhold a current exposure estimate if the mark is stale. These facts can coexist. Keep their source, effective time and certainty visible.

## 1. Language shared across workflows

| Term | Meaning and boundary |
| --- | --- |
| Deployment | One installation and its controlled senders. The manual stop applies across its books. |
| Book | The accounting history for a single account alias and mode. Every experiment has its own paper book. A change in dashboard selection does not retarget work. |
| Mandate | Attribution and delegated spending within a book. Core, high volatility and unassigned amounts share the same underlying wealth. Unassigned is an accounting category with no trading authority. |
| Instrument | A specific product at a venue, including its currency and listing or chain where relevant. A ticker and an underlying exposure are separate identifiers. |
| Observation | A fact received from a source, with native scope, version and timing. It may still be staged or disputed. |
| Snapshot | A book-scoped version of reconciled quantities and their coverage. A marked valuation additionally identifies prices, FX and quality. No verified total follows from quantities alone. |
| Review and decision | One review can cover many instruments. A decision records a conclusion about one opportunity. A hold can end without a trade. |
| Intent | One intended economic transaction with immutable revisions. All slices share the parent bounds. A changed revision cannot inherit incompatible approval. |
| Authority | A recorded basis for a bounded action under a specific policy, scope and expiry. A recommendation and a funding assignment grant no order authority by themselves. |
| Reservation, attempt and fill | A reservation restricts funds. An attempt records an effort to transmit. A fill establishes an execution. None proves the next occurred. |

A position has several useful views. Portfolio owns inventory and free units. Risk estimates exposure and hedge effects. Execution tracks working and uncertain quantities. Accounting groups reported disposal slices by acquisition evidence. Agents record a thesis against a snapshot. Simulation selects a different book and timeline. Avoid a mutable position object shared by all six.

## 2. Responsibility and write ownership

The following map refines the runtime responsibilities in [design 02](02%20-%20System%20Architecture.md). Each row names a logical owner, its Python module and representative data. The list includes future work. Create only the records and behavior used by a current slice.

| Context and module | Owns the decision or invariant | Authoritative records and published result |
| --- | --- | --- |
| Identity and access · `identity` | Which owner is authenticated, which books are accessible and whether a session or context is current | Owner, session, grants and context version. Publishes authorized actor and scope. |
| Portfolio · `portfolio` | Reconciled quantities, valuation, available balances, mandate funding and inventory conservation | `book`, `mandate`, `snapshot`, `snapshot_line`, `journal_event`, `posting`, `reservation`, `lot`, `lot_disposal`. Owns account imports, observed commitments, statement previews and private feed staging and checkpoints. Publishes versioned positions and cash. |
| Market data · `market_data` | Instrument identity, product capability evidence, prices, sessions and completed indicators | `instrument`, `instrument_alias`, `capability`, source marks, `feature`, `feature_input` and market feed checkpoints. Publishes eligible observations and coverage flags. |
| Research · `research` | Evidence availability, revisions, licensing, permitted summaries and source relationships | `source`, `rights_version`, `evidence` and research intake progress. Publishes an evidence set usable by a specified cutoff and recipient. |
| Agent network · `agents` | Independent assessments, dissent, aggregation, abstention and decision history | `review`, `review_evidence`, `assessment`, `decision`, `objection` and conversational drafts. Publishes a recommendation with its supporting record. |
| Risk · `risk` | Validity of valuations for risk, drawdown, stress, leverage, forecast independence and trigger clearance | `risk_assessment`, `risk_block`, peak history, scenario results and alert transitions. Publishes separate restriction causes. |
| Policy and authorization · `policy` | Confirmed restrictions, owner protection, eligibility for delegation, approval and deployment stop | `policy_version`, `control_state`, release previews, policy drafts, `approval_request` and `authority`. Publishes a disposition, reasons and current control generation. |
| Execution · `execution` | Parent identity and bounds, attempts, exclusive transmission start and reconciliation of initiated orders | `intent`, `intent_revision`, `dispatch_attempt`, `venue_order`, `matched_fill` and execution aliases. Publishes order state and canonical matched executions. |
| Simulation · `simulation` | Trial isolation, simulated time, reproducibility and simulated venue behavior | Run manifest, branch, timeline, synthetic order responses and trial deviations. Uses the same portfolio writer for paper books. |
| Performance · `performance` | Forecast targets, scoring eligibility, attribution, benchmark comparisons and proposed changes to influence | `outcome`, score revisions, comparison series and evaluation reports. Publishes evidence for owner review. |
| Accounting and reporting · `accounting` | Tax-year interpretation, broker comparisons, statements, discrepancies and exports | Rule editions, reported values, adjustments, exceptions and report manifests. Reads inventory lots and prepares correction proposals. |
| Operations · `operations` | Scheduled slots, worker leases, health, command deduplication, audit storage and notification delivery | `job`, `lease`, command receipts, `audit_event`, `outbox` and delivery attempts. Publishes operational status. |
| Cost management · `costs` | Real project spend across all books, price versions, service periods and spend admission | Allowance versions, paid-work reservations, `cost_event` and invoice matches. Publishes headroom and actual charges. |

### Resolve overlaps explicitly

- **Private observations and execution.** In I02 the portfolio adapter records observed orders and external activity without inventing AMI attempts. Later, execution matches an initiated order to its attempt. Portfolio alone posts the economic result. One native fill seen through multiple feeds maps to one canonical economic event. Execution owns order and attempt aliases. Portfolio owns journal aliases and the link to an execution key. Enforce uniqueness in the appropriate scope.
- **Lots and tax.** Portfolio maintains the acquired quantity, remaining quantity, basis evidence and disposal links as part of posting. Accounting reads those facts and preserves an independent broker interpretation. It can request a correction. Only the portfolio command applies a confirmed ledger correction. No second balance exists in reporting.
- **Evidence and features.** Market data owns calculated market observations. Research packages eligible source and feature references into evidence. Agents keep the exact IDs used. Later corrections cannot rewrite that decision. Where I02 needs only a recorded entitlement check, keep the evidence on the capability record until the research service is needed.
- **Stop and risk.** Policy owns the manual stop and confirmed limits. Risk owns measured or forecast restrictions. Execution enforces both at its gate. A recovered price clears only the relevant risk block. Operations records the event and never decides whether a release is valid.
- **Shared record shapes.** A staging page for a private account, a market feed and a filing can have similar fields. Give each physical relation a single owner. Use owner-specific tables where separate retention or access applies. If a shared staging table is introduced, name one writer and provide a scoped interface before migration.
- **Presentation.** Dashboard and conversation are entry points. Store an interpreted draft with the context responsible for its meaning. A chat message can refer to a policy draft but cannot issue a token of authority.

## 3. Units of consistency

An entity has stable identity across revisions. A value object is compared by meaning, such as an asset quantity, a USD amount or a time interval. An aggregate groups state whose invariants must hold at each accepted change. Use the smallest boundary that protects the rule. Several owners can participate in one local database transaction under [design 26](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md).

| Change and owner | Consistency key | Invariant checked before commit |
| --- | --- | --- |
| Select context · identity | Owner session and context version | A change invalidates that session's outstanding confirmation previews. An accepted command keeps its original scope. |
| Activate or release stop · policy | Deployment and control generation | Activation advances generation. Release validates and consumes a preview of the current generation. Old authority stays invalid. |
| Publish refresh · portfolio | Book, source scope and expected revision | Staged activity reconciles to closing observations. Publication advances the snapshot and verified checkpoints together. |
| Reserve or release funds · portfolio | Book, mandate, funding assets and commitment IDs | One reservation per authorized obligation. Count existing holds once. Preserve uncertain obligations. |
| Bound an intent · execution | Book, parent, revision and slice | Prior fills plus outstanding and proposed commitments stay within the current approved bounds. One active attempt per slice. |
| Confirm authority · policy | Book, request, revision, owner and policy version | The reviewed terms are still valid. The same confirmation cannot authorize another revision. |
| Complete a review · agents | Book, review, decision, provider and round | One accepted independent response per provider per decision and round. Missing input never becomes a hold. |
| Admit paid work · costs | Project, service period and work ID | Concurrent reservations cannot spend the same headroom. A new experiment does not reset the allowance. |

Keep a book's historical entries addressable by ID. A command to reserve cash needs only the relevant balances and active commitments. Avoid loading the entire account history. A projection may combine many contexts for display. It has no authority to write those records back.

## 4. Worked example · one fill, several meanings

Follow [REV-125](05%20-%20Deliberation%20and%20Decision%20Protocol.md) through [settlement](06%20-%20Investment%20and%20Portfolio%20Management.md). The scope is one paper book. Labels here identify examples. Production records use scoped durable IDs.

1. Agents preserve three views of +$90, +$125 and +$150. Method B proposes +$125. Execution represents that candidate as parent `INT-125`. The recommendation alone leaves $180 free.
2. Portfolio supplies verified equity of $12,000. Policy calculates a $120 delegated threshold. The $125 parent requires owner confirmation. The $0.25 fee allowance affects funding. Authorization never creates cash.
3. After confirmation and rechecks, portfolio reserves $125.25 and execution creates a ready attempt together. The reserved cash remains in equity. Free delegated cash falls to $54.75.
4. Execution matches `F70` for 70 units at $1. Portfolio posts a $70 principal debit and $0.14 fee, records 70 units, and retains $55.11 against the unfilled portion. Settled cash is $109.86. Free cash remains $54.75.
5. Confirmed cancellation releases $55.11. At the unchanged mark, total equity is $11,999.86. Accounting can explain basis, performance can report a 56% fill rate and operations can notify. None can debit the fee again.

An identical delivery of `F70` leaves all amounts unchanged. Conflicting economics under the same key require investigation. A fill reported for another book cannot satisfy this attempt. A complete simulation cannot appear in the owner's real tax schedules.

## 5. Implementation order

Start I01 with identity, portfolio, policy and operations. Fixture instrument IDs can be opaque values. Introduce the market data catalog and the portfolio's read-only Kraken adapter in I02. Keep real spend disabled until the spending checks exist. Add the remaining contexts when the [iteration plan](../iterations/00%20-%20Iteration%20Plan.md) introduces their first real use case. Before creating a relation, identify its owner, consumers, permitted corrections, uniqueness rule and recovery test.

[Continue to 25 · Module dependencies and interfaces](25%20-%20Module%20Dependencies%20and%20Interfaces.md)
