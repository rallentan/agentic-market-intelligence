# 22 · Development roadmap

**AMI** · Design draft 0.3 · 23 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Requirements](01%20-%20Software%20Requirements%20Specification.md) · [Acceptance criteria](21%20-%20Testing%20and%20Acceptance%20Criteria.md)

The first useful outcome is an explanation of the existing Kraken portfolio. The owner should be able to open AMI on the Windows PC, see the technology and crypto exposures, understand a committee recommendation and find the evidence behind it. Missing tax history or an unverified execution route should be visible on day one.

The roadmap groups work by demonstrable outcomes and dependencies. It preserves the full design for later iteration planning. It makes no assumptions about staffing, sprint length, delivery dates or permission to trade.

## 1. Delivery sequence

| Milestone | Owner demonstration | Depends on | Evidence to close |
| --- | --- | --- | --- |
| M0 · Local foundation | Open an authenticated local dashboard and inspect mode, control state and a synthetic ledger. | Project definitions and versioned fixtures | Reproducible install, isolated books, durable audit and no live adapter |
| M1 · Existing portfolio | Reconcile a dated Kraken snapshot and explain exposure, liquidity, risks and missing basis. | M0 | Opening totals, identity and coverage report, evidence timestamps and initial tax exceptions |
| M2 · First recommendations | Review independent opinions, disagreement and a proposed change or hold across supported assets. | M1 and verified data and provider access for the demonstration | One traceable real observation review, risk comparison, estimated cost and visible gaps. **Local observation milestone.** |
| M3 · Controlled simulation | Confirm a paper allocation, inspect approvals, follow fills, stop automation and recover it. | M1 ledger, M2 decision contract and M0 control foundation | Both reference trades and failure branches in [21](21%20-%20Testing%20and%20Acceptance%20Criteria.md) reconcile. Observed holdings unchanged. Actual service costs remain recorded. |
| M4 · Evaluation | Compare strategies, committee contributions, operating costs and reports against the original holdings and benchmarks. | M3 and approved experiment scope | Reproducible research, prospective paper results and a documented disposition. **Paper operation milestone.** |
| M5 · Continuous operation | Inspect the private cloud dashboard after an outage, restore and cutover. | M3 controls, measured resource needs and a funded deployment | One active installation, verified stop, reconciled recovery and measured monitoring coverage. **Production candidate only.** |
| M6 · Scoped activation review | Decide whether a particular account, product, strategy and route qualify. | M4 evaluation and M5 operational evidence for the requested scope | Recorded rejection, deferral or explicit owner authorization for a bounded scope |

M0–M2 implement local observation. M3–M4 establish paper operation. M5 can begin in parallel with M4 when continuous forward evidence requires a cloud host. M5 measures availability even when committees abstain or the strategy performs poorly. M4 evaluates the strategy on the qualifying observations. Record both results separately so neither milestone depends on the other passing. M6 can document a deferral or rejection. Only a passing acceptance disposition allows the dashboard to offer activation. Each milestone may be split into smaller iterations without changing approval rules or dropping later capabilities.

## 2. Build the first complete decision

### M0 · Establish the boundaries

[M0 owner decision](../reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) conditionally closes this dependency for synthetic and public-data I02 work only. See the [backlog](../Backlog.md) for outstanding evidence and operational restrictions.

Create a versioned Python application, React dashboard and PostgreSQL schema following [02](02%20-%20System%20Architecture.md), [11](11%20-%20Database%20and%20Data%20Structures.md) and [15](15%20-%20Security%20and%20Credential%20Management.md). Make book identity, decimal units, clock, event IDs, policy versions and correlation IDs common contracts before building adapters. Supply deterministic fixtures, a clock that tests can advance and a recording transport. Keep the owner's PC as the only dashboard entry point.

Demonstrate a fresh installation, migration, restart and restore into an isolated instance. Verify authenticated stop status and unavailable-state behavior. Attempt a mismatched book read and confirm denial. No paid service or private credential is necessary for this demonstration.

### M1 · Reconstruct the account

Check read permissions and data rights before connecting a real source. Build the [Kraken read and import paths](10%20-%20Kraken%20Integration.md) and [portfolio model](06%20-%20Investment%20and%20Portfolio%20Management.md) together. Begin with fixtures, then a permitted read-only connection or dated statement. Include real share, ETF and spot crypto identities in the catalog. Test a duplicate symbol, an unverified route, a missing lot, a debt and an open order. Verify deposits and existing holdings do not inflate available funds.

