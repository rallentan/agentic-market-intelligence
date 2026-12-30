# 00 · Agentic Market Intelligence

**Project overview** · Design draft 0.4 · 26 December 2026

AMI helps one investor manage an existing Kraken portfolio. Two committees evaluate opportunities and explain their disagreements. The owner reviews proposed changes to core holdings. The high-volatility committee can act within a smaller, separately approved capital allocation. Both answer to the same portfolio policy.

The first release should answer a practical question for the owner. **Given what I hold now, what should change, why, and what would it cost to be wrong?** A decision to keep the portfolio unchanged deserves the same evidence as a proposed trade.

## Reading order

Start with the owner's [requirements interview](../AMI%20-%20Requirements%20Interview.md) and designs 01–02 for scope and system boundaries. For an implementation change, follow designs **23–28** in order, then apply the [development standards](../iterations/00%20-%20Development%20Standards.md) to the relevant [iteration](../iterations/00%20-%20Iteration%20Plan.md). Check [status](../../STATUS.md) for verified behavior and open findings.

| Document | Use it to |
| --- | --- |
| [Requirements interview](../AMI%20-%20Requirements%20Interview.md) | Recover the owner's choices, rejected proposals and unresolved details. Later answers override earlier ones. |
| [01 · Software requirements](01%20-%20Software%20Requirements%20Specification.md) | Find the behavior and acceptance check for each requirement. |
| [02 · System architecture](02%20-%20System%20Architecture.md) | Locate the code responsible for data, decisions, authority and recovery. |
| [03 · Agent network](03%20-%20Agent%20Network%20Architecture.md) | Follow an independent assessment through dissent, aggregation and evaluation. |
| [04 · Agent roles and responsibilities](04%20-%20Agent%20Roles%20and%20Responsibilities.md) | Identify who supplies evidence, resolves a concern and can authorize an action. |
| [05 · Deliberation and decision protocol](05%20-%20Deliberation%20and%20Decision%20Protocol.md) | Reproduce the committee result, including disagreement, abstention and expiry. |
| [06 · Investment and portfolio management](06%20-%20Investment%20and%20Portfolio%20Management.md) | Reconcile delegated cash, partial fills, fees and the cost of a rebalance. |
| [07 · Risk management](07%20-%20Risk%20Management.md) | Distinguish observed losses, forecast warnings, leverage alerts and recovery. |
| [08 · Policy and authorization system](08%20-%20Policy%20and%20Authorization%20System.md) | Follow a confirmed policy from the dashboard to the final dispatch check. |
| [09 · Market data and research](09%20-%20Market%20Data%20and%20Research.md) | Trace market observations, filings and sentiment from release to a time-bounded review. |
| [10 · Kraken integration](10%20-%20Kraken%20Integration.md) | Verify product access, monitor account state and reconcile events after an outage. |
| [11 · Database and data structures](11%20-%20Database%20and%20Data%20Structures.md) | Trace records across books and enforce financial and audit invariants in PostgreSQL. |
| [12 · Dashboard and user experience](12%20-%20Dashboard%20and%20User%20Experience.md) | Review wireframes, dashboard states, accessibility and the owner confirmation flow. |
| [13 · Conversational interface](13%20-%20Conversational%20Interface.md) | Connect owner questions and administrative requests to controlled tools and dashboard actions. |
| [14 · Discord integration](14%20-%20Discord%20Integration.md) | Trace an outbound alert, its delivery status and what happens when the owner is offline. |
| [15 · Security and credential management](15%20-%20Security%20and%20Credential%20Management.md) | Check credential scope, owner sessions, isolation, rotation and incident response. |
| [16 · Agent performance evaluation](16%20-%20Agent%20Performance%20Evaluation.md) | Measure individual evidence quality, group decisions and actual implementation separately. |
| [17 · Simulation and backtesting](17%20-%20Simulation%20and%20Backtesting.md) | Design reproducible historical and paper tests with realistic timing, costs and approval behavior. |
| [18 · Operating cost management](18%20-%20Operating%20Cost%20Management.md) | Set a proposed monthly allowance, reserve spend and reconcile usage without weakening safety controls. |
| [19 · Tax and financial reporting](19%20-%20Tax%20and%20Financial%20Reporting.md) | Trace gains and remaining basis through a partial sale, reconcile statements and export unresolved items. |
| [20 · Deployment and infrastructure](20%20-%20Deployment%20and%20Infrastructure.md) | Operate locally, migrate to a private cloud host and restore service without reviving stale authority. |
| [21 · Testing and acceptance criteria](21%20-%20Testing%20and%20Acceptance%20Criteria.md) | Find a regression case for each requirement and distinguish a failed release test from missing evidence. |
| [22 · Development roadmap](22%20-%20Development%20Roadmap.md) | Sequence demonstrations and decisions from the first holdings view through a scoped activation review. |
| [23 · Software architecture principles](23%20-%20Software%20Architecture%20Principles.md) | Choose where to implement a feature and how to keep its effects local. |
| [24 · Domain model and bounded contexts](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md) | Find the owner of each business rule, record and correction. |
| [25 · Module dependencies and interfaces](25%20-%20Module%20Dependencies%20and%20Interfaces.md) | Check import direction, public contracts and compatibility with existing callers. |
| [26 · Event architecture and transaction boundaries](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) | Decide what must commit together, what can happen later and how to recover from an interruption. |
| [27 · Architecture governance and complexity management](27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) | Review the likely impact of each iteration, its regression checks and its rollback plan. |
| [28 · Concurrency and consistency strategy](28%20-%20Concurrency%20and%20Consistency%20Strategy.md) | Choose synchronization, prevent indirect blocking and test concurrent outcomes. |
| [Iteration plan](../iterations/00%20-%20Iteration%20Plan.md) | Find the implementation sequence, review criteria and first two specifications. |
| [Reporting, deployment and test sources](../../info/2026/AMI-reporting-deployment-and-test-sources.md) | Check the tax-year, infrastructure and time-zone references used by designs 19–22. |
| [Research guide](../../info/2026/Kraken-research-guide.html) and [source register](../../info/2026/market-research-sources.csv) | Investigate data sources, published evidence and provider limitations. |

