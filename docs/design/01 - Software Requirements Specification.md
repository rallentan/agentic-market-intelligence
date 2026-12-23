# 01 · Software requirements specification

**AMI** · Design draft 0.2 · 22 December 2026 · [Project overview](00%20-%20Project%20Overview.md)

This specification translates the [owner interview](../AMI%20-%20Requirements%20Interview.md) into observable behavior. Section references point to the interview. Use the IDs in tests, tickets and decision logs.

**Scope.** Unless marked production or later, demonstrate the behavior in the local pilot using observed or simulated data. All order examples refer to the paper ledger until separately authorized production activation. Production must enforce the same policy. The acceptance checks below are proposed tests. The final section isolates unresolved policy choices.

## 1. Portfolio and data

*Interview §§1, 2, 5, 6*

| ID | Required behavior | Acceptance check |
| --- | --- | --- |
| PF-01 | Evaluate the existing USD portfolio on first usable snapshot. Include cash, held assets, open orders, liabilities and unrealized results. | Seed $12,000 across investments and cash. A holding worth $2,000 cannot also appear as $2,000 of spendable cash. Reserved cash stays in equity but is unavailable to spend. |
| PF-02 | Keep Kraken as the only venue. Distinguish research coverage, account eligibility and order-route support for each instrument. | An unverified brokerage route still supports a clearly labeled analysis. It produces no API order and never substitutes a token for a share. |
| PF-03 | Include technology stocks, ETFs and crypto in the first release. Discover assets beyond the watchlist. | Add a new eligible symbol and a restricted token with the same ticker as another asset. Only the verified instrument can become an actionable candidate. |
| PF-04 | Allow the approved strategy universe where eligible. Exclude dollar-cost averaging. | A recurring purchase based only on a schedule is rejected. A scheduled review can legitimately return no trade. |
| PF-05 | Reinvest gains, assume no scheduled deposits and allow zero to full cash. | A closed gain stays in portfolio equity. No minimum cash rule or compulsory buy is generated. |
| PF-06 | Associate each observation with its source, availability time, units and instrument. Distinguish missing from neutral. | A filing revised tomorrow is unavailable in today's replay. An absent sentiment feed shows unavailable. A forming bar never substitutes for a completed interval. |
| PF-07 | Track realized gains and cost basis, account for tax effects when supportable, and provide reporting exports. | An imported holding with unknown basis shows an unresolved lot. The export flags it and never assumes zero cost. |

Coverage includes AI, chips, robotics, automation, quantum, cybersecurity, cloud, biotech, space, energy, data centers and emerging technology. Eligible strategies may include equities, ETFs, spot crypto, staking, shorts, margin, futures, other derivatives, hedging and stablecoins. Eligibility, liquidity and permissions apply even after discovery.

The coverage plan spans filings, issuer news, prices, technical indicators, macro releases, online sentiment, on-chain activity, public officials' disclosures, institutional and insider trading, hedge fund holdings, patents, government contracts, geopolitics, central banks, large transfers, repository activity, Reddit, X, earnings calls, interviews and supply chains. Record each feed's status, cost and usage rights. A listed feed is a coverage goal, not an assertion that an account or license exists.

## 2. Mandates and decisions

*Interview §§1, 2, 4, 5*

| ID | Required behavior | Acceptance check |
| --- | --- | --- |
| MD-01 | Review core holdings daily or weekly. Analyze speculative opportunities hourly. Monitor portfolio risk continuously in production. | A core review and an hourly review can share inputs. A risk event is processed while both committees are waiting for providers. |
| MD-02 | Recommend an initial high-volatility allocation of 1–2.5% for confirmation. Do not imply a permanent floor or exit threshold. | At $12,000 show $120–$300. Confirming $180 changes delegated capital once and places no order. |
| MD-03 | Allow cash, overnight holds, smaller tokens and memecoins after liquidity and risk checks. Keep a single portfolio drawdown limit. | A speculative holding can remain open at midnight. A low-liquidity candidate fails screening. No automatic sale follows solely from the group gaining or losing value. |
| MD-04 | Require explicit approval for every replenishment from core after autonomous losses. | If $180 falls to $150, a $30 top-up needs approval despite being below the ordinary transaction threshold. Declining it leaves $150. |
| MD-05 | Review profit rebalancing periodically. Compare portfolio risk with and without each change, including hedge effects and trading costs. | A profitable short offsets a core exposure. Closing it makes the stress loss larger. AMI shows the deterioration and cannot classify the close as protective solely because gross exposure falls. |
| MD-06 | Obtain independent assessments from OpenAI, Anthropic and Google Gemini. Preserve minority objections, revisions and the group conclusion. | No initial analyst receives peer output. The record still shows a minority hold after the group recommends buying. |
| MD-07 | Evaluate individual contributions from recorded forecasts without separate agent portfolios. Present weight changes for confirmation. | Scoring a weak forecast creates no weight mutation. Confirming a proposed change starts a new version for future decisions. |
| MD-08 | Permit automated strategy proposals and experiments in simulation using the autonomous amount as reference capital. | A trial can lose its full simulated amount without changing holdings, delegated funds, policy or live authority. |

