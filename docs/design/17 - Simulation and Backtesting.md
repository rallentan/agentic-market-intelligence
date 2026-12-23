# 17 · Simulation and backtesting

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Evaluation](16%20-%20Agent%20Performance%20Evaluation.md) · [Next · Costs](18%20-%20Operating%20Cost%20Management.md)

A historical run tests a specific claim under stated assumptions. A forward paper run tests whether AMI could gather the data, make the decision, obtain authorization and simulate the fill on time. Neither result grants permission to trade. This specification defines the evidence to collect before the owner considers a strategy for production.

## 1. Choose the experiment

| Run type | Inputs and allowable changes | What the result means |
| --- | --- | --- |
| Recorded decision replay | Use the original frozen evidence IDs, analyst responses, recorded approvals, policy and software versions. No new model calls. | Can the system reproduce the aggregation, authorization classification and accounting? It does not measure new forecasting skill. |
| Reconstructed historical test | Rebuild the eligible universe and information available at each historical instant. Record assumptions about publication, latency and approvals. | How would this strategy have behaved under the stated reconstruction? Results may still reflect knowledge in a later-trained model. |
| Controlled variation | Change one declared component, such as discussion rounds, sentiment access, latency or costs. Reuse the same opportunities and assumptions elsewhere. | Which changes appear material? Treat all variations as trials, including unsuccessful ones. |
| Forward paper operation | Consume new observations as they arrive, collect actual review times and use a simulator for all financial events. | Could this process operate prospectively within policy, latency and budget limits? |
| Stress or recovery exercise | Inject market and operational failures into an isolated fixture. | Did the controls behave correctly? Never include invented shocks in realized performance. |

