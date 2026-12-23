# 05 · Deliberation and decision protocol

**AMI** · Design draft 0.1 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Roles](04%20-%20Agent%20Roles%20and%20Responsibilities.md) · [Next · Portfolio](06%20-%20Investment%20and%20Portfolio%20Management.md)

This protocol turns independent opinions into a recommendation that can be reproduced from stored responses. It implements the proposed pilot methods in [03](03%20-%20Agent%20Network%20Architecture.md). Method choice, participation rules and discussion limits are experimental under D3. Neither method grants trading authority.

## One question per decision

A review can batch several instruments. Within it, form each decision around one committee, instrument, exposure basis, purpose and horizon. Keep related legs linked. Combining a sale of owned shares with the opening of a short would conceal a change of strategy. Evaluate those separately and preserve their common economic intent for authorization.

The coordinator freezes the following before contacting providers.

| Field group | Required values |
| --- | --- |
| Identity | Mode, review ID, decision key, committee, instrument, account alias and optional linked decision IDs |
| Time | Evidence cutoff, provider deadlines, proposal expiry and forecast horizon with an explicit start instant |
| Reproducibility | Snapshot, policy, method, prompt, provider roster and weight versions, admissible action set and evidence IDs |
| Economics | Current exposure, mandate funds, comparison with no change, units, currency, applicable price and fee assumptions |

The cutoff determines admissible evidence. The response deadline limits waiting for analysts. Expiry bounds the useful life of the proposal. The outcome horizon determines when to measure a forecast. These times need not coincide. A receipt at or after its deadline is late. Store it for diagnostics without changing the closed round.

## Review sequence

| State | Coordinator action | Exit |
| --- | --- | --- |
| Prepared | Check permissions, data quality and provider budget. Save the sealed review packet. | Collect independently, or record a skipped review and reasons. |
| Collecting | Dispatch the same source set to each configured provider. Keep replies private until the round closes. | Validate when all required responses arrive or a deadline is reached. |
| Validating | Check identity, schema, horizon, claimed evidence, sign, units and consistency with allowed actions. | Proceed, retry a correctable failure within the original time and budget, or abstain. |
| Reviewing objections | Record differences, isolate factual conflicts and request bounded clarification where warranted. | Aggregate, abstain or open a linked replacement if material inputs changed. |
| Aggregating | Apply the method frozen at preparation. Save the exact inputs, rule, outcome and reasons. | Hold, abstain or forward a candidate for portfolio comparison. |
| Comparing | Check related proposals, funding, indirect exposure and the effect of a lost hedge. | Return one conflict to the groups for revision, defer to owner review, or send the full candidate to risk and policy. |
| Recorded | Preserve initial and revised views, group result and subsequent dispositions as separate events. | Attach outcomes at the agreed horizon. A new run never overwrites this one. |

A material change to the source set, mandate or policy invalidates affected proposals. Keep the old run, expire its open requests and create a linked review. Fresh executable quotes may be checked within existing proposal bounds. Do not insert information obtained after the cutoff into a historical decision.

### Which responses count?

