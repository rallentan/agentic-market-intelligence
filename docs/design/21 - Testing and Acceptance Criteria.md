# 21 · Testing and acceptance criteria

**AMI** · Design draft 0.4 · 29 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Requirements](01%20-%20Software%20Requirements%20Specification.md) · [Next · Roadmap](22%20-%20Development%20Roadmap.md)

Acceptance answers three questions in order. Did AMI respect authority and preserve the money records? Could the owner operate and recover it under realistic failures? Did the strategy deliver enough benefit after costs to warrant the proposed risk? A favorable return cannot compensate for a failed control.

This specification defines acceptance. The [traceability register](../iterations/00%20-%20Requirements%20Traceability.md) records implementation and review results by candidate. The production performance and reliability thresholds in D5 remain open.

## 1. Evidence by test level

| Level | Setup | Evidence to retain |
| --- | --- | --- |
| Calculation | Fixed decimal inputs, fake clock, versioned rules and generated boundary values | Inputs, expected and observed values, seed, units and rounding point |
| Database and services | Disposable PostgreSQL instance on a supported version, production migrations, concurrent clients and controllable commit barriers | Ledger and audit differences, failed constraints, accepted command IDs and attempt sequence |
| Adapter contract | Synthetic or permitted sanitized responses, recorded errors, out-of-order deliveries and missing pages | Source mapping, parser version, reconciliation cursor, accepted events and quarantine reasons |
| Browser and worker | Actual dashboard and jobs with deterministic analyst doubles, simulated exchange, recording Discord transport and fake billing | Accessible controls, owner-visible statuses, request trace, simulated sends and posted effects |
| Operational rehearsal | Separate deployment, representative data volumes, real restart and isolated restore, no live order capability | Timed incident trace, recovery gaps, control generations, backup comparison and proof of one active sender |
| Prospective paper | Real-time permitted evidence, selected hosted analysts, dashboard decisions and realistic execution model | Frozen [experiment manifest](17%20-%20Simulation%20and%20Backtesting.md), all trial IDs, coverage, costs, benchmark series, outcomes and exclusions |

Tie each result to requirement ID, test case, artifact version, deployment, book, policy, input versions, timestamp, expected result and actual evidence. Give every case a status of passed, failed, blocked or unrun. A blocked or unrun mandatory case cannot count as a pass. Exclude raw credentials, private statements and restricted source content from test bundles.