Display the portfolio and data-quality panel as soon as trustworthy marks exist. Show ETF overlap, liquid cash, unassigned positions, commitments, leverage and observed drawdown coverage. Keep the incomplete-window safeguards from [07](07%20-%20Risk%20Management.md). Keep an unknown acquisition cost separate from incomplete inventory. Retain original acquisition evidence and the time it was created, even when imported later. Add the [reporting exception list](19%20-%20Tax%20and%20Financial%20Reporting.md) here so historical gaps can be resolved while current research proceeds.

### M2 · Turn evidence into a recommendation

Build the [research pipeline](09%20-%20Market%20Data%20and%20Research.md) with a dated filing, a completed market interval, a sentiment observation and an economic event. Demonstrate usable-time cutoffs, a revision and a missing source. Maintain a coverage register for all requested source families. Distinguish a disabled feed, missing license and genuine absence of observations.

Implement the [committee roles](04%20-%20Agent%20Roles%20and%20Responsibilities.md) and [decision protocol](05%20-%20Deliberation%20and%20Decision%20Protocol.md) behind one recorded interface. Start with deterministic replies for repeatability. Implement the shared spending lock and call reservations before using the three hosted providers. Verify provider-specific rights to process the evidence and confirm the spending rule before paid requests. Record a skipped slot when the full required round cannot be funded. Demonstrate independent first passes, a minority objection and a legitimate abstention. An unavailable provider must produce a coverage gap.

On the [dashboard](12%20-%20Dashboard%20and%20User%20Experience.md), let the owner expand a concise recommendation, inspect expected benefit after costs, compare downside with holding and follow evidence links. Use [Ask AMI](13%20-%20Conversational%20Interface.md) to explain the decision. Include technology stocks, ETFs and crypto in this release even when recommendations have no active order route. A fixture-only review qualifies as a development demonstration until actual source access is verified.

## 3. Prove financial behavior before judging performance

### M3 · Control and paper operation

Implement the [policy evaluator](08%20-%20Policy%20and%20Authorization%20System.md), direct stop, reservations and dispatch ordering before connecting simulated fills. Use a separate paper book seeded once from a verified observed snapshot. Complete the dashboard's policy editor, approval queue and confirmation previews. Add conversational drafts and [outbound Discord](14%20-%20Discord%20Integration.md) only through those existing authority and event boundaries.

