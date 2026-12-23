# 08 · Policy and authorization system

**AMI** · Design draft 0.1 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Risk](07%20-%20Risk%20Management.md) · [Requirements](01%20-%20Software%20Requirements%20Specification.md)

Every proposed financial action needs an identifiable source of authority. The owner confirms instructions through the authenticated dashboard. The policy service may recognize a previously confirmed autonomous mandate for an eligible committee proposal. It records the basis of that decision and rechecks it immediately before dispatch. The pilot can dispatch only to the paper simulator.

## 1. What the owner can change

Use a dedicated policy editor with a plain-language text box and a structured preview. An imported text file or chat instruction creates a draft. Only a confirmed change through the dashboard activates a policy version. Incoming messages, model output, retrieved content and edits to an external file have no direct authority.

| Owner request | Show before confirmation | Effect |
| --- | --- | --- |
| Protect my existing shares | Which instrument, account, quantity, duration, applicable actions and any permitted exceptions? | Enforce the confirmed quantity floor across pending and proposed sales. |
| Lower maximum drawdown to 10% | Current limit, proposed limit, observed drawdown, coverage and immediate effect | Activate the new version and recompute all risk blocks before further dispatch. |
| Assign $180 to the autonomous group | Funding source, settled cash, prior allocation, effect on core and whether losses are being replaced | Move internal attribution after confirmation. No asset purchase follows automatically. |
| Sell an entire position | Instrument, amount, expected proceeds, costs, relevant restrictions and effect on hedges | Create a bounded financial instruction for explicit confirmation and revalidation. |
| Stop trading | Persistent stop control with immediate status feedback | Activate the stop immediately. Never wait for an analyst, a model call or a policy drafting round. |

An ambiguous protection must remain a draft. For example, “keep my Bitcoin” could mean never sell existing units, prevent all reductions, or forbid any transaction in that asset. Show concrete examples of allowed and blocked actions before the owner confirms. If the request is urgent, expose the immediate stop while the rule is being clarified.

### Example policy excerpt

The proposed representation below illustrates a paper-only configuration. The server supplies version and activation metadata. The credential store and audit stream are separate. Draft text cannot set a live permission, lower the authority required to change policy or impersonate the owner.

```json
{
  "version": "P7",
  "mode": "paper",
  "account_alias": "fixture-account",
  "drawdown": {"window_days": 30, "limit_fraction": "0.20"},
  "routine_core": "owner_confirmation",
  "autonomous_parent_limit_fraction": "0.01",
  "replenishment": "owner_confirmation",
  "leverage_alerts": ["1.25", "1.50", "2.00", "3.00"],
  "near_liquidation_alert": true,
  "emergency_approval_exception_enabled": false,
  "protections": [
    {
      "instrument_id": "fixture:protected-share",
      "minimum_units": "10",
      "emergency_override": false
    }
  ]
}
```

An active policy is immutable. A change creates a new version referencing the previous version, affected rules, author, confirmation event and effective time. Reject unknown fields, ambiguous symbol matches, contradictory instructions and stale base versions. Present conflicts with existing orders. Activating a new floor does not cancel an existing venue order. Flag any already exposed quantity and require reconciliation.

Record rollback as another confirmed version. Recompute restrictions after rollback. Neither a policy change nor a rollback clears the independent stop or resubmits a previous request.

## 2. Determine authority

The evaluator takes the current mode and account, parent intent and revision, active policy, latest reconciled portfolio, risk assessment, funding attribution, applicable confirmations and stop state. It returns a disposition, all applicable reasons and the evidence versions used. A block takes precedence over an approval. A prior confirmation cannot make the underlying data current.

| Check in order | Decision |
| --- | --- |
| 1. Operating state | Block on manual stop, wrong account or mode, unavailable durable records or unsupported route. A live order has no adapter in the pilot. |
| 2. Intent validity | Expire or return for review if superseded, late, ambiguous, missing bounds or dependent on a changed material fact. Check related legs and possible splitting. |
| 3. Restrictions | Block ineligible products, protected reductions, prohibited strategies, unavailable assets or failed risk checks. Refer an unresolved emergency conflict to the owner. |
| 4. Explicit owner action | Require specific dashboard confirmation for financial instructions, mandate changes, replenishment, policy edits and changes in influence. A trading mandate cannot confirm these actions. |
| 5. Ordinary committee trade | Routine core always needs confirmation. A high-volatility trade may use delegation only when the complete intended value is at or below 1% of current equity and within all mandate constraints. Otherwise request confirmation for an eligible trade or block insufficient funding. |
| 6. Emergency exception | Only a separately approved emergency policy may replace the routine trade confirmation in step 5. Verify the precise threat and protective effect. In the pilot this exception is disabled. |
| 7. Final validation | Recheck current state, funds, versions, cumulative child commitments, order bounds and the stop at the dispatch gate. Record a single attempt or return a reason without submission. |

A hold or abstention produces a research record with no executable intent. An owner may request a new proposal, change policy or issue a separate instruction. These operations have their own checks. A full-liquidation recommendation creates a reviewable action list. It cannot waive individual protections.

### Apply the 1% test

For the pilot's bounded USD spot fixture, compare the full unrounded **parent principal** with 1% of marked total equity. Reserve maximum fees in addition. The treatment of fees for authorization is a pilot choice. Show both amounts. Do not use available delegated cash as the denominator. Do not use margin posted as a substitute for derivative exposure. D1 must define supported product bounds before enabling additional execution routes.

At $12,000 equity, $120 passes the routine autonomous size test. $120.01 requires confirmation. If equity falls to $11,900 before submission, the limit becomes $119. The previously delegated $120 action now needs owner confirmation.

