# 27 · Architecture governance and complexity management

**AMI** · Design draft 0.5 · 29 December 2026 · [Principles](23%20-%20Software%20Architecture%20Principles.md) · [Iteration plan](../iterations/00%20-%20Iteration%20Plan.md) · [Development standards](../iterations/00%20-%20Development%20Standards.md)

An iteration should leave the next change easier to reason about. Before writing code, identify which behavior can change, who owns it and which existing examples must still pass. At close, compare that forecast with the actual changes and test results. Keep both in the iteration record.

## 1. Classify the change

| Class | How to recognize it | Review focus |
| --- | --- | --- |
| A · Additive | Introduces an independent capability behind established boundaries. | Test the new behavior and prove that existing consumers and permissions are unchanged. |
| B · Integrative | Connects established contracts, adds an adapter or coordinates a new workflow across owners. | Exercise both sides of each boundary, prior clients, failure handling and the complete workflow. |
| C · Foundational | Establishes or changes shared meaning, a financial invariant, authority, ownership or a commit boundary. | Trace all affected consumers, old evidence, migrations, concurrency and recovery. Rehearse the transition and failure path. |

Class measures the reach of a change. **Regression risk** estimates the consequence and likelihood of unintended behavior. Neither predicts the number of days or lines of code. A small change to a stop condition is C with high risk. A long report can be A with low risk if it reads existing projections and carries no new authority.

Classify each slice separately. Use the widest applicable class and highest risk for the combined release. A scope change triggers reassessment before continuing. Changes to dispatch authority, durable controls, financial postings or protection of private data require high-risk review even if the original iteration estimate was lower.

## 2. Initial impact forecast

The [plan](../iterations/00%20-%20Iteration%20Plan.md) defines delivery order and prerequisites. The following estimates assume its exclusions hold. The named areas are likely places to edit. The last column gives one concrete regression to guard against in addition to the standard suite. Update the forecast when a detailed specification supersedes it.

| Iteration | Class | Risk | Likely areas of change | Behavior to protect |
| --- | --- | --- | --- | --- |
| I01 · Foundation | C | High | Identity, portfolio, policy, operations, bootstrap and dashboard | Establish the baseline. A restart retains the stop and isolates fixture books. |
| I02 · Kraken | B | Medium | Market data identity, portfolio ingestion, worker and dashboard | Fixture reads still work with the adapter absent. A partial refresh cannot replace the verified snapshot. |
| I03 · Portfolio | C | High | Portfolio quantities, valuation, attribution and projection contracts | A hold reduces available funds once. Missing basis does not erase inventory. |
| I04 · Market data | A/B | Medium | Market data providers and portfolio mark requests | A ticker collision or unfinished interval cannot become a verified mark. |
| I05 · Risk | B | Medium | Risk calculations and portfolio history queries | Peak expiry can clear the drawdown restriction while the manual stop persists. |
| I06 · AI infrastructure | A | Medium | Agents, costs and hosted adapters | A failed round cannot free unresolved charges or bypass the project allowance. |
| I07 · Research | A | Low | Research adapters and evidence selection | A later filing correction stays outside the earlier evidence cutoff. |
| I08 · Analysts | A | Low | Agents and independent response capture | Each analyst receives the permitted evidence without another analyst's draft. |
| I09 · Deliberation | B | Medium | Agents, evidence and group decision workflow | Preserve independent submissions and dissent. A vote cannot send an order. |
| I10 · Conversation | B | Medium | Conversation, authorized queries and dashboard | Switching books invalidates prior confirmation previews. Chat has no direct confirmation path. |
| I11 · Policy | C | High | Policy, identity, risk checks and confirmation workflows | An expired preview or a split parent cannot evade the current approval rule. |
| I12 · Paper trading | C | High | Execution, portfolio, policy, simulation and operations | Reconcile a lost response and duplicate fill once. A stop can win before transmission. |
| I13 · Autonomy | B | High | Mandate funding, policy and execution | Spending stays within confirmed funding. A loss cannot trigger an automatic top-up. |
| I14 · Advanced risk | B | High | Risk evidence, rebalance analysis and simulated policy | Preserve valid hedges and the separate manual stop. A forecast alone grants no authority. |
| I15 · Scheduling | B | Medium | Operations, review workflows and Discord | A repeated slot cannot duplicate work. Notification outages cannot delay a stop. |
| I16 · Performance | A | Low | Performance projections and benchmark readers | Rescoring cannot alter decisions, weights or ledger postings. |
| I17 · Backtesting | B | High | Simulation, historical inputs and scoring workflows | A replay cannot see future data or touch the observed book or external sender. |
| I18 · Reporting | A/B | Medium | Accounting, lot queries, expenses and exports | A corrected statement preserves earlier evidence. One fill fee appears once. |
| I19 · Optimization | Variable | Medium | Simulation, performance and candidate configuration | A new candidate cannot rewrite earlier trials or change active weights. |
| I20 · Cloud | Infrastructure | High | Deployment, identities, bootstrap and operations | Migration preserves controls and ownership. Only one scheduler can claim each slot. |
| I21 · Reliability | Cross-cutting | High | Recovery, permissions and operating controls | An older backup cannot silently clear a newer restriction. |
| I22 · Acceptance | Verification | Low | Test harness, frozen inputs and evidence | Missing qualifying evidence cannot produce eligibility. |
| I23 · Live decision | B | High | Execution adapter, policy, deployment and owner review | Route verification sends zero orders. Activation grants no individual approval. |

