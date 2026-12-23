# 06 · Investment and portfolio management

**AMI** · Design draft 0.1 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Decisions](05%20-%20Deliberation%20and%20Decision%20Protocol.md) · [Next · Risk](07%20-%20Risk%20Management.md)

AMI manages one economic portfolio with two mandates. The ledger answers three different questions. What does the owner have? Which committee is responsible for each exposure? How much can that committee commit now? A single headline balance cannot answer all three.

## Establishing the opening portfolio

1. Obtain dated Kraken account observations for USD, other currencies, securities, tokens, debt, accrued charges, open orders and unsettled activity. Record the source account and observation times. Where no verified read route exists, accept a dated owner-provided statement and label its limitations.
2. Resolve each instrument with a venue, product class, stable identifier and currency. Map the economic underlying separately. Do not merge distinct assets by ticker or substitute tokenized exposure for brokerage shares.
3. Reconcile quantities, liabilities, commitments and fees. Keep unmatched items in an unassigned category with their value included in portfolio totals wherever measurable. Prevent affected actions while unresolved. An absent price is unknown, never zero.
4. Analyze existing holdings immediately. Display missing cost basis or incomplete history separately from missing current exposure. The former limits tax estimates. The latter can prevent reliable sizing and new risk.
5. Record the confirmed mandate assignments. Before a high-volatility allocation is confirmed, its spending authority is zero. Initializing the paper ledger copies one reconciled snapshot. Later real-account activity must never overwrite simulated positions silently.

Use distinct observed, paper and future live records. Connect a paper run to its opening snapshot and record subsequent differences. A reset creates a new run and preserves prior decisions and simulated fills.

## Values and ownership

For a cash-funded spot or equity portfolio, value each economic item once in USD. Use signed quantities and one approved mark and FX conversion per item. Do not add a broker's summary equity to its component balances.

```text
equity = marked cash + marked holdings + recognized receivables
         − liabilities − unpaid charges

free cash for a mandate = assigned settled cash
                         − unique active cash commitments
                         − other unavailable amounts
```

A charge already deducted from cash is no longer an unpaid charge. Open-order reservations constrain spending while remaining part of equity. Where Kraken reports an available balance net of holds, reconcile to the gross balance and link its holds before subtracting local reservations. Preserve deficits and flag them. Never invent spendable cash from an unsettled sale, an unrealized gain or an unverified collateral balance.

| Invariant | Check on every posting |
| --- | --- |
| Portfolio conservation | Core plus high-volatility plus unassigned net value equals portfolio equity within the recorded instrument precision. |
| Inventory | Sum of assigned lots matches observed or simulated quantity for that mode. Include held-for-sale units exactly once. |
| Availability | A cash purchase needs principal and fees. A sale needs units free of other commitments. Check each funding currency and fee asset separately. |
| Approval basis | Compare the complete transaction to total current portfolio equity. Check delegated funds independently. Owner approval does not supply missing funds. |
| Uniqueness | Each execution and fee is posted once. Deduplicate by mode, account, venue and execution or ledger ID. Corrections link to the original posting. |
| Attribution | Assign realized results, remaining quantity, fees and financing to the responsible mandate. Internal capital transfers do not count as returns. |

Shorts, derivatives, staking and margin require separate product accounting. Use contract-specific marks and settlement rules. The full derivative notional is an exposure measure and must not be added to equity as if it were cash. When accounting or collateral treatment is unverified, retain labeled research and block automated sizing for that exposure. See [risk measurement](07%20-%20Risk%20Management.md).

## Delegating and rebalancing capital

The committees can recommend a starting allocation within 1–2.5% of reconciled equity. Show the amount, intended use, liquidity needs and the effect on core. The owner confirms an exact amount. Do not assume $12,000 in investments means $12,000 in cash. If funding requires a core sale, that sale has its own review and settlement.

- The high-volatility mandate may leave cash unused, hold overnight or retain a hedge. The initial range is guidance for funding and does not create a permanent cap, floor or automatic exit.
- Keep gains in the portfolio. Periodically assess whether returning some profit to core improves the combined portfolio. Show realized gains separately from marked gains and available cash.
- Every loss replenishment from core requires separate owner approval. A transfer proposal must show the prior funding amount, previous transfers, realized and unrealized changes, available cash and amount requested. Never use a periodic rebalance to bypass this decision.
- A confirmed internal transfer changes attribution only. Reallocating an illiquid holding, closing a position or converting an asset is a distinct economic action and must pass its own checks. No exchange withdrawal is needed to update an internal mandate.

## Worked example · INT-125

Start a paper run with $9,000 in core holdings and $3,000 settled USD, no debt, no other holds and stable marks. The owner assigns $180 to high volatility, leaving $2,820 cash in core. The committee proposes buying up to 125 units at $1, with maximum fees of $0.25. For this fixture, fees are paid in USD at 0.2% of filled principal. These are illustrative terms, not a venue fee schedule.

