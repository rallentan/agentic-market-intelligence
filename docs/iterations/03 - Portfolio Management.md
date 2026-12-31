# I03 · Portfolio management

**Implementation specification 0.2 · 31 December 2026** · Ready for offline synthetic implementation · [Iteration plan](00%20-%20Iteration%20Plan.md) · [Traceability](00%20-%20Requirements%20Traceability.md) · [Standards](00%20-%20Development%20Standards.md)

**Owner outcome.** Select an observation and explain why $11,500 of net equity can coexist with only $2,800 of available USD. Inspect which holdings contribute, where exposures overlap and which answers depend on missing information.

## 1. Entry and limits

The [I02 handoff](02%20-%20Kraken%20Integration.md) was accepted for the synthetic scope at checkpoint `f0d2ba9`. Use an isolated revision 007 installation. Private I02-T10 remains blocked and is not an entry requirement for this work. Require a replayable published revision, the prior revision, exact instrument IDs, feed boundaries, commitment and fee links, basis evidence and explicit gaps. Reconcile the opening and incremental figures below before accepting the interface. A staged page or failed comparison is never a current position. Preserve [M0 restrictions](../Backlog.md) and any I02 exceptions. This plan assumes synthetic data and grants no account access.

I03 owns the PF-01 calculation and display for reconciled cash, spot and conventional equity holdings. It supplies partial evidence for PF-05, PF-07, MD-02, MD-05, AU-02, RK-01 and UX-01. Apply [portfolio rules](../design/06%20-%20Investment%20and%20Portfolio%20Management.md) and [system acceptance cases](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md). Keep M1 open until the [roadmap](../design/22%20-%20Development%20Roadmap.md) evidence exists.

| Include | Defer |
| --- | --- |
| Dated USD valuation, FX, commitments, liabilities, free units, exceptions and unrealized results | I04 sourcing and indicators, I05 drawdown, stress and leverage decisions |
| Core, high-volatility and unassigned attribution with read-only scenario comparisons | I11–I13 confirmation, authorization, reservations, execution and mandate funding |
| Acquisition lineage and missing-basis coverage | I18 lot elections, realized tax reporting and exports |
| Direct and overlapping exposure with dated evidence | Strategy selection, automatic rebalancing and estimates for unsupported product accounting |

[Open decisions](../design/01%20-%20Software%20Requirements%20Specification.md) D1 and D4 remain open. Use labeled fixture assumptions for mark eligibility, conversion, external flows and basis sources. Keep derivatives, shorts, margin and ambiguous collateral visible as exceptions. No unsupported sizing or verified aggregate across an unresolved material exposure.

### I02 input mapping

