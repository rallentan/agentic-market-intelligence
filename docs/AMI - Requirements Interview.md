# Agentic Market Intelligence (AMI)
## Requirements interview and decision record

**Interview date** — 21 December 2026  
**Participants** — Project owner and AI design specialist  
**Scope** — Personal investment research, portfolio management and trading on Kraken  
**Status** — Initial interview complete. The owner selected Agentic Market Intelligence (AMI) as the project name.

This is an edited record of the interview, organized by subject. Question numbers refer to the opening questionnaire, letters to the second round, and Q1–Q9 to the third round. Later answers take precedence. The last two sections separate design recommendations and unresolved implementation details from owner decisions. This document grants no live trading authority.

## 1. Investment mandate and starting point

*Opening 1.1–1.5, 2.1–2.6, 3.1–3.5. Follow-up D1–D5, F4–F6. Q6.*

| Topic | Owner decision |
| --- | --- |
| Objective | Adapt the balance between growth, preservation and income to market conditions. Seek growth within the same risk tolerance in both rising and falling markets. |
| Capital | Approximately USD 12,000 already invested on Kraken. No scheduled deposits. Reinvest all profits. |
| Initial analysis | Evaluate current holdings and recommend changes immediately once data are available. No requirement to import the entire trading history on startup. |
| Account | Personal use, Tennessee, United States. Kraken exclusively. Check product and interface eligibility for this account. |
| Horizon | Intraday trading first, with daily or weekly oversight of core holdings. Add explicit medium-term strategies measured in months later. |
| Universe | Include technology stocks, ETFs and crypto from the initial release. Discover opportunities beyond the initial watchlist. |
| Cash | No mandatory cash or defensive allocation. The portfolio may remain entirely uninvested if justified. |
| Strategies | Allow consideration of stocks, spot crypto, ETFs, staking, short selling, margin, futures, derivatives, hedging and stablecoins where eligible. Exclude dollar-cost averaging. |

Cover AI, semiconductors, robotics and automation, quantum computing, cybersecurity, cloud computing, biotechnology, space technology, energy and data-center infrastructure, and emerging technologies. Favor established large-cap cryptocurrencies for the bulk of crypto exposure. Smaller tokens, including memecoins, may qualify for autonomous trading after liquidity and risk checks.

## 2. Two committees, one portfolio

*Opening 3.4, 4.1–4.6 and 5.1–5.2. Follow-up A1–A4, D3–D5 and E1–E4. Q3 and final clarification 1.*

| | Core committee | High-volatility committee |
| --- | --- | --- |
| Responsibility | Majority of the portfolio, including established holdings | Smaller speculative allocation and intraday opportunities |
| Review frequency | Daily or weekly | Hourly, with continuous risk monitoring in production |
| Authority | Prepare trades for user approval | Autonomous decisions within policy and transaction limits |
| Holding period | Driven by the investment thesis | May hold overnight if the committee considers it appropriate |

The owner accepted an initial recommendation of **1–2.5%** of portfolio value for the autonomous group, subject to user approval. At the initial estimate this is **$120–$300**. The range guides the initial allocation. It is not a permanent minimum or an automatic liquidation trigger.

- The high-volatility committee should reduce exposure as uncertainty rises and wait for worthwhile opportunities. It may hold cash or retain a position that protects the overall portfolio.
- Apply the portfolio-wide drawdown policy. The owner declined a separate drawdown limit for the high-volatility group.
- Periodically rebalance profits within the portfolio. Replenishing autonomous losses from the core requires explicit approval, including when a recalculated target would otherwise restore the funds.
- New strategies may be proposed and tested automatically in simulation using the autonomous allocation as the reference capital. Simulations do not spend that capital. The owner expressed no preference about promotion to live use.

### Why the original allocation formula was rejected

The designer proposed shrinking the autonomous allocation linearly as portfolio drawdown increased. The owner explained that this could force an exit from a profitable short because of the group holding it. Closing that short could increase total portfolio risk. Evaluate the effect of the position on the entire portfolio before recommending a change.

### Rebalancing question

The owner asked whether AMI could estimate the cost of carrying excess exposure and rebalance when that cost exceeds transaction costs. The preferred direction is to compare holding the existing portfolio with a proposed rebalance over the same horizon. Weekly or monthly rebalancing is an acceptable fallback.

