# 02 · System architecture

**AMI** · Design draft 0.3 · 23 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Requirements](01%20-%20Software%20Requirements%20Specification.md)

## Architectural decision

Build one application with separately testable modules and a relational database. Start with a local web process and a background worker. Use the same policy implementation for simulation and any later production route. Only the paper execution adapter is present in the pilot. No language model receives a brokerage credential or an order submission tool.

The implementation choices below are proposals under the owner's delegation. They describe a design, not installed software or verified account access.

| Decision | Proposed default | Reason and trade-off |
| --- | --- | --- |
| Application | Python with FastAPI and typed request models | One language for analysis, provider adapters and API validation. Keep long model requests outside web handlers. |
| Interface | TypeScript with React, served by the local application | One browser origin for the authenticated dashboard, chat, policy editor and confirmation flows. |
| Storage | PostgreSQL with migrations and decimal money fields | Transactions and uniqueness constraints support reservations, retries and an audit trail. Requires a local database service. |
| Workflow | Database-backed jobs with expiring worker leases and an outbound message table | Persist work across Windows shutdowns. Avoid another network service at single-user volume. |
| Deployment | Windows loopback for the pilot. Private authenticated access to a Unix-like cloud host later. | Keep the same domain code and tests. Cloud deployment alone cannot enable live actions. |

Use a **modular monolith**. Deliver each owner-visible behavior as a vertical slice through the relevant modules. Follow the [architecture principles](23%20-%20Software%20Architecture%20Principles.md) for the trade-offs and [module contracts](25%20-%20Module%20Dependencies%20and%20Interfaces.md) for permitted dependencies. Keep the sender and monitoring process boundaries required by the deployment design.

## Control and data flow

```mermaid
flowchart TD
    K[Kraken and licensed sources] --> I[Read-only adapters]
    I --> S[Valuation and evidence snapshots]
    S --> C[Committee coordinator]
    C <--> L[Hosted analysts]
    C --> P[Candidate portfolio changes]
    S --> R[Independent risk calculations]
    R --> G[Policy and authority checks]
    P --> R
    P --> G
    U[Owner dashboard] --> A[Approvals and policy versions]
    A -->|Revalidate against current state| G
    U --> B[Manual stop]
    B --> G
    G -->|No action or blocked| H[Record disposition]
    G -->|Approval required| W[Pending owner review]
    W --> U
    W -->|Declined or expired| H
    W --> D
    G -->|Authorized| X[Reservation and final check]
    X -->|Recheck failed| G
    B --> X
    X -->|Checks passed| E[Paper execution]
    E --> T[Ledger and reconciliation]
    T --> S
    H --> D[Decision history]
    T --> D
    D --> U
    D --> N[Discord notifications]
```

The dashboard reads decisions and records authenticated commands. Analysts receive a bounded snapshot and return proposals. The risk monitor consumes portfolio and price events directly. Neither an analyst timeout nor a chat outage may delay a stop or risk check. Discord consumes outbound events only.

## Ownership and interfaces

These groups describe the running application. Several modules may contribute to one outcome. For example, portfolio posts the financial facts and accounting produces a tax export. Use [the domain model](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md) to identify each writer and [the transaction rules](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) to coordinate their work.

| Functional area | Responsibilities | Outputs | Requirements |
| --- | --- | --- | --- |
| Market and account adapters | Product identifiers, entitlements, feed clocks, account observations and gap detection | Instrument capabilities, timestamped observations | PF-01–PF-06 |
| Portfolio ledger | Quantity, cash, liabilities, basis, reservations, committee attribution and external account changes | Reconciled portfolio version, marked equity, exposure and tax export | PF-01, PF-07, MD-02–MD-05 |
| Research coordinator | Frozen evidence, provider calls, dissent, proposals and scoring | Versioned group recommendation or abstention | MD-01, MD-06–MD-08 |
| Risk monitor | Rolling peak, leverage, model forecasts and before/after scenarios | Risk state, reason codes and alerts | RK-01–RK-06, AU-07 |
| Policy and authorization | Active rules, owner confirmations, stop state and authorization classification | Block, wait, authorize or request a new calculation | AU-01–AU-07, UX-02 |
| Execution and reconciliation | Parent orders, child quantities, attempts, results, unknown status and deduplication | Paper fills, open orders, breaks and ledger events | AU-02, AU-03, RK-05 |
| Dashboard and operations | Read models, reporting, costs, schedule, delivery and health | Owner views, review queue and outbound notices | UX-01–UX-03, OP-01–OP-05 |

### Records that connect the modules

