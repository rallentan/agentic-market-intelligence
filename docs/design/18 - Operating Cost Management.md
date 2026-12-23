# 18 · Operating cost management

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Evaluation](16%20-%20Agent%20Performance%20Evaluation.md) · [Simulation](17%20-%20Simulation%20and%20Backtesting.md)

The owner wants operating expenses of $25–$50 per month or 10% of growth, whichever is higher. AMI needs to know what it has spent, what it has already committed and whether it can afford another complete review. An allowance is permission to spend within a boundary. It is never a requirement to use the balance.

The formulas below are proposed settings under D4. The project has no approved production spending formula, vendor contract or guaranteed operating cost. Illustrative prices demonstrate accounting only.

## 1. Define growth before setting the allowance

Use a calendar month in America/Chicago. Store events in UTC and the local service period separately. Start from an owner-selected base between $25 and $50. The following examples use the upper end, $50. Before the first complete, reconciled month, use the confirmed base alone. An example base supplies no spending authority. Without a confirmed allowance, hold new discretionary paid work.

```text
net external funding   = owner deposits − owner withdrawals
portfolio change       = closing marked equity − opening marked equity
owner result           = portfolio change − net external funding
                         + operating amounts already deducted from equity
                         − total operating cost incurred for this service month
growth used for budget = max(0, prior completed month's owner result)
next monthly allowance = max(confirmed base, 0.10 × growth used for budget)
```

Use USD marks for the same reconciled account scope at both month boundaries. Include realized and unrealized investment changes in this proposal. Trading commissions, funding, borrowing and other activity already reflected in marked equity are already counted. For operating costs, first reverse their net effect on the month's equity change, including any refunds. Then deduct all service costs incurred this month, whoever paid them. A transfer paying a service invoice is excluded from owner withdrawals. Match the transfer, invoice and usage by cost event. Do not add back an amount paid entirely outside the portfolio.

**Timing check.** A $40 December service is paid from the portfolio in January. With no other activity, December equity is unchanged and the owner result is −$40. January equity falls $40. The $40 add-back and zero new service cost give a January result of $0. An owner withdrawal unrelated to operations would instead reduce net external funding.

Internal movements between mandates are not external funding. Paper returns and reconstructed profits cannot raise the real operating allowance. A model experiment may spend real API dollars even when every simulated trade is fictional. Include those actual charges in the real cost ledger.

In these four examples, the owner pays the entire $40 service cost outside the portfolio in the same month.

| Prior month | Net external funding | Outside operating expenses | Owner result | Next allowance at $50 base |
| --- | ---: | ---: | ---: | ---: |
| $12,000 opening, $12,900 closing | $0 | $40 | $860 | $86 |
| $12,000 opening, $12,900 closing | $800 deposit | $40 | $60 | $50 |
| $12,000 opening, $11,800 closing | $0 | $40 | −$240 | $50 |
| $12,000 opening, $11,800 closing | $1,000 withdrawal | $40 | $760 | $76 |

Positive changes in unrealized value can make this allowance unstable. Show a realized-only comparison when cost-basis coverage permits. Retain the last confirmed rule until the owner changes it. If account boundaries, marks or funding are unreliable, display “growth unavailable” and do not raise the allowance above the confirmed base. Flag any unavoidable commitments above it. Set the allowance at the start of the service month and record its inputs and rule version. Under this proposal each month stands alone. Unspent funds and investment losses do not carry forward. A late correction revises the affected report. Show its effect on the calculated allowance. Changing an active limit midmonth requires dashboard confirmation. While a lower corrected amount is under review, admit new discretionary work only within the smaller amount.

## 2. Account for every operating service

| Category | Unit of accounting | Reconciliation source |
| --- | --- | --- |
| Hosted inference | Provider, project, model revision, service tier, input, cached reads, cache writes, output and separately billed features | Request-level usage plus provider billing records |
| Tools and research | Billable searches, document queries, licensed feeds and overages | Usage export, entitlement period and invoice |
| Hosting | Compute, storage, backups, network charges and applicable taxes | Host invoice and service dates |
| Application services | Monitoring, identity, notifications and other enabled paid dependencies | Subscription agreement and invoice |
| Experiments | References to the same underlying provider charges tagged by run or strategy | Cost event IDs linked to experiment manifests. Never book a second copy. |

Keep exchange fees and investment carry in the trading ledger. Display them alongside operating expenses in owner reports, with the totals reconciled to [06](06%20-%20Investment%20and%20Portfolio%20Management.md). Show tax estimates separately. Count shared costs once at project level. Any allocation to committees or experiments is an explanatory breakdown that sums back to the same total.

### Version the rates