## 3. Order authority

*Interview §§2, 3, 6*

An **intent** is one economic decision before any execution split. **Current equity** is the marked USD value of the whole portfolio less liabilities, including unrealized gains and losses. **Delegated capital** is the portion assigned to the high-volatility committee. Unused delegated cash is part of total equity, but core cannot also spend it.

For a routine spot order, compare the full parent’s bounded USD value to 1% of current equity before reserving funds and again before dispatch. Use total equity for the threshold and independently check available funds in the mandate. If either the order value or equity cannot be established, withhold automatic execution. Contract sizing remains open under D1.

The owner confirms financial instructions in the dashboard. For committee proposals, AU-01 and AU-02 govern routine trades. AU-07 is the only exception to ordinary trade approval. It cannot clear a manual stop, change policy or replenish capital.

| ID | Required behavior | Acceptance check |
| --- | --- | --- |
| AU-01 | Every routine core trade needs dashboard approval regardless of size. | A $1 core sale remains pending until confirmed, declined or expired. |
| AU-02 | Apply the strict greater-than-1% threshold to each complete intended transaction. Allow smaller autonomous actions within authority. | With $12,000 of current equity and sufficient delegated funds, $119.99 and $120 pass the size check. $120.01 requires approval. Compare before display rounding. |
| AU-03 | Prevent evasion through execution splits. Keep decisions distinct when truly independent. | Six $100 executions of a $600 proposal require approval for the $600 parent. Two unrelated $75 proposals do not trigger a cumulative $150 approval rule. Each must independently satisfy funding and portfolio checks. |
| AU-04 | Confirm financial instructions, policy changes and protected holdings through the authenticated dashboard. Discord is outbound only. | A Discord reply, unconfirmed chat request or untrusted article cannot change policy or authorize an order. A confirmed user restriction prevents a conflicting routine trade. |
| AU-05 | Reconsider an unanswered ordinary request at the next analysis cycle. Do not treat silence as approval. | An unattended risk-reducing sale over 1% remains unexecuted absent a qualifying emergency. The next review evaluates current information. |
| AU-06 | Permit the committees to recommend full liquidation. Separate that recommendation from authority to execute. | A liquidation recommendation generates a reviewable list of intended changes. It supplies no blanket approval. |
| AU-07 | Limit any exception to ordinary approval to an eligible, predefined emergency action that demonstrably reduces the identified risk. | An unrelated purchase or a sale that increases modeled stress loss stays blocked even during a confirmed breach. |

## 4. Risk and recovery

*Interview §§2, 3, 7*

| ID | Required behavior | Acceptance check |
| --- | --- | --- |
| RK-01 | For periods without external cash flows, drawdown equals 1 minus current equity divided by the highest marked equity in the trailing 30 days. Include the current mark and unrealized changes. Start at a 20% user-adjustable limit. | For an unchanged cash-flow history, a $15,000 peak and $12,000 current equity give exactly 20% drawdown. The threshold is reached. |
| RK-02 | At or above the limit, suspend new risk, request intervention and evaluate eligible protective actions. Reevaluate immediately after confirmed policy changes. | With 12% drawdown, lowering the limit from 20% to 10% activates the emergency state before the next routine review. |
| RK-03 | Require agreement from multiple independent quantitative risk models for forecast-based emergency authority. | Negative expected returns, one breach prediction or two personas repeating one forecast do not qualify. Matching independent forecasts still need the action checks in AU-07. |
| RK-04 | Clear the drawdown restriction automatically when rolling drawdown returns below the limit. | The $15,000 peak exits the window and all remaining marks equal $12,000. Drawdown falls to zero. Clear that restriction without clearing a manual stop or reviving old orders. |
| RK-05 | Give the owner an immediate master stop for further automated trades. | Activate the stop with a queued order and an in-flight order. No new submission may start after stop activation. Display and reconcile the in-flight order separately. |
| RK-06 | Alert at 1.25×, 1.5×, 2×, 3× and approaching liquidation. Evaluate position and portfolio exposure. | A position nearing liquidation generates an alert even when portfolio leverage remains low. Crossing a notification threshold alone does not force liquidation. |