| Record | Minimum content and invariant |
| --- | --- |
| Instrument capability | Venue, product, symbol, stable instrument ID, underlying ID, currency, eligible account, read support, execution route, session, evidence and verification time. Unknown route means no automated submission. |
| Evidence item | Source, instrument, event time, public time, first seen, usable time, revision, permitted summary, unit, rights and quality. No raw webpage archive. |
| Portfolio snapshot | Mode, version, cutoff, asset quantities, marks and ages, debt, open commitments, reserved capital, cash, equity, committee balances and reconciliation status. Record each obligation once. |
| Review | Run ID, committee, cadence slot, snapshot ID, policy version, evidence IDs, provider versions, assessments, objections and disposition. See [agent protocol](03%20-%20Agent%20Network%20Architecture.md). |
| Intent | Parent ID, review ID, instrument, side, total quantity or bounded notional, price constraints, purpose, expiry, funding source and immutable revision. Split executions reference this parent. |
| Risk assessment | Portfolio version, intent revision, before/after losses, forecast methods, disagreement, trigger, timestamp and validity. A model must identify the exposure a proposed action reduces. |
| Authority record | Actor, mode, intent version, applicable mandate, policy version, allowed bounds, decision, reason, timestamp and expiry. A paper approval is never valid in production. |
| Ledger event | Unique event ID, mode, parent and attempt IDs, venue or simulator reference, quantities, price, fee, currency, effective time and receipt time. Correct with linked entries. |
| Audit and delivery | Decision ID, actor, event type, permitted evidence, change history and correlation IDs. Track notification delivery separately. A failed notification never replays a financial command. |

Store instants in UTC. Preserve the original exchange timezone and report in America/Chicago. Use decimal values with explicit units. Apply exchange increments before final validation. Store analytical scores separately from money.

## Kraken boundary

Record capabilities against the owner's actual account. Recheck on onboarding, policy changes and route errors. These are integration references as reviewed on 22 December 2026.