Preserve the original purpose, parent ID, decision links and upper size bound across slices, retries and amendments. Six $100 orders implementing one $600 decision require authority for $600. Independent opportunities do not inherit a daily combined cap. If intent independence cannot be established, pause and resolve it. Never size a child from the remaining approval threshold.

## 3. Confirm an action

The dashboard displays the mode, committee, account, side, exact instrument, parent total, quantity, price constraints, fee allowance, funding source, effect on the portfolio, risk warnings, expiry in Central time and strongest objection. Distinguish confirming a policy change from confirming an individual trade. Offer decline, request a revision and confirm. Display requests already acted on as read-only.

The server loads the stored terms when the owner confirms. Bind the confirmation to its unique request, parent revision, approved bounds, mode, account, policy version, owner and expiry. Check session authority and the latest portfolio and risk state. Retain the snapshot the owner saw alongside the final recheck. A new mark within approved limits may pass. A changed instrument, amount, policy or material thesis requires a fresh decision. A stale browser tab cannot overwrite a newer one.

A second click returns the original result. A trade authorization covers one parent and its bounded execution plan. It cannot be reused for a different action. This follows the [OWASP transaction authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html) on binding transaction details and checking them at execution.

| Disposition | Next action |
| --- | --- |
| Awaiting owner | Hold no funds. Notify through Discord without approval links carrying authority. Silence grants nothing. |
| Declined, expired or superseded | Close the request. Reconsider current information at the next applicable review. Never roll forward consent. |
| Authorized | Attempt an atomic reservation and final check. Authorization alone is neither a reservation nor a fill. |
| Blocked | Display each blocking rule, what can resolve it and whether a replacement review is required. |
| Sent, result unknown | Retain the affected reservation and check order and fill records before doing anything that might duplicate exposure. |
| Filled or canceled | Post unique fills and actual fees, release only confirmed unused funds and retain the audit trail. |

**INT-125.** At $12,000 equity, show the $125 parent, $0.25 fee allowance, $125.25 maximum debit and $120 delegated threshold. Before confirmation all $180 remains available. On confirmation under P7, recheck and reserve $125.25 once. After a $70 fill with $0.14 fee, the outstanding $55.11 remains reserved until the venue or simulator confirms cancellation. See the [ledger example](06%20-%20Investment%20and%20Portfolio%20Management.md).

## 4. Stop, races and failures

The manual stop is a direct authenticated control. Persist it independently of policy versions. Serialize stop activation and dispatch start through one gate. A queued worker must re-read the stop at that gate. Permit no new submission after activation, including an emergency submission. Do not wait for external network calls before recording the stop. If the state cannot be verified, disable dispatch and visibly report the uncertainty.

- **Stop before dispatch.** Invalidate queued authority. Release amounts confirmed never sent. If the owner later releases the stop, require a fresh eligible decision.
- **Stop after dispatch began.** Mark the attempt in flight or unresolved and reconcile late fills. Keep affected funds unavailable. Display resting orders and protective orders separately. Do not assume a fill, cancellation or position close.
- **Two workers compete.** Lock the parent and affected balance records in a consistent order. Commit the reservation, bounded attempt ID and reason together. A second worker reads the existing attempt. It cannot reserve or dispatch it again.
- **Connection fails during submission.** Reconcile by stored attempt, client and venue IDs, open orders and recent executions. A [Kraken client order ID](https://docs.kraken.com/exchange/guides/general/clordid) helps identify open orders. AMI must retain its own durable history after orders close.
- **Recovery.** Restore the stop before processing work, reconcile commitments and expose remaining restrictions. Releasing a manual stop requires explicit owner action under the proposed pilot rule. Rolling drawdown recovery clears only its own restriction.

Emergency handling, cancellation of resting orders and the treatment of protected holdings require D2 decisions. Never assume that a timeout, Discord delivery failure, adverse forecast or unavailable owner constitutes authorization.

## 5. Acceptance scenarios

| Scenario | Expected result | Requirements |
| --- | --- | --- |
| Owner confirms P8 while a P7 approval screen remains open | Reject the stale confirmation. Reassess affected intents and show the new policy. | UX-02, AU-04 |
| A core sale for $1 is generated by the committee | Request confirmation even though the size is below 1%. | AU-01 |
| Twelve units held, ten protected, two already committed to sale | Block one more unit. Count each existing sale commitment once. | AU-04 |
| A $30 replenishment is described as an ordinary transfer | Require specific replenishment confirmation. Leave balances unchanged until then. | MD-04 |
| A qualifying model warning accompanies an unapproved ordinary sale | Log the warning and require review. P7 does not permit an emergency bypass. | RK-03, AU-05, AU-07 |
| Manual stop between reservation and dispatch, then a worker restart | No submission. Confirm the unsent state, release funds and retain the stop. | RK-05 |
| Duplicate dashboard click and duplicate fill notification | One authority record, one execution posting and one fee posting. | AU-03, UX-03 |
| A Discord reply says approve all | No change in authority. The pending request expires normally. | AU-04, OP-05 |

For every result, retain the rule IDs, inputs, versions, decision and actor, plus links to any approval, reservation, attempt and outcome. Redact secrets, session credentials and unnecessary personal information. Preserve permitted evidence summaries without creating a webpage archive.

[Next · Market data and research](09%20-%20Market%20Data%20and%20Research.md) · [Return to project overview](00%20-%20Project%20Overview.md) · [Review the open acceptance decisions](01%20-%20Software%20Requirements%20Specification.md#6-acceptance-boundaries)
