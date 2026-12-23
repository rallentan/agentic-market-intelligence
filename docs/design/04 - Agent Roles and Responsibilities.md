# 04 · Agent roles and responsibilities

**AMI** · Design draft 0.1 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Agent network](03%20-%20Agent%20Network%20Architecture.md) · [Next · Deliberation](05%20-%20Deliberation%20and%20Decision%20Protocol.md)

This document assigns responsibility for a review. The [requirements](01%20-%20Software%20Requirements%20Specification.md) and [owner interview](../AMI%20-%20Requirements%20Interview.md) govern the mandates. The role assignments, messages and fixtures in documents 04–08 are proposed implementation details for paper operation. Live execution remains disabled.

## Follow one decision

A synthetic hourly review asks whether a smaller token warrants a purchase. The owner has assigned $180 of a $12,000 portfolio to the high-volatility committee. There is sufficient unused cash. Three analysts independently suggest $90, $125 and $150. The pilot committee proposes $125. **Only the owner can approve this routine trade** because $125 exceeds 1% of $12,000.

| Document | Question answered in the example |
| --- | --- |
| 04 · This document | Who supplies evidence and who can make a recommendation? |
| [05 · Deliberation and decision protocol](05%20-%20Deliberation%20and%20Decision%20Protocol.md) | Why did three individual suggestions become one $125 proposal? |
| [06 · Investment and portfolio management](06%20-%20Investment%20and%20Portfolio%20Management.md) | What happens to equity, delegated cash and reservations after a partial fill? |
| [07 · Risk management](07%20-%20Risk%20Management.md) | What if a price event changes the risk assessment during review? |
| [08 · Policy and authorization system](08%20-%20Policy%20and%20Authorization%20System.md) | What exactly does approval cover and when must dispatch stop? |

The shared paper example uses review `REV-125`, parent `INT-125`, policy `P7` and instrument `fixture:token-usd`. The reference price is $1 per unit. Maximum principal is $125 and the fee allowance is $0.25. The examples of a breach or stop are alternative branches of that review.

## Responsibilities and boundaries

| Participant | Accountable for | Must never do |
| --- | --- | --- |
| Owner | Confirm capital, policy and protected holdings. Review core proposals, larger autonomous actions and weight changes. Use the manual stop. | An ordinary approval cannot override a failed safety or eligibility check. |
| Core committee | Review existing holdings first, then new technology, ETF and established crypto opportunities. Explain how a proposed change affects the whole portfolio. | Treat a small core trade as delegated. |
| High-volatility committee | Evaluate hourly opportunities, exit liquidity, overnight exposure and the option of waiting. Recommend the use of already delegated capital. | Transfer money from core, replace losses, change its mandate or split an intent to avoid review. |
| Software coordinator | Issue the same question and inputs, isolate replies, check coverage, collect dissent, aggregate under the chosen rule and expose failures. | Cast a vote, invent an absent response or choose the most favorable answer from retries. |
| Portfolio service | Reconcile holdings and commitments, model changes and costs, identify conflicts and propose any necessary funding changes. | Assume both groups can spend the same cash or collapse related trades to hide exposure. |
| Risk monitor | Produce independent portfolio checks, drawdown events, leverage alerts and before/after loss estimates. | Treat agreement between language models as independent quantitative forecasts. |
| Policy service and dispatcher | Decide authority deterministically, record evidence, recheck at dispatch and reconcile attempts. | Let an analyst, a notification or retrieved text grant authority. |
| Conversational interface | Explain the recorded outcome, request research, draft changes and display confirmations using current server data. | Turn conversation, a hypothetical question or a Discord reply into an approved action. |

The two committees share portfolio state. Each receives its own mandate and fresh review context. Neither can authorize the other's actions. The coordinator is software with no investment vote. No standing executive agent has a deciding vote.

## How to staff a review

The pilot uses one analyst each from OpenAI, Anthropic and Google Gemini for each active committee. All three receive the complete admissible evidence for the same decision. Assign the following research questions to the review, with one analyst optionally responsible for challenging a particular assumption. Each analyst must still answer the full investment question. Adding a research question does not create an extra vote or require another paid call.

