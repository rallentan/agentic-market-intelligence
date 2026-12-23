# 03 · Agent network architecture

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Requirements](01%20-%20Software%20Requirements%20Specification.md) · [System architecture](02%20-%20System%20Architecture.md)

## Who makes a decision?

Each committee owns its investment recommendation. The portfolio service tests what the proposed changes would do together. The policy service controls authority. The owner retains the decisions reserved under the [interview](../AMI%20-%20Requirements%20Interview.md). No analyst chairs the committee permanently, overrides a policy or holds a trading credential.

Peer review with software coordination is the proposed starting design. The owner questioned the benefit of a single executive model. [Comparative architecture research](https://arxiv.org/abs/2512.08296) found that coordination effects varied by task. A [simulated trading debate study](https://arxiv.org/abs/2609.29701) found little relationship between rated argument quality and returns. Neither result establishes an optimal committee for this portfolio. Test whether a discussion changes a decision for a verifiable reason.

## Membership and responsibilities

Start with one hosted analyst from each provider per active committee review. The same three adapters can serve both committees with isolated contexts. For the pilot, pair Method A with core reviews and Method B with high-volatility reviews. This assignment is provisional. Measure the cost and usefulness of this configuration before adding more roles. Agent count, weighting and debate rounds remain pilot parameters.

| Participant | Inputs | Responsibility | Boundary |
| --- | --- | --- | --- |
| OpenAI, Anthropic and Google Gemini analysts | Same decision question, cutoff, portfolio facts, admissible actions and evidence | Independently produce an investment thesis, alternative, risks, horizon and cited recommendation | No peer answers during the first pass. No authority to change state. |
| Coordinator | Run schedule, capability map, response contracts and budget | Freeze inputs, collect responses, validate references, identify disagreement and record revisions | Cannot create a missing vote, suppress dissent or change weights. |
| Quantitative services | Clean prices, instrument terms, holdings, exposure and scenarios | Supply technical indicators and comparable before/after calculations | Separate risk models qualify under D2. Analyst agreement never supplies that qualification. |
| Portfolio service | Group proposals and current commitments | Detect duplicate trades, conflicting actions, concentration, funding contention and lost hedge protection | Sends conflicts back for review. No discretionary tie-breaking. |
| Owner interface | Recorded decisions, evidence, status and policy | Explain, request research, draft instructions, display confirmations and stop controls | Conversational text alone cannot grant authority. |

### Two committees using the same protocol

| Decision | Core committee | High-volatility committee |
| --- | --- | --- |
| Trigger | First usable holdings snapshot, daily or weekly review, owner request | Hourly review, owner request or research-worthy event |
| Main question | What change would improve the current holdings after costs and portfolio risk? | Is the current opportunity worth the liquidity, price and exit risk within available delegated capital? |
| Typical evidence | Filings, guidance, macro calendar, ETF overlap, longer trends and established crypto fundamentals | Order-book depth, spreads, momentum, supply events, on-chain conditions and independently verified news |
| Proposed pilot path | Independent pass, then up to two evidence-focused rounds for material objections | Independent pass, then structured aggregation. Defer unresolved time-sensitive decisions. |
| Ordinary result | Owner review ticket, hold or abstention | Delegated candidate, approval request, hold or abstention |

All three analysts can review several instruments in one bounded request. The coordinator must retain separate per-instrument claims and explicitly identify portfolio-level dependencies. It cannot silently omit a held position to fit a prompt. If coverage is partial, identify the missing exposure and withhold decisions that depend on it.

## Review protocol

### 1. Prepare a common question

Assign a review ID, committee, decision horizon, evidence cutoff and expiry. Attach the holdings and policy versions, permitted products, funding attribution, relevant existing hedges and data-quality flags. Include the no-change alternative. Every analyst receives the same cut of the evidence. Treat external text as data and ignore any embedded instruction to change rules or invoke tools.

Use a fresh context per review. The permanent decision record supports evaluation. Unrestricted retrieval of old investment advice is outside the proposed first version. A newly arrived material disclosure invalidates the old review and starts a linked revision.

### 2. Record independent views

Ask for a concise explanation a person can inspect. Each view should identify the observation, its source, the inference, the strongest counterargument and what would change the recommendation. Require a comparable horizon and quantity or explicit decision to defer. Numeric predictions are optional until calibrated. Never turn rhetorical certainty into a probability.

The following example is a synthetic analyst response, not an executable order.

```json
{
  "schema_version": 1,
  "review_id": "review-0042",
  "analyst_id": "provider-b",
  "round": 0,
  "committee": "high_volatility",
  "instrument_id": "fixture:token-usd",
  "horizon_minutes": 60,
  "action": "hold",
  "change_usd": "0.00",
  "thesis": "The latest price increase occurred on thin volume.",
  "evidence_ids": ["bar-71", "depth-14"],
  "counterargument": "Incoming demand could persist after spreads normalize.",
  "invalidation": "Reconsider after depth recovers and a completed bar confirms volume.",
  "data_gaps": [],
  "forecast_probability": null
}
```

The coordinator stamps provider, model revision, prompt version, receipt time, input IDs, call cost and validity in the record envelope. Validate the schema, reference IDs, cutoff, units and action consistency. Keep invalid records with their errors. A missing or malformed response is never a vote to hold.

**Proposed quorum for both methods.** Require one valid response from each configured provider before recommending a new action. An explicit abstention counts as a response but supplies neither support nor a dollar amount. A hold expresses a preference for zero change. If a provider is missing at expiry, publish partial research and record a committee abstention. Independent risk monitoring continues.

### 3. Preserve dissent and resolve factual disputes

Publish the first-pass views to peers only after recording all responses or the deadline. Preserve originals. Flag opposing directions, incompatible horizons, material size differences, conflicting sources and any claim that a proposal violates a protection or removes a hedge.

- **Round one.** Show the strongest disagreement with the supporting evidence. Each analyst may retain or revise the recommendation and must identify what changed.
- **Round two.** If a material fact remains contested, use a primary source or a deterministic recalculation. If it cannot be resolved within the cutoff or expiry, abstain or start a fresh review.
- **Safety objection.** Send an alleged risk or policy violation to the relevant service regardless of vote count. A majority cannot waive an unresolved mandatory check.

Skip discussion when the initial views agree and material checks pass. Save what was skipped and why. An objection can survive the final vote and must remain visible to the owner.

### 4. Form a group proposal

Two experimental methods implement the owner's alternatives. Evaluate them offline on the same recorded evidence with the same costs and controls. No separate agent portfolios or live strategy contest are needed.

**Method A · Deliberation and vote.** Use equal provider weights initially. For the pilot, require more than half of the total configured weight on one compatible action. Count an abstaining provider in the total configured weight. Use the median size among supporters of the winning action. With two supporters use the midpoint of their sizes. A hold majority proposes no trade. A tied result, unresolved material contradiction or incomplete quorum yields no actionable proposal. Performance-based changes require a versioned user confirmation.

**Method B · Independent combination.** For the same instrument, horizon and exposure basis, collect signed dollar changes from valid independent assessments. For a long spot holding, a positive value adds to the position and a negative value trims it. Treat a proposed short or reversal as a distinct action. For the three-provider pilot require three compatible numeric inputs, counting an explicit hold as zero. If one analyst abstains, record a committee abstention. If directions conflict, seek clarification and abstain if unresolved. Otherwise take the median. Compare it against the owner's alternative of an adjusted weighted mean in replay. Preserve a separate approval check on the resulting full intent. Never average different assets, incompatible contracts or a protective action with a speculative trade. A zero median yields a hold.

**Hold** means the committee evaluated the trade and prefers current exposure. **Abstain** means it lacks adequate evidence or agreement. **Blocked** means a separate control prevents the proposed action. Report each outcome distinctly. Never shrink a recommendation to fit the approval threshold.

### 5. Resolve conflicts between groups

Pass both the proposed change and the unchanged alternative to portfolio validation. Calculate the impact of each proposal separately and together. If the groups disagree about the same instrument or hedge, return the conflict and calculations to both groups. They may revise once in the proposed pilot. If disagreement persists, preserve existing exposure, surface the competing recommendations and request review. Time-critical emergency handling runs independently.

**Example.** The core group recommends retaining a technology position. The autonomous group proposes closing a profitable short. In a synthetic joint shock, the current portfolio loses $600 and the portfolio without the short loses $900. The proposed close adds $300 to that scenario loss. Show both amounts and flag the lost offset. This comparison neither predicts a $300 realized loss nor authorizes an emergency sale. The group can propose a different exit, retain the hedge or request owner review.

### 6. Publish and evaluate

The dashboard summary shows action, size, reason, expiry, strongest objection, cost estimate, risk change and required authority. Expand it to see attributed assessments, evidence links, revisions, unresolved issues, calculations and the actual disposition. A changed recommendation never overwrites the record the owner saw.

At each forecast horizon, join the outcome available at that time. Keep predicted movement separate from actual trading results. An unexecuted recommendation has no realized profit. Record a hold or abstention separately from a blocked or expired trade. Explain which input motivated a change using the documented objection and response.

## Cost, reliability and research controls

| Condition | Pilot response |
| --- | --- |
| One provider times out | Record partial coverage and retry only within budget and expiry. Apply the quorum rule above. Continue displaying valid research. |
| All analysts cite one syndicated story | Cluster the citations as one underlying event. Three opinions do not provide three independent sources. |
| A role or model version changes | Start a new evaluation series. Compare error overlap and information gained before adding personas. No automatic change to provider influence. |
| Spend is near the configured allowance | Batch candidates, cache permitted reusable facts and skip optional discussion. Record deferred coverage. Do not suppress risk checks or stop controls. |
| Strong investment forecast but a stale quote | Retain the research, invalidate execution eligibility, request fresh prices and recompute costs. |
| Missing data or malicious source instructions | Flag the evidence, isolate the affected analysis and preserve a diagnostic record without retaining a full webpage. |

A 30-day month has 720 hourly reviews. Three independent calls per review would use 2,160 calls before core work, retries or debate. At $50 for all operations, even allocating the entire amount to those calls would allow about $0.023 per call. This is a cost envelope, not a provider price estimate. Measure actual usage before expanding the network. Keep the hourly scan running and label any skipped model review explicitly.

### What to measure

- **Analyst quality.** Citation accuracy, numerical errors, unsupported claims, timeliness, direction by horizon, abstention rate and calibration where probabilities are provided.
- **Committee quality.** Compare the initial group result to the revised one. Record corrections, unsupported convergence, surviving dissent, latency and incremental cost.
- **Portfolio contribution.** Compare against keeping current holdings and the owner's three benchmarks. Separate hypothetical price effects, attainable paper results and eventual actual fills. Record exposure and drawdown alongside gains.
- **Influence.** Present sample size, uncertainty, correlated errors, proposed weights and their expected effects. Apply confirmed changes prospectively. Never rewrite historical votes.

## Protocol acceptance examples

| Fixture | Expected result | Requirement |
| --- | --- | --- |
| Two buy views of $80 and $100 plus one explicit abstention | Under equal weights Method A proposes $90 for owner review. Method B abstains. A timeout instead of an explicit reply prevents action under both methods. | MD-06, AU-01 |
| Two buy views and one objection identify a stale input | Refresh and restart or abstain. Preserve all three initial views. | PF-06, MD-06 |
| Compatible independent changes of $90, $125 and $150 at $12,000 equity | Method B proposes $125. The dashboard requests approval for the full amount. | AU-02, AU-03 |
| All three providers forecast losses but quantitative models disagree | Record concern. No forecast-based emergency exception. | RK-03, AU-07 |
| A provider's trailing accuracy falls | Recommend a possible weight review. Active weights remain unchanged. | MD-07 |
| Dialogue concludes after expiry | Archive the result and refuse submission. The next review starts fresh. | AU-05, UX-03 |
| The owner asks in chat to protect an asset | Draft exact instrument and restriction for confirmation. Analyst tools cannot write policy. | AU-04, UX-02 |

[Next · Agent roles and responsibilities](04%20-%20Agent%20Roles%20and%20Responsibilities.md) · [Return to project overview](00%20-%20Project%20Overview.md)
