# 16 · Agent performance evaluation

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Decision protocol](05%20-%20Deliberation%20and%20Decision%20Protocol.md) · [Next · Simulation](17%20-%20Simulation%20and%20Backtesting.md)

The owner needs to know which analysts supply useful evidence, whether deliberation changes decisions for good reasons and what the portfolio earned after costs. Measure these separately. A correct forecast can lead to an uneconomic trade. An excellent objection can prevent a bad trade without generating a fill.

AMI evaluates the existing two committees from shared decision records. It does not operate a competition, maintain independent agent portfolios or adjust voting weights automatically. This design implements MD-06, MD-07, UX-01, UX-03, OP-03 and OP-04.

## 1. Units of evaluation

| Unit | Comparison | Evidence |
| --- | --- | --- |
| Individual assessment | First independent view against the later observation for its stated horizon | Provider, model and prompt versions, evidence cutoff, thesis, action, size, disclosed uncertainty and any explicit forecast |
| Revision | Revised assessment against its original view | Objection, source or corrected calculation, changed fields, elapsed time and incremental cost |
| Group result | First-pass aggregation against final aggregation under the same method | All valid views, dissent, method and weight versions, applicable quorum, hold or abstention reason |
| Policy disposition | Proposed action against authorized or blocked action | Risk, eligibility, funding, expiry, approval and stop records |
| Implementation | Confirmed intent against actual or simulated fills | Available quote after review, filled units, delay, spread, fees, cancellations and remaining exposure |
| Portfolio | Net performance against the unchanged opening portfolio and owner's benchmarks | Aligned marks, distributions, external flows, trading and operating costs, drawdown and coverage |

Scope the opportunity key to a book and run. Include review, decision, instrument, forecast target, horizon and cutoff. Retain committee, mandate and mode. Each analyst has at most one accepted first-pass record for that opportunity. Later rounds are paired observations. Provider retries and syndicated reports do not create more independent trials.

Report by provider, model revision, prompt version, assigned role, mandate, horizon, market conditions and product. When one dimension changes, start a distinct series. Show counts before displaying comparisons. Do not combine an hourly token forecast with a multi-day equity forecast into one accuracy ranking.

## 2. Freeze the scoring contract

Before collecting forecasts, freeze the target variable, units, reference market, cutoff mark, outcome time, permitted timestamp tolerance, market calendar, treatment of distributions and price-neutral band, if applicable. Record the exact model input IDs and the reference series version. Store evaluation rules under a version ID. If a mark cannot be obtained under those rules, flag the observation as unscorable and preserve the reason.

The expression “60 minutes” means elapsed time from the recorded forecast start unless the contract explicitly uses trading minutes. Define how closed equity sessions are handled before observing prices. Changing the horizon because the original result is inconvenient invalidates the comparison.

Keep the forecast start, response receipt, decision time and first executable quote separate. Accept only a response received strictly before both its round deadline and the outcome time. Keep late replies for diagnostics. A review using information outside its frozen evidence window cannot supply a valid forecast score. For an explicit forecast attached to REV-125 the window is 15:00–16:00 UTC. If authorization arrives at 15:05, a price move at 15:02 counts toward that forecast target. The proposed trade earns nothing from that move. Measure execution only from a quote available after all dispatch checks.

- **Directional forecasts.** Score the declared price direction only when a direction was explicitly predicted. A sell recommendation to reduce concentration does not necessarily predict a fall. A hold supplies zero position change, not a forecast of zero price movement.
- **Probabilities.** Record the event definition and probability at decision time. Use null for missing probabilities. Never infer a number from wording such as “high confidence.” Assess probability quality on resolved, eligible cases.
- **Evidence.** Check facts against the recorded source version. Audit numerical extraction, unit consistency, relevance, independent corroboration and whether the analyst separated observation from inference. Mark a claim unverifiable when source rights prevent rechecking it.
- **Challenges.** Preserve challenges raised, verified, rejected or unresolved. Show whether a correction changed direction, size, timing or abstention. An independently verified correction is useful even if the next price move goes against the decision.
- **Outcomes.** Link the decision to any subsequent order. An expired request may have a valid forecast outcome. It cannot have realized trading profit without a fill.

## 3. Scorecard and denominators

Count scheduled, assigned and attempted work separately. Freeze one assignment per analyst and opportunity before the budget check when the opportunity is known. A budget skip after assignment stays in coverage. A slot skipped before any opportunities are identified counts against schedule coverage only. Record attempted calls and retries as costs. Use first-pass responses for the primary scorecard and pair later revisions separately. Show numerator and denominator for each rate. With zero eligible cases, display “unavailable.”

