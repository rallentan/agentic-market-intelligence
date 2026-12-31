# AMI · Requirements traceability

**Planning draft 0.9 · 31 December 2026** · [Iteration plan](00%20-%20Iteration%20Plan.md) · [Requirements](../design/01%20-%20Software%20Requirements%20Specification.md) · [Acceptance cases](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md) · [Standards](00%20-%20Development%20Standards.md)

**Baseline.** All 36 requirements have planned work. The [first review](../reviews/01%20-%20Application%20Foundation%20Review.md) led to [remediation](../reviews/01%20-%20Application%20Foundation%20Remediation.md). [Review 02](../reviews/01%20-%20Application%20Foundation%20Review%202.md#i01-acceptance-cases) failed four of nine I01 cases despite the passing automated suite. [Review 03](../reviews/01%20-%20Application%20Foundation%20Review%201.md) also failed T02, T05, T06 and T08. [Review 04](../reviews/01%20-%20Application%20Foundation%20Review%204.md) failed T03, T06, T07 and T08. [M0 owner decision](../reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) conditionally closes M0 for sequencing. Broader acceptance cases remain open. This register links design to evidence. Track results by scope. Early iterations supply partial evidence for several later requirements. A passing early test cannot close the entire requirement.

## 1. Reading the matrix

- **ID** is the common key in designs 01 and 21. The pass condition below summarizes the corresponding regression case. Use the full specifications for other branches and exceptions.
- **Primary** identifies the iteration accountable for demonstrating the complete behavior within its scope. **Related** identifies prerequisites, additional scenarios or later verification. Run every applicable pre-authorization case again in I22. Record subsequent identity and scope checks in I23. Production-only behavior needs production candidate evidence.
- **Design** lists the detailed specifications by number in the [design index](../design/00%20-%20Project%20Overview.md). **Result** starts at Unrun. Replace it with a link to the current evidence and status when a case runs. Keep earlier results in the iteration record.
- The [interview](../AMI%20-%20Requirements%20Interview.md) records owner intent. The open decisions at the end identify which evidence is still needed. A fixture can establish deterministic behavior without establishing private access or production readiness.

## 2. Portfolio and data

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| PF-01 | I03 | I01, I02, I05 | 06, 10, 11 | Reconcile the opening account, prior activity, debt and existing holds. Explain $11,500 net equity versus $2,800 available in the debt fixture. | [I01 and I02 fixture evidence](../../STATUS.md) · Full case unrun |
| PF-02 | I02 | I01, I04, I23 | 09, 10, 15 | Keep Kraken exclusive. Verify research, visibility, eligibility and routing separately. An unverified share route cannot use a token substitute. | [I01 and I02 fixture evidence](../../STATUS.md) · Full case unrun |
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
| MD-08 | I17 | I01, I02, I12, I13 | 11, 17, 18 | Two experiments share an opening reference. Losing one allocation changes only that run. Count actual service charges once. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |

## 4. Authority and protection

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| AU-01 | I11 | I12, I13 | 06, 08 | A routine $1 core sale awaits owner confirmation. | Unrun |
| AU-02 | I11 | I03, I12, I13 | 06, 08 | At $12,000 test $119.99, $120 and $120.01. Recheck $120 against $11,900 before sending. | Unrun |
| AU-03 | I12 | I11, I13 | 08, 11 | Six $100 slices retain the $600 parent. Two unrelated $75 intents retain independent thresholds and compete for actual funds. | Unrun |
| AU-04 | I11 | I01, I02, I10, I15 | 08, 12–15 | Only authenticated dashboard confirmation of current terms is effective. Reject chat consent, Discord replies, stale previews and protected reductions. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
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
| RK-05 | I12 | I01, I02, I11, I20, I21 | 08, 11, 15, 20 | Prove both stop orderings at the sender. Recover uncertain attempts and prevent stale authority after restart or migration. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
| RK-06 | I15 | I05, I14 | 07, 14 | Log all crossed position and portfolio bands. Group the jump to 2.10×, then alert at 3× and independently near liquidation. | Unrun |

## 6. Owner experience and operations

| ID | Primary | Related | Design | Minimum observable evidence | Result |
| --- | --- | --- | --- | --- | --- |
| UX-01 | I18 | I01, I02, I03, I04, I05, I07, I09, I11, I16 | 12, 19 | Traverse all seven modules by keyboard, inspect dissent and outcomes, and reach the stop inside a dialog. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
| UX-02 | I11 | I01, I10 | 08, 12, 13 | Clarify an ambiguous protection. A context switch invalidates the preview. Confirm exact revised terms separately. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
| UX-03 | I12 | I01, I02, I04, I07, I09, I16, I18, I21 | 09, 11, 16, 19 | Recover permitted evidence, calculations, original decision, revisions and final effects after a source disappears. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
| OP-01 | I20 | I01, I02, I21 | 02, 15, 20 | Restrict Windows access to the PC, record downtime, use hosted models and prove a single active cloud installation. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
| OP-02 | I15 | I01, I02, I04, I18, I20 | 11, 20 | Verify Central time on both platforms, including 23 and 25 hourly slots and a single scheduled core review per local date. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
| OP-03 | I06 | I01, I02, I04, I07, I15, I17, I19, I20 | 03, 18 | Reserve across books before paid work. Race two $10 requests for $16. Keep controls available at exhaustion. Recheck each added cost source. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |
| OP-04 | I22 | I16, I17, I19, I21, I23 | 16, 17, 21 | Compare against three benchmarks and unchanged holdings. Missing prospective evidence or failed controls keep live activation disabled. | Unrun |
| OP-05 | I15 | I01, I12, I20, I21 | 14, 20 | Expire a rate-limited review, recover a stop notice and retry delivery without repeating a financial command. | [I01 fixture evidence](../../STATUS.md) · Full case unrun |

## 7. First two iterations and open decisions

Record results using the full local case ID, such as I02-T05, alongside each applicable requirement. For an early check that passes, record the observed scope and leave the broader requirement open. Mark an unavailable external check Blocked. Preserve the last successful scope and the latest failed or blocked run separately. I22 adjudicates pre-authorization evidence and I23 verifies any newly provisioned identity.

| Local suite | What it proves early | What remains |
| --- | --- | --- |
| [I01 tests](01%20-%20Application%20Foundation.md) | Local access, session boundaries, decimal fixture, book isolation, durable stop, failure states, clock and restore | The stop race requires an actual simulated sender in I12. Continuous coverage requires the cloud rehearsal. |
| [I02 tests](02%20-%20Kraken%20Integration.md) | Identity, permission checks, account intake, holds, cursor recovery, duplicate prevention and statement exceptions | Valuation comes in I03. Instrument discovery expands in I04. Broker permissions require dated account evidence. |
| [I03 tests](03%20-%20Portfolio%20Management.md#5-reference-inputs-and-acceptance-cases) | Reconciled valuation, distinct free balances, missing basis, overlapping exposures, attribution and immutable history | Market feeds arrive in I04 and risk in I05. No real account, tax election, delegated spending or execution evidence. |
| [I04 tests](04%20-%20Market%20Data.md#5-acceptance-cases) | Identity, dated marks, revision eligibility, indicator inputs and recovery | Research packets follow in I07. No live entitlement or account evidence. |

<a id="i02i06-planning-coverage"></a>

### I03–I07 planning coverage

[Review 02](../reviews/02%20-%20Kraken%20Integration%20Review%202.md) resolved ten findings from [Review 01](../reviews/02%20-%20Kraken%20Integration%20Review%201.md) after [Remediation 01](../reviews/02%20-%20Kraken%20Integration%20Remediation%201.md). Four blockers remained partial. [Remediation 02](../reviews/02%20-%20Kraken%20Integration%20Remediation%202.md) maps the five new Integration cases to those blockers. See [execution evidence](../../STATUS.md#i02-verification). Independent regression verification passed. [Owner acceptance](../reviews/02%20-%20Kraken%20Integration%20Owner%20Acceptance.md) covers synthetic T01–T09. Synthetic outcomes do not close system-level cases. [M0 restrictions](../Backlog.md) remain in force.

| Local cases | Requirement contributions | Current evidence |
| --- | --- | --- |
| I02-T01–T04 | PF-01–PF-03, PF-07, AU-04, UX-03, OP-01 · access, product identity, opening quantities, fees | Synthetic · R1-03–07 and R1-12 cover versioned source and product terms, historical purchases, fractional fills, fee identities and itemized holds |
| I02-T05–T09 | PF-01, PF-03, PF-06, PF-07, MD-08, AU-04, RK-05, UX-01, UX-03, OP-01–OP-03 · recovery, coverage, imports, isolation and Stop | Synthetic · R1-01–03 and R1-05–12 cover stale consent, Stop progress, discrepancy details, opaque continuation, claim replacement and read-only replay. R1-13–14 cover registration and checkout evidence. |
| I02-T01/T08 · R1-12, R2-01 | PF-02, OP-01, ARCH4 | `test_I02_R2_provider_inputs` checks permission structure before dependent reads and equivalent USD and unit scales. |
| I02-T03/T04/T06 · R1-05 | PF-01, UX-03, ARCH6 | `test_I02_R2_order_principal` compares unique principal with native fulfillment and preserves the head on disagreement. |
| I02-T05/T07/T09 · R1-02, R1-09 | PF-06, AU-04, OP-02, ARCH6 | `test_I02_R2_confirmation_clock`, `test_I02_R2_confirmation_replay` and `test_I02_R2_retained_binding` exercise time reversal, atomic refusal, duplicate receipts, retained terms and historical recovery. |
| I02-T10 | PF-01, PF-02, OP-01 · dated private account comparison | Blocked · B01–B03, separate authorization and D4 evidence required |
| I03-T01–T05, T10–T11 | PF-01 primary · equity, availability, coverage, publication and recovery. T05 also supports PF-05. | Unrun · synthetic |
| I03-T06–T09, T12 | PF-07, MD-02, AU-02, MD-05, RK-01, UX-01 · basis, scenarios, exposure, flows and accessible display | Unrun · synthetic |
| I04-T01–T05 | PF-02, PF-03 primary, PF-06, RK-01, MD-03, OP-02, OP-03 · identities, rights, FX, liquidity, calendars and actions | Unrun · synthetic |
| I04-T06–T08 | PF-06, UX-03 · closed intervals, revisions and replay | Unrun · synthetic |
| I04-T09–T12 | PF-06, RK-01, OP-03, UX-01, UX-03 · atomic publication, recovery, isolation and history | Unrun · synthetic |
| [Near-term checks](00%20-%20Iteration%20Plan.md#3-near-term-work-boundaries) | I05 · RK-01 and RK-04 risk. I06 · OP-03 spending and MD-06 provider isolation. I07 · PF-06 primary, PF-03, MD-06, UX-03 and OP-03 dated evidence and rights. | Planned · detailed case IDs follow at each boundary |

### I01 local evidence

**Historical decision · [Review 06](../reviews/01%20-%20Application%20Foundation%20Review%206.md) · FAIL on Remediation 05.** R6-01 affected T08 (OP-01, UX-03, RK-05) and ARCH6. Carry forward the remaining local conclusions within their reviewed scope. Four advisories remain deferred.

**[Regression verification 06](../reviews/01%20-%20Application%20Foundation%20Regression%20Verification%206.md) · PASS.** R6-01 resolved for T08 and ARCH6. Owner evidence is partial for shutdown, isolation and recovery. See [M0 owner decision](../reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) and [backlog](../Backlog.md) B01–B06. I02-T10 remains blocked.

**[Remediation 06](../reviews/01%20-%20Application%20Foundation%20Remediation%206.md) · 30 December · independently verified.** `test_R6_pending_lease` reproduced the obsolete failure and lease. Direct and cold verification now reject the contradiction. The valid path retains the +29 lease, renews at +30, waits at +31 and completes once at +60. Stop remains independent. One `.\scripts\Check.ps1 -Suite All` run passed all 176 mandatory cases in 431.63 s (441.60 s wall time). Fast 54, Integration 108 and Chrome 14. Exit 0, zero missing, failed or skipped cases. PostgreSQL shutdown and temporary cleanup passed.

**[Remediation 05](../reviews/01%20-%20Application%20Foundation%20Remediation%205.md) · 29 December · candidate 0.9.** One `.\scripts\Check.ps1 -Suite All` run passed all 175 mandatory cases in 377.75 s (385.58 s wall time). Fast 54, Integration 107 and Chrome 14. Exit 0, zero missing, skipped or failed cases. Shutdown and temporary cleanup passed. Review 06 subsequently failed this build. The [handoff record](../reviews/01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint) identifies all inputs.

| Review 05 finding | Requirement or decision | Candidate evidence |
| --- | --- | --- |
| R5-01 | T06–07, ARCH6–7 · corrected | R5_independent_feedback, R4_dashboard, R3_reverse_delivery |
| R5-02 | T08, ARCH6 · approved scope revision | R4_retry_intervals, R4_stopped_copy[attempts], R5_diagnostic_counter and R3_worker_intervals. Keep operational checks. Retire synthetic retry arithmetic. |
| R5-03 | T06–07, ARCH6 · corrected | R5_final_sample, R5_preview_wait, R5_preview_elapsed, R2_01 and R4_observation_time |
| R5-04 | T03, ARCH7 · corrected | R5_holdings, R4_incomplete_dashboard and R4_fixture_membership |
| R5-05 | T07, ARCH6–7 · corrected | M8_ARCH6_disconnect_after_control_update |
| R5-06, R5-07 | ARCH2–3 · advisory, deferred | R4_layers and R4_sql_context retain bounded forms. See design 27 for manual checks. |
| Other retained scope | T01–02, T04–05, T09 and ARCH1, ARCH4–5 | [Local results and owner limits](../reviews/01%20-%20Application%20Foundation%20Remediation%205.md#11-verification-results) |

**Historical independent decision · [Review 05](../reviews/01%20-%20Application%20Foundation%20Review%205.md) · FAIL against 0.8.** The 169-case candidate left T03, T06, T07 and T08 open. [Specification 0.9](01%20-%20Application%20Foundation.md#required-extensions-after-review-05) revises only the diagnostic retry proof in R4-05 and R5-02. It retains the operational tests, other functional guarantees and bounded architecture examples.

**Historical independent decision · 28 December · [Review 04](../reviews/01%20-%20Application%20Foundation%20Review%204.md#3-requirements-and-acceptance-matrix) · FAIL.** The reviewed candidate passed its 152 automated cases. The additional independent observations below govern acceptance. All [specification 0.8 branches](01%20-%20Application%20Foundation.md#required-extensions-after-review-04) were submitted to Review 05. The Chrome-only baseline preserved 150 cases.

**Remediation 04 · implementation evidence.** The [candidate and execution record](../reviews/01%20-%20Application%20Foundation%20Remediation%204.md) links the seven rows to their regression cases and verification limits. The 169-case inventory adds R4_dashboard for T06, R4_stopped_copy and R4_revision_four_upgrade for T06/T08, R4_observation_time for T07, R4_fixture_membership and R4_incomplete_dashboard for T03, R4_retry_intervals for T08 and R4_layers and R4_sql_context for ARCH1–3. T01–T09 and ARCH1–7 retain prior coverage. On 28–29 December Codex ran Setup, Fast (54 passed), Integration (104 passed), Browser (11 passed) and three consecutive All runs (169 passed each) on the same 51-file candidate. No failed, skipped or missing mandatory cases. This is implementation evidence. Review 05 subsequently failed. Physical checks and the owner's external comparison remain open. The table below records the earlier independent decision.

| I01 scope | Review 04 outcome | Finding and next evidence |
| --- | --- | --- |
| T03 · PF-01, UX-01, OP-02 | Failed | R4-04 · Incomplete holdings after a successful opening check |
| T06 · RK-05, AU-04, UX-03 | Failed | R4-01 and R4-02 · Same-page status convergence and bootstrap ordering |
| T07 · OP-01, OP-02, RK-05 | Failed | R4-03 · Two clients across clock reversal and catch-up |
| T08 · OP-01, UX-03, RK-05 | Failed | R4-02 and R4-05 · Bootstrap, retained book identities and feasible retry counts |
| T01, T02, T04, T05, T09 | Passed in reviewed scope | Retain all five. Physical checks remain open. T09 does not certify static coverage. |
| ARCH1–3, ARCH6–7 | ARCH6 failed. Others partial. | R4-06 and R4-07 · Paired architecture examples. R4-01 through R4-05 · Recovery, timing, observable state and effect checks. |
| ARCH4–5 | Passed in reviewed scope | Keep v1 compatibility and assembled fixture exclusions. |

### Prior I01 evidence

The [earlier automated results](../reviews/01%20-%20Application%20Foundation%20Remediation.md#6-verification-record), [Review 02](../reviews/01%20-%20Application%20Foundation%20Review%202.md#i01-acceptance-cases) and [Review 03](../reviews/01%20-%20Application%20Foundation%20Review%201.md) refer to their respective builds. Review 03 is filed as “Review 1”.

**Remediation 03 · 27 December · Automated results before Review 04.** Codex ran all 152 mandatory cases on the [identified candidate](../reviews/01%20-%20Application%20Foundation%20Remediation%203.md#2-build-and-baseline) using isolated Windows installations, browser profiles and synthetic data. The [execution record](../reviews/01%20-%20Application%20Foundation%20Remediation%203.md#9-verification-record) covers the three suites and three consecutive All runs. The independent results below remain historical. The owner walkthrough, physical console and second-machine checks and independent recovery comparison remain open.

| Local case | Result on the Remediation 03 candidate | Historical test name fragments |
| --- | --- | --- |
| I01-T01 | Passed locally · Loopback HTTPS sign-in, request boundaries and the additional session query | I01_T01_T09, L1_chrome_launcher_and_tls, R3_session_query |
| I01-T02 | Passed locally · Expiry and revocation persisted after waits, rejection, statement failure and rewind | I01_T02, R2_01, R3_read_observation, R3_failed_read_expiry, R3_control_recheck_failure, R3_denied_navigation |
| I01-T03 | Passed locally · A stayed at $12,000 with $3,000 cash. A missing mark remained unavailable. | I01_T03_T04, M1_exact_source_and_database, M9_ARCH4_v1 |
| I01-T04 | Passed locally · B remained $500 across stale responses. Mismatched scopes were refused. | I01_T03_T04, R2_02_stale_selection, I01_T01_T04_T05_T06_T09 |
| I01-T05 | Passed locally · Keyboard Stop acknowledged and persisted with catalog blocked during first render, reload and reconnect in both browsers. Worker health remained independent. | R3_catalog_outage, R3_initial_service_failure, R2_02, R2_06, R2_07, R3_heartbeat_states |
| I01-T06 | Passed locally · Replays stayed single-effect. Stale terms, superseded generations, expired reviews and late responses could not restore authority. | I01_T06, R2_05, R3_deadline_edges, R3_transition_sequences, R3_overlapping_control, R3_reverse_delivery |
| I01-T07 | Passed locally · Worker and Central time boundaries, failure precedence, disconnect and rollback retained their expected outcomes. | I01_T05_T07_worker, I01_T05_failed_worker_retries_one_job, I01_T07_rollback, R3_heartbeat_states, M8_ARCH6 |
| I01-T08 | Passed locally · Cold restore and revisions 1, 2 and 3 to 004 preserved fixture evidence. Impossible control or worker histories failed verification. | I01_T08, ARCH3_legacy_upgrade, R2_04, R3_revision_three_upgrade, R3_causal_history, R3_worker_intervals |
| I01-T09 | Passed locally · Assembled capabilities, owner map, runtime grants and paired architecture examples passed within [documented limits](../reviews/01%20-%20Application%20Foundation%20Remediation%203.md#6-regression-coverage-and-independence). | M8_ARCH3, M8_ARCH5, R3_layers, R3_writers, R3_sql_scope, R3_inventory |

Names are searchable test fragments. Parameterized IDs can differ between builds. The following tables retain earlier automated and independent results.

**Second remediation · 26 December.** The [implementation record](../reviews/01%20-%20Application%20Foundation%20Remediation%202.md) documents the additional cases below. Review 03 passed the 103 mandatory cases in one combined run and reported six findings beyond them. M2 limits architecture coverage and L1 affects worker guidance. See the [focused assessment](../reviews/01%20-%20Application%20Foundation%20Architecture%20Assessment.md).

| Cases | Additional evidence in the required suite |
| --- | --- |
| T01, T02, T07 | R2-01 checks final sign-in, private read and command times across actual waits, rollback and reversal. R2-02 verifies both sign-out orders. |
| T03, T04 | Preserve exact fixture and v1 cases. R2-02 checks a delayed selection against a newer context. R2-04 preserves the populated upgrade. |
| T05 | R2-02 checks Stop during both book waits. R2-06 checks web-only operation. R2-07 checks exit and restart in both browsers. |
| T06 | R2-01, R2-03 and R2-05 cover deadline enforcement, one consumption, replay and delayed presentation. |
| T08 | R2-03 and R2-04 check ordered history, restored access, job chronology and concurrent first starts. |
| T09 | R2-06 and R2-08 cover optional worker access and prohibited layer and ownership examples. |

| Case | Supporting requirements | Automated evidence · 24 Dec | Review 02 · 26 Dec | Review 03 · 27 Dec |
| --- | --- | --- | --- | --- |
| I01-T01 | OP-01, AU-04 | Passed · HTTPS loopback listener and negative origin, host, sign-in and certificate cases. H4, M6, L1, L3. | Passed locally · second PC untested | Passed locally · second PC untested |
| I01-T02 | AU-04, UX-02 | Passed · Rotated and revoked cookies, expiry, CSRF and reversed UTC denied stale authority. H1, H2, M7. | **Failed** · R2-01 | **Failed** · H1 session expiry |
| I01-T03 | PF-01, UX-01, OP-02 | Passed · Exact A reimport, $12,000 total, $3,000 cash and null valuation on missing mark. M1, M2, M9. | Passed | Passed · fixture scope |
| I01-T04 | MD-08, UX-03 | Passed · Delayed A did not replace B at $500. Cross-book keys and stale versions rejected. H1, M9. | Passed · R2-02 covers Stop contention under T05 | Passed · stale response rejected |
| I01-T05 | RK-05, OP-03, OP-05 | Passed · Stop persisted without worker. Retry, restart and short and long boundaries retained evidence. H1, H3, L2. | **Failed** · R2-02, R2-06 | **Failed** · H2 Stop hidden on reload |
| I01-T06 | RK-05, AU-04, UX-03 | Passed · Lost acknowledgement, idempotent replay, both race orders, preview invalidation and reachable Stop. H2, H3, M4, M5, M7, M8. | **Failed** · R2-01, R2-05 | **Failed** · H1 preview expiry |
| I01-T07 | OP-01, OP-02, RK-05 | Passed · UTC and Central offsets distinct. Database disconnect and audit refusal rolled back. H2, M7, M8, L2. | Passed for specified faults · R2-01 covers a separate clock reversal | Passed for specified faults · L1 guidance open |
| I01-T08 | OP-01, UX-03, RK-05 | Passed · Cold copy, legacy stage, control and exact fixture checks. Contradictions refused. H3, M2, M3, M6, L3. | **Failed** · R2-03, R2-04 | **Failed** · H3 and M1 impossible histories |
| I01-T09 | PF-02, OP-03, OP-05 | Passed · Local target, route, job, role, secret, browser traffic and architecture checks. H4, M6, M7, M8. | Passed in observed scope | Passed in observed scope · M2 enforcement open |

### Open decisions

| Decision | First evidence | Before enabling dependent behavior |
| --- | --- | --- |
| D1 · Valuation | I02–I05 | Record accepted marks, coverage, flows and product-specific exposure rules. Missing contract sizing blocks that product. |
| D2 · Emergency actions | I11–I14 | Specify independent forecasts, restrictions, clearance, protection precedence and outstanding orders. Keep exceptions disabled meanwhile. |
| D3 · Portfolio decisions | I08–I09, I14, I16–I19 | Retain experiment results and confirm the selected protocol, influence changes and rebalance treatment. |
| D4 · Integrations | I02–I04, I06–I07, I18, I20 | Verify scope and rights before connecting, confirm budget before spending and verify basis sources before claiming coverage. |
| D5 · Release | I12, I17, I19–I23 | Freeze qualifying targets before tests. Distinguish eligibility for review, owner authorization and subsequent identity checks. |

For each run retain requirement, case, iteration, build, environment, data origin, expected result, actual result, evidence path and reviewer disposition. Keep **Unrun**, **Blocked**, **Failed** and **Passed** distinct. A passed local case supports only its demonstrated scope. Reopen affected rows when contracts change. A complete row count is a planning check.

[Return to the plan](00%20-%20Iteration%20Plan.md) · [Development standards](00%20-%20Development%20Standards.md)
