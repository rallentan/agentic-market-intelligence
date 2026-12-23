# 07 · Risk management

**AMI** · Design draft 0.1 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Portfolio](06%20-%20Investment%20and%20Portfolio%20Management.md) · [Next · Authorization](08%20-%20Policy%20and%20Authorization%20System.md)

The risk monitor evaluates the combined portfolio whenever material inputs change. It can block an action and request intervention. Only the [policy service](08%20-%20Policy%20and%20Authorization%20System.md) can determine that an action has authority. This distinction matters when an analyst recommends a sale during a drawdown.

## Policy baseline

| Owner decision | Operational consequence |
| --- | --- |
| One rolling 30-day drawdown limit, initially 20% | Measure marked portfolio equity including unrealized changes. Apply the same limit across both committees. There is no separate speculative drawdown stop. |
| Adjustable through the dashboard | On confirmation, recalculate before allowing another dispatch. A lower limit may trigger immediate intervention. |
| Automatic drawdown recovery | Clear the drawdown block when verified drawdown falls below the active limit, including when an old peak expires. Leave every other block intact. |
| Multiple independent risk forecasts | Ordinary negative return forecasts, committee votes and repeated runs of one risk model cannot establish a forecast emergency. |
| Leverage notifications | Alert at 1.25×, 1.5×, 2×, 3× and near liquidation. No independent hard leverage limit was selected. |
| Manual stop | Prevent further automated submissions immediately. Recovery in prices or forecasts cannot clear the stop. |

The drawdown setting is an intervention threshold. A rapid move, an unavailable market or an existing order may produce a larger loss. Never label the difference between today's equity and the threshold as guaranteed spending capacity.

## 1. Measure the portfolio

