# 10 · Kraken integration

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Market data](09%20-%20Market%20Data%20and%20Research.md) · [Next · Storage](11%20-%20Database%20and%20Data%20Structures.md)

Kraken is the only trading venue. AMI starts with an existing personal Tennessee account. Reconstruct what the owner holds before advising on changes. Verify each product and interface separately. A visible symbol, an approved account and a programmatic order route answer different questions.

## 1. Boundaries by mode

| Context | Allowed operation | Forbidden crossover |
| --- | --- | --- |
| Observation | Read public data and, where configured, private balances, activity and orders with read permissions. Import a dated owner statement when needed. | A read adapter never places, changes or cancels an order. |
| Paper | Start an isolated run from one reconciled snapshot, consume permitted market data and simulate requests, fills, fees and failures. | Paper requests have no live execution endpoint, no trade credential and no authority over observed holdings. |
| Future live | Only a separately enabled route may receive a revalidated, bounded dispatch from the policy service after production acceptance. | No automatic promotion, no replay of a paper approval, no withdrawal or money-transfer operations. |

Do not use an authenticated live order endpoint as a simulator. Kraken's [Add Order reference](https://docs.kraken.com/api-reference/trading/add-order) describes validation without matching. Validation cannot determine a fill, and the pilot has no reason to send an order to that endpoint.

## 2. Product capability register

Record evidence, verification time, scope and expiry for each account, product, instrument and action. Maintain separate fields for research coverage, holding visibility, account eligibility, pricing, order entry, cancellation, execution history and current session. Distinguish verified, restricted, unverified and temporarily unavailable. Preserve restrictions when refreshing a public listing.