Record provider, model or plan, effective interval, billing currency, unit size, request-length tiers, caching rules, fixed minimums, tool charges and source URL. Retain historical price versions. Use official [OpenAI pricing](https://developers.openai.com/api/docs/pricing), [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing) and [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing) plus actual account terms. Do not assume identical token categories across providers.

Normalize overlapping usage fields before pricing. For instance, where cached input is included in total input, charge only the remainder at the ordinary rate. Store the original metering fields without prompt content. Use decimal arithmetic and round at the provider's documented billing boundary rather than rounding every small call to cents.

**Synthetic metering test.** A request reports 4,000 input tokens including 1,000 cached and 500 output tokens. At hypothetical prices of $2, $0.50 and $8 per million ordinary input, cached input and output tokens respectively, the cost is $0.006 + $0.0005 + $0.004 = **$0.0105**. A thousand identical calls cost $10.50 before any other charges.

## 3. Reserve spend before starting optional work

The cost ledger is separate from the cash reservations used for orders. A spending approval cannot grant trading authority. Apply one project-wide monthly limit across all books and experiments to prevent a new simulation from resetting a real provider budget.

```text
available for new work =
    active allowance
    − incurred operating costs
    − portions of fixed commitments still to be incurred this period
    − outstanding reservations for paid calls
```

Represent any given amount in just one of those deductions. Allocate prepayments to their service intervals. Meter included usage against the plan and reserve only incremental charges beyond the included entitlement. An invoice date alone does not determine whether the service cost was incurred. When a fixed fee is incurred, reduce the corresponding outstanding commitment. If the result is negative, display the overrun and allow zero new discretionary cost. The application cannot cancel a vendor subscription merely by blocking calls.

1. Obtain the effective rates and a defensible upper bound for the complete planned round, including tools, maximum output, required participants and permitted retries. If the price or bound is unavailable, defer paid work and report the missing input.
2. Under a shared budget lock, check available funds and create one reservation with a unique work ID. Simultaneous workers cannot both claim the same remaining dollars. Admit a complete independent round or defer it. Do not silently drop a provider to manufacture quorum.
3. Record each attempted provider call, including retry attempts, against its reservation. Retry only within both the reserved amount and the review deadline. Every billable attempt matters even if the response is invalid.
4. Replace the relevant reservation with incurred cost when verified. Release only confirmed unused amounts. If a timeout leaves usage unknown, retain the unresolved amount at its reserved upper bound. A retry needs separate capacity within the round. Never subtract the same amount as both incurred and pending.
5. Deduplicate provider usage and invoice lines using stable account, request and charge references. Apply any variance as a linked adjustment, never as a second full charge. If actual charges exceed estimates, record the true amount, report the overrun and stop new optional commitments.
6. At rollover, assign usage to its service month and preserve unresolved liabilities there. Release verified unused capacity in that same period. Reprice and reserve any unsent work against the new month before starting it. Do not reset a pending charge or reissue a paid request merely because a new period began.

### Example budget decision

With a $50 allowance, $18 in incurred cost, $12 of remaining fixed commitments and $4 reserved, $16 remains. A $3 round brings spendable headroom to $13. If the verified cost is $2.20, release $0.80 and display $13.80 available. With unknown usage the full $3 remains reserved until resolved. If $1.20 is verified and a second attempt with a $1.80 bound is unresolved, headroom stays at $13. When that attempt settles at $1, move $1 to incurred cost and release $0.80. Headroom becomes $13.80.

## 4. Review cadence and degradation

For 720 hourly slots in an illustrative 30-day period without a daylight-saving change, three initial analysts require 2,160 calls if each review fits one request per provider. A daily core review adds 90. With $50 total and $20 committed to fixed services, $30 divided by 2,250 leaves about $0.0133 per initial call before discussion, tools, retries or chat. A real scheduler must count actual slots and planned batches. This calculation is a feasibility check, not a claim that the selected models fit.

| Condition | Action |
| --- | --- |
| Projected spend fits | Run the configured schedules. Reuse permitted evidence snapshots and avoid duplicate provider or data calls. |
| Forecast above allowance | Notify the owner, show the drivers and defer optional experiments or enrichment first. Preserve required evidence and the configured decision method. |
| Incomplete funding for a mandatory round | Keep the scheduled slot, record the missed paid analysis and publish the coverage gap. If a required discussion round cannot complete, abstain. Never treat a missed response as a hold. |
| Paid feed or provider unavailable | Continue independent controls. Withhold affected actions when critical information is unavailable. Show the affected instruments and restoration requirements. |
| Fixed commitments exceed allowance | Report the unavoidable amount and service decisions requiring owner action. No automatic budget increase, model substitution or subscription change. |

Budget exhaustion must never switch off the manual stop, local risk monitoring, logging of unresolved orders, reconciliation or essential alert processing. Plan continuity for the services they depend on. If an external dependency nevertheless fails, surface uncertainty and block dependent dispatch under [07](07%20-%20Risk%20Management.md) and [08](08%20-%20Policy%20and%20Authorization%20System.md). Do not advertise protection while the local PC is offline.

## 5. Owner report and acceptance

System health shows the current rule and version, service month, allowance, incurred cost, remaining commitments, unsettled usage, remaining headroom and projected month-end total. Break down variable spend by provider, committee, run and purpose. Show skipped reviews, invoice discrepancies and the last billing refresh. Link a review to its costs without displaying API keys or raw prompts.

For `INT-125`, the $0.14 trading fee enters the portfolio once. Research calls belong to `REV-125` even if the owner declines the purchase. Alert retries affect the operating record only if separately billable. A missing fill cannot erase provider spend.

| Test | Expected result | Requirement |
| --- | --- | --- |
| Two $10 requests compete for $16 available | Only one reservation succeeds. Exactly $6 remains available. | OP-03 |
| The same invoice confirms an already metered request | The existing event is reconciled. No duplicate charge. | OP-03, UX-03 |
| A paper strategy earns $5,000 | The real allowance is unchanged. Actual research costs still count. | MD-08, OP-03 |
| The inference budget runs out during an incident | Risk state, direct stop and outstanding commitments remain visible. A failed model round cannot authorize a trade. | RK-05, OP-03, OP-05 |
| A report includes realized and unrealized changes | Explain the rule, show external flows separately and calculate the same owner result once across reports. | PF-01, OP-04 |

[Continue to 19 · Tax and financial reporting](19%20-%20Tax%20and%20Financial%20Reporting.md) · [Return to the project overview](00%20-%20Project%20Overview.md) · [Open acceptance decisions](01%20-%20Software%20Requirements%20Specification.md#6-acceptance-boundaries)