| Metric | Computation | Interpretation |
| --- | --- | --- |
| Response coverage | Valid responses divided by assigned opportunities | Includes explicit abstentions as responses. Keep timeouts, invalid outputs and budget skips distinct. |
| Forecast coverage | Accepted explicit forecasts for the stated target divided by assignments for that target | Shows whether an analyst answers only easy cases. Report unresolved and unscorable counts separately. |
| Directional hit rate | Correct explicit directions divided by mature, scorable directional forecasts | Freeze the treatment of a flat outcome, including both boundaries of any neutral band. Disclose exclusions and the baseline. |
| Probability loss | Mean of `(p − y)²` for a binary event with probability `p` and observed outcome `y` equal to 0 or 1 | Lower is better on the same cases. Also plot observed frequency against forecast probability and show counts per band. |
| Verified claim accuracy | Correct claims divided by adjudicated claims in a defined audit sample | Show the sampling rule, unverifiable count and material errors. Do not let repeated trivial claims dominate. |
| Revision value | Corrections gained and new errors introduced on paired initial and final assessments | Show unchanged cases, added time and inference spend. Distinguish corrected evidence from mere consensus. |
| Execution quality | Fill fraction, elapsed decision-to-fill time and signed cost relative to the eligible reference quote | For each fill use quantity × (fill price − reference price) for buys and reverse the sign for sells. Positive cost is adverse. Show fees and missed units separately. Missing quotes yield unavailable cost. |
| Operating efficiency | Attributable cost per completed review and per distinct verified correction | Show total spend, shared allocation method and unproductive retry costs. An empty denominator yields unavailable. |

The binary score is the Brier loss. Its value reflects more than calibration alone. Interpret it with reliability plots and a reference forecast as described in the [probability calibration guide](https://scikit-learn.org/stable/modules/calibration.html).

**Example.** An analyst receives 10 opportunities. Eight responses are valid, including two abstentions. Six contain directional forecasts. Five are mature and scorable, four of those correct. Show 80% response coverage, 60% forecast coverage and 80% directional accuracy on five cases. A probability of 0.70 for an event that occurs contributes 0.09 to the sum of binary losses. Five outcomes are too little evidence for a dependable ranking.

## 4. Measure the value of collaboration

Recompute the first-pass group result with the frozen [Method A or B](05%20-%20Deliberation%20and%20Decision%20Protocol.md) and compare it with the final recorded decision. Use the same opportunity, horizon, market inputs and cost model. Where the first pass requires further discussion or clarification, record that state. Never invent a vote or actionable trade to populate the comparison. If a required round fails, preserve the initial evidence and record group abstention. Retain the original selection of opportunities, including abstentions and blocked cases. Where comparison requires a hypothetical action, label it as a simulation under [17](17%20-%20Simulation%20and%20Backtesting.md).

Report material disagreements preserved, factual errors corrected, errors introduced, changed outcomes, incremental cost and added latency. Check for cases where multiple analysts followed the same source or repeatedly made the same mistake. A [study of simulated trading debates](https://arxiv.org/abs/2609.29701) motivates measuring decision outcomes independently from the perceived quality of discussion.

For each analyst, identify distinct cited information, accepted objections and changes in the group result attributable to their documented input. Distinguish association from causation. Removing an analyst would break the three-provider quorum. Do not silently compute a two-member vote and attribute its difference to that analyst. Any alternative protocol requires a separately labeled, predeclared experiment.

### Worked decision · REV-125

The original amounts are +$90, +$125 and +$150. Method B returns +$125, creating `INT-125` for owner review. The median analyst did not independently earn the resulting profit. The other two analysts did not have separate trades. If no explicit direction or probability accompanied a recommendation, the corresponding accuracy field stays unavailable.

In the [paper ledger example](06%20-%20Investment%20and%20Portfolio%20Management.md), 70 of 125 units filled, a 56% fill rate. The $0.14 entry fee belongs to that execution. At the optional $0.80 stress mark, the 70 units show a $14 unrealized decline and a $14.14 reduction in equity including the fee. That stress branch is not a realized sale or a measured forecast outcome. Never substitute it for the scheduled horizon mark.

## 5. Owner review and weight changes

The AI performance page shows sample size, paired coverage, error patterns, uncertainty, latency and spend before any suggested weight change. Use common cases for head-to-head comparisons and show the broader coverage each comparison excludes. Group overlapping horizons and repeated observations by time block when estimating uncertainty. A single event affecting several assets should not be presented as several independent successes.

A weight proposal records the evaluation window, observed deficiencies, existing and proposed influence, expected scope, counterevidence and rollback plan. Insufficient or unstable evidence produces no recommendation. The owner must confirm any change through [08](08%20-%20Policy%20and%20Authorization%20System.md). Apply it only to future reviews. Method A weights affect direction. The current Method B median is unweighted. Giving Method B weights would be a protocol change requiring a separate test.

## Acceptance checks

- Replaying the same outcome twice does not change counts, fees or weights. A corrected outcome creates a traceable revision.
- A missing provider, a valid abstention, an explicit hold and a policy block produce distinct labels. No missing assessment counts as a successful hold.
- A model revision starts a separate series. Prior scores and original voting rules remain recoverable.
- A profitable portfolio with weak selection scores displays both results. Exposure to a rising market cannot be attributed automatically to analyst skill.
- One analyst has two assigned opportunities. One returns a timely hold without a forecast and one is skipped for budget. Response coverage is 1/2, forecast coverage is 0/2 and directional accuracy is unavailable.
- An unavailable horizon mark stays unscored. The owner can inspect the excluded opportunity and reason.
- A weight recommendation is inert until confirmed and cannot change an already opened review.

[Continue to 17 · Simulation and backtesting](17%20-%20Simulation%20and%20Backtesting.md)
