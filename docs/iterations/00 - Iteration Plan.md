# AMI · Iteration plan

**Planning draft 0.8 · 31 December 2026** · [Development roadmap](../design/22%20-%20Development%20Roadmap.md) · [Traceability](00%20-%20Requirements%20Traceability.md) · [Standards](00%20-%20Development%20Standards.md)

**First demonstration.** Open the authenticated Windows dashboard, inspect a $12,000 synthetic portfolio, activate the master stop and see the same stop after a restart. The second demonstration uses a separate read-only Kraken observation view and shows the difference between a complete account snapshot and a partial import.

[M0 owner decision](../reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) · Conditionally accepted for sequencing. I02 may proceed with synthetic fixtures and public data under the [backlog](../Backlog.md) restrictions. See [status](../../STATUS.md) for the handoff and [iteration references](../../info/2026/Iteration%20references/) for sources.

## 1. How to read the plan

The [interview](../AMI%20-%20Requirements%20Interview.md) records owner decisions. [Design 01](../design/01%20-%20Software%20Requirements%20Specification.md) defines 36 requirements. [Design 21](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md) provides their acceptance cases. [Design 22](../design/22%20-%20Development%20Roadmap.md) groups outcomes into milestones M0–M6. Use **I01–I23** for increments of implementation. For example, I02 implements the initial read path from design 10. Design 02 describes architecture across many iterations.

| Planning horizon | What the team prepares | When to update |
| --- | --- | --- |
| Whole project | Outcome, dependency and demonstration for each iteration | When a dependency, scope or milestone changes |
| Next five | Explicit entry conditions, work boundaries and handoff | On closing each iteration |
| Next two | Detailed specification, tests, demonstration and completion checklist | Before starting the earlier of the pair |
| Current iteration | Ordered implementation tasks and expected evidence | As each independently testable change lands |

