# AMI · Requirements traceability

**Planning draft 0.2 · 23 December 2026** · [Iteration plan](00%20-%20Iteration%20Plan.md) · [Requirements](../design/01%20-%20Software%20Requirements%20Specification.md) · [Acceptance cases](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md) · [Standards](00%20-%20Development%20Standards.md)

**Baseline.** All 36 requirements have planned work. All implementation cases are unrun. This register links design to evidence. Track results by scope. I01 and I02 supply partial evidence for several later requirements. A passing early test cannot close the entire requirement.

## 1. Reading the matrix

- **ID** is the common key in designs 01 and 21. The pass condition below summarizes the corresponding regression case. Use the full specifications for other branches and exceptions.
- **Primary** identifies the iteration accountable for demonstrating the complete behavior within its scope. **Related** identifies prerequisites, additional scenarios or later verification. Run every applicable pre-authorization case again in I22. Record subsequent identity and scope checks in I23. Production-only behavior needs production candidate evidence.
- **Design** lists the detailed specifications by number in the [design index](../design/00%20-%20Project%20Overview.md). **Result** starts at Unrun. Replace it with a link to the current evidence and status when a case runs. Keep earlier results in the iteration record.
- The [interview](../AMI%20-%20Requirements%20Interview.md) records owner intent. The open decisions at the end identify which evidence is still needed. A fixture can establish deterministic behavior without establishing private access or production readiness.

## 2. Portfolio and data

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| PF-01 | I03 | I01, I02, I05 | 06, 10, 11 | Reconcile the opening account, prior activity, debt and existing holds. Explain $11,500 net equity versus $2,800 available in the debt fixture. | Unrun |
| PF-02 | I02 | I01, I04, I23 | 09, 10, 15 | Keep Kraken exclusive. Verify research, visibility, eligibility and routing separately. An unverified share route cannot use a token substitute. | Unrun |
| PF-03 | I04 | I02, I07 | 09, 10 | A stock, ETF and crypto holding appear. Discovery adds an eligible identity and keeps a restricted look-alike separate. | Unrun |
| PF-04 | I11 | I09, I13, I15 | 04, 05, 08 | Reject scheduled dollar-cost averaging. A scheduled review may end without a purchase. Check product permissions independently. | Unrun |
| PF-05 | I13 | I03, I12 | 06, 08 | Gains stay in the portfolio. Full cash is allowed without a compulsory reserve, recurring deposit or forced reinvestment. | Unrun |
| PF-06 | I07 | I02, I04, I17 | 09, 10, 17 | Reproduce the information available at cutoff. Distinguish revisions, missing sentiment, duplicate sources and unfinished bars. | Unrun |
| PF-07 | I18 | I02, I03, I12 | 06, 19 | Trace disposals to lots. Preserve unknown basis and known proceeds, then reconcile a correction without another financial posting. | Unrun |

## 3. Mandates and decisions

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| MD-01 | I15 | I05, I13, I20, I21 | 03, 07, 20 | Run hourly and daily or weekly schedules once per slot. Risk processing continues while analysts stall. Measure production monitoring independently. | Unrun |
| MD-02 | I13 | I03, I11 | 06, 08 | Recommend $120–$300 on $12,000. Confirm $180 once despite a repeated command. No trade or equity change. | Unrun |
| MD-03 | I13 | I04, I05, I14 | 06, 07 | Permit overnight holdings and cash. Reject insufficient liquidity. No second drawdown stop or sale triggered solely by allocation drift. | Unrun |
| MD-04 | I13 | I11, I12 | 06, 08 | After a $30 loss, declining a $30 transfer leaves $150. The small amount never bypasses confirmation. | Unrun |
| MD-05 | I14 | I03, I18, I19 | 06, 07 | Compare holding with closing a profitable hedge. Include costs and show any increase in portfolio stress loss. | Unrun |
| MD-06 | I09 | I06, I07, I08 | 03, 04, 05 | Prove independent first views from three providers. Preserve dissent and abstain if required clarification fails. | Unrun |
| MD-07 | I16 | I09, I11, I19 | 05, 16 | Repeated outcomes count once. A confirmed influence change applies only to future reviews. No competing portfolios. | Unrun |
| MD-08 | I17 | I01, I02, I12, I13 | 11, 17, 18 | Two experiments share an opening reference. Losing one allocation changes only that run. Count actual service charges once. | Unrun |

## 4. Authority and protection

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| AU-01 | I11 | I12, I13 | 06, 08 | A routine $1 core sale awaits owner confirmation. | Unrun |
| AU-02 | I11 | I03, I12, I13 | 06, 08 | At $12,000 test $119.99, $120 and $120.01. Recheck $120 against $11,900 before sending. | Unrun |
| AU-03 | I12 | I11, I13 | 08, 11 | Six $100 slices retain the $600 parent. Two unrelated $75 intents retain independent thresholds and compete for actual funds. | Unrun |
| AU-04 | I11 | I01, I02, I10, I15 | 08, 12–15 | Only authenticated dashboard confirmation of current terms is effective. Reject chat consent, Discord replies, stale previews and protected reductions. | Unrun |
| AU-05 | I15 | I11, I12 | 05, 08 | An unanswered ordinary sale expires. Reassess at the next cycle. Retain commitments for working orders. | Unrun |
| AU-06 | I11 | I09, I14 | 05, 08 | Show all liquidation legs and protection conflicts. Recommendation supplies no blanket authority. | Unrun |
| AU-07 | I14 | I11, I12, I23 | 07, 08 | P7 never bypasses approval. Only an explicitly eligible protective action under a separate emergency fixture may qualify. | Unrun |