The designer proposed comparing the change in expected return, risk penalty and holding costs against fees, spread, slippage, applicable taxes and forecast uncertainty. A risk penalty is a modeled preference expressed in dollars. It is not a realized expense. No penalty formula, forecast horizon, trading threshold or fallback frequency was approved.

## 3. Risk, authorization and emergencies

*Opening 2.1–2.6 and 8.4. Follow-up B1–B4 and C1–C4. Q1, Q2, Q4, Q5, Q8 and final clarification 2.*

### Portfolio drawdown

The user dynamically sets risk tolerance as a maximum drawdown percentage. The initial setting is **20%**, measured from the highest marked portfolio value in the trailing **30 days**, including unrealized gains and losses. Use Central time for reports and review boundaries.

For a portfolio without external cash flows, drawdown equals one minus current equity divided by peak equity in the window. A $12,000 peak gives a $9,600 threshold. A $15,000 peak gives a $12,000 threshold while that peak remains in the window. A threshold is a trigger, not a guaranteed maximum loss.

- If the user lowers the limit below current drawdown, enter emergency mode immediately.
- Resume ordinary operation automatically when rolling drawdown permits it. The owner explicitly accepted that a peak aging out can clear a breach without a recovery in value.
- Keep the manual emergency stop independent. It must immediately prevent further automated trading. The proposed release procedure requires a manual restart.
- Use leverage alerts. The owner did not select a separate hard leverage cap. Notify at 1.25×, 1.5×, 2×, 3× and approaching liquidation. Monitor individual positions as well as the portfolio.

### Approval rules

| Situation | Expected behavior |
| --- | --- |
| Routine core trade | Submit for dashboard approval regardless of size. |
| Routine autonomous trade at or below 1% of portfolio value | May proceed within the approved mandate and policy. Exactly 1% does not exceed the threshold. |
| Individual intended trade above 1% | Require dashboard approval unless a predefined emergency permits a risk-reducing action. |
| Execution split into smaller orders | Apply the threshold to the original intended transaction. Splitting cannot bypass authorization. The threshold is per transaction, not a cumulative daily cap. |
| User unavailable | Reconsider ordinary unapproved proposals at the next review. Silence does not authorize a sale. The later emergency-only answer supersedes the earlier broader instruction. |
| Full liquidation | AMI may recommend liquidating all holdings. A recommendation does not itself authorize execution. |
| Discord | Notifications only. Financial authorization occurs exclusively through the dashboard. |

At $12,000, the 1% threshold is $120. A proposed $600 purchase requires approval even if executed as six $100 orders.

### Emergency authority

Suspend new risk-taking at the drawdown limit and request intervention. Automatic trades that would ordinarily require user approval are permitted only if they reduce risk under a predefined emergency condition. For a forecast-based emergency, the owner selected agreement by **multiple independent quantitative risk models** predicting a breach. Ordinary negative predicted returns alone do not qualify.

Emergency mode is not blanket authority to liquidate. Define the qualifying forecasts, risk-reduction check, protected-position rules and applicable order types before enabling emergency execution.

## 4. How the agents collaborate

*Opening 4.1–4.6. Follow-up E1–E4. Q7, Q9 and final clarification 3.*

Use OpenAI, Anthropic and Google Gemini. Obtain each analyst’s independent verbal assessment before sharing other opinions. Record the initial assessments, supporting evidence, objections, revisions, collective decision and subsequent outcome. Use the group decision for the portfolio. Evaluate individuals from their recorded contributions without running a separate competition or individual virtual portfolios.

The owner proposed two procedures for evaluation.

1. Hear dissent from the majority, conduct two or three discussion rounds, then combine votes using performance weights.
2. Aggregate independent recommendations using an adjustment formula and submit the result for review.

The groups may use different procedures. The final method, weighting and number of rounds remain experimental. Track individual performance continuously. Recommend changes in voting influence to the user for approval. Do not automatically reduce an agent’s weight.

The owner is interested in additional model versions and specialist personas if they produce genuinely different perspectives. The number of agents is open. A persona does not guarantee access to a distinct internal model expert. The proposed 12-agent matrix was illustrative.

Keep permanent decision records. The owner questioned the need for agents to recall past conversations. The proposed starting point is fresh analysis each cycle with separately maintained performance statistics. Optional retrieval of prior experiences requires evaluation.