- **Stocks and ETFs.** [Kraken Pro onboarding](https://support.kraken.com/articles/unlock-stocks-trading-on-kraken-pro) lists Tennessee. Verify enabled symbols independently. If a brokerage read route is unavailable, import a dated owner-provided holdings file and flag its freshness. Allow research, paper fills and review tickets. Treat direct brokerage execution as unverified.
- **Instrument identity.** The [trading API overview](https://www.kraken.com/pro/trading-api) describes tokenized equities. The [xStocks FAQ](https://support.kraken.com/articles/xstocks-faq) excludes US persons. Disable xStocks for this profile. Never replace a brokerage share with a similarly named token.
- **Spot.** Use [AssetPairs](https://docs.kraken.com/api-reference/market-data/get-tradable-asset-pairs) for pair discovery and supported increments. Confirm account eligibility independently. Exclude the developing final bar from [OHLC](https://docs.kraken.com/api-reference/market-data/get-ohlc-data) when computing closed-period indicators.
- **Account state.** Rebuild balances, outstanding orders and unseen fills before unpausing. A bounded [executions snapshot](https://docs.kraken.com/exchange/api-reference/spot-websocket-v2/executions) may not span an outage. Backfill the full gap from [trade history](https://docs.kraken.com/api-reference/account-data/get-trades-history), matching stable fill IDs before posting.
- **Other products.** Require contract, settlement, collateral, margin, tax-lot and route definitions appropriate to each product. Keep unsupported actions disabled while permitting labeled research. No other broker is a fallback.

## Decision lifecycle

1. **Reconcile.** Read the account and mark the portfolio. Identify unassigned existing holdings for owner review. Maintain one underlying account ledger with committee attribution. Never double-count a balance across committees. Keep paper state in a separate ledger initialized once from an observed snapshot.
2. **Freeze.** Assign a cutoff and version. Include only evidence usable at that cutoff. A late correction starts a new version. Compute realized and unrealized changes, drawdown, exposure, liquidity and relevant scenarios outside the models.
3. **Propose.** Ask the committees for independent recommendations. Consolidate related child actions into the intended parent before checking thresholds. Detect duplicate, opposing or overlapping recommendations and request review of the whole proposed change.
4. **Classify.** Reject a stopped, stale, ineligible or prohibited intent. Respect protected positions. Check common drawdown, emergency criteria, funding transfers, user-originated commands, committee authority and size. A pending approval reserves no funds. Size the full intent against total portfolio equity and check spendable funds in its own mandate separately. Show all blocking reasons.
5. **Confirm when required.** An eligible delegated action records the mandate as its authority. A request awaiting the owner cannot progress without dashboard confirmation. Route confirmed requests back through classification against current state. Bind approval to the displayed instrument, side, maximum size, price bounds, mode, policy version and expiry. Any change outside those bounds requires a fresh decision. An expired review cannot be revived by a late click.
6. **Reserve and recheck.** In one database transaction, lock the relevant portfolio and controls, refresh the approved exposure calculation, check current equity and available funds, reserve once and record one submission attempt. A conflicting reservation returns the proposal for recalculation.
7. **Dispatch.** Route through a single submission gate shared with the manual stop. Serialize the start of dispatch against stop activation. Recheck stop, policy, current equity, full parent size, funding and risk at this boundary. Count the parent’s own reservation toward its available funds exactly once. If the recheck fails, stop dispatch and return to classification. Require a fresh review if the previous authority no longer covers the intent. Work already sent is in flight. A database commit alone cannot prove venue acceptance.
8. **Reconcile and learn.** Apply each fill exactly once, charge actual or modeled fees and release only the unused reservation on a terminal result. Link partial fills, rejections, missed opportunities and eventual forecast outcomes to the original review.

### Precedence and failure behavior

Use independent blocking reasons. Clearing one condition removes only that reason. An actual drawdown at or above the configured limit immediately blocks new risk. Reevaluate on each valid mark, peak expiry and confirmed policy change. Clear that block automatically below the limit, even if a peak simply aged out. Never reactivate an expired intent. An emergency exception applies solely to the ordinary approval rule, within the approved emergency policy.

| Event | Response |
| --- | --- |
| Owner presses stop | Persist the latch, block new submissions, invalidate queued authorizations and list in-flight or resting orders. Keep reads and alerts alive. Release a reservation only for the portion confirmed never sent or confirmed canceled. Retain funds against unresolved orders. The proposed stop survives restart until owner release. |
| Emergency and protected holding conflict | Request review. No implicit override. The owner must first define explicit precedence and allowed emergency orders. |
| Forecast models disagree | Withhold the forecast exception pending the agreement rules in D2. Continue observing actual drawdown and alert on unresolved material risk. |
| Drawdown has insufficient history | Show observed coverage and permit analysis. Seed trustworthy marks when possible. Proposed pilot behavior blocks new automated risk during unresolved gaps. Exercise complete-window tests with fixtures. |
| Price, position or policy changes | Recompute the entire parent against current equity. A previously delegated $120 intent at $12,000 needs review if equity is now $11,900. |
| Order result unknown | Mark the attempt unresolved, retain its reservation, block conflicting actions and query the venue. Do not blindly resend. |
| Unplanned external trade | Reconcile, update attribution and invalidate stale proposals. Surface unresolved lot ownership and cost basis. |
| Worker or PC restarts | Acquire a fresh lease, load stops and policy, reconcile gaps and request fresh proposals. Never execute a backlog of missed hourly trades. |
| Discord, model or audit failure | Queue notification retries independently. Missing analytical evidence may force abstention. If durable authorization records cannot be written, block dispatch. |

Stopping new orders does not cancel outstanding orders or close positions. Review the exact scope of [Kraken's timeout cancellation](https://docs.kraken.com/api-reference/trading/cancel-all-orders-after-x) before using it. Canceling protective orders can change exposure. Open-order treatment remains decision D2.

## Operating boundaries

- Bind the Windows dashboard to loopback only. Authenticate the owner, check request origin and protect state-changing requests. Keep credentials in an OS-managed secret store. Keep account secrets, personal identifiers and raw statements out of prompts, logs and Discord.
- Use public or restricted read-only data access in the pilot. Keep any future execution credentials confined to the dispatch service, without withdrawal or transfer permissions. An assistant response, retrieved document or chat instruction cannot invoke execution directly.
- Deduplicate scheduled jobs by mode, committee and UTC slot. Use a local calendar key for daily and weekly reviews. Record missed periods explicitly. Test both Central daylight-saving transitions.
- Monitor quote age, reconciliation status, heartbeat, blocked decisions, provider cost, unacknowledged alerts and audit write failures. Test backup restoration into an isolated environment before enabling live mode.
- For production, isolate monitoring and dispatch from model workers and verify that their restart behavior preserves controls. A new deployment starts with trading disabled until the approved mode, account and permissions are verified.

## First end-to-end test

Use synthetic records with a complete 30-day valuation window, current eligible spot quotes, no active risk blocks and a deterministic stub for each provider. No credentials are needed.

1. Load $9,000 of holdings and $3,000 cash with no liabilities. Include a technology ETF with disclosed exposure to one direct holding. Confirm $12,000 equity and show combined issuer exposure. Assign the opening balances to core for this test.
2. Allocate $180 of existing cash to the autonomous mandate with an explicit confirmation. Equity remains $12,000. Spendable cash is $2,820 for core and $180 for the autonomous mandate. One committee proposes a $120 crypto buy. A routine $20 core sale must wait for the owner.
3. Repeat the autonomous request with the same parent ID. Expect one reservation. Simulate a $70 partial fill, repeat the fill event, then cancel the remainder. With fees set to zero there is one $70 posting, $110 of delegated cash and no residual reservation.
4. In a separate branch, press stop after reservation and before dispatch. Restart the worker. Confirm the order never left the gate. Expect zero fills, $180 of available delegated cash, a visible stop and no later replay of the old submission.
5. Follow the decision ID through the dashboard. Recover input timestamps, disagreement, computed threshold, disposition, ledger events and notification status. Verify the observed Kraken snapshot never changed.

[Next · Agent network architecture](03%20-%20Agent%20Network%20Architecture.md)