## 5. Risk and recovery

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| RK-01 | I05 | I03, I04 | 06, 07 | $15,000 peak to $12,000 reaches 20% including unrealized losses. Verify the separate cash-flow fixture. | Unrun |
| RK-02 | I11 | I05, I14 | 07, 08 | Lower the limit to 10% while down 12%. Suspend new risk and request intervention before another dispatch. | Unrun |
| RK-03 | I14 | I05, I17 | 07 | Exclude a negative outlook, a stale forecast and duplicate families. Verify independent agreement separately from authority. | Unrun |
| RK-04 | I05 | I11, I12 | 07, 08 | A peak ages out of the window. Clear only the drawdown block. Leave a manual stop active and expired work ineligible. | Unrun |
| RK-05 | I12 | I01, I02, I11, I20, I21 | 08, 11, 15, 20 | Prove both stop orderings at the sender. Recover uncertain attempts and prevent stale authority after restart or migration. | Unrun |
| RK-06 | I15 | I05, I14 | 07, 14 | Log all crossed position and portfolio bands. Group the jump to 2.10×, then alert at 3× and independently near liquidation. | Unrun |

## 6. Owner experience and operations

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| UX-01 | I18 | I01, I02, I03, I05, I07, I09, I11, I16 | 12, 19 | Traverse all seven modules by keyboard, inspect dissent and outcomes, and reach the stop inside a dialog. | Unrun |
| UX-02 | I11 | I01, I10 | 08, 12, 13 | Clarify an ambiguous protection. A context switch invalidates the preview. Confirm exact revised terms separately. | Unrun |
| UX-03 | I12 | I01, I02, I07, I09, I16, I18, I21 | 09, 11, 16, 19 | Recover permitted evidence, calculations, original decision, revisions and final effects after a source disappears. | Unrun |
| OP-01 | I20 | I01, I02, I21 | 02, 15, 20 | Restrict Windows access to the PC, record downtime, use hosted models and prove a single active cloud installation. | Unrun |
| OP-02 | I15 | I01, I02, I18, I20 | 11, 20 | Verify Central time on both platforms, including 23 and 25 hourly slots and a single scheduled core review per local date. | Unrun |
| OP-03 | I06 | I01, I02, I04, I07, I15, I17, I19, I20 | 03, 18 | Reserve across books before paid work. Race two $10 requests for $16. Keep controls available at exhaustion. Recheck each added cost source. | Unrun |
| OP-04 | I22 | I16, I17, I19, I21, I23 | 16, 17, 21 | Compare against three benchmarks and unchanged holdings. Missing prospective evidence or failed controls keep live activation disabled. | Unrun |
| OP-05 | I15 | I01, I12, I20, I21 | 14, 20 | Expire a rate-limited review, recover a stop notice and retry delivery without repeating a financial command. | Unrun |

## 7. First two iterations and open decisions

Record results using the full local case ID, such as I02-T05, alongside each applicable requirement. For an early check that passes, record the observed scope and leave the broader requirement open. Mark an unavailable external check Blocked. Preserve the last successful scope and the latest failed or blocked run separately. I22 adjudicates pre-authorization evidence and I23 verifies any newly provisioned identity.

| Local suite | What it proves early | What remains |
| --- | --- | --- |
| [I01 tests](01%20-%20Application%20Foundation.md) | Local access, session boundaries, decimal fixture, book isolation, durable stop, failure states, clock and restore | The stop race requires an actual simulated sender in I12. Continuous coverage requires the cloud rehearsal. |
| [I02 tests](02%20-%20Kraken%20Integration.md) | Identity, permission checks, account intake, holds, cursor recovery, duplicate prevention and statement exceptions | Valuation comes in I03. Instrument discovery expands in I04. Broker permissions require dated account evidence. |

| Decision | First evidence | Before enabling dependent behavior |
| --- | --- | --- |
| D1 · Valuation | I02–I05 | Record accepted marks, coverage, flows and product-specific exposure rules. Missing contract sizing blocks that product. |
| D2 · Emergency actions | I11–I14 | Specify independent forecasts, restrictions, clearance, protection precedence and outstanding orders. Keep exceptions disabled meanwhile. |
| D3 · Portfolio decisions | I08–I09, I14, I16–I19 | Retain experiment results and confirm the selected protocol, influence changes and rebalance treatment. |
| D4 · Integrations | I02, I04, I06–I07, I18, I20 | Verify scope and rights before connecting, confirm budget before spending and verify basis sources before claiming coverage. |
| D5 · Release | I12, I17, I19–I23 | Freeze qualifying targets before tests. Distinguish eligibility for review, owner authorization and subsequent identity checks. |

For each run retain requirement, case, iteration, build, environment, data origin, expected result, actual result, evidence path and reviewer disposition. Keep **Unrun**, **Blocked**, **Failed** and **Passed** distinct. A passed local case supports only its demonstrated scope. Reopen affected rows when contracts change. A complete row count is a planning check.

[Return to the plan](00%20-%20Iteration%20Plan.md) · [Development standards](00%20-%20Development%20Standards.md)