**After I02 · 31 December 2026.** [Owner acceptance](../reviews/02%20-%20Kraken%20Integration%20Owner%20Acceptance.md) closes the synthetic I02 scope. [I03](03%20-%20Portfolio%20Management.md) and [I04](04%20-%20Market%20Data.md) are detailed. The [completed checklist](../../STATUS.md#i02-planning-handoff) covers I03–I07. At I03 close, review I04, detail I05 and extend through I08.

Check current prerequisites before coding. Split an oversized iteration into named parts under the existing ID. Preserve the original acceptance cases and record any change to the handoff.

### Architecture review for each iteration

Each iteration delivers a testable outcome through one or more long-lived modules. The [impact forecast for I01–I23](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) identifies likely changes, regression risk and an earlier behavior to protect. The forecast guides planning. The detailed specification records the current assessment and the completed review records actual impact.

For example, I02 introduces an account reader and extends the snapshot view. I01 session validation and deployment stop behavior should remain stable. If integration requires changing either guarantee, revise the assessment and expand the regression plan before making that change.

## 2. Delivery sequence

### Phase I · Know what the owner holds

| ID | Outcome | Needs | Demonstration |
| --- | --- | --- | --- |
| I01 | [Application foundation](01%20-%20Application%20Foundation.md) | M0 design contracts | Sign in locally, inspect a fixture, stop, restart and restore in isolation. |
| I02 | [Kraken integration](02%20-%20Kraken%20Integration.md) | I01 | Reconcile read-only balances, commitments and activity. Show dated security holdings and an interrupted refresh. |
| I03 | [Portfolio management](03%20-%20Portfolio%20Management.md) | I02 | Reconcile value, availability, liabilities, mandate ownership and overlapping exposures. |
| I04 | [Market data](04%20-%20Market%20Data.md) | I02 identity, I03 mark contract | Trace a price and indicator to a completed interval. Discover an instrument and reject a symbol collision. |
| I05 | Risk management | I03, I04 | Explain a marked drawdown, leverage alert, coverage gap and recovery without clearing the manual stop. |

### Phase II · Explain a decision

| ID | Outcome | Needs | Demonstration |
| --- | --- | --- | --- |
| I06 | AI infrastructure | I01, I04, D4 spending and processing checks before paid use | Collect independently metered replies through three hosted provider adapters. Defer an unaffordable round. |
| I07 | Research intelligence | I04, I06 | Freeze a filing, sentiment, price and macro event at a cutoff. Show data rights, revisions and missing feeds. |
| I08 | Independent analysts | I05–I07 | Preserve independent views from OpenAI, Anthropic and Gemini on the same evidence. |
| I09 | Committee deliberation | I08 | Compare a change with holding, surface dissent, record a group result or abstain. Include a complete liquidation proposal. |
| I10 | Conversational interface | I09 | Ask why the committee disagreed. Follow the answer back to the evidence. Changes remain drafts. |

### Phase III · Rehearse financial decisions

| ID | Outcome | Needs | Demonstration |
| --- | --- | --- | --- |
| I11 | Policy and authorization | I05, I09, I10 | Protect holdings, change the drawdown limit, reject a stale preview and classify a split intent. |
| I12 | Paper trading | I11 | Reserve once, post a partial fill and fee, reconcile a lost reply and prove stop ordering. |
| I13 | Autonomous portfolio | I12 | Confirm delegated cash, process independent small trades and require approval for replenishment. |
| I14 | Advanced risk management | I13 | Test independent risk forecasts, a retained hedge and rebalance costs. Exercise exceptions only under a separate simulated rule. |
| I15 | Scheduling and notifications | I13, I14 | Run hourly and daily or weekly reviews across a clock change. Recover a missed slot and a failed outbound Discord alert safely. |

### Phase IV · Evaluate the evidence

| ID | Outcome | Needs | Demonstration |
| --- | --- | --- | --- |
| I16 | Performance evaluation | I09, I12, I15 | Score forecasts and committee decisions separately. Compare net results with unchanged holdings, S&P 500, Nasdaq-100 and Bitcoin. |
| I17 | Backtesting | I16 | Reconstruct a point-in-time decision, compare variants in isolated books and preserve all trials. |
| I18 | Tax and financial reporting | I02, I03, I12, I16 | Reconcile lot slices, costs and corrected statements. Export incomplete basis explicitly. |
| I19 | Optimization | I14, I16–I18 | Compare decision methods and costs on development data. Present proposed influence changes and freeze a candidate for independent evaluation. |

### Phase V · Establish readiness

| ID | Outcome | Needs | Demonstration |
| --- | --- | --- | --- |
| I20 | Cloud deployment | M3, measured resource needs and confirmed funding | Move to a private Unix-like candidate in observation and paper modes. Prove one scheduler and preserved stop state. |
| I21 | Reliability and security | I20 | Restore an older backup, recover a newer stop, resolve obligations and measure downtime under load. |
| I22 | Acceptance testing | I19, I21, predeclared D5 plan | Complete untouched and prospective tests. Report failed, insufficient evidence or eligible for owner review. |
| I23 | Live integration and owner decision | I22 disposition and applicable account evidence | Record rejection or deferral if I22 did not establish eligibility. Otherwise verify the route without sending an order and present the decision to the owner. Provision and check a live identity only after authorization. |

I20–I21 may overlap I16–I19 after M3. Freeze the recovery targets before any qualifying I21 drill. Use earlier exploratory measurements to choose them. Repeat a drill if a later candidate changes the tested controls. Use the cloud candidate for continuous forward observation when the Windows PC cannot supply it. Freeze the applicable evaluation plan before gathering qualifying observations. Repeat affected evaluations after a material build, model or infrastructure change. An implementation checkpoint cannot promote a strategy.

## 3. Near-term work boundaries

Entry conditions describe engineering dependencies. They do not authorize access or spending. Use isolated fixtures under the M0 exceptions. Until I06, only separately permitted and verified no-cost public data may supplement synthetic inputs under those exceptions. Keep fixture tests offline.

| Iteration | Entry conditions | Include now | Defer and hand off |
| --- | --- | --- | --- |
| I03 · Portfolio | Accepted I02 revision 007 fixture, scoped observations, dated statements, separate debt-v1 and injected marks | Dated fixture marks and FX, equity, availability, mandate scenarios, overlap, basis gaps, unrealized results and external flows | I04 gets exact mark requests. I05 gets versioned history and gaps. No assignment authority, tax exports or broker lot elections. |
| I04 · Market data | I02 identities, I03 mark contract and evidence of rights for each external source | Technology shares, ETFs and crypto, instrument discovery, sessions, corporate actions, prices, conversion, usable times, closed intervals and indicators | I05 gets complete and degraded histories. I06 gets dated test inputs. I07 gets cutoff-aware evidence. Defer text research and model calls. |
| I05 · Risk | I03 equity and external flows, I04 mark histories, versioned fixture assumptions for D1 | Rolling 30-day drawdown at an initial 20% limit, limit edits in fixtures, peak expiry, gaps, leverage alerts and liquidation proximity where supported | Give I06–I09 read-only results with assumptions and gaps. Defer real policy edits, automatic emergency action and forecast calibration. |
| I06 · AI infrastructure | I01 operations and clock, I04 frozen inputs, synthetic rates and allowance. D4 processing rights and confirmed allowance before paid use. | [Provider adapters](../design/03%20-%20Agent%20Network%20Architecture.md) for OpenAI, Anthropic and Gemini, validated replies, timeouts, usage and [project-wide cost reservations](../design/18%20-%20Operating%20Cost%20Management.md). Start with recording transports. | I07–I09 receive versioned requests, validated results, explicit missing replies and cost receipts. Defer research ingestion, analyst recommendations and voting. Simulated calls cannot establish hosted coverage. |
| I07 · Research intelligence | I04 cutoff and revision contracts, I06 metering and processing checks, rights by dataset and intended use | Freeze linked filing, sentiment, market and macro evidence at one cutoff. Preserve accession, publication and usable times, group syndicated sources, flag missing or restricted inputs and exclude future amendments. | Give I08 one shared packet with citations, versions, permitted summaries and gaps. I09 receives provenance and dissent inputs via I08. Defer analyst recommendations, voting and execution. |

**I03 check.** Use $9,000 of holdings, $3,000 gross cash, $200 already held and $500 debt. Equity is $11,500. Only $2,800 of that cash is available. A missing acquisition price leaves gain unknown without deleting market value. A missing current mark prevents a verified total.

**I04 check.** Supply a completed interval and a newer unfinished one, plus a filing revision usable tomorrow. Today's indicator uses the completed interval. The I04 availability filter excludes the later revision using synthetic timestamps. I07 repeats this check through the filing adapter. A similarly named token cannot satisfy a share mark request.

**I05 check.** At a $15,000 peak and $12,000 current, intervention starts at exactly 20%. Remove that peak at the proposed 720-hour boundary with the remaining marks all $12,000. The drawdown restriction clears. A separately activated manual stop persists. With only ten days of marks, display observed coverage and withhold a verified all-clear.

**I06 check.** Under OP-03 race two $10 reservations from different books against $16 project headroom. Admit one. After a timeout retain the unresolved $10 and display $6 remaining. Defer a further $10 round without calling a provider. Stop, alert handling and reconciliation remain available without model spend. Use a recorded alert in advance of the notification adapter. Test three distinct recorded provider replies and a malformed reply separately. A malformed reply cannot count as a hold.

**I07 check.** Freeze a Friday filing, 12 syndicated mentions of one event, a missing sentiment feed, a completed price bar and an unreleased macro revision. Friday replay retains one originating event, the missing-feed warning and the prior macro vintage. A Monday amendment appears only in a new eligible packet. Omit display-only evidence from all hosted requests. Use synthetic examples until access is authorized.

## 4. Milestone exits and decisions

| Milestone | Evidence needed | Limitation to display |
| --- | --- | --- |
| M0 · I01 | Fresh install, authenticated fixture, durable stop, isolated restore | Synthetic data only |
| M1 · I02–I05 | Dated, permitted account snapshot, exposure, open commitments, risk and missing-basis report | Fixture tests alone cannot verify account coverage. A dated statement cannot prove API access. |
| M2 · I06–I10 | Traceable observation review with actual permitted inputs and configured hosted analysts, dissent and cost | Recommendation only |
| M3 · I11–I15 | Both fee cases, funding, expiry, stop races, notification failures and recovery pass in simulation | Paper authority stays in its originating book. |
| M4 · I16–I19 and I22 | Reproducible trials, all costs, benchmark comparisons and prospective disposition | I19 freezes the candidate. I22 records the qualifying result, which can be a failed strategy. |
| M5 · I20–I21 | Measured operating coverage and isolated recovery with one sender | Cloud deployment grants no trading authority. |
| M6 · I22–I23 | Reviewed disposition, bounded scope and recorded decision | A failed or incomplete candidate stays disabled. Activation supplies no individual trade confirmation. |

Follow the [open decisions](../design/01%20-%20Software%20Requirements%20Specification.md) by affected capability. D1 governs valuation assumptions. D2 governs emergency authority and resting orders. D3 governs committee and rebalance methods. D4 governs access rights, data licenses, basis sources and real spend. D5 governs production readiness. Keep unresolved settings visibly provisional and use isolated fixtures to exercise alternatives.

## 5. Planning and closing an iteration

1. **Plan and review.** Check the next demonstration, affected requirements, expected results, dependencies and explicit exclusions against the current designs. Complete the [impact assessment](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) for the iteration, including protected behavior, migration and rollback.
2. **Implement.** Deliver changes in small, reviewable steps. Establish controls before the first dependent operation. I06 delivers the shared budget controls. Until they are available, use fixtures or verified no-cost reads in I02–I05. If a required source would incur charges, bring the spending controls forward or record that source as blocked. Record operational costs from the first paid request, decision evidence from the first recommendation and lots from the first financial event.
3. **Verify.** Follow the [verification frequency rules](00%20-%20Development%20Standards.md#verification-frequency). Include prior regressions and iteration-specific failure cases in the single handoff run. Preserve versions, commands, results and known gaps.
4. **Review independently.** Use the [independent review procedure](00%20-%20Development%20Standards.md#independent-review-procedure). Examine the actual changes for authority, data quality, security, accounting and design deviations. Compare actual modules, dependencies and side effects with the forecast. Resolve blockers, record advisory work separately and repeat affected checks. Return corrected work for independent verification before owner acceptance.
5. **Demonstrate.** Follow the owner walkthrough. Record what was shown and whether it used fixtures, recorded responses or authorized observations.
6. **Close.** Update [traceability](00%20-%20Requirements%20Traceability.md), project status and decisions. Record actual impact, supporting evidence, the reviewed Git checkpoint and remaining blocks. Complete the [rolling planning window](00%20-%20Development%20Standards.md#7-rolling-planning-window-checklist) and record the result in `STATUS.md`.

If an external integration is unavailable, record the verified simulated scope and the blocked external check separately. Do not mark the dependent milestone passed. Medium-term strategies, mobile access and an optional technical-analysis ML signal remain beyond this initial sequence.

[Next · Requirements traceability](00%20-%20Requirements%20Traceability.md) · [Begin I01](01%20-%20Application%20Foundation.md)