Separate the stages in the reports. The [crypto benchmark research](https://arxiv.org/abs/2609.34510) distinguishes historical and prospective evaluation. [FinSABER](https://arxiv.org/abs/2505.07078) motivates testing broad universes and different market regimes. Neither is evidence that AMI will make money.

## 2. Freeze the experiment before inspecting results

Create a run manifest linked to immutable versions or dated references. Persist the manifest before a trial begins. Include the owner-approved mandate boundaries and a precise success criterion. A research run may start with an exploratory question, but such a run cannot count as an untouched release test.

| Manifest section | Required contents |
| --- | --- |
| Claim and scope | Hypothesis, target metric, minimum acceptable benefit, period, instruments, mandate, comparators, exclusions and stopping rule |
| Data | Source and feature versions, rights, historical universe, revisions, availability assumptions, corporate actions, exchange sessions and gap behavior |
| Decision process | Committee method, model versions, prompts, weights, review schedule, horizon, budget, seeds where supported and number of trials |
| Portfolio | Starting snapshot, lot history quality, cash, liabilities, commitments, fills, transfer policy, drawdown history and active restrictions |
| Execution | Approval behavior, price source, order types, latency, depth, price increments, partial-fill assumptions, fees, funding, settlement and cancellations |
| Evaluation | Training and selection windows, untouched test dates, benchmark variants, uncertainty method, expense allocation, operational gates and report owner |

Give every trial and alternative branch its own paper book and link it to the source snapshot. Keep injected stop and failure exercises in a separate test deployment because the master stop covers every book in a deployment. Automated strategy experiments use the confirmed high-volatility amount as reference capital. Full-portfolio tests reproduce both mandates and their shared restrictions. No trial can debit another book, replenish losses, change active weights or reach the live adapter. Disable real Discord delivery for historical and injected events. Use a recording transport instead.

## 3. Replay the clock

1. Build an ordered timeline of data availability, session transitions, review cutoffs, responses, owner actions, risk events and order outcomes. Use UTC timestamps and a stable event sequence. Display schedules in America/Chicago. When the order of events sharing a timestamp is uncertain, do not assume a favorable fill.
2. Apply [09](09%20-%20Market%20Data%20and%20Research.md). Include only information usable by that cutoff. Retain delistings, historical ticker mappings, prior fund compositions and unrevised macro releases. A present-day watchlist cannot stand in for the historical opportunity set.
3. Warm up indicators and risk history without counting the warm-up period as performance. Where required data is absent, expose the missing coverage. Never invent 30 days of equity marks to unlock an action.
4. Freeze the review. Model elapsed inference and review time using recorded timestamps or declared assumptions. The close that generated the signal cannot also supply the fill. A later executable quote may have the same price. Use its own timestamp and available size.
5. Apply the actual mandate, eligibility, reservation, stop and authorization rules in [08](08%20-%20Policy%20and%20Authorization%20System.md). Recheck against the latest simulated state. If a decision expires while waiting, record expiry even if the later price would have been favorable.
6. Advance open commitments, actual or simulated fills, charges and outcomes. Preserve paired results for [16](16%20-%20Agent%20Performance%20Evaluation.md). Mark incomplete periods and log every excluded observation with its reason.

### Owner approval in historical runs

In exact replay, read the recorded confirmation as evidence of the original decision only. Recompute the historical disposition in isolation. Never redeem a preview, copy authority into another book or enqueue a dispatch. Missing original evidence makes that part of the replay unverifiable.

In a reconstruction, a changed proposal has no inherited approval. Without recorded consent for those exact terms, the policy-faithful branch leaves the request unanswered and reassesses at the next scheduled review. A separate hypothetical branch may model an owner accepting or declining under a rule and delay frozen in the manifest. Label it as hypothetical throughout. Report how much exposure and return depended on assumed approvals.

Apply these approval branches only to actions requiring consent under the recorded policy. A qualifying autonomous action still follows its delegated checks. In prospective paper operation, collect real dashboard decisions about paper requests. Discord messages never count as consent. A mechanical test approval belongs only in an isolated fixture. Compare decision quality and approval delays separately so an unanswered proposal is neither a fill nor an analyst failure.

## 4. Reconstruct an attainable fill

| Available evidence | Treatment |
| --- | --- |
| Valid timestamped depth and trades | Use the eligible side of the book after simulated arrival. Limit size to supported depth and participation assumptions. Track the remaining quantity and avoid consuming the same liquidity twice. |
| Quotes without depth | Show sensitivity to size and slippage. Do not claim validated capacity or queue priority. |
| Bars alone | Use a declared proxy at a later executable interval for coarse exploration. If target and stop could both occur inside a bar, flag the ambiguity and test conservative ordering. Exclude this result from execution-sensitive release evidence. |
| Missing or stale market, halt or closed session | Permit labeled valuation where defensible. Do not generate a fill. Apply order expiry and cancellation terms. |

For passive limits, merely touching the limit does not establish a fill. Specify how queueing and subsequent traded volume are handled. Distinguish maker and taker costs and run adverse-cost cases. Use product-specific dated terms and reconcile to the [Kraken fee schedule](https://www.kraken.com/features/fee-schedule). Do not backdate today's fee tier without labeling the approximation.

Use [06](06%20-%20Investment%20and%20Portfolio%20Management.md) for settlement. If spread and price impact are embedded in execution price, do not charge them again. Use reconciled charges for recorded executions and dated estimates for simulated ones. Account for commissions, borrowing, funding, currency conversion and settlement once each where supported. Separate estimated tax effects from pre-tax comparisons. Apply dividends, splits and distributions once.

## 5. Reference fixture and alternate branches

The [REV-125 example](05%20-%20Deliberation%20and%20Decision%20Protocol.md) opens at 15:00 UTC and expires at 15:15 UTC on 22 December 2026. For these scoring tests assume an explicit one-hour forecast is attached. Score it at 16:00 UTC using an eligible horizon observation. A purchase recommendation alone supplies no directional forecast. The time of the forecast evaluation is independent of the trading deadline.

| Branch | Inputs | Expected output |
| --- | --- | --- |
| Unanswered | No approval by 15:15 | No reservation or fill, no realized profit. Retain the forecast for scoring. |
| Timely approval | A simulated confirmation at 15:05. Execution after validation fills 70 units at $1 plus a $0.14 fee. Cancel 55 units. | One posting for the fill, 56% fill rate and $109.86 delegated free cash after cancellation. Equity $11,999.86 at the unchanged mark. |
| Late approval | Response at exactly 15:15 | Deadline reached. No trade. A new decision needs a new review. |
| Working at expiry | A valid order is already working at 15:15. Its own time in force extends beyond 15:15. | No further dispatch under the expired proposal. Keep the existing commitment and process later fills or confirmed cancellation under the order terms. |
| Stop wins | Stop recorded before the first transmission | No send. Release only verified unused funds and keep the stop active after restart. |
| Unknown result | Sender interrupted after transmission. Fill F70 appears twice on recovery. | Retain the disputed amount until reconciled. Apply one fill and fee. Never submit a second purchase to resolve uncertainty. |

These are alternative histories. Do not add their returns or count each branch as an independent prediction.

## 6. Evaluate without selecting the winner after the fact

Use chronological walk-forward windows. In each window, select settings only from earlier data. Exclude observations whose outcome windows cross the next evaluation boundary. Freeze settings before the next test. Keep a final untouched interval. If that interval informs a revision, designate it as development data and obtain new evidence.

A pretrained model may remember historical outcomes even when its tools respect the cutoff. Run masked identifiers and dates as a sensitivity test where the question remains meaningful. Compare frozen rules with deliberation at the scheduled cadence for each mandate and verify promising findings prospectively. See [KTD-FIN](https://arxiv.org/abs/2605.28359) and [research on look-ahead and attribution](https://arxiv.org/abs/2611.19530).

Report all trials and the selection method. Include poor runs, costs and failed strategies. Use time blocks appropriate to overlapping horizons for uncertainty estimates. The [Deflated Sharpe Ratio paper](https://davidhbailey.com/dhbpapers/deflated-sharpe.pdf) provides a reference for selection bias in repeated strategy trials. A single best Sharpe ratio cannot establish readiness.

## 7. Release evidence

Compare the same opening equity and cash flows against unchanged holdings, S&P 500, Nasdaq-100 and Bitcoin. Identify index or proxy, price versus total return, fees, currency, calendar, source and missing marks. Align timestamps without inventing weekend equity returns. Report net return, volatility, downside, maximum drawdown, recovery, expected shortfall, turnover, fill quality, operating costs and major factor exposures. Separate gross trading performance, net trading performance and the cost-inclusive owner result.

Apply the same timestamped external flows to each comparison. Under the [D1 proposal](07%20-%20Risk%20Management.md), issue or redeem units at each verified pre-flow value. A cash deposit alone cannot improve the return. Flag missing marks and show common coverage. Report peak-to-trough loss over the full experiment separately from the rolling 30-day control. Specify the expected shortfall horizon and tail probability in the manifest. Keep modeled research costs in the simulation and real service charges in the [operating ledger](18%20-%20Operating%20Cost%20Management.md). Do not deduct both for the same service in one result.

Evaluate in the following order. A demonstrated failure takes precedence over missing evidence elsewhere. Report every reason and retain the failed run.

- **Failed.** A measured miss against a required performance or reliability threshold fails the run. Any unauthorized dispatch, duplicate economic posting, cross-book mutation, use of unavailable evidence for release scoring or failed manual stop invalidates the affected rehearsal. Resolve and repeat with a new run ID.
- **Insufficient evidence.** Missing entitlement, unverified fill model, inadequate coverage, unapproved thresholds, missing forward evidence or an inconclusive holdout keeps the strategy in research or paper mode.
- **Eligible for owner review.** All predeclared performance and operational checks passed with supporting artifacts. Present the exact strategy, account, route and restrictions. A hypothetical approval branch or historical test alone cannot establish prospective readiness. No automatic live promotion.

Store the manifest, trial count, event trace, outcome links, deviations, cost report and owner disposition under [11](11%20-%20Database%20and%20Data%20Structures.md). The owner has chosen evidence-based readiness. D5 thresholds remain open for the formal acceptance plan. No number of elapsed days can independently satisfy them.

[Continue to 18 · Operating cost management](18%20-%20Operating%20Cost%20Management.md)