Run the [first architecture scenario](02%20-%20System%20Architecture.md#first-end-to-end-test) and the fee-bearing `INT-125` sequence independently. Demonstrate both routine mandates, a refused top-up, conflicting proposals, a protected holding and an unanswered request. Press stop during approval, after admission and after transmission. Interrupt each recovery path and reproduce the results. A duplicate fill or an unauthorized send prevents progression to performance evaluation on that build.

### M4 · Evidence of benefit

Connect the [individual and group scorecards](16%20-%20Agent%20Performance%20Evaluation.md), [simulation harness](17%20-%20Simulation%20and%20Backtesting.md), [operating ledger](18%20-%20Operating%20Cost%20Management.md) and [financial exports](19%20-%20Tax%20and%20Financial%20Reporting.md). Complete all seven dashboard modules, including economic calendar and System health. Reproduce the worked trade from assessment through report. Reconcile owner results to the unchanged opening portfolio, S&P 500, Nasdaq-100 and Bitcoin on aligned intervals.

Use exploratory runs to compare both committee methods, forecast calibration, the cost of retaining exposure and the impact of missing or delayed inputs. Keep strategy proposals inside separate experiments using the confirmed high-volatility amount as reference capital. Measure inference, tool and data charges per scheduled and completed review. Report any gap between the requested cadence and affordable coverage.

Freeze the candidate and evaluation plan before the untouched holdout and prospective tests. Retain all trials, including failed ones. Distinguish completion of the evaluation work from a passing strategy result. If the strategy fails, return to research, record what changed and gather fresh validation evidence.

## 4. Move to continuous operation

### M5 · Cloud rehearsal

Use [20](20%20-%20Deployment%20and%20Infrastructure.md) to size and fund the host, rehearse migration and prove that only one installation can schedule outbound work. Run the cloud candidate in observation and paper modes. Collect restart, network interruption, disk pressure, backup loss, provider outage and clock-change evidence. Test the direct stop with all analysts unavailable. Compare the resulting account state with an independent fixture or authorized read-only record. Include a stop during handover and a repeated schedule slot in the rehearsal. Confirm the target cannot resume with stale controls or spend twice on a completed slot.

Record the shutdown gap on the Windows installation. Do not count powered-off hours as monitored time. If the cloud move changes inputs, scheduling or execution assumptions, identify affected evaluation windows and repeat the relevant prospective tests. Return to a verified deployment with dispatch disabled if cutover fails.

### M6 · Owner decision

Prepare an activation record containing the exact release, accepted strategy, instruments, account, permissions, capital assignment, order types, approved policy, monitoring targets, cost forecast, unresolved exclusions and rollback instructions. Separate the checks possible before owner authorization from those requiring the future credential. First verify account and product eligibility, route support and the exact adapter build using non-transmitting tests. Record the expected permissions and an explicit list of checks still required against the provisioned identity. Missing account eligibility or an untested adapter blocks the proposal. Require the “Eligible for owner review” [acceptance disposition](21%20-%20Testing%20and%20Acceptance%20Criteria.md) before presenting any live activation.

The owner may decline, request revisions or confirm the precise scope in the dashboard. Only after authorization may a separate live identity be provisioned under [15](15%20-%20Security%20and%20Credential%20Management.md). Keep dispatch disabled while checking the identity against the approved account, exact permissions and route. Use nonfinancial checks. Reject excess permissions as well as missing ones. Record the result and recheck the active release, stop, current policy, sender ownership and reconciled commitments. Keep the route closed on failure or uncertainty. A change outside the authorized scope requires fresh review and confirmation. Successful activation supplies no trade approval. Apply the ordinary authorization checks to every new intent. Paper approvals and pending opportunities never migrate into live authority.

A new product, changed strategy or expanded mandate must return through the affected checks. An owner stop takes effect independently of this release process. Record what was already sent and keep reconciling. A rollback cannot erase an execution or replace a newer control state.

## 5. Resolve open choices where evidence becomes available

| Decision from [01](01%20-%20Software%20Requirements%20Specification.md) | Earliest useful evidence | Decision needed before dependent use |
| --- | --- | --- |
| D1 · Valuation | M1 account gaps, mark ages, mixed-session history and cash-flow examples | Confirm mark limits, startup coverage, flow treatment, conversion, leverage and contract sizing for each enabled product. |
| D2 · Emergency actions | M3 stop races, protective hedge scenarios, forecast disagreements and protected holdings | Define qualifying independent forecasts, thresholds, validity, precedence, eligible actions and open-order treatment. Keep approval bypass disabled wherever unresolved. |
| D3 · Portfolio decisions | M2 independent views and M4 paired experiments | Choose committee methods, review cadence within the agreed ranges, rebalance estimates and fallback, calibration and promotion rules. Weight changes require owner confirmation. |
| D4 · Integration | M1 account and lot coverage, M2 source rights and metered requests, M5 hosting measurements | Verify each entitlement before using it. Confirm spend before paid work. Record basis sources and supported account interfaces. |
| D5 · Release | M3 control traces, M4 development results and M5 rehearsal measurements | Use development rehearsals to propose recovery objectives. Freeze targets and scope before qualifying trials. A rehearsal used to select a threshold cannot also prove it was met. Authorize activation separately. |

A missing capability blocks its dependent use. For example, a missing equity execution route leaves share analysis and paper scenarios available. An incomplete tax lot leaves marked exposure visible. An uncertain current balance prevents reliable sizing. Track these distinctions in the release record.

## 6. Later work and planning handoff

Medium-term horizons, a mobile application and an optional technical-analysis ML signal remain later extensions. Preserve instrument identity, horizon, evidence and authority contracts so each can be evaluated without rewriting the ledger. The optional signal supplies evidence to committees. It receives no financial authority.

When dividing milestones into iterations, start each work item with an owner-visible result, the applicable IDs from [21](21%20-%20Testing%20and%20Acceptance%20Criteria.md), required data rights, a repeatable fixture and the expected behavior when a dependency fails. Close it with observed evidence and outstanding limitations. The first implementation demonstration is the local, authenticated view of a reconciled fixture with an explicit mode, verified control status and no live order path.

Before implementation, apply the [software architecture principles](23%20-%20Software%20Architecture%20Principles.md) and include the [architectural impact assessment](27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md) in each detailed specification. Compare the actual dependencies, changed contracts and recovery evidence with that assessment at close.

[Open the iteration plan](../iterations/00%20-%20Iteration%20Plan.md) · [Return to the project overview](00%20-%20Project%20Overview.md) · [Review the original decisions](../AMI%20-%20Requirements%20Interview.md)