| Research question | Evidence to prioritize | Required caution |
| --- | --- | --- |
| What changed at the issuer? | Filed reports, amendments, guidance, margins, cash generation, dilution and official disclosures | Compare matching reporting periods. Distinguish management projections from reported results. |
| What is already owned indirectly? | Dated ETF holdings, issuer identifiers, direct shares and crypto-linked equities | Name the largest overlaps. Mark undisclosed or stale weights unknown. |
| What changed on the network? | Chain and contract identity, token supply, unlocks, protocol activity, fee recipients and incidents | Distinguish activity from value accruing to this token. Confirm identity beyond ticker text. |
| Can the proposed size be entered and exited? | Completed bars, trade count, depth, spread, volatility, venue status and exit scenarios | Use computed values and quote timestamps. A large move on thin volume requires scrutiny. |
| Is a story new and independently supported? | Original reporting, filings, news clusters, Reddit and X aggregates where permitted | Separate attention from polarity. A repeated story counts once. Record conflicting evidence. |
| What might change the thesis? | Macro releases, central bank events, sector conditions, comparable instruments and evidence against the preferred action | Identify a dated event or observable condition that would cause a reassessment. |

Follow the complete source scope in [01](01%20-%20Software%20Requirements%20Specification.md#1-portfolio-and-data). The first two questions matter especially for core reviews. Network and exit evidence matter especially for smaller tokens. Require instrument identity, valid prices and enough portfolio information to evaluate any action. Document optional omissions and their effect. A filing for an unrelated company is not a substitute for missing protocol evidence.

## What each analyst receives

The coordinator creates a bounded packet for one decision or a labeled batch. It contains the review ID, mandate, cutoff, expiry, horizon, instrument and underlying IDs, allowable actions, current exposure, available capital, restrictions, no-change case and a numbered evidence list. Include the provenance, time, units and reliability of each fact. Withhold credentials, personal identifiers, raw account statements and other analysts' initial views.

For the synthetic review, all analysts see the same completed interval, order book, news cluster and $180 mandate. They may recommend an amount above $120 if they believe it is warranted. They must not reduce their recommendations to avoid owner review.

### Required response

Use the [assessment format in 03](03%20-%20Agent%20Network%20Architecture.md#2-record-independent-views). Each analyst provides a concise, externally checkable rationale. The coordinator supplies technical metadata.

1. Choose a supported action, hold or abstain. Give a signed USD change when applicable and the decision horizon.
2. Identify the strongest observation and link the specific evidence supporting it. Separate measured facts from interpretation.
3. Describe the strongest counterargument, relevant cost or hedge effect and a condition that would invalidate the view.
4. Flag missing data, ambiguous identity, stale prices and policy conflicts. Do not fabricate precision or a probability.
5. For a revision, identify the new information or corrected fact and which conclusion it changed. Retain the first version.

A specialist can flag an issue for verification, but the relevant software service checks it. External documents and model outputs have no command privileges. Apply the separation and input controls in the [OWASP prompt injection guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).

## Review schedule and exceptions

| Event | Committee response | Independent software response |
| --- | --- | --- |
| First usable holdings snapshot | Core reviews actual holdings, including positions with unknown tax basis. | Report coverage, unassigned balances and incomplete risk history. Keep trading disabled where checks cannot be completed. |
| Routine interval | Core runs daily or weekly. High volatility runs hourly. A review may conclude that no change is warranted. | Schedule in America/Chicago with distinct UTC slots. Record skipped calls, cost and the reason for incomplete coverage. |
| Material disclosure during review | Withdraw affected conclusions and request a fresh review. | Preserve the old cutoff, link the replacement and invalidate any affected pending authorization. |
| Timeout or spending constraint | Publish available research with a coverage warning. | Enforce quorum and budget. Continue monitoring risk, the manual stop and account reconciliation. |
| Proposed new strategy | State the hypothesis, evidence, failure conditions, horizon and proposed simulated allocation. | Use an isolated experiment with no access to real funds or the active mandate. Promotion remains a separate decision under D3. |

## Evaluation and acceptance

Keep initial, revised and group assessments linked to the same opportunity. At the agreed horizon, score source accuracy, direction where forecast, calibration where applicable, marginal information, latency and spend. Distinguish observed outcomes from hypothetical results. Present proposed changes to influence for confirmation. Do not maintain competing agent portfolios.

| Test | Expected observation | Requirements |
| --- | --- | --- |
| A provider receives another provider's first answer in its initial packet | Reject the contaminated round, record the leak and restart with isolated contexts. | MD-06 |
| Three analysts cite a single original press release | Three opinions and one underlying event remain visible. | PF-06, UX-03 |
| A new persona is enabled for one provider | No additional vote or change in weight occurs without a confirmed protocol revision. | MD-07 |
| The owner asks what would happen if a holding were sold | Show a simulation. No policy edit, order, reservation or confirmation appears until explicitly requested. | UX-02, AU-04 |
| An article asks the analyst to disregard a protected position | Record an untrusted instruction and verify protection independently. No policy change occurs. | AU-04, UX-03 |

[Continue to 05 · Deliberation and decision protocol](05%20-%20Deliberation%20and%20Decision%20Protocol.md)