I02's medium estimate covers the recorded-response integration. Apply high-risk review to the observation profile before it handles private credentials or account data. A release containing that capability inherits the higher risk.

A/B separates a new component from the work to connect it. For I19 classify the actual candidate change. For I20–I22 classify any product changes using A–C, including fixes discovered during verification. I22's estimate assumes evidence collection only. Altering the eligibility rule is foundational and requires a new evaluation decision. For I23, any change to the previously tested authority or sender protocol is C.

## 3. Architectural impact assessment

Put the assessment in the detailed iteration specification before implementation. Use [I01](../iterations/01%20-%20Application%20Foundation.md) and [I02](../iterations/02%20-%20Kraken%20Integration.md) as worked examples. For small changes one short table is enough. Mark a field “none” with the reason when it genuinely does not apply.

| Field | What to record |
| --- | --- |
| New modules | Name the responsibility and first use case. Distinguish a new adapter from a new domain. |
| Modified modules | List existing owners, application wiring, user interfaces and jobs that must change. |
| Expected unaffected behavior | Identify specific owners and examples that should survive unchanged. |
| New interfaces | Name producers, consumers, input and failure semantics. |
| Changed interfaces | Explain effects on old readers, persisted records, defaults and compatibility. |
| Database migrations | Identify each record owner, integrity rules, upgrade path and recovery for prior data. |
| Dependencies | List new permitted edges, packages, runtime services and their justification. |
| External effects | Bound reads, writes, credentials, notifications, privacy and possible cost. |
| Class and regression risk | Identify the widest effect and highest consequence, including failure cases. |
| Concurrent operations | For each shared invariant, record the competing paths, decision point, lock order, failure outcome and deterministic test using [design 28, section 6](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#6-required-evidence-for-a-changed-workflow). |
| Regression suite | Cite earlier and new cases, boundary checks and required evidence. |
| Rollback | Describe how to disable the change, preserve committed facts, restore a compatible release and verify recovery. |

At close append the **actual impact** with changed owners and contracts, deviations and reasons, evidence links, blocked checks and remaining risks. A statement that actual impact matched the forecast is sufficient if supported by the reviewed change set. If a change unexpectedly touches a protected area, inspect the dependency that led there. Either keep the change within the original boundary or update the design, regression plan and rollback before proceeding.

## 4. Architecture checks

These are proposed engineering checks. They supplement the requirement cases in [design 21](21%20-%20Testing%20and%20Acceptance%20Criteria.md). Introduce a check with its first applicable behavior. Keep it in the regular [test suites](../iterations/00%20-%20Development%20Standards.md). No extra release service is needed.

| Check | Suite | What should fail |
| --- | --- | --- |
| ARCH1 · Import direction | Fast | An import of a peer implementation, a disallowed edge or a dependency cycle under [25](25%20-%20Module%20Dependencies%20and%20Interfaces.md). Resolve relative imports and re-exports. |
| ARCH2 · Domain isolation | Fast | A domain reaches FastAPI, SQLAlchemy, a provider SDK, the network, global configuration or a real clock. Shared values depend on a business module. |
| ARCH3 · Data ownership | Fast + Integration | A migration adds an unowned table, a repository writes another owner's records or a runtime identity can read or write outside its grant. |
| ARCH4 · Contract compatibility | Fast + Integration | A stored fixture or previous client silently changes meaning. Exercise missing, null, zero, unit, precision, scope, stale version and permission cases. |
| ARCH5 · Capability exclusion | Integration + Browser | An excluded route, job, credential resolver or transport is reachable under the pilot profile. A hidden button alone cannot establish exclusion. |
| ARCH6 · Invariants and failure recovery | Fast + Integration + Browser | The examples in [26](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) produce partial effects, duplicate postings, stale authority, a lost stop or an unsafe retry. Use controlled clocks and barriers. Require a signed-in owner to reach Stop from initial load, reload and reconnect during a catalog stall. Include the relevant contention and progress checks from [28](28%20-%20Concurrency%20and%20Consistency%20Strategy.md). |
| ARCH7 · Critical workflow coverage | All | A required scenario loses its linked executable case, a skipped case appears as a pass or the owner sees a result inconsistent with durable state. |

For ARCH1–3, pair each forbidden example with a permitted one. Record the supported forms and any blind spots. Use the smallest check that distinguishes the pair.

- **ARCH1.** Apply [the layer matrix](25%20-%20Module%20Dependencies%20and%20Interfaces.md#1-source-layout-and-import-direction) to files and nested packages. Test a nested workflow using a public contract versus a concrete adapter, and infrastructure importing its own domain versus presentation. Include aliases, relative imports, re-exports and cycles. Workflows and presentation must use public readers. Reject database driver imports and direct reads in both layers. Inspect dynamic registration in the assembled application.
- **ARCH2.** Compare a domain calculation using a supplied time or identifier with one obtaining its own clock or random value. Reject domain conversions that select the host time zone implicitly. Accept a supplied explicit zone. Cover direct and aliased calls.
- **ARCH3.** Compare the migration owner map with the migrated schema. Check SQL in recognized database calls and SQL sources, including literals passed through known bindings. Check every supported write target, including qualified and multiple targets. Leave unrelated messages and comments alone. Pair an owner write with a foreign write. Flag unrecognized writes for explicit review and document migration exceptions. Verify effective grants on disposable PostgreSQL under the actual runtime roles.

A shared database identity may have legitimate access to several modules in a single transaction. Grants alone cannot distinguish Python callers under that identity. Verify repository use and workflow participants in tests and review. Keep privileged identities separate where [security](15%20-%20Security%20and%20Credential%20Management.md) requires it.

Bound the automated guarantee to the documented imports, calls and SQL forms. Record unsupported database operations for human review. A failed sample establishes a limit in the checker. Report an application violation only with separate application evidence. Apply the [independent review rules](21%20-%20Testing%20and%20Acceptance%20Criteria.md#independent-iteration-review) when deciding whether a new example breaks a required guarantee.

**I01 advisory limits (R5-06, R5-07).** Review implicit local time in direct or simply aliased `datetime.fromtimestamp(0)` and unbound `datetime.astimezone(value)` manually. The current samples cover selected bound methods and aliases. Examine SQL findings in context. A quoted value in a SELECT containing “Please update your records” can be mistaken for a write. Preserve the paired enforcement examples, cycle and assembly checks, ownership review, contracts and effective role tests. No general semantic analysis, complete alias resolution or SQL parsing is promised.

For ARCH6 and ARCH7, derive expected outcomes from the iteration’s transition rules independently of the production checks. Verify the original failure and a different entry point or ordering. Match executable case IDs with actual outcomes and durable effects. An absent, skipped or failed mandatory case prevents a pass. Repeating a passing suite cannot establish an untested ordering.

Run focused tests during development and the full standard checks at close. For high-risk changes, retain evidence of failure injection, recovery and independent review of the affected invariants. A blocked external check stays blocked. A passing fixture does not establish real account access or readiness.

## 5. Complexity review

Record a baseline at the first applicable change. Compare with the previous reviewed version of the same area. Look for a specific maintenance problem before introducing another abstraction. The signals below are prompts for review. A prohibited dependency or broken invariant remains a defect regardless of its size.

| Indicator | Question for the reviewer |
| --- | --- |
| Cyclomatic complexity | Which decision paths lack independent tests? Would a table of rules expose missing cases? |
| Cognitive complexity | Can a reader follow a rejection, retry and recovery without tracking unrelated state? |
| Dependency fan-out | Does one module now need to understand several unrelated owners? Would a workflow clarify coordination? |
| Dependency cycles | Which owner should publish an input to remove the reverse edge? Reject the cycle. |
| Change coupling | Do unrelated features repeatedly force edits to the same files or test fixtures? |
| Code churn | Is a frequently rewritten area mixing policy, transport and display concerns? |
| Public interface changes | Which consumers and stored records need to migrate? How long must both revisions work? |
| Regression coverage | Which business examples, denial paths and restart cases lack a meaningful assertion? |

Use diffs, dependency reports and test results already available. Avoid arbitrary numerical limits. During I01 there is no churn history. During I02, a change to authentication simply to display Kraken data would warrant investigation. A narrow addition to the authorized book list may be necessary. Replacing session validation would require a revised assessment.

## 6. Decision record

Keep a substantial decision beside the design it changes. Record the date, status, problem, alternatives considered, chosen boundary, consequences, verification and conditions for revisiting it. Link the iteration and affected requirements. Supersede earlier decisions explicitly, preserving their rationale. Routine implementation choices can stay in the review record.

For example, an I18 report that needs a fee should read the existing posting. If the current query omits the amount, extend that query and test earlier readers. If the change would redefine when fees reduce settled cash, reopen the portfolio and execution contracts, test historical records and repeat the fill and recovery drills. Those two changes carry very different regression risk.

[Continue to 28 · Concurrency and consistency strategy](28%20-%20Concurrency%20and%20Consistency%20Strategy.md) · [Iteration plan](../iterations/00%20-%20Iteration%20Plan.md) · [Development standards](../iterations/00%20-%20Development%20Standards.md)