The interview governs product intent. The architecture, interface contracts and pilot defaults are design proposals. Examples use fictional positions and outcomes. These documents do not authorize trading.

## What the owner sees

**On first connection.** The owner starts with about $12,000 already invested on Kraken. AMI reconciles balances, holdings, liabilities and open orders, shows data gaps, and immediately evaluates existing exposure. Incomplete tax history should mark a cost basis unknown without blocking all research.

**At a routine review.** The dashboard leads with the proposed action, expected benefit after costs, downside, strongest objection and required authorization. The owner can expand each analyst's evidence, ask a question or change a policy. An edit that affects money or permissions goes through a confirmation screen. Discord only delivers notifications.

**When conditions deteriorate.** The owner sees which positions add risk and which offset it. AMI compares the whole portfolio before and after a proposed change. A drawdown does not automatically shrink the high-volatility allocation. Selling a profitable short, for example, may remove protection against a decline. The owner can stop automation immediately.

## One portfolio, two mandates

| Decision | Core committee | High-volatility committee |
| --- | --- | --- |
| Research | Existing holdings, technology companies, ETFs and established crypto | Intraday opportunities, including smaller liquid tokens |
| Review | Daily or weekly | Hourly, with permission to hold overnight or stay in cash |
| Routine authority | Every trade needs owner approval | May act up to and including 1% of current portfolio equity per intended transaction, within mandate. Larger routine trades need dashboard approval. |
| Funding | Existing portfolio net of the delegated amount | Initial recommendation of 1–2.5% requires confirmation. Replacing losses from core always needs explicit approval. |