| Product | Design behavior |
| --- | --- |
| Spot crypto | Resolve eligible quote pairs, increments, status and liquidity. Observe and simulate eligible pairs. Require a verified account route before any future live activation. |
| Brokerage stocks and ETFs | Include from the first release. [Kraken Pro onboarding](https://support.kraken.com/articles/unlock-stocks-trading-on-kraken-pro) lists Tennessee. Verify the individual account and each symbol. Support dated statements, licensed prices, paper fills and manual review where programmatic capabilities remain unverified. |
| Tokenized xStocks | Separate identity and rights. [Kraken's xStocks FAQ](https://support.kraken.com/articles/xstocks-faq) excludes US persons. Keep this route disabled for the stated profile. Never substitute a token for a share. |
| Margin, futures and other derivatives | Use product-specific eligibility, exposure, collateral, funding, liquidation and settlement rules. [Kraken's exchange overview](https://docs.kraken.com/exchange/guides/overview) separates spot and derivatives. Never send a derivative through the spot mapping. [Retail equity perpetuals on Kraken Pro](https://support.kraken.com/articles/equity-perpetuals-overview) have a separate API restriction. |
| Staking and restricted balances | Distinguish an owned amount from transferable or immediately tradable units. Record unbonding and availability where verified. Unknown availability cannot fund an intent. |

The [public trading API description](https://www.kraken.com/pro/trading-api) does not establish an ordinary brokerage stock order route for this account. A manual review ticket is informational. If the owner acts independently in Kraken, reconcile the resulting activity as external and link it to the ticket only after matching the evidence. Do not generate a replacement order.

## 3. Spot adapter contracts

The adapter translates venue records into application records. Retain both native and internal IDs. A response is successful only after transport, provider error fields, schema, identity, time and completeness checks pass. The interface references below were reviewed on 22 December 2026. Recheck them before live enablement.

| Purpose | Kraken reference | AMI output and validation |
| --- | --- | --- |
| Instrument discovery | [AssetPairs](https://docs.kraken.com/api-reference/market-data/get-tradable-asset-pairs) and [instrument v2](https://docs.kraken.com/exchange/api-reference/spot-websocket-v2/instrument) | Versioned pair ID, base and quote, increments, minima, status and allowed uses. Country filters are only an initial screen. |
| Bars and trades | [OHLC](https://docs.kraken.com/api-reference/market-data/get-ohlc-data) and [trade v2](https://docs.kraken.com/exchange/api-reference/spot-websocket-v2/trade) | Completed intervals and uniquely attributed trades. REST has a bounded recent window and a current unfinished row. Backfill longer gaps from permitted history. |
| Price and depth | [book v2](https://docs.kraken.com/exchange/api-reference/spot-websocket-v2/book) | Apply snapshot then ordered changes. Verify the published top-of-book checksum. Invalidate the local book on mismatch and obtain a new snapshot before using it for execution estimates. |
| Cash and asset balances | [Balance](https://docs.kraken.com/api-reference/account-data/get-account-balance) and [balances v2](https://docs.kraken.com/exchange/api-reference/spot-websocket-v2/balances) | Store balance scope and native asset. Balance is net of pending withdrawals. Reconcile commitments separately and never subtract an already reflected deduction twice. |
| Working orders | [OpenOrders](https://docs.kraken.com/api-reference/account-data/get-open-orders) and [QueryOrders](https://docs.kraken.com/api-reference/account-data/query-orders-info) | Order status, filled amount, remaining quantity, client ID where available, venue ID and relevant holds. A missing open order alone cannot prove cancellation. |
| Executions | [executions v2](https://docs.kraken.com/exchange/api-reference/spot-websocket-v2/executions) and [TradesHistory](https://docs.kraken.com/api-reference/account-data/get-trades-history) | Distinguish order updates from fills. Match economic fills across sources before posting. Never sum cumulative quantity updates as individual trades. |
| Fees and other movements | [Ledgers](https://docs.kraken.com/api-reference/account-data/get-ledgers-info) | Reconcile provider ledger IDs to fills, charges, distributions and other movements. Link a fee already included with a fill instead of debiting it again. |

Observe [Kraken API rate limits](https://support.kraken.com/articles/206548367-what-are-the-api-rate-limits-) across the application. Use shared request budgets, bounded retries, provider retry instructions and explicit unavailable states. No analyst polls private data independently. Keep secrets outside logs, prompts and browser payloads. Follow [Kraken key security guidance](https://support.kraken.com/articles/api-key-security).

## 4. Bootstrap and recovery

Use the following recovery process for venue-backed books after startup, a dropped connection, an unexplained balance movement or a process crash. Set the affected scope to **reconciling**. Continue displaying last verified figures with timestamps. Prevent new actions relying on unresolved funds.

Paper books replay only their own simulator events and checkpoints. They may consume permitted public prices. They never synchronize their balances or orders from a real account after initialization.

Use two separate progress markers. The **download cursor** tracks pages durably staged for one fixed query. The **reconciled boundary** records the last interval with complete history, matched activity and a successful closing comparison. A later download cursor must never make a book look ready.

1. Load the persistent stop and policy first. Read the last reconciled boundary per account, feed and product. Start buffering new private events when authorized. Track sequence within each subscription that supplies one. A gap, unexpected reset or buffer overflow invalidates continuity. Restart recovery from the last reconciled boundary and never compare counters from different subscriptions. A disconnected public feed cannot establish private account health.
2. Capture balance and order snapshots with receipt times. Record a recovery boundary and retrieve history from before the last reliable checkpoint through that boundary. Overlap windows to catch ties, late postings and reconnect duplicates. Do not assume separate endpoints share an atomic snapshot.
3. Page trades and ledgers independently. For their documented cursor mode, request `with_cursor`, follow `cursor.next` as an opaque token and continue until exhausted. Commit each staged page and its next cursor together, retaining query bounds and filters. If a cursor expires, repeat the bounded query with overlap and deduplication. A repeated cursor or interrupted page is not evidence of completion. Never use the recent execution snapshot as a complete history.
4. Match native IDs, client IDs and execution references to canonical events. Where feeds use different identifiers, maintain explicit aliases. Treat order IDs, fill IDs and fee ledger IDs as distinct. A coincident price, size and time can suggest a match but cannot prove it. Multiple partial fills may belong to the same order. A fee confirmed in both a fill and a ledger entry has one economic posting. Hold ambiguous records for reconciliation.
5. Apply unseen events once. Build from a known prior balance and deltas, or initialize from a verified current snapshot with older events retained for history. Never add pre-snapshot activity to an opening balance that already contains it.
6. Drain buffered events, obtain a closing comparison and match balances, positions, open quantities, charges and reservations. If an inconsistency remains, expose the affected amount and reason. Repeat within the rate budget or leave the action blocked.
7. Publish a new reconciled boundary and portfolio version together only after all required feeds cover the interval and the comparison passes. Do not publish a partial recovery to the dispatcher. Recheck that no new gap or unresolved event appeared while comparing. Refresh decisions and review restrictions. Reconnection never releases a manual stop or authorizes expired work.

An initial balance without complete purchase history can still support analysis. Label missing tax lots. An unknown current liability, unknown order status or absent required valuation is a different problem and blocks dependent automation.

## 5. Order identity and uncertain results

Keep one economic parent, one or more bounded execution slices and a distinct attempt ID for each permitted dispatch. Store a durable client-to-venue mapping. [Kraken client identifiers](https://docs.kraken.com/exchange/guides/general/clordid) distinguish open orders. Retain closed-order and execution history locally for deduplication across restarts.

The future execution adapter accepts an authorized attempt ID from [08](08%20-%20Policy%20and%20Authorization%20System.md), never free-form model text. Recheck product, side, increments, price, quantity, principal, time bounds, status, stop and current policy. If compliant rounding would exceed a bound or fall below a minimum, return a revision request. Do not increase size to force acceptance.

A timeout after transmission, or a crash after dispatch admission without proof of non-transmission, leaves the result unknown. Neither a missing acknowledgement nor a lookup that returns no open order permits automatic resubmission. Keep the disputed reservation. Query existing activity before considering further execution. A successful cancellation request still needs confirmation of the final state and any intervening fills. The [timeout cancellation mechanism](https://docs.kraken.com/api-reference/trading/cancel-all-orders-after-x) affects orders, including potentially protective ones. Its use remains subject to D2 and is separate from the manual stop.

### Paper recovery exercise

Inject these events through the simulator's normalized adapter for `INT-125`. No private connection is involved.

| Event | Expected result |
| --- | --- |
| Paper dispatch for $125 principal and $0.25 maximum fee. Response lost. | Preserve $125.25 and mark the attempt unresolved. No second dispatch. |
| Recovery returns fill `F70` for 70 units at $1 with a $0.14 fee. Buffered events repeat it. | One fill, one fee, $109.86 delegated settled cash, $55.11 outstanding and $54.75 free. |
| The order disappears from the open list, without a terminal record. | Keep the remaining commitment. Request status and check for additional fills. |
| A terminal cancellation confirms 55 units unfilled. | Release $55.11. Free cash equals $109.86. At the unchanged mark total equity is $11,999.86. |
| A second restart replays the history. | All balances and quantities are unchanged. No repeated fee, approval or notification-driven order. |

**Separate venue recovery test.** Replay synthetic private-feed records against an isolated adapter. Interrupt the second ledger page after the trade history completes. The prior reconciled boundary remains active and the account is still reconciling. Resume with a repeated fill, a second distinct fill on the same order and a matching fee entry. Expect two economic fills and one posting per actual fee. The new account state becomes eligible only after the closing comparison succeeds.

## Acceptance boundaries

- **PF-01, PF-02, PF-03.** A verified stock holding lacking a confirmed route remains visible and cannot dispatch. A symbol collision never changes product identity.
- **PF-06, OP-01.** A stale book, interrupted pagination or restart leaves a visible coverage gap until recovered. Missing credentials still allow public research.
- **AU-03, RK-05.** Simulate a stop before and after dispatch. Release verified unsent amounts, retain unresolved commitments and never auto-cancel protective orders by assumption.
- **MD-08, OP-05.** Prove the simulator has no trading credentials or reachable live submission adapter. Replaying an alert cannot replay a fill.

[Continue to 11 · Database and data structures](11%20-%20Database%20and%20Data%20Structures.md)