| Event | Delegated settled cash | Reserved cash | Free cash | Token units | Whole equity |
| --- | ---: | ---: | ---: | ---: | ---: |
| Owner approves funding | $180.00 | $0.00 | $180.00 | 0 | $12,000.00 |
| $125 proposal awaits approval | $180.00 | $0.00 | $180.00 | 0 | $12,000.00 |
| Approved, rechecked and reserved | $180.00 | $125.25 | $54.75 | 0 | $12,000.00 |
| 70 units fill at $1, $0.14 fee | $109.86 | $55.11 | $54.75 | 70 | $11,999.86 |
| Same fill arrives again | $109.86 | $55.11 | $54.75 | 70 | $11,999.86 |
| Unfilled 55 units confirmed canceled | $109.86 | $0.00 | $109.86 | 70 | $11,999.86 |

The owner approved the parent because $125 exceeded $120. The $70 fill does not retroactively qualify as an independent delegated trade. The $55.11 remains reserved until cancellation is confirmed. The $70 holding replaces $70 of cash. Only $0.14 disappears from equity at unchanged prices.

A separate stress fixture can move the mark to $0.80. Then the holding is worth $56 and total equity is $11,985.86. This mark changes the risk calculation without creating a realized sale. The zero-fee example in [02](02%20-%20System%20Architecture.md) is a different test.

## When is a rebalance worthwhile?

Start with keeping the current positions. Compare a candidate using the same market snapshot, time horizon, cost assumptions and portfolio-wide scenarios. Include fund look-through exposure, duplicate issuer or chain exposure and the role of any hedge. Display unknowns. A smaller position does not necessarily make the portfolio safer.

The following pilot calculation expresses the owner's cost-of-exposure question in USD. The general approach of weighing returns, risk, trading and carrying costs follows [Boyd and colleagues](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html). AMI's choices of penalty, horizon and decision margin remain experimental under D3.

```text
benefit of change =
    (expected gross gain after change − expected gross gain if held)
  + (risk penalty if held − risk penalty after change)
  + (holding costs if held − holding costs after change)
  − incremental trading costs
  − estimated incremental tax cost
  − allowance for uncertainty
```

Compute incremental trading costs from fees, spread, slippage, market impact and conversion. Do not charge a spread again when simulated fill prices already reflect it. Include financing and borrowing in holding costs. Do not book a modeled penalty as a cash expense. Do not equate a stress loss directly with a dollar penalty unless a calibrated, approved mapping says so.

**Illustrative seven-day comparison.** Expected gross gain falls from $180 to $165. The illustrative risk penalty falls from $95 to $48. Holding costs fall from $8 to $3. Trading costs are $12. Assuming no incremental tax cost in this fixture and an $8 uncertainty allowance gives −$15 + $47 + $5 − $12 − $8 = **+$17**. If the penalty reduction were only $20, the result would be **−$10**. Show both outcomes so the owner can see what drives the conclusion.

A favorable comparison supports a recommendation. It never overrides authorization or an emergency restriction. If the cost model is uncalibrated, the estimates overlap materially, or the result depends on missing basis, show a sensitivity range or mark the comparison incomplete. Use a scheduled review without mandatory trading until a validated trigger exists. Weekly versus monthly fallback remains open.

## Reporting and verification

Record activity by Central reporting date and original UTC instant. Keep quantities, proceeds, acquisition records, fees, basis source, adjustments and missing-lot flags attached to lot IDs. Report gains as provisional where allocations are uncertain. Export source transactions and unresolved exceptions alongside calculated amounts. No tax-lot election is implied by a simulated run.

Compare net results to the unchanged opening holdings, S&P 500, Nasdaq-100 and Bitcoin over aligned intervals. Identify series, currency, distribution treatment and missing sessions. Attribute trading costs and operating costs separately, subtracting each once. Explain weekend crypto changes without fabricating equity fills.

| Acceptance case | Expected result | Requirements |
| --- | --- | --- |
| Missing basis on a marked existing lot | Include the marked value, show the basis exception and omit an unsupported exact tax estimate. | PF-01, PF-07 |
| Two intents compete for $180, each requesting $100 plus fees | They are not automatically a combined $200 approval event. Only one can reserve the contested funds. Recalculate the other. | AU-03, MD-02 |
| A $30 transfer would restore a loss | Wait for owner confirmation regardless of transaction threshold. | MD-04 |
| A profitable short reduces a common stress loss | Show the impact of closing it. No exit follows mechanically from a change in allocation. | MD-03, MD-05 |
| The paper experiment loses its entire allocation | Only the experiment ledger changes. The observed account and other runs retain their balances. | MD-08 |

[Continue to 07 · Risk management](07%20-%20Risk%20Management.md)