An actual breach (RK-02) triggers intervention without waiting for a forecast. A forecast alone requires RK-03. Neither trigger authorizes an order by itself. Until D2 defines the eligible emergency trades, simulate the trigger and request review without bypassing approval.

A new account feed can lack 30 days of marks. Show the coverage window and the highest observed value. Do not label an incomplete history a verified 30-day drawdown. The startup behavior proposed in [02](02%20-%20System%20Architecture.md) preserves immediate research while withholding new automated risk until the missing history is resolved.

## 5. Product, operations and evidence

*Interview §§4–7*

| ID | Required behavior | Acceptance check |
| --- | --- | --- |
| UX-01 | Provide a minimalist browser dashboard with portfolio, agent activity, risk, history, AI performance, economic calendar and system health. | Open a decision summary, expand its evidence and objections, and follow the linked approval, execution and outcome. A skipped review shows a reason. |
| UX-02 | Support conversational administration and policy text entry. Separate drafts from active rules. | Enter “Protect my existing shares.” AMI requests the missing instruments and quantities. No rule activates until the owner confirms an unambiguous interpretation. |
| UX-03 | Keep permanent decision evidence and calculations without a local webpage archive. | A reviewer can recover the citation, permitted evidence summary, input values, model and policy versions, alternatives and action history even after a URL changes. Mark unavailable original text explicitly. |
| OP-01 | Run locally on Windows, accessible only from the owner's PC. Move to a continuously available Unix-like host for production. Use hosted language models only. | A remote client cannot reach the local dashboard. After a local shutdown, AMI records the monitoring gap and reconciles before considering fresh actions. |
| OP-02 | Use America/Chicago for reports, scheduled reviews and trading-day labels. | Two distinct fall-back hours retain different UTC instants and offsets. A daily review runs once per local date. No missing spring hour causes a catch-up trade. |
| OP-03 | Meter inference, data, infrastructure and APIs against the operating budget. | Display spend by category and projected total. A provider budget failure is visible and never disables stop, risk alerts or reconciliation. |
| OP-04 | Evaluate against S&P 500, Nasdaq-100 and Bitcoin. Remain in simulation until predefined tests pass. | A report identifies the series, currency, period, return basis and missing intervals for each comparison. Elapsed time alone cannot activate a trading route. |
| OP-05 | Send notifications through Discord. Preserve dashboard access when notification delivery fails. | A delivery failure appears in system health. A retry cannot repeat an order or suppress the recorded risk event. |

## 6. Acceptance boundaries

These design questions require a recorded decision or test result before the affected production feature is enabled. The team can build and test the pilot with explicitly labeled fixtures.

| Open item | Required evidence | Affected requirements |
| --- | --- | --- |
| D1 · Valuation | Mark frequency and freshness, partial history policy, cash-flow adjustments, asset conversion, leverage and parent notional for derivatives | PF-01, AU-02, RK-01, RK-06 |
| D2 · Emergency actions | Independent model families, horizons, thresholds, failure behavior, allowable order types, protected-position precedence and handling of open orders after a stop | AU-07, RK-02–RK-05 |
| D3 · Portfolio decisions | Rebalance horizon and costs, fallback cadence, committee protocol, strategy promotion rules and calibration period | MD-05–MD-08 |
| D4 · Integration | Account-specific product and API rights, data licenses, cost-basis sources and approved budget formula | PF-02, PF-06, PF-07, OP-03 |
| D5 · Release | Predeclared return and reliability criteria, benchmark conventions, evaluation windows, recovery drill and explicit scope of enablement | OP-01, OP-04, OP-05 |

Later work includes medium-term strategies, mobile access and an optional technical-analysis ML input. Other standalone ML decision systems are outside the owner's mandate.

[Next · System architecture](02%20-%20System%20Architecture.md)