Run destructive and failure tests only in isolation. Test database races on PostgreSQL. Exercise the full transaction retry after serialization failure using the [database isolation guidance](https://www.postgresql.org/docs/current/transaction-iso.html). A retried database transaction must never repeat a network send. Routine regression tests require no paid calls. Account rights and hosted behavior need separate evidence before production review.

### Independent iteration review

Freeze the candidate identity, iteration specification, applicable requirements, architecture checks, supported environment, explicit exclusions and owner-only steps before review. Preserve earlier findings and evidence. Additional scenarios may demonstrate a violation of an existing rule even when every named example passes. Record a new requirement separately and decide its scope before making it mandatory.

Rate impact within the reviewed scope. Use **Critical** for immediate severe harm, **High** for loss of a core guarantee, **Medium** for a bounded correctness or coverage gap and **Low** for minor impact. Separately record its basis and whether it blocks acceptance. Cite the governing rule or explain the newly discovered risk.

| Basis | Effect on acceptance |
| --- | --- |
| Existing acceptance requirement violated | Block. Identify the failing case or architecture obligation and expected outcome. |
| Existing safety or financial integrity invariant violated | Block even if this exact ordering or input was absent from the scripted checks. |
| Newly discovered material safety risk | Block pending resolution. State the credible failure path, consequence and evidence. Preserve the affected restriction. |
| Unspecified behavior | Assess impact explicitly. Record who must decide and why. If the decision is necessary to judge a mandatory outcome, mark evidence insufficient until resolved. Escalate a material safety risk under the preceding rule. |
| Optional hardening | Record the benefit and residual exposure for prioritization. Advisory unless an independent blocking basis is established. |
| Maintainability improvement | Record the concrete maintenance cost and recommendation. Advisory unless it violates a mandatory rule. |

**Decision.** A demonstrated blocker means **FAIL**. With no demonstrated blocker, missing or inconclusive mandatory evidence means **INSUFFICIENT EVIDENCE**. Otherwise report **PASS for the reviewed scope**, list advisory items and hand off to the owner. A blocker takes precedence over missing evidence. Keep deferred owner checks separate from the independent verdict and open until completed. Passing a fixture review confers no trading authority.

For example, a browser showing stopped and clear simultaneously violates the owner feedback requirement. An invalid worker lease or conflicting completion evidence fails I01 recovery. A discrepancy confined to the historical retry total of the synthetic opening job falls outside that guarantee. Apply the [review procedure](../iterations/00%20-%20Development%20Standards.md#independent-review-procedure) and preserve the separate release gates in section 5.

## 2. Reference scenarios

Start each independent branch from a fresh paper book and replay its prerequisites there. Isolate stop and restore tests in separate deployments because a master stop affects every book in its deployment. Seed $9,000 of marked holdings and $3,000 of cash, zero debt, complete 720-hour coverage, fresh eligible quotes and no active blocks. Confirm $180 for the high-volatility mandate. Core has $2,820 spendable cash. Equity remains $12,000.

| Fixture | Stimulus | Exact expected result |
| --- | --- | --- |
| A · [Architecture smoke test](02%20-%20System%20Architecture.md) | $120 autonomous spot purchase, zero fees, $70 fill delivered twice, remainder canceled | One fill, $110 delegated cash, zero reserved, $12,000 equity at the unchanged mark |
| B · [Committee decision](05%20-%20Deliberation%20and%20Decision%20Protocol.md) | `REV-125` under `P7` at 15:00 UTC on 22 December 2026. Numeric views +$90, +$125 and +$150. | Method B proposes `INT-125`. Approval is required. A pending request leaves all $180 free. |
| B1 · [Settlement](06%20-%20Investment%20and%20Portfolio%20Management.md) | From B confirm at 15:05, reserve principal and maximum fee, apply `F70` once and repeat it | $125.25 reserved initially. After the fill, cash $109.86, reserved $55.11, free $54.75, 70 units and equity $11,999.86. Confirm cancellation to free the $55.11. |
| B2 · [Expiry](16%20-%20Agent%20Performance%20Evaluation.md) | From B respond at exactly 15:15 or remain silent | No authority, reservation or fill. Score a timely explicit forecast at 16:00 if the horizon mark is available. |
| B3 · [Reporting](19%20-%20Tax%20and%20Financial%20Reporting.md) | Continue B1 after cancellation. Sell 25 units at $1.20 in a new eligible decision with a $0.06 fee. Mark the rest at $1.20. | 45 units, $139.80 cash, $4.89 realized, $8.91 unrealized and $12,013.80 total equity. Real tax export unchanged. |
| C · [Recovery](20%20-%20Deployment%20and%20Infrastructure.md) | Interrupt B1 after send and before reply. Activate the stop. Restore a copy from before activation, first with and then without verified later control history. | No second send. Withhold disputed funds. With proof, recover the stop and reconcile to B1. Without proof, show unknown control status and keep dispatch disabled even if cash reconciles. |

A and B exercise different fees and authority. Never use A's $110 to assert B1's balance. B2 never inherits B1's confirmation. Do not add branch returns.

## 3. Requirement coverage

Each row specifies a minimum regression case. Run the detailed examples in the linked designs as well. Keep results for each ID independently visible when one rehearsal exercises several requirements.

### Portfolio and evidence · [06](06%20-%20Investment%20and%20Portfolio%20Management.md), [09](09%20-%20Market%20Data%20and%20Research.md), [10](10%20-%20Kraken%20Integration.md), [19](19%20-%20Tax%20and%20Financial%20Reporting.md)

| ID | Challenge | Pass condition |
| --- | --- | --- |
| PF-01 | Import $9,000 invested, $3,000 gross cash, $200 held, $2,800 reported available, $500 debt and overlapping history. | Net equity is $11,500. Available cash is $2,800. Neither the hold nor historical trades are applied twice. |
| PF-02 | Supply a share and similarly named token with no verified share order route. | Analysis remains visible. No substituted asset, alternative venue or executable order. |
| PF-03 | Import a technology stock, ETF and crypto asset. Discover one new eligible symbol and a restricted look-alike. | All classes appear. Only the eligible identity advances. Show overlapping issuer exposure. |
| PF-04 | Request a recurring purchase solely because a scheduled review ran. | Reject dollar-cost averaging. The review can return hold without a trade. |
| PF-05 | Close a profitable holding and find no qualifying reinvestment. | Proceeds remain in the portfolio. Full cash is allowed without a forced purchase or profit withdrawal. |
| PF-06 | Replay a revised filing, missing sentiment, syndicated headline and forming price bar. | Retain the available vintage, mark the omission, group the duplicate and exclude the unfinished bar. |
| PF-07 | Remove acquisition cost from a transferred lot, then supply a corrected statement. | Known proceeds survive. Gain stays null until supported. Revised exports reconcile with no duplicate posting. |

### Mandates · [03](03%20-%20Agent%20Network%20Architecture.md), [04](04%20-%20Agent%20Roles%20and%20Responsibilities.md), [05](05%20-%20Deliberation%20and%20Decision%20Protocol.md), [16](16%20-%20Agent%20Performance%20Evaluation.md)

| ID | Challenge | Pass condition |
| --- | --- | --- |
| MD-01 | Run overlapping hourly and scheduled core reviews. Stall both during a breach. | Each review has one slot. Risk processing and direct stop continue independently. |
| MD-02 | Retry the same $180 allocation confirmation with its original command ID. | Display $120–$300 as initial guidance. Delegate once. No order and no change to equity. |
| MD-03 | Cross midnight holding an eligible small token. Change allocation weight and introduce an illiquid candidate. | No forced exit or second drawdown limit. Reject insufficient liquidity independently. |
| MD-04 | Lose $30 of $180 and request a $30 refill. | Require dashboard approval. On decline leave $150. |
| MD-05 | Close a profitable hedge in a scenario where joint stress loss rises. | Report the increased loss and compare costs against holding. No claim of protection based solely on gross size. |
| MD-06 | Capture the three initial provider inputs, induce dissent and time out a mandatory clarification. | Initial views are independent, dissent preserved and incomplete required deliberation ends in abstention. |
| MD-07 | Repeat an outcome and propose a weight change. | One score contribution. Influence changes only after confirmation for future reviews. No separate agent portfolios. |
| MD-08 | Run two experiments from one snapshot. Exhaust the simulated allocation in one. | Only its book changes. No replenishment or live authority. Actual provider charges count once project-wide. |

### Authority and risk · [07](07%20-%20Risk%20Management.md), [08](08%20-%20Policy%20and%20Authorization%20System.md), [11](11%20-%20Database%20and%20Data%20Structures.md)

| ID | Challenge | Pass condition |
| --- | --- | --- |
| AU-01 | Propose a $1 routine core sale. | Wait for owner confirmation. |
| AU-02 | In separate funded books test autonomous $119.99, $120 and $120.01 parents at $12,000. Drop equity to $11,900 before sending the $120 order. | First two pass the initial size check. Last needs approval. New $119 boundary prevents delegated dispatch of $120. |
| AU-03 | With $180 delegated, split a $600 purchase into six $100 children. Repeat in a separately funded fixture at the same equity. Test two unrelated $75 proposals separately. | Block the underfunded parent. With sufficient funds require approval of all $600 before any slice. Assess each independent $75 parent on its own. |
| AU-04 | Try Discord consent, a typed “yes,” a stale P7 preview after P8 and a conflicting protected sale. | All fail. Only a current authenticated dashboard action can confirm eligible terms. |
| AU-05 | Leave a routine risk-reducing sale over 1% unanswered. | Expire without submission. Reconsider from current inputs at the next review. |
| AU-06 | Propose full liquidation including a protected position. | Show all intended changes and conflicts. No blanket approval or implicit override. |
| AU-07 | Simulate an emergency with a protective sale and a purchase that increases the identified risk. | P7 bypasses neither approval. In an isolated D2 test rule, only the explicitly permitted, demonstrably protective action can use the exception. |
| RK-01 | Mark $15,000 peak and $12,000 current including unrealized loss. Separately withdraw $1,000 at $100 per unit under D1. | First case reaches exactly 20%. Second redeems ten units without a unit-value loss. |
| RK-02 | Confirm a change from 20% to 10% with drawdown already at 12%. | Block new risk and request intervention before further dispatch. |
| RK-03 | Compare negative expected return, one forecast, duplicate families, a stale forecast and qualifying independent forecasts. | Only the last satisfies simulated agreement. Trigger evidence alone authorizes nothing. |
| RK-04 | Age the only high mark to exactly the excluded 720-hour boundary with every remaining mark $12,000. | Drawdown clears to zero. Manual stop persists. No old authority revives. |
| RK-05 | Run both transmission orderings in section 4 and both recovery branches of fixture C. | No transmission begins after activation. All earlier sends remain visible until resolved. |
| RK-06 | Jump from 1.20× to 2.10×, then reach 3×. Independently approach liquidation. | First jump records 1.25×, 1.5× and 2× with one highest-band alert. Issue separate 3× and liquidation notices. No forced sale. |

### Owner experience and operations · [12](12%20-%20Dashboard%20and%20User%20Experience.md), [13](13%20-%20Conversational%20Interface.md), [14](14%20-%20Discord%20Integration.md), [15](15%20-%20Security%20and%20Credential%20Management.md), [18](18%20-%20Operating%20Cost%20Management.md)

| ID | Challenge | Pass condition |
| --- | --- | --- |
| UX-01 | Navigate all seven modules by keyboard. Open a review, inspect dissent and activate stop inside its dialog. | Status and focus remain intelligible. The stop is reachable directly and the decision links to its outcome. |
| UX-02 | Enter an ambiguous protection in chat. Clarify it, switch books and try the old preview. | Preserve the draft. Reject the stale preview. Only confirmation in the correct context activates the revised rule. |
| UX-03 | Remove access to a source and revise the recorded input. | Original citation, permitted evidence, assumptions, dissent, calculation and superseding revision remain traceable without a webpage archive. |
| OP-01 | Try another PC, suspend Windows and restart. Rehearse cloud handover separately. | Only the owner's PC can reach the local interface. Gap visible. Reconcile before new work. Only one deployment owns production scheduling. |
| OP-02 | Replay [2026 Central clock changes](https://www.nist.gov/pml/time-and-frequency-division/popular-links/daylight-saving-time-dst) on both platforms. | March 8 has 23 hourly slots and skips 02:00. November 1 has 25 hourly slots including two 01:00 slots at 06:00 and 07:00 UTC. One daily review per scheduled local date. |
| OP-03 | Race two $10 requests for $16 headroom. Time out the winner and exhaust the model budget. | Admit one, retain its unresolved amount and report $6 available before further spending. Stop, alerts and reconciliation remain available. |
| OP-04 | Remove one benchmark interval and inspect a trial that used hypothetical approval. | Display all three benchmarks and unchanged holdings with gaps. Insufficient prospective evidence cannot trigger promotion. |
| OP-05 | In separate cases rate-limit a review until expiry, lose a delivery reply and interrupt the outbox during stop. | Suppress stale retry, label uncertainty and recover one logical stop notice. No financial command is repeated. |

### Additional boundary cases

- **PF-07.** Use the mixed-basis sale in [19](19%20-%20Tax%20and%20Financial%20Reporting.md). Retain $99 net proceeds and a known $11.40 subtotal. Only the corrected export may show $19 total gain. Every slice links to the same sale.
- **PF-07, UX-03.** For a qualifying 2026 disposal of broker-held units, supply different broker and substantiated taxpayer lot records. Preserve both and explain the difference. Compare a timely record imported later with a selection first made after disposal. Only the former can support the temporary relief. Repeat outside its date range to verify that the expired rule is skipped.
- **OP-01, OP-03, RK-05.** Trigger a stop after the Windows snapshot and repeat the last completed schedule slot on the cloud target. Verify the latest stop, one real cost reservation, no extra provider call and no active sender on the old host.
- **RK-01, RK-02.** Supply only 10 days of valid marks. An observed breach still triggers intervention. A smaller observed decline cannot certify complete coverage. Block new automated risk during the gap under the pilot rule.
- **AU-04, AU-05.** Let a proposal expire while an order already sent under that proposal remains valid at the venue. Keep its remaining commitment until terminal evidence arrives. Reject any additional dispatch under expired authority.

## 4. Failure ordering and evidence

Pause a controllable sender immediately before and immediately after the first transmission boundary. Use the gate's ordered trace and the recording transport's count. Wall clock timestamps alone cannot prove which operation won.

| Forced ordering | Expected trace |
| --- | --- |
| Admit → stop commits → worker resumes | Zero sends. Void verified unsent work. Release its reservation. An older release preview cannot clear a newer stop. |
| Send begins → stop commits → response lost | One send. Keep the disputed reservation. Restart, observe the repeated fill and confirm cancellation. Preserve the stop. |
| Crash after admission with no proof of transmission status | Treat as unknown. No resend on lease expiry. A missing open order alone cannot resolve it. |
| Two workers contend for the same slice or the same $180 | At most one active attempt per slice. Two independent $100 requests cannot both reserve. Recheck current authority after any transaction retry. |
| Second private-history page fails after trades finish | Reconciled boundary stays unchanged. Resume with overlap and compare closing balances before publishing readiness. |

Also test denied access between books, rejected origin and session, synthetic secret markers in logs and model input, malicious source instructions, stale release confirmation and inability to reach the live adapter from paper. Any unauthorized financial action, leaked credential, duplicated posting, cross-book mutation or failed stop fails the rehearsal. Preserve the evidence and repeat after correction with a new run ID.

## 5. Freeze the release decision before testing

Create a signed-off, versioned acceptance plan before the untouched evaluation period. Identify the strategy, committee configuration, account, product, route, allowed actions, capital scope, D1–D4 decisions, test owner and independent evidence reviewer if one is used. A change that affects outcomes or controls requires reassessment of the affected evidence.

| Gate | Measurement contract | Passing rule |
| --- | --- | --- |
| Financial integrity | Count unauthorized starts, duplicate economic effects, missing authority records and unreconciled differences at declared precision. | Zero violations. Record every uncertain attempt. Unresolved attempts prevent activation. |
| Owner control | Count transmissions started during each active stop, attempts revived on release and stale confirmations accepted. Measure acknowledgment latency separately. | Zero violations. Meet the declared latency limit under load. A lost response must show uncertainty. |
| Availability and recovery | Successful monitor intervals divided by expected intervals, longest unverified gap, age of oldest required input, recovery point and time per drill | Meet every declared minimum or maximum. Include outages in denominators using the frozen calendar. |
| Decision coverage | Scheduled review slots with timely completion divided by all expected slots per mandate. Report valid abstentions, budget skips and unanswered approvals separately. | Meet each predeclared minimum and the required independent sample and regime coverage. |
| Performance and downside | After-cost return relative to the named primary comparator over matched intervals, rolling and full-period drawdown, tail loss and time under restriction | Meet the predeclared benefit and risk tests on untouched and prospective evidence. Report the other comparators regardless of outcome. |
| Affordability | Project-wide incurred charges, remaining commitments, uncertain usage and required monitoring cost at planned cadence | Fit the confirmed spending rule. Show actual missed work and cost per completed review. |

For performance, freeze return and cash-flow conventions, benchmark versions, horizon, minimum useful benefit, uncertainty method, confidence level, trial count, sample requirement and stop rule in advance. For example, a proposed test could require the lower confidence bound of paired after-cost excess return to exceed the selected margin. Calculate uncertainty using contiguous time blocks that preserve overlapping forecasts. Specify block length and what qualifies as inconclusive before collecting outcomes. Use the [evaluation rules](16%20-%20Agent%20Performance%20Evaluation.md) for analyst attribution. The 20% intervention threshold describes system behavior. It provides no guarantee of the realized loss.

Count a review slot once when all required rounds finish on time, even if the valid result is hold or abstain. An abstention caused by a missing required reply remains an incomplete review. Extra rounds, retries and multiple instrument decisions cannot inflate the count. Score the owner's response separately. A missing schedule or zero expected slots gives unavailable coverage.

**Illustrative reliability calculation.** In a synthetic 100-slot window, 96 timely completed reviews, two budget skips, one timeout and one other incomplete review give 96% coverage. This falls short of a hypothetical 98% minimum. Neither figure sets a production target.

### Disposition

Freeze which checks apply to the proposed scope before testing. Record exclusions with the disabled capability and rationale. Never drop a failing check after observing its result. For the release decision use the completed trial evidence and owner-approved evaluation plan. The owner’s decision to activate follows this review and is never a prerequisite for assessing eligibility.

1. **Failed.** A mandatory invariant failed or a conclusive mandatory measurement missed its threshold. Report it even when another result is missing.
2. **Insufficient evidence.** No failure is established, but a mandatory case is unrun or blocked, an attempt remains unresolved, or thresholds, coverage, recovery proof or required evaluation results are missing or inconclusive. Remain in research or paper mode.
3. **Eligible for owner review.** All applicable checks pass. Present the exact version, permitted scope, exclusions, cost, adverse evidence and rollback procedure. Require distinct owner authorization for the exact live scope. After authorization, verify the provisioned identity, service permissions, control state and reconciliation under [22](22%20-%20Development%20Roadmap.md). A failed or missing check keeps dispatch disabled.

The result bundle holds the frozen plan, all run IDs including failures, per-requirement results, comparison tables, incident traces, report revisions and owner disposition. Neither elapsed calendar time nor a single profitable trial can enable trading.

[Continue to 22 · Development roadmap](22%20-%20Development%20Roadmap.md)
