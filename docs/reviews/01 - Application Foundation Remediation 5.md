# Iteration 01 — Application Foundation Remediation 5

29 December 2026 · Codex implementation and engineering self-review · [Specification 0.9](../iterations/01%20-%20Application%20Foundation.md) · M0 open

## 1. Executive summary

**Ready for Independent Review 06.** Four [Review 05](01%20-%20Application%20Foundation%20Review%205.md) findings have corrections. The owner revised the recovery guarantee for one synthetic job. Two limitations in development tools remain advisory. The final candidate passed 175 mandatory cases once, including shutdown and cleanup. This is implementation evidence. Independent review and owner acceptance remain separate.

The most consequential defect was a second way to announce Stop status. A failed heartbeat query could leave an old uncertainty message beside a confirmed Stop. The signed-in dashboard now derives its verdict exclusively from control state. Chrome and a separate database read verified that Stop committed while the heartbeat table remained locked.

## 2. Engineering intention and approved scope changes

Use the [consequence classifications](../iterations/00%20-%20Development%20Standards.md#proportional-engineering) for deciding how much evidence to retain. Financial integrity and authority require strict evidence. Portfolio data must be accurate within the declared fixture. Operational recovery has explicit, testable conditions. Diagnostic counts and static tooling have narrower guarantees. A diagnostic that affects a consequential decision inherits the stronger requirement.

The owner retired historical retry-count reconstruction and mathematical capacity bounds **only for verify-opening-v1**. The owner also deferred two additional static-analysis examples. The first accepted database compatibility baseline remains undecided. Both the original control contract and upgrades from every supported version remain in force.

## 3. Implementation baseline and source fingerprint

The repository base is `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. The input tree already contained uncommitted documentation and untracked implementation. Preserve the working tree. HEAD alone cannot reproduce either build.

| Candidate | Inputs | Required IDs | SHA-256 of source inventory |
| --- | ---: | ---: | --- |
| Review 05 / Remediation 04 | 51 | 169 | `ED95D996B8DBDDD0BB82C6F25B350B000E7E7AF2DB20C40D436C912C4B4F2038` |
| Remediation 05 | 55 | 175 | `C9FE9F39AF313A166288BA652513F244B59E84D78516BF5C2F7D7975B1E45CE0` |

Use the [same method as Remediation 04](01%20-%20Application%20Foundation%20Remediation%204.md#2-candidate-identity). Sort `git ls-files --cached --others --exclude-standard -- backend frontend scripts` with Windows PowerShell `Sort-Object`. Compute SHA-256 over UTF-8 lines joined with LF and no final newline, each containing lowercase file SHA-256, two spaces and the repository-relative path using forward slashes. This includes tests, manifests, locks and migrations. Documentation and ignored outputs are outside the hash.

[Mandatory inventory](../../backend/tests/required.txt) SHA-256 changed from `4D8BA90E46994F3F26B99265E47A0C9438585493C7007A1535D0A8B6E77A45BC` to `9F7881EE0F99DDDA127B267E75F6397CE05D40D989B820B246ADE97B4F494599`. The 169 original IDs remain in order.

## 4. Root-cause analysis

- **R5-01.** The HTTP exception handler attached a control conclusion to every service failure. A dashboard-wide error string then outlived the failed component. The reducer could clear its own feedback but had no control over that second message. Previous assertions concentrated on the strip.
- **R5-02.** The verifier packed hypothetical failures into recorded activity intervals. That upper bound could not establish the number of mandatory attempts. The job already uses the current lease and completion to decide whether to run. Reconstructing a diagnostic total added a second, incomplete model of the worker.
- **R5-03.** Policy read the locked state before completing work. The original context manager checked time again on exit, after the handler had already selected the earlier response. A fixed per-request clock made these instants look identical.
- **R5-04.** The empty card interpreted the number of returned rows as evidence of completeness. Portfolio already supplies a reason and null totals when lines cannot be verified.
- **R5-05.** A failed assertion inside the injected request fault could turn into the expected HTTP 503 before the connection closed. The observer needed to distinguish a verified interruption from any handler failure.
- **R5-06 and R5-07.** A syntax-based check has limited receiver and alias information. A pattern over SQL text can treat quoted prose as a write. Both concern the limits of enforcement.

## 5. Finding-by-finding dispositions

Paths are relative to the project root. Line references identify the implementation reviewed here. Test names below omit the common `test_` prefix.

| ID · severity | Requirement | Disposition | Implementation and evidence |
| --- | --- | --- | --- |
| R5-01 · High | T06–07, ARCH6–7 | Corrected | `backend/src/ami/bootstrap/api.py:89`, `frontend/src/main.tsx:203–361`, `control.ts:68`, `Health.tsx:19`, `Portfolio.tsx:45`. Chrome R5_independent_feedback, R4_dashboard and R3_reverse_delivery. |
| R5-02 · Medium | Revised T08, ARCH6 | Resolved through approved scope revision | `backend/src/ami/modules/operations/infrastructure.py:53–149`. R4_stopped_copy[attempts], R4_retry_intervals, R5_diagnostic_counter and R3_worker_intervals. The old count guarantee remains unproved. |
| R5-03 · Medium | T06–07, ARCH6 | Corrected | `backend/src/ami/bootstrap/runtime.py:28–71`, `bootstrap/api.py:166–189`, `modules/policy/infrastructure.py:39–68`, `frontend/src/control.ts:130–142`. R5_final_sample, R5_preview_wait and R5_preview_elapsed. |
| R5-04 · Medium | T03, ARCH7 | Corrected | `frontend/src/Portfolio.tsx:186–297`. R5_holdings and R4_incomplete_dashboard. |
| R5-05 · Low | T07, ARCH6–7 | Corrected | `backend/tests/test_integration.py:1404–1441`. M8_ARCH6_disconnect_after_control_update. |
| R5-06 · Low | ARCH2 | Advisory — deferred | `backend/tests/test_fast.py:55,141`. [Design 27](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md#4-architecture-checks) records the unsupported forms. |
| R5-07 · Low | ARCH3 | Advisory — deferred | `backend/tests/test_fast.py:193`. Same design section. Existing R4_sql_context remains mandatory. |

## 6. Design and implementation changes

**Dashboard.** The server owns control, receipts and audit. The control reducer owns the current verdict, generation, review and feedback. Session handling in `main.tsx` handles authentication, expiry and logout. Connectivity events cancel stale reads and invalidate dependent views. The health hook publishes worker facts and clock observations. Its failure clears its own data. The portfolio hook owns scope, navigation, cancellation, snapshot and retry. Component-specific messages keep unrelated server text out of the signed-in control display. Recheck requests control status. Retry portfolio requests the failed portfolio resource. Neither action clears another component’s warning.

**Time.** Bootstrap runs tentative work in the guarded savepoint and returns its result together with the successful final sample after persistence. The handler uses that observation for current state on Stop, release and identical retry, and for preview verification. Policy uses its locked state observation for issuance and expiry. The preview includes that original instant in the additive `X-AMI-Preview-Issued` response header. All saved JSON shapes remain identical. This small addition distinguishes two timing quantities that the old body alone cannot express for a shortened review.

The browser takes the earlier of request start plus the original review lifetime and response receipt plus the remaining verified lifetime, using monotonic elapsed time. A missing header falls back to the earlier conservative calculation. Trusted server expiry, context changes and superseding commands still dismiss the review. The server independently checks authority at confirmation. The stored session maximum protects deadlines. It never substitutes for actual observed UTC in the reply.

**Holdings.** The card derives completeness from the existing reason, equity and invested value. It shows a count only when complete. A complete empty B is cash only. Missing all A rows yields “Holdings unavailable.” Surviving rows or quantities with missing marks remain visible as partially verified. Unverified allocation and definitive counts stay hidden.

**Operations.** The claim predicate still requires incomplete work and an absent or expired lease. PostgreSQL now increments the diagnostic integer with a wider intermediate and caps it at the column maximum. This prevents a restored maximum count from aborting an otherwise eligible retry. No new storage, history, job or dependency was introduced.

## 7. Complexity removed or reduced

- Removed the shared dashboard error string, duplicate active-context reference, snapshot sequence counter and stale flag. The existing cancellable poll mechanism rejects obsolete snapshots. React effect events read current state without rebuilding the poll timer. An in-flight selection still needs cancellation and the selector still needs a disabled state.
- Moved HTTP and poll handling, time display, health and portfolio responsibilities into four small frontend files. The entry point went from 913 to 495 lines. Total frontend source grew slightly. The useful change is that a portfolio retry no longer has to know which control or health error is displayed.
- Removed `prior_failure_capacity`, its historical-count comparison and the unused return of activity intervals. Retained intervals for recorded outcome validation. Kept the existing checker and test harness. No parser, alias engine, framework or new clock service.

## 8. Retained safety and correctness guarantees

A signed-in owner can use direct Stop without catalog, portfolio or worker availability. An unverified control result withholds release. Rechecks replace obsolete feedback. Delayed reads and previews cannot restore superseded authority. Reversal after observed expiry cannot restore a session or release a stale preview. One accepted command produces one generation, one receipt and one required audit atomically. An identical retry returns its historical receipt alongside current state.

Retained fixture identities, exact decimals, book isolation, missing-data semantics, bootstrap order, required outcome evidence, worker gap chronology, exclusive expiry, completion idempotency and shutdown checks. All activity used isolated synthetic fixtures. No real installation, accounts, order capability, hosted service or external integration was used.

## 9. Assurance intentionally relinquished

The drill no longer certifies that an opening job’s total retries could fit every known interval or that the counter includes every inferable tick. Structural evidence remains mandatory. An untouched job without activity must be pristine. After activity the count must be positive. A completed job distinguishes a first success from success after a recorded failure. A discrepancy solely in the number of earlier retries can pass. The diagnostic counter can saturate. Scheduling and completed-work suppression depend on lease and completion. Consequential attempts, financial audit, receipts, reservations and future reconciliation retain their strict requirements.

## 10. Regression coverage added, modified or removed

No case ID was removed. [Integration](../../backend/tests/test_integration.py) adds three cases and [Chrome](../../backend/tests/test_browser.py) adds three. Fast is unchanged.

| New ID | Distinct evidence |
| --- | --- |
| R5_independent_feedback | Real PostgreSQL waits on pulse while clear and stopped. Actual neutral health 503, full-page verdict checks, keyboard Stop and committed receipt and audit before unlock. Independent snapshot failure, health recovery, actual failed control read, successful verification and portfolio retry. |
| R5_holdings | Intact A → B → no A lines → B → missing ETF mark → B → intact A. Checks cash, known units, missing value and mark, count, allocation and absence of misleading text. |
| R5_preview_elapsed | Chrome uses synthetic elapsed offsets and an adjusted response observation, preserving real issue and expiry. An 80-second server wait within 120 seconds still permits review. A further 41 seconds of delivery delay in the second example prevents display. No long sleep. |
| R5_final_sample | Frozen initial Stop then a clock advancing a second per sample. Compare new Stop, preview, confirmed release and replays to the last sample and stored session maximum. Check historical receipt, audit and current state separately. |
| R5_preview_wait | Hold the preview insert, observe PostgreSQL waiting and advance the fixture clock 119 seconds. Verify issue at zero, final observation at 119, deadline at 120 and refusal at equality and after rewind. |
| R5_diagnostic_counter | Restore the maximum counter after a failure. At lease expiry complete once, then tick again. Verify completion, cleared lease, one audit and independent Stop. |

| Changed ID and original purpose | Reason and approved change | Retained or replacement evidence | Assurance relinquished |
| --- | --- | --- | --- |
| R4_dashboard · keep portfolio errors separate during control races | R5-01 assigns messages to their source. Inject the old conflicting error text rather than using a unique server phrase as the UI label. | Require the local snapshot warning to survive rechecks and older replies. Assert no conflicting verdict. Retain preview, lost reply and refusal branches. | No functional coverage removed. Verbatim backend prose is no longer the expectation. |
| R4_incomplete_dashboard · missing ETF after opening | R5-04 requires accurate interpretation of remaining lines. | Retain missing total, known cash, surviving instrument, Stop and switching checks. Add partial label and exclude complete count and cash-only text. | None |
| R4_stopped_copy[attempts] · reject an impossible first count in direct and cold verification | R5-02 retires that capacity rule. | A failed first tick with count two passes the cold drill. A tick at +29 still cannot claim work. Set a plausible count and a wrong lease. Both direct and cold checks must reject it. Stop remains independent. | Historical count feasibility only |
| R4_retry_intervals · test lease boundaries and reconstructed capacity across gaps | R5-02 retires packing unrecorded failures. | Keep actual attempts at 0, 29, 30, 100 and success at 130 seconds. Accept totals five and two in place of four. Check no duplicate work, inherited interval acceptance, missing completion audit rejection and direct Stop. | Certifying upper or lower historical retry bounds |
| M8_ARCH6_disconnect_after_control_update · rollback on interruption | R5-05 requires proof outside the exception handler. | Capture tentative stopped generation 1, matching ID, closed connection and failed subsequent database operation. Assert externally, then check 503, clear generation 0 and no receipt or Stop audit. Retry and replay the same ID with one durable result. | None |

## 11. Verification results

Windows NT 10.0.26300.0 · Windows PowerShell Desktop 5.1.26100.10248 · Chrome 159.0.8154.113 · Python 3.14.6 · pytest 9.2.0 · Node 24.22.3 · npm 11.6.2 · uv 0.13.15 · PostgreSQL 17.12. Existing local locked tools were available. No Setup or installation step was necessary.

**Development evidence.** A sandboxed attempt failed at disposable PostgreSQL startup before the four new tests could run. Windows could not start the test server in that process context. The fixture was preserved as designed. The creating environment confirmed no server via pg_ctl status 3 and no PID, removed that exact temporary directory and verified absence. Subsequent fixture tests ran outside that sandbox. No existing installation was touched.

| Stage | Observed result |
| --- | --- |
| Before correction · focused pytest, four new cases | Four expected failures in 44.06 s. Chrome showed both clear and unknown, and missing A lines appeared cash-only. Stop replay returned +2 vs +3. Preview after the database wait returned 0 vs +119. |
| After dashboard and timestamp corrections | Seven passed in 47.72 s. The four failures above plus R4_dashboard, R4_incomplete_dashboard and R3_catalog_outage. |
| Worker, interruption and elapsed-time checks | Five passed in 31.93 s. R4_retry_intervals, R4_stopped_copy[attempts], R5_diagnostic_counter, M8_ARCH6_disconnect_after_control_update and R5_preview_elapsed. |
| Final `.\scripts\Check.ps1 -Suite All` | 175 passed in 377.75 s of pytest time, 385.58 s wall time (6 min 25.58 s). Exit 0. Fast 54, Integration 107 and Chrome 14. Zero missing, skipped, failed or unregistered mandatory cases. |

Started at 17:27:03 CST and finished at 17:33:29 CST on 29 December. Ruff formatting and lint, mypy, Prettier and the TypeScript and Vite build passed. The mandatory-case hook checked actual outcomes. An independent comparison of the emitted passing IDs with the inventory also matched. PostgreSQL teardown checked process exit and PID removal. No new AMI temporary directories remained. The source and inventory hashes matched before and after. No separate suite prerequisites or repeated full run.

**Acceptance summary for specification 0.9**

| Scope | Local evidence | Limits |
| --- | --- | --- |
| T01–02 | Fresh install, local Chrome sign-in, session and command refusal, expiry, rotation, logout and reversal | Owner console and second-machine check outstanding |
| T03–04 | Exact A/B, missing line and mark, stale selection, delayed response and snapshot isolation | Synthetic books only |
| T05–06 | Worker outage, blocked catalog, reload, reconnect, two sessions, retry identity, release races, health timeout and superseded responses | Physical demonstration outstanding |
| T07 | Worker gap, repeated Central hour, reversal, guarded waits, real disconnect and recovery | Observed time changes only |
| T08 | Cold drills, upgrades 1–4, activity, lease, outcome, completion, control and balance checks | External freshness and origin comparison outstanding |
| T09 | Fixture assembly, grants, local-only calls, route and job inventory, fixture markers | No real transport or financial integration |
| ARCH1–3 | Dependency direction, cycles, domain isolation, supported calls and writes, migration owner map and actual role grants | Advisory limits in section 13 |
| ARCH4–5 | Saved v1 exchanges, precision, scope and runtime capability exclusions | Only installed fixture profiles |
| ARCH6–7 | Controlled orderings, atomic effects, recovery, whole-page checks and mandatory result inventory | Independent review remains open |

## 12. Recovery and compatibility evidence

No migration changed. The suite covers fresh schema 005 and stopped copies of revisions 1, 2, 3 and 4 through ARCH3_legacy_upgrade, R2_04_revision_two_upgrade, R3_revision_three_upgrade and R4_revision_four_upgrade. Retain originals offline. Verify the staged copy, preserved identities, restrictions, audit and balances. Invalidate transient authority. I01_T08_restore, I01_T08_cold_copy and the stopped-copy variants distinguish good copies from control, book, holding and lease contradictions. Recorded interval endpoints and inherited gaps remain covered. No running worker is needed to verify a cold copy.

M9_ARCH4_v1 replays the unchanged examples. The session query and assembly checks protect the additional operation and route inventory. The new header leaves the eleven operations on nine paths and JSON contracts intact. Generic service failures retain HTTP 503 and the detail field with neutral wording. The control-specific unavailable response remains distinct.

## 13. Deferred advisory findings

**R5-06.** Inspect direct and simply aliased implicit local-time conversions and unbound datetime methods manually. **R5-07.** Examine a flagged SQL statement for quoted message text before deciding it writes a table. Source review found no corresponding application violation. The existing automated forms and negative examples remain. These limitations do not change effective database permissions or domain time rules.

## 14. Architectural impact assessment

**Foundational · high impact.** The [pre-change assessment](../iterations/01%20-%20Application%20Foundation.md#remediation-05--pre-implementation-assessment--29-december-2026) covered browser feedback, the shared command boundary, outcome validation and restoration. Actual impact stayed within the same owners. Identity supplies guarded observations. Policy owns issuance and confirmation. Operations owns receipt, audit, heartbeat and job evidence. Portfolio supplies completeness without new I/O. Bootstrap composes the existing public ports. Its private guarded helper now invokes the operation and returns its observation, so sign-in, logout and selection also received regression coverage.

READ COMMITTED, session → deployment → applicable preview order, job → pulse order and short independent read observations remain. No job or catalog dependency entered the Stop path. The additive header and saturation of the diagnostic counter are the two localized implementation choices. Neither changes the schema or adds a dependency. Roll back paired web assets and backend on a stopped compatible copy. Keep the latest evidence and restrictions. If older verification rejects the diagnostic history, keep the installation offline for forward repair. Never repair by resetting data.

**Changed files.** In `backend/src/ami/` changed `bootstrap/api.py`, `bootstrap/runtime.py`, `modules/operations/infrastructure.py` and `modules/policy/infrastructure.py`. In `backend/tests/` changed `test_browser.py`, `test_integration.py` and `required.txt`. In `frontend/src/` changed `main.tsx` and `control.ts` and added `Health.tsx`, `Portfolio.tsx`, `requests.ts` and `time.tsx`. Documentation changes comprise this new record, README, STATUS, designs 11, 12, 20, 21, 27 and 28, Development Standards, Requirements Traceability and I01. Earlier assessments, reviews and remediation records remain intact.

## 15. Remaining limitations

The evidence verifies the exercised orderings and fixture data. It cannot establish the freshness of an independently stored backup, unobserved clock changes, real accounts, live execution, remote operation or production recovery. The browser delay test simulates elapsed offsets. The blocked preview and health checks use actual database waits. No fresh dependency download was tested. The dashboard entry point still coordinates commands, session and the modal. No further split was required to isolate these failures.

## 16. Independent Review 06 readiness

**Engineering self-review.** The signed-in control reducer is the sole verdict source. Component failures remain separate and clear on their own successful reads. Final command observations, monotonic review limits, irreversible observed expiry, complete and incomplete holdings, failed-job leases and one-time completion have paired evidence. Historical packing was removed. No reduction in financial, authorization or data-integrity requirements was identified. Static enforcement is bounded and documented. Existing application and database contracts remain available. Each owner has a narrower decision to make. One successful combined verification supplies the handoff evidence.

The independent reviewer should match the source and inventory hashes, environment, outcomes and cleanup before reusing that run under the [verification rules](../iterations/00%20-%20Development%20Standards.md#verification-frequency). Review the remaining limitations separately. The [owner walkthrough](../iterations/01%20-%20Application%20Foundation.md#6-owner-walkthrough-and-completion), physical shutdown, second-machine isolation, external restore comparison, reviewed checkpoint and owner decision remain outstanding. No commit, publication, M0 closure or I02 implementation.