Read [ObservationStore.view](../../backend/src/ami/modules/portfolio/public.py) at the requested observation revision. Use the [I02 contract](02%20-%20Kraken%20Integration.md#remediation-01-implementation). Keep the following inputs separate.

| Input | Interpretation for future valuation |
| --- | --- |
| `revision`, `history[].published`, `spot.as_of`, `boundaries`, `history_start`, `opening` | Choose only facts available at the cutoff. Statement effective time and publication time can differ. A missing spot record means no verified opening. |
| `account`, `source_revision`, `instrument`, `pair`, `currency`, `fixture` | Retain the historical binding. A current listing supplies no historical price or authority. |
| `cash`, `held`, `available`, `units`, `orders` | Exact strings. Orders are keyed by native ID. Their remaining USD matches the aggregate hold. O1 is an example. Subtract no additional hold from the supplied availability. |
| `acquisitions`, `fills`, `fee_ref`, `fee_asset`, `at`, `observed_at` | Earlier acquisitions explain inventory already present. Incremental fills and their matched charges already affect cash. Keep missing cost and partial history explicit. |
| `liabilities`, `unpaid_charges`, `receivables`, `external_movements`, `mark` | Recorded zeros and empty movement lists cover only this funded spot scope. Missing marks and statement bases stay unknown. |
| `statements` and current `job.gap` | Keep statement scopes separate. The authorized sources API pairs historical facts with current job status. A later failure leaves dated amounts intact and can invalidate their use for current availability. Do not backdate that diagnostic. |

Replay S1 independently of spot. The paper opening prices are outside both sources. For the aligned debt example use [debt-v1](../../backend/tests/debt-v1.json) with the I03 reference marks below. Its liabilities must never enter the recorded spot account.

**Cutoff and scope.** Bind the authorized book and context outside the reader. `view(at)` accepts an integer revision, not a timestamp. Pin the published history prefix available at the cutoff and use each scope’s latest eligible evidence within it. For fixture replay set the knowledge cutoff after publication and use the separate source instant for the independent mark. Before first publication show no verified result. Use `orders[native_id].confirmed_at` on each native order and preserve status. Reconcile repeated charge and receivable fields once. Keep statement rows within the selected synthetic account and statement ID. Do not assume that a holdings-only statement supplies commitments.

**I04 boundary.** The accepted [Market Data public API](../../backend/src/ami/modules/market_data/public.py) supplies product terms, no prices. Define the minimum mark contract in I03.1 and inject deterministic fixtures. [I04](04%20-%20Market%20Data.md) later supplies eligible price and FX evidence behind it. No feed connection is required to start I03.

## 2. Owner view and calculation rules

Extend the [portfolio overview](../design/12%20-%20Dashboard%20and%20User%20Experience.md). Show mode, book, revision, cutoff in Central time, per-source dates, last verified result and current coverage. The owner can inspect each component and follow it back to the quantity, price, conversion, commitment or exception. A keyboard user can open and close those details and reach Stop. Keep historical results clearly dated when current inputs fail.

1. **Freeze inputs.** Resolve a single authorized book and immutable set of scope revisions. Require compatible dates and coverage for a combined current view. Keep distinct dates visible. Reuse I02 event links so opening history, fills, fees and duplicated statements do not change inventory twice.
2. **Mark each economic item once.** Use exact decimal quantities and rates with currency, units and precision. For a holding multiply signed units by price in quote currency and USD per quote unit. USD has conversion factor one. Keep full precision until display. Reject wrong instrument, unsupported units, nonfinite values and missing or ineligible conversions. A fill price is not a current mark.
3. **Calculate equity.** Sum marked cash, holdings and recognized receivables, then subtract liabilities and unpaid charges once. Exclude broker summary totals, unused credit and charges already settled. Keep held cash and reserved inventory in equity. If required information is missing, show the measured subtotal with gaps and leave the affected total unknown. Missing basis alone does not invalidate value.
4. **Explain availability by funding asset.** From gross settled amounts deduct each unique active commitment and other unavailable amount once. Link broker holds to the corresponding orders and reconcile reported net availability. Never deduct the same hold from a net figure again. Keep fee assets separate. Exclude unsettled proceeds, retain deficits and flag contradictions. If a commitment is unresolved, preserve the known restriction and withhold unsupported free amounts.
5. **Attribute without moving funds.** Reconcile each quantity and net value across core, high volatility and unassigned. Show unmatched items wherever measurable. Unconfirmed allocations confer zero delegated spending authority. A scenario can redistribute the display while the authoritative book, commitments and equity stay unchanged.
6. **Show gains and exposures.** For supported lots subtract documented remaining USD basis from marked value. Label known subtotals and coverage. An unknown lot prevents an exact combined gain. Link later corrections to their predecessors. Group direct and fund exposures using dated underlying weights. Keep unmapped weights visible. Never add look-through exposure to balance-sheet value or infer hedge protection from gross exposure.
7. **Preserve history.** Keep valuation time, source boundaries, UTC event instants, original offsets, Central reporting dates, confirmed external flows and their evidence. Distinguish internal assignments, fees and market movement from deposits and withdrawals. Flag missing pre-flow marks for I05. No return or drawdown rule is approved by this fixture.

## 3. Contracts and architectural impact

**C · Foundational · High regression risk.** Changing shared valuation semantics affects every later consumer. Follow [23](../design/23%20-%20Software%20Architecture%20Principles.md), [24](../design/24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md), [25](../design/25%20-%20Module%20Dependencies%20and%20Interfaces.md) and [27](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md). Extend existing modules. No new service, external call, scheduling loop or financial posting.

| Boundary | Contract and ownership |
| --- | --- |
| I02 → Portfolio | Read published book, mode, account, scope revisions, stable instrument and currency IDs, quantities, linked holds, balances, receivables, liability and charge status, acquisition references, events, coverage and gaps. Unknown differs from confirmed zero. Preserve prior revisions. |
| Portfolio → Market data | Request immutable marks by instrument ID, product, units, quote and reporting currency, cutoff and eligibility rule version. I03 uses an injected fixture through `market_data.public`. I04 supplies permitted observations under the same contract. |
| Market data → Portfolio | Return price and FX with direction, effective time, usable time, source, revision, quality and gap reason. Use only evidence eligible at the cutoff under [design 09](../design/09%20-%20Market%20Data%20and%20Research.md). A later correction creates a new input version. |
| Portfolio → dashboard and I05 | Return immutable valuation ID, input revisions, rule version, as-of times, itemized amounts and units, net equity, free assets, assignments, basis and exposure coverage, dated flow references and gaps. Provide ordered history with explicit gaps for [risk](../design/07%20-%20Risk%20Management.md). Preserve old paper responses and I02 source status. |

Keep calculations pure in Portfolio. Only its application layer consumes Market data’s public contract. Workflows bind authorized context and transaction scope. Use a separate typed valuation projection under the authenticated portfolio API. Queries read committed results without fetching prices or starting jobs. The browser formats server values and discards stale responses. Missing valuation must not hide account facts or affect Stop.

**Persistence and recovery.** Use a versioned [migration](../design/11%20-%20Database%20and%20Data%20Structures.md) for Portfolio’s derived revisions, component references and coverage where I02 does not already retain them. Market data owns source marks. Preserve prior readers, book-scoped references and grants. Verify new installation and upgrade of a populated I02 copy. Reconstruct the last valuation from pinned inputs on an isolated restore. For rollback disable derived publication and views, retain evidence and continue compatible I02 reads. Keep incompatible storage offline for forward repair.

### Concurrent changes

Apply [commit boundaries](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) and [design 28](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md). Compute outside write locks. No book work holds a session or deployment control lock while waiting.

| Competing paths | Decision point and order | Failure and deterministic evidence |
| --- | --- | --- |
| Refresh or corrected input during calculation | In one short transaction take the book publication guard before the derived revision. Check the expected source and valuation revisions and pinned input versions. Publish components, coverage, required evidence and pointer together. | Pause A after reading, advance the source with B, resume A. Reject stale promotion. Reverse the order and show the prior valuation as historical when the source advances. |
| Duplicate calculation or interrupted write | Unique book and normalized input version set, including cutoff, marks, FX, allocation and rule versions. Same lock order. Reuse identical results. | Interrupt before commit and retry with two connections. Observe one complete result, unchanged postings and no duplicate flows. |
| Book switch, logout or Stop during a read | Bind immutable IDs, then recheck session and context before response. Stop retains its independent path. | Hold the valuation path at a barrier. Stop must commit before release. Switch books or expire access and reject stale output on server and client. |

## 4. Ordered work and evidence

| Task | Deliverable | Evidence |
| --- | --- | --- |
| I03.1 | Capture a fresh opening, S1, incremental refresh and failed follow-up. Define typed valuation and mark contracts | Pin actual revision IDs and publication times. Replay each prefix using T02. Old paper and observation readers still work. |
| I03.2 | Implement pure valuation, conversion and availability | Exact arithmetic, missing data and debt cases T01–T05 |
| I03.3 | Add attribution, lot coverage, overlapping exposure and flow classification | Conservation, provenance and scenarios T06–T09 |
| I03.4 | Persist and publish derived revisions through the authorized workflow | Fresh and upgraded storage, rollback, concurrency and isolated restore T10–T11 |
| I03.5 | Deliver the overview, details and incomplete states | Keyboard walkthrough and isolation T12 |
| I03.6 | Verify compatibility and hand off versioned examples | One final suite result, independent review, owner evidence and explicit limitations |

## 5. Reference inputs and acceptance cases

Use independent synthetic cases. In **debt-v1** at 2026-12-22 15:00 UTC, supply a complete, aligned observation with 10 shares at $300, 20 ETF units at $150 and 60 coins at $50. Supply $3,000 settled USD, a $200 order hold also reported against $2,800 available, $500 outstanding debt and no other changes. Earlier trades are already reflected. These marks are independent fixture evidence. Do not change I01 Paper A or inject debt into I02’s spot example.

| Case | Exercise | Required observation | Supports |
| --- | --- | --- | --- |
| I03-T01 | Replay debt-v1 with overlapping history and a broker summary | Holdings $9,000, equity $11,500, available USD $2,800. No repeated posting or hold. | PF-01 |
| I03-T02 | Replay I02 spot only, opening and completed, with independent $50 marks at both boundaries | 60 then 65 coins. Scope equity $6,000 then $6,199.90, free USD $2,800 then $2,749.90. Two fees totaling $0.10 remain deducted once. The older holdings-only statement cannot establish current combined coverage. After a failed follow-up, the current gap remains visible and replay of the opening still shows 60 units without the later warning. | PF-01 |
| I03-T03 | Separately remove a required mark and debt evidence. Separately mark two units at EUR 40 with 1.25 USD/EUR and then remove FX, expire the mark or supply a future revision. | Missing or stale required inputs prevent a verified total. Valid conversion gives $100. Keep native quantities. Reject symbol collisions and later revisions at the earlier cutoff. | PF-01 |
| I03-T04 | Add a $100 receivable and $10 unpaid charge to debt-v1, then settle the charge. Reserve 3 of 10 shares for sale. | Equity $11,590 before and after settling the charge. Free USD $2,800 then $2,790. Seven shares free, ten marked. | PF-01 |
| I03-T05 | Separately supply conflicting holds, a known $25 funding deficit and a fully settled cash-only book | Flag the conflict, show the deficit without clamping it, and allow 100% cash with no required action. | PF-01, PF-05 |
| I03-T06 | Omit share basis, then link supported $2,500 total basis | Share value stays $3,000. Gain changes from unknown to $500. Original revision survives. No new trade or cash entry. | PF-01, PF-07 |
| I03-T07 | Start with debt-free $12,000 and no holds. Preview $180 high-volatility cash from $3,000 core cash. Separately leave one $300 share unassigned. | Preview shows $2,820 core cash and $180 proposed. Delegated authority remains zero. All three categories sum to equity. Publish equity revision for later sizing, no approval decision. | MD-02, AU-02 |
| I03-T08 | Give the $3,000 ETF a verified 20% weight in the issuer of the $3,000 direct holding. Remove the weight in a second case. | Attributed issuer exposure $3,600. Equity unchanged. Missing weight leaves overlap incomplete. No hedge or stress conclusion. | MD-05 |
| I03-T09 | Record a confirmed $1,000 withdrawal from $12,000 at stable marks, replay it and compare an internal transfer | One external outflow and $11,000 closing equity. Internal transfer has zero external flow. Preserve pre-flow evidence or an explicit gap. | RK-01 |
| I03-T10 | Race publication, correction and retry as in section 3 | One coherent revision per input set. Never combine old units with new cash or present an obsolete result as current. | PF-01 |
| I03-T11 | Upgrade a populated copy, interrupt publication, restore and replay | Prior paper, observed, control and audit evidence unchanged. Rebuilt figures match the pinned versions. | PF-01 |
| I03-T12 | Exercise the paused read, context switch and expiry cases using Chrome and keyboard | No cross-book disclosure. Stop stays reachable. Coverage and missing basis are distinguishable. | UX-01 |

**Owner demonstration.** Open debt-v1, explain the $500 debt and $200 hold, inspect a held asset and the overlapping ETF, then load variants missing basis and price separately. Restore the mark and inspect the dated correction. Compare the proposed allocation in T07, return to Paper A and verify its unchanged $12,000. Use separate fixture variants for the overlap and correction.

## 6. Completion and handoff

- [ ] Record actual impact, ownership, migrations, compatibility, concurrency and recovery against section 3. Exercise ARCH1–ARCH7 and prior applicable I01 and I02 regressions with T01–T12 under the [verification contract](00%20-%20Development%20Standards.md#6-verification-contract).
- [ ] Record independent review, reviewed checkpoint, owner demonstration, remaining restrictions and evidence by case. Keep unavailable real checks blocked and broader requirements open.
- [ ] Give I04 exact mark requests with eligible, missing, stale, revised and wrong-instrument examples. Give I05 dated valuation and flow histories with complete and partial coverage.
- [ ] Update status, traceability, D1 and D4 evidence and the [planning window](00%20-%20Development%20Standards.md#7-rolling-planning-window-checklist) for I04–I08. Detail I05 beside I04.