Use [06's ledger](06%20-%20Investment%20and%20Portfolio%20Management.md) for marked USD equity and pending commitments. Revalue after material price, FX, account, liability, fill or policy changes. Run the monitor independently from scheduled analyst reviews and provider budgets. Record the source and age of each valuation, its market session and its quality.

For the paper pilot, use a trailing 720-hour interval measured by elapsed UTC time. Include observations later than the left boundary and up to and including the evaluation instant. Use America/Chicago for reports. This precise boundary is a proposed D1 convention. Recalculate at peak expiry even without a new trade, provided current marks remain valid.

For a positive portfolio without external cash flows, let `E` be current equity, `H` the highest verified equity in that window including the current mark, and `L` the active limit as a fraction.

```text
drawdown            = 1 − E / H
intervention equity = H × (1 − L)
distance in USD     = E − intervention equity
breach              = E <= intervention equity
```

Compare unrounded decimal values. Display rounding must not determine a breach. If a verified equity value is zero or negative while the peak is positive, treat it as a breach and disable ordinary sizing. If the peak is invalid, withhold ratios and escalate the valuation problem. Preserve any known breach while data is unreliable.

### Valuation quality and history

| Condition | Proposed pilot response |
| --- | --- |
| Complete history, reliable current marks | Evaluate the rolling limit normally. |
| Startup or missing historical interval | Show the observed peak and coverage. An observed breach still triggers intervention. A smaller observed drawdown cannot establish a verified all-clear. Withhold new automated risk. |
| Exchange closed on schedule | Identify the last valid close and how long the underlying has been closed. Distinguish scheduled closure from a broken feed. Include gap scenarios before relying on a mixed-session valuation. |
| Missing price, inconsistent debt or stale required FX | Flag the affected values and stop risk-increasing dispatch. Never use zero or silently carry a stale executable quote forward. |
| Unexpected external deposit or withdrawal | Reconcile the transfer before interpreting the equity jump. Pause automated sizing if attribution is uncertain. |

**Cash-flow proposal for D1.** Maintain a unit value for the portfolio. A confirmed external cash flow issues or redeems units at the verified pre-flow unit value. Subsequent drawdown uses unit values and their rolling peak. For example, 120 units at $100 equal $12,000. A $1,000 withdrawal redeems 10 units. The remaining 110 units at $100 show no investment loss. An internal mandate transfer changes no units. Trading fees and investment losses reduce unit value. Without reliable pre-flow marks, flag a gap rather than inventing performance. Handle a complete redemption as a closed valuation period requiring reconciliation before any restart.

## 2. Test a proposed change

Evaluate the current portfolio, the candidate on its own, the other committee's pending changes and the combined result. Include resting orders, unresolved submissions, partial fills and available collateral. Do not assume that both sides of a hedge fill simultaneously. Reprice each state under the same versioned scenarios and report the largest losses and their causes.

| Scenario | Exposure the review must reveal |
| --- | --- |
| Growth stocks and crypto fall together | Common market exposure, including technology ETFs, crypto-linked issuers and direct positions |
| Equity market closed while tokens move | A stale stock reference, overnight gap risk and inability to sell the underlying immediately |
| Thin token market or withdrawal of displayed depth | Exit cost, delayed execution, incomplete fills and concentration in a single venue |
| Stablecoin loses value or becomes unavailable | Loss of purchasing power, unavailable collateral and dependence on a shared issuer |
| A short moves against the account | Funding, collateral pressure, liquidation proximity and ability to maintain protection |
| Only one leg executes | Temporary unhedged exposure and the effect of canceling remaining orders |

Report losses in USD and as a fraction of equity with horizon, liquidity assumptions and instrument coverage. Show before and after values. With $12,000 current equity and a $13,000 peak, a hypothetical $1,700 loss leaves $10,300 against a $10,400 threshold. This scenario crosses the threshold by $100. It is neither an actual breach nor sufficient by itself to establish forecast agreement.

For a prospective protective action, identify the specific threat and show its modeled improvement after costs. If closing a profitable short increases a joint stress loss from $600 to $900, flag the $300 deterioration. A lower gross position size alone does not qualify that close as protective. If reducing one loss increases another materially, escalate the trade-off for review.

## 3. Decide what a forecast means

Forecast agreement is a separate path from measured drawdown. The proposed experiment uses two quantitative approaches that can run without any language model.

| Candidate | Calculation | Failure to check |
| --- | --- | --- |
| Historical path replay | Apply aligned historical price changes to current holdings and commitments. Recompute peaks and drawdowns along each path. | Missing instruments, survivorship, sparse samples or broken session alignment |
| Factor and shock analysis | Reprice positions under explicitly specified joint moves in equity, crypto, FX, liquidity and collateral factors. Recompute the same drawdown measure. | Unmapped exposures, stale factor sensitivities, implausible joint assumptions or a hedge modeled at an unavailable price |

These are candidates for testing. Shared feeds and assumptions can make two methods fail together. A stress crossing is not a probability estimate. Before qualifying a pair, document distinct methodologies, common inputs, correlated failure modes, evidence of independence and an approved mapping from each output to a breach signal. Separate model instances or personas do not qualify.

Each forecast record carries the model and family ID, version, portfolio version, cutoff, horizon, rolling limit, validity, assumptions, projected path loss, result and reason. Freeze the qualifying roster and rule before observing results. Compare the same portfolio, horizon and policy. A stale model, duplicate family or missing required forecast cannot be counted as agreement.

| Evidence | Disposition |
| --- | --- |
| Verified actual breach | Block new risk immediately and alert the owner. Do not wait for any forecast. |
| Negative expected gains alone | Request ordinary review. No emergency permission. |
| One qualifying prediction or disagreement | Record the warning and uncertainty. No forecast exception. |
| Multiple qualifying independent predictions of the same breach | Flag the threat for protective evaluation. Require a separate before/after risk check and all policy checks. |
| Ineligible action, unresolved protected holding or unknown effect | Withhold automatic intervention even if the threat is confirmed. |

**Pilot boundary.** Until D2 is approved, record forecast agreement in simulation and request owner review. Neither forecast agreement nor an actual breach grants automatic approval. Forecast-only restrictions must have a documented refresh and clearance rule before live use.

## 4. Monitor leverage and liquidation separately

A proposed display measure is the sum of absolute, USD-equivalent economic exposures divided by positive marked equity. Exclude idle cash from this numerator and avoid double-counting collateral and fund holdings. Preserve short exposure by magnitude. Show signed net exposure separately. Mark unsupported product conversions as incomplete. A simple gross ratio cannot determine a contract's liquidation level.

Retain venue-specific margin, collateral, liquidation and position details where supported. [Kraken's trade balance reference](https://docs.kraken.com/api-reference/account-data/get-trade-balance) describes a margin summary. Reconcile its scope to the actual product rather than assuming it covers the entire mixed portfolio. D1 must define contract conversions and near-liquidation criteria before enabling such actions.

On an upward crossing, log every newly crossed band and issue one notification at the highest severity. A jump from 1.20× to 2.10× records 1.25×, 1.5× and 2×. Proposed behavior rearms a band after a verified reading below it. A near-liquidation event is independent of the portfolio ratio. Alert on the dashboard even if Discord is unavailable. Alerts alone never place orders.

## 5. Recovery traces

**Alternative branch of INT-125.** Suppose the current equity is $12,000 but the verified peak is $15,000. Drawdown is exactly 20%. Suspend the proposed exposure increase even if the owner already confirmed $125. If nothing was sent, release the reservation after verifying that fact. If execution status is uncertain, retain the disputed amount and reconcile. A price recovery requires a fresh eligible decision.

| Test | Expected result | Requirement |
| --- | --- | --- |
| Equity $12,000. Peak $12,000. Limit 20%. | Drawdown 0%. Threshold $9,600. Other policy restrictions remain effective. | RK-01 |
| Equity $13,200. Peak $15,000. Limit changes from 20% to 10%. | Drawdown 12%. Enter intervention immediately on policy activation. | RK-02 |
| A $15,000 peak leaves the window and all remaining marks are $12,000. Manual stop remains active. | Verified drawdown clears to 0%. Trading stays stopped. No queued approval revives. | RK-04, RK-05 |
| Two forecasts use one model family, or one relies on an old policy. | No independent agreement. Record the excluded forecast and reason. | RK-03 |
| Position approaches liquidation at low portfolio leverage. | Send a specific alert and escalate evaluation without an implicit sale. | RK-06, AU-07 |

Record each active block, its cause, activation time, source versions and clearance evidence. A dashboard that says only “paused” is insufficient. Show which restriction remains, whether the owner can resolve it and which reviews were invalidated.

[Continue to 08 · Policy and authorization](08%20-%20Policy%20and%20Authorization%20System.md)