The owner controls a common 20% drawdown limit, initially measured from the rolling 30-day equity peak. The system counts unrealized gains and losses. No fixed cash floor, separate speculative drawdown limit or mechanical sale based solely on allocation drift applies. At or above the threshold, AMI blocks new risk. When drawdown falls below it, only that block clears. A manual stop stays in force. The threshold cannot guarantee a loss ceiling. See [order authority and emergency rules](01%20-%20Software%20Requirements%20Specification.md#3-order-authority).

### A decision the first build must handle

At $12,000 of equity the owner approves $180 for the autonomous group. That funding approval does not approve a $180 trade. A proposed $120 purchase can proceed under routine delegated authority if all other checks pass. A $120.01 purchase needs approval. Splitting a $180 decision into three $60 orders preserves the original $180 authorization requirement.

Core cannot spend cash already assigned to the autonomous mandate. If two proposals compete for the same available balance, AMI must flag the conflict and recalculate before submission. A pending approval reserves no cash. In the pilot, only the paper ledger can change.

## Delivery plan

| Stage | Deliverable | Evidence needed to proceed |
| --- | --- | --- |
| 1 · Local observation | A Windows dashboard on the owner's PC. Read a holdings snapshot, evaluate crypto, technology stocks and ETFs, and explain a hold or change. | Reconcile a known account fixture, show data gaps and trace a recommendation back to its inputs. No live order path exists. |
| 2 · Paper operation | Run both committees on schedule, simulate approvals, model costs, record outcomes and rehearse failures. | Pass the requirements checks under repeatable scenarios. Report the performance and reliability measures below on unseen observations. |
| 3 · Production candidate | Run continuously on a Unix-like cloud host. Verify account permissions separately for each product and route. | Meet predeclared acceptance thresholds, test restoration and manual stopping, and obtain explicit activation for the intended scope. |
| Later | Medium-term investment horizons, mobile access and an optional technical-analysis ML signal. | Assess separately once the initial workflow is reliable. |

Stage 1 observes and recommends. Stage 2 adds simulated execution. Neither stage can submit live orders. The local PC may be off. A production risk monitor must run independently of committee schedules and provider availability. The project excludes other brokerages, multi-user administration, local language models, dollar-cost averaging and a competition between virtual portfolios.

## How to judge the result

| Question | Measure |
| --- | --- |
| Did the decisions help? | Net portfolio results after trading and operating costs alongside the S&P 500, Nasdaq-100, Bitcoin and the unchanged starting portfolio over aligned intervals. Explain differences in exposure. |
| Was the risk acceptable? | Peak-to-trough loss, time above the intervention threshold, stress loss before and after changes, and retained or lost hedge protection. |
| Can the owner trust the controls? | Unexpected approvals, duplicate submissions, stale decisions acted on, reconciliation gaps, ability to stop and evidence completeness. A single unauthorized submission fails a release rehearsal. |
| Did the agents earn their cost? | Incremental information, corrected errors, calibration, latency and spend by provider. Compare committee decisions and individual forecasts from the same records. |

The operating target starts at $25–$50 per month or 10% of growth, whichever is higher. The exact accounting rule and live performance thresholds remain open. Calendar time alone cannot qualify the system for production.

## Next design decisions

1. Specify risk measurement, independent forecast agreement, protected holdings and outstanding orders during a stop.
2. Calibrate the cost of retaining exposure versus rebalancing. Fix the forecast horizon and define fallback reviews.
3. Finalize the input contracts, rights to model processing and cost-basis import for each available market.
4. Freeze measurable release thresholds before evaluating the final holdout and forward paper period.

Use the [roadmap](22%20-%20Development%20Roadmap.md) to sequence the work and the [acceptance matrix](21%20-%20Testing%20and%20Acceptance%20Criteria.md) to check it. Start with [I01 · Application foundation](../iterations/01%20-%20Application%20Foundation.md). Build toward the [end-to-end paper scenario](02%20-%20System%20Architecture.md#first-end-to-end-test) in milestone M3 once the necessary portfolio, policy and execution components exist.