Investment judgment is a verbal process. Conventional software may calculate indicators, exposure, costs and independent risk checks. Later, a technical-analysis machine learning model may supply evidence to the agents. The owner declined other standalone machine learning decision systems.

### Why a single director is optional

The owner questioned giving one model authority over collaborating peers and made acceptance of a director conditional on evidence. The research discussed did not establish that one executive model consistently makes better investment decisions. The designer therefore proposed peer committees with conventional software coordinating workflows, validating proposals and applying portfolio-wide policy. The conversational interface would represent the network. This was the closing design recommendation, not a separately approved hierarchy.

## 5. Research, records and evaluation

*Opening 5.1–5.4 and 8.1–8.6. Follow-up E1–E4 and F4.*

- Analyze SEC filings, issuer disclosures, financial news, online sentiment, prices, liquidity, technical indicators, crypto fundamentals and economic conditions.
- Include congressional trading disclosures, institutional activity, insider trades, hedge fund positions, patents, government contracts, geopolitical developments, Federal Reserve announcements, large crypto transfers, GitHub activity, Reddit, X, earnings calls, executive interviews and supply-chain developments. Check permissions, availability and cost before activation.
- Preserve each decision permanently with supporting evidence, calculations, alternatives, approvals, executions and outcomes. Do not maintain a local archive of source webpages. Store permitted evidence summaries, citations, timestamps and derived inputs. Later changes to external material may limit exact reconstruction.
- Support tax-aware analysis, realized gains and tax reporting exports. Flag missing cost basis or transaction history before treating results as complete.
- Compare results with the S&P 500, Nasdaq-100 and Bitcoin. Continue simulation until predefined performance and reliability requirements are satisfied. No fixed calendar duration was selected.

Related research is organized as direct webpage shortcuts in the [2026 source folder](../info/2026/).

## 6. Product experience and operations

*Opening 5.2–5.4, 6.1–6.5 and 7.1–7.4. Follow-up F1–F6. Q1, Q7, Q9 and final clarifications 4–5.*

**Dashboard.** A modern, minimalist browser interface with portfolio overview, agent activity, risk management, trade history, AI performance, economic calendar and system health. Show concise deliberation summaries by default and expandable evidence, arguments and decisions. A mobile application is a later objective.

**Conversational administration.** Support questions, research requests, portfolio instructions and full administrative control through the dashboard. Require explicit confirmation for financial actions and policy changes. Record confirmations. Discord receives alerts only.

**Policy editing.** Provide a dedicated policy file or text box for user instructions, including protection of specific investments. The designer proposed translating text into structured rules, showing the interpretation for confirmation and retaining policy history. No specific file format was chosen.

**Deployment.** Start on the owner’s Windows PC, accessible only from that PC. The computer will not remain online continuously. Move to a Unix-like cloud server such as a DigitalOcean Droplet before serious 24/7 trading, including weekends and holidays. No local language models or offline analysis mode. The architect selects the stack. Use America/Chicago for local scheduling and reporting, including daylight-saving changes.

**Budget.** The owner indicated $25–$50 per month or 10% of growth, whichever is higher, for inference, data, hosting and APIs. The owner delegated the precise formula. The designer suggested the greater of $50 or 10% of positive prior-month profits. The treatment of unrealized profits and expenses remains open.

**Name.** The owner chose Agentic Market Intelligence (AMI). The existing workspace name is unchanged.

## 7. Design handoff

The following items need specification or testing before production. They are not additional owner requirements.

1. Verify Kraken product and API permissions for the Tennessee account. Define how to handle eligible stock and ETF recommendations when execution is unavailable through an API.
2. Specify drawdown sampling, treatment of deposits and withdrawals, stale valuations, leverage calculations, alert behavior and recovery after downtime.
3. Define independent risk models, forecast horizon, agreement criteria, emergency permissions, precedence of protected holdings and manual stop behavior for outstanding orders.
4. Test group decision protocols, rebalancing costs and forecast calibration. Define how to resolve disagreement between committees and how to approve changes to voting weights.
5. Set measurable release gates, including net performance after costs, policy compliance, simulated failures, order reconciliation and the approval process for new strategies.
6. Select the operating budget formula, data licenses, evidence retention fields, cost-basis import process and cloud deployment plan.

The next phase is formal product and technical design. This interview records stakeholder intent and does not represent an implemented or validated trading system.