Use the [assessment fields](03%20-%20Agent%20Network%20Architecture.md#2-record-independent-views). For a long spot position, `buy` carries a positive decimal USD change, `sell` a negative change limited to owned units, `hold` exactly zero and `abstain` a null amount plus a reason. A malformed amount, unsupported instrument or unknown evidence ID fails validation. Handle non-spot exposure in a separate approved contract specification.

The proposed pilot requires one valid reply from each of the three providers. The coordinator accepts the first valid response per review, decision, provider and round. Retry only a failed or invalid attempt. Keep a duplicate in diagnostics without adding voting weight. Missing providers, unresolved invalid responses or expired windows prevent an actionable recommendation. An explicit abstention is a valid response.

## Method A · Core committee

1. Record the independent votes. If actions agree and no material issue remains, aggregate directly. Otherwise send an attributed summary of the strongest disagreement and supporting source IDs to all participants.
2. Allow one response round and one additional factual verification round at most. Each participant confirms or revises its view. Requested rounds require a complete set of valid responses. Do not interpret a timeout as consent or substitute an earlier vote after a required round fails.
3. Verify disputed numbers with the original evidence or a deterministic recalculation. Unresolved questions of fact that could change eligibility, direction, funding or protection prevent a proposal. Ordinary disagreement about the outlook can survive a vote.
4. Start with equal weights. Sum weights by compatible action. An action wins only when its support exceeds half the total configured weight, including abstainers. A hold majority produces hold. A tie or no majority produces abstention.
5. For a winning trade use the unweighted median of its supporters' signed changes. For two supporters take the arithmetic midpoint. Record the full precision before venue rounding. Weights select a direction and do not secretly multiply the amount.

A dissenting view remains visible in the owner summary. If repeated discussion creates pressure to conform without new evidence, flag the change for evaluation. No agent may use the voting result to dismiss a factual safety objection.

## Method B · High-volatility committee

Use the three independent numeric opinions on the same exposure. Count a hold as zero. An explicit abstention prevents a numeric result. For opposite directions, request one independent clarification of units and intent without disclosing other providers' amounts. Preserve original opinions. If directions still conflict or a required response is missing, abstain. Do not net a proposed buy against a sale to manufacture consensus.

Sort the compatible signed amounts and select the middle value. Zero produces hold. Preserve the full proposed value even when it exceeds delegated authority. An adjusted weighted mean may be examined in replay. Changing the active method or influence requires a new confirmed version.

### Paper example REV-125

This fixture assumes all data and policy checks are current. The three rows are illustrative inputs and have no connection to real provider output.

| Analyst | Recommendation | Main evidence | Strongest objection |
| --- | ---: | --- | --- |
| A | +$90 | Completed trading volume improved. | Few independent news sources support the move. |
| B | +$125 | Recorded depth supports the proposed entry size. | The exit could be more expensive. |
| C | +$150 | Short-horizon momentum and volume agree. | The price may reverse before the planned review. |

All three propose increasing the same spot holding over the same horizon. The median is $125. The portfolio service receives the following proposed record. The clock values are test inputs, not an approved timeout policy.

```json
{
  "mode": "paper",
  "review_id": "REV-125",
  "committee": "high_volatility",
  "instrument_id": "fixture:token-usd",
  "snapshot_id": "S1",
  "policy_version": "P7",
  "cutoff_utc": "2026-12-22T15:00:00Z",
  "expires_at_utc": "2026-12-22T15:15:00Z",
  "horizon_minutes": 60,
  "method": "B",
  "assessment_ids": ["A0", "B0", "C0"],
  "changes_usd": ["90.00", "125.00", "150.00"],
  "outcome": "propose",
  "parent_id": "INT-125",
  "change_usd": "125.00",
  "strongest_objection": "Exit depth could deteriorate."
}
```

The decision horizon starts at the cutoff for this fixture. A forecast can be scored at 16:00 UTC even if the proposal expired unanswered at 15:15. Expired proposals have no fill and no realized profit.

## Cross-committee conflicts

Evaluate the unchanged portfolio, each proposed change alone and the changes together. If both committees refer to the same economic action, identify the original intended size before splitting, netting or checking the approval threshold. Do not guess whether two ambiguous proposals are independent.

For a conflict, return comparable exposure, cost and scenario effects to both committees. Allow one joint reconsideration using the same evidence versions. Reapply the original method to the affected decisions. If unresolved, keep the existing exposure and request a human review. Neither group can spend the other's reserved cash. An emergency risk calculation remains independent of this conversation.

## Replay and acceptance

Replaying recorded responses should yield the same decision and explanation of the aggregation. A new model call is a new experiment. Record which objections changed the result, how long the process took and what it cost. A missed review, an abstention, a hold and a policy block must remain distinguishable.

| Inputs or event | Method A | Method B |
| --- | --- | --- |
| +$80, +$100, explicit abstention | +$90 at equal weights | Abstain |
| +$80, +$100, timeout | Abstain for missing quorum | Abstain for missing quorum |
| $0, $0, +$100 | Hold | Hold |
| −$40, −$20, $0 on a sufficient holding | Sell $30 | Sell $20 |
| +$80, −$60, $0 after clarification | No majority | Opposing directions, abstain |
| +$80, +$100, hold with weights 25%, 25%, 50% | Exactly half fails the strict majority test | Median +$80. Method B does not use the weights. |
| Material post-cutoff filing | Expire affected recommendation and restart | Expire affected recommendation and restart |

Verify MD-06 and MD-07 by retrieving original responses and confirming replay leaves provider weights unchanged. Verify AU-02, AU-03 and AU-05 by following `INT-125` through [portfolio accounting](06%20-%20Investment%20and%20Portfolio%20Management.md) and [authorization](08%20-%20Policy%20and%20Authorization%20System.md).
