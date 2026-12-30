# Iteration 01 — Application Foundation Remediation 4

28–29 December 2026 · [Specification 0.8](../iterations/01%20-%20Application%20Foundation.md) · Implementation and self-review by Codex · Synthetic Windows fixtures · M0 open

## 1. Executive summary

**Ready for Independent Review 05.** Seven findings resolved within the specification 0.8 fixture scope, none partially resolved or unresolved. The three consecutive All runs each passed 169 of 169 mandatory cases. M0 remains open.

[Independent Review 04](01%20-%20Application%20Foundation%20Review%204.md) failed T03, T06, T07 and T08. This candidate addresses the two High, four Medium and one Low findings. One control reducer coordinates dashboard decisions. Actual UTC and the session maximum have separate uses. One shared database verdict checks bootstrap order. The stopped-copy drill reconciles session books and bounds retries. Portfolio checks membership before reporting equity. Fast checks the specified layer and SQL examples.

The application remains a four-owner modular monolith. HTTP v1, monetary precision, synthetic books, deployment restrictions and lock order remain in place. The change adds no service, runtime package or external capability. This document records implementation evidence only. Independent Review 05 and the owner gates remain separate.

## 2. Candidate identity

Base `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. The implementation files were untracked. A checkout of that revision alone cannot reproduce these results. The unnumbered review is the first review. The next three are filed as “Review 2”, “Review 1” (27 December) and “Review 4” (28 December). Their conclusions apply to their respective builds. Earlier browser and shell runs are historical.

| Inventory | Files | Required cases | SHA-256 |
| --- | ---: | ---: | --- |
| Chrome-only input | 49 | 150 | `0AAD57D09817FEB21E5A0C2A5D86C91D2038F557F267DEE00208C12CC513C3A1` |
| Remediation 04 | 51 | 169 | `ED95D996B8DBDDD0BB82C6F25B350B000E7E7AF2DB20C40D436C912C4B4F2038` |

Reproduce with `git ls-files --cached --others --exclude-standard -- backend frontend scripts` sorted by PowerShell `Sort-Object`. For each file concatenate its lowercase SHA-256, two spaces and the repository-relative path with forward slashes. Hash the UTF-8 lines joined by LF without a final newline. This includes manifests, scripts, tests, locks and migrations. It excludes documentation, installations and generated outputs. The [required inventory](../../backend/tests/required.txt) hashes to `4d8ba90e46994f3f26b99265e47a0c9438585493c7007a1535d0a8b6e77a45bc`. The original 150 entries remain in order. Added 10 Fast, 7 Integration and 2 Browser cases.

## 3. Disposition and changed files

Paths below are relative to `backend/src/ami/` unless rooted at `backend/` or `frontend/`. Each row includes its test file. Test file basenames refer to `backend/tests/`. All new cases are registered in `backend/tests/required.txt`. Test names below omit the common `test_` prefix. Sections 4–9 record the before and after evidence, limits and run results.

| Finding and requirement | Root cause and correction | Files and regression evidence | Status and limit |
| --- | --- | --- | --- |
| R4-01 · High · T06, ARCH6–7 | Status, preview and alerts changed independently. Reduce status, history, review, deadline and feedback together. Invalidate uncertain evidence and reread. | `frontend/src/main.tsx`, new `frontend/src/control.ts`, `backend/tests/test_browser.py` · R4_dashboard, R3_reverse_delivery, M4_M5_L2_chrome | Resolved for the authenticated page. Another view is observed on verification, without push delivery. |
| R4-02 · High · T06, T08, ARCH6 | Counting bootstrap did not establish precedence. Internally coherent session IDs could name no retained book. Require first audit sequence and reconcile books offline. | New `backend/migrations/005_bootstrap_order.sql`, `bootstrap/main.py`, `bootstrap/migrate.py`, `bootstrap/recovery.py`, `backend/tests/test_integration.py` · R4_stopped_copy[bootstrap, book], R4_revision_four_upgrade | Resolved within retained evidence. No invented legacy identities or proof of freshness. |
| R4-03 · Medium · T07, ARCH6 | Readers treated maximum session time as current. Return the guarded sample with the protected session. | `modules/identity/infrastructure.py`, `bootstrap/runtime.py`, `backend/tests/test_integration.py` · R4_observation_time, R3_read_observation, R3_deadline_edges | Resolved for observed clock changes. Unobserved jumps leave no evidence. |
| R4-04 · Medium · T03, ARCH6 | A complete sum of returned rows could omit an instrument. Compare identities, kinds and multiplicity against the fixture revision. | `modules/portfolio/domain.py`, `modules/portfolio/infrastructure.py`, `backend/tests/test_fast.py`, `test_integration.py`, `test_browser.py` · R4_fixture_membership, R4_stopped_copy[holding], R4_incomplete_dashboard | Resolved for known revisions. The exact opening comparison still belongs to verification. |
| R4-05 · Medium · T08, ARCH6 | Last outcome and lease checks allowed excess earlier failures. Bound capacity in closed intervals before the fixed last failure. | `modules/operations/infrastructure.py`, `backend/tests/test_integration.py` · R4_retry_intervals, R4_stopped_copy[attempts], R3_worker_intervals | Resolved where bounds are known. An inherited prefix has no provable first tick. |
| R4-06 · Medium · ARCH1–2 | Import-only checks missed direct operations and implicit host-zone conversion. Check layer, operation and conversion arguments. | `backend/tests/test_fast.py` · R4_layers × 5 and prior layer examples | Resolved for specified examples. Static checks cannot infer arbitrary runtime types. |
| R4-07 · Low · ARCH3 | Scanning every string treated prose as a write. Inspect database calls and simple SQL bindings. | `backend/tests/test_fast.py` · R4_sql_context, M8_sql, R2_08_ownership, R3_writers, R3_sql_scope | Resolved for supported forms. Dynamic SQL needs explicit review. |

## 4. Reproduction and expected results

New tests ran against the affected original code before its correction. Expectations come from the specification, the fixture definition, committed generations, recorded sequence, controlled clocks and the 30-second minimum spacing. Each group ran first on an isolated copy. Failures below are intentional evidence except where identified.

- **Dashboard.** A real second Chrome session released generation 1. The first tab received 409 while still showing stopped 1 and Review release. After correction it shows unknown without release and starts a read while an older response is held. It then shows clear 2, stopped 3 and ignores delayed 1. A forced 503 independently removes the review action. Losing the response after the next Stop leaves uncertainty until same-page Recheck verifies generation 4. A separate portfolio error survives. The test ends at the recent-authentication boundary, where review is refused and Stop remains available.
- **History.** Moving the one bootstrap behind dependent events without changing counts or timestamps returned 200 for status. Replacing the session book and matching sign-in reference consistently passed the direct verifier. The new tests require denial for the first case and offline rejection for both. A gap allocated before worker verification and equal timestamps pass on the intact source. The old staging entry point also rejected a revision 4 source.
- **Time.** Only one client saw the 15:05 pulse before rewind. It reported Current at 15:01. The corrected case requires agreement at four instants and checks the separately retained maximum. My first post-change test expected 409 on blocked release. The pre-existing release deadline rule and tests specify 403. I corrected that new assertion and reran it. No refusal rule changed.
- **Portfolio.** After a successful opening job, removing the ETF left $6,000 invested and $9,000 equity on the API and $9,000 on screen. Previously duplicates and kind changes produced totals and unknown instruments could raise a lookup error. Valid A has $3,000 cash plus three $3,000 positions. B has $500 cash only. Removing a mark leaves all three quantities and a mark-specific reason. Removing a holding leaves two known positions, cash and a different reason. Both totals are unavailable. The job stays completed at one attempt.
- **Retries.** Two attempts at the first failed observation passed direct verification, as did an excess attempt across a recorded gap. Both the direct verifier and the stopped-copy drill must reject the first. The interval test independently checks the second against actual failed ticks and completion.
- **Architecture.** All five prohibited layer examples initially passed. The harmless message “Please update your records” failed as a foreign write to `your`. Paired tests now require acceptance of the public reader, presentation import, explicit zone, ordinary prose and own-table write. The prohibited examples must fail the checks.

## 5. Decisions, complexity and concurrency

The [pre-implementation assessment](../iterations/01%20-%20Application%20Foundation.md#remediation-04-scope) predicted the affected callers and owners. The [earlier architectural assessment](01%20-%20Application%20Foundation%20Architecture%20Assessment.md) remains historical. The actual work added one reducer file and one versioned SQL file. It did not change public ports, HTTP routes, database tables, grants, role boundaries or package locks.

- **Dashboard.** The session key scopes a mounted dashboard. A single reducer replaces independently mutable current and prior status, preview state, three deadline refs and control errors in the general error channel. It retains the last accepted deployment and generation even while the current value is unknown. A matching preview ticket and book context are required. An older generation cannot replace newer evidence. Same-generation disagreement triggers a bounded reread. Poll cancellation, command order and in-flight count remain transport concerns. A known refusal requiring sign-in hides review. A missed acknowledgement never causes automatic release. Browser-side elapsed time uses `performance.now()` and cannot extend the server deadline.
- **Identity and Policy.** A single sample after lock acquisition supplies actual time and advances the retained maximum only when later. The final guarded observation supplies control verification and worker health. The short read transactions still bracket I/O and the final control comparison. Commands still lock the session before deployment, with unchanged rollback, invalidation, receipt and audit boundaries. No new lock or catalog dependency enters Stop.
- **Portfolio and Operations.** Portfolio reuses existing definitions and projects only uniquely attributable lines when membership differs. It never queues repairs. Operations reuses the verified activity intervals and existing lease constant. Job then pulse locking, the worker claim and the verification savepoint are unchanged. All new retry work is read-only during recovery.
- **Ordering evidence.** Chrome holds actual results with explicit release signals and observes rendering before proceeding. Database cases retain forced session, catalog, worker and command interleavings, including the stalled projection, disconnected writer, identical receipt, overlapping read and catalog outage cases. Added tests use clock values and database outcomes. No timeout was extended.

## 6. Time and retry evidence

| Actual UTC | Expected for both sessions | Evidence |
| --- | --- | --- |
| 15:01:00 | Delayed | A future 15:05 heartbeat cannot be current. |
| 15:03:00 | Delayed | Stop commits and its acknowledgement and both status reads use actual UTC. The first session retains 15:05 and remains blocked for release. |
| 15:05:00 | Current | Catch-up requires no new pulse. |
| 15:05:15 | Delayed | The open end of the 15-second health window is excluded. Release remains blocked for the affected session. |

For the retry oracle, failures at seconds 0, 30 and 100 and success at 130 give four attempts. The tick at 29 cannot claim. The tick at 30 can. A fifth attempt would require an earlier failure inside the gap after 30 and before 100. The verifier reserves the fixed last failure and, where present, completion. For earlier failures, the earliest feasible slot leaves at least as much space for later attempts as any later choice. Count whole lease spacings per interval and carry the next eligible instant across gaps. This costs one pass over the intervals regardless of the claimed count. With an inherited prefix an earlier failure before zero is possible. Known gaps, outcome membership and fixed lease relationships still apply.

## 7. Migration, rollback and recovery assurance

[Revision 005](../../backend/migrations/005_bootstrap_order.sql) is an Operations-owned replacement of `control_history` in place, with Policy responsible for the release rules and Identity for transient session invalidation. Policy review is part of the independent handoff. Session removal cascades to transient previews. The marker moves from 4 to 5. There are no new tables, grants or changes to historical migrations. The four baseline migration hashes and saved exchanges matched file by file.

**Deployment procedure.** Follow the [stopped upgrade instructions](../../README.md#data-and-recovery). Fresh installs run through 005. The staged paths are 1 → 2 → 3 → 4 → 5, 2 → 3 → 4 → 5, 3 → 4 → 5 and 4 → 5. Startup requires the current marker. Never upgrade an active source in place. Retain the stopped original, run the drill on the restricted sibling and compare the latest restrictions and evidence independently before cutover.

**Rehearsal.** ARCH3_legacy_upgrade checks legacy fields, exact snapshots, stopped generation and grants. R2_04_revision_two_upgrade, R3_revision_three_upgrade and R4_revision_four_upgrade compare original source files by hash, retained database rows, worker history, pulse and privileges. They check invalidation, a subsequent tick, sign-in and the next Stop. For 3 and 4 a removed Stop event causes the migration transaction to fail. Its rollback restores the prior marker, view result, session and preview. A failed or uncertain stage stays offline. Retain both directories. Reuse an earlier verified source only when no later evidence could be lost. After new activity preserve the latest history and repair forward. No down-migration is offered.

| Assurance | Evidence and scope |
| --- | --- |
| Structural integrity | Fresh installation, migration owner map, schema checks, effective grants, exact fixtures, verifier structure and isolated startup of a stopped database copy. The drill runs read-only with no web server or worker. |
| Semantic consistency | The shared verdict requires the sole owner bootstrap with the deployment reference at the minimum sequence. This permits sequence gaps and tied timestamps. Startup, status, preview, new commands, replay, worker ticks and restore consume that verdict. R4_stopped_copy verifies bad status, both command paths, replay, withheld startup and tick, plus offline failures. The startup assertion intercepts server launch and worker construction after real database admission checks. Recovery alone reconciles modern session books to validated opening identities and verifies worker history. |
| Authenticity and freshness | T08 compares independently retained synthetic source rows to copies. Staging also compares stored pre-upgrade evidence with the staged database. No live installation was inspected. An internally consistent older copy could omit later activity. External comparison of the owner's independently retained evidence, including the latest Stop, is outstanding. |

Legacy fields that were never recorded, unobserved time changes, exact issue ordering across sessions without an issuance sequence and individual unrecorded ticks cannot be reconstructed. A feasible count proves only that the recorded attempts could fit.

## 8. Architectural enforcement and compatibility

- **ARCH1–2.** The import graph still covers private edges, disallowed dependencies, re-exports and cycles. Workflow and presentation examples pair public reads with database operations. The driver example uses an import alias. The domain examples exercise direct and simply bound conversions with a supplied zone versus implicit local time or literal None. Infrastructure can still import the database driver.
- **ARCH3.** Check literals and simple, singly assigned names at recognized database calls, including a bound execute method. Existing own and foreign examples now pass their unchanged SQL through an explicit database call instead of a free-standing Python expression. This preserves target assertions while implementing the required prose distinction. Supported literal forms retain the qualified, ONLY and multi-target checks. Unknown bindings, unsupported methods or statements, multiple statements and SELECT INTO require review. Numbered migration reads and bootstrap role provisioning and rotation have explicit exceptions. Review their SQL, schema ownership and actual role grants together.
- **Boundaries of automation.** These are syntax checks with a bounded method and import vocabulary. They do not infer runtime zone values or prove coverage of indirect dispatch, generated code, arbitrary alias chains, custom wrappers or all SQL dialects. Name-based checks can flag unrelated methods with the same spelling. Assembly review and PostgreSQL checks remain necessary.
- **ARCH4–7.** The saved v1 exchanges and precision cases, assembled capabilities, actual transaction barriers, rollback and restart evidence, and Chrome workflow outcomes remain mandatory. No old ID was removed. Existing migration assertions now require the new target revision. The shared staged fixture also constructs a genuine revision 4 schema and checks rollback to the actual input version. Historical tests and reporting otherwise retain their functional expectations.

## 9. Verification record

Windows x64, Windows PowerShell 5.1.26100.10248 (`powershell.exe`), Google Chrome 159.0.8154.113, Python 3.14.6, PostgreSQL 17.12. The PowerShell version guard ran inside the verification commands. No Edge or PowerShell 7 verification was used. The initial tool-shell version probe identified a different host, so the checks ran explicitly under Windows PowerShell. The clean source copy used locked dependencies, offline caches and the setup script's checksum for the cached npm archive. This exercises fresh local setup and synthetic initialization, not an uncached network download.

**Focused runs.** The first offline setup succeeded in 32.08 seconds. The two-view reproduction failed at stale generation 1. The first clock reproduction returned Current instead of Delayed. The combined pre-fix recovery run had six failures and the corrected clock test passed. The separate membership, browser and static examples failed in all eleven cases before their fixes. After correction, the dashboard subset passed 5 cases, history and staging 6, portfolio 7, retry and worker 7 and Fast 54. These overlapping runs guided development. They are separate from the frozen candidate results. Preflight lint identified import ordering, literal style and loop binding in the new tests. The fixes were made before the final sequence.

**Supplementary retry check.** I compared the interval bound with an independent exhaustive search over subsets of observed seconds 0, 1, 29, 30, 31, 59, 60, 61, 89, 90, 91 and 120. For every nonempty observation set, I coalesced adjacent seconds into closed intervals. For each possible last failure I enumerated every subset of earlier observations at least 30 seconds apart including the final spacing. The largest feasible count agreed with the implementation in all 24,576 comparisons. This checks the discrete boundary examples without claiming to enumerate all possible timelines.

The 15 supplementary Node assertions against the candidate reducer passed. They covered late rejected reviews, context dismissal, lower generations, same-generation disagreement, a different deployment, a queued old result during a required reread, recovery and the single automatic retry limit. They are separate from the mandatory pytest count. Node 24.22.3 and uv 0.13.15 were available.

**Frozen candidate.** Each row records wall time around the script process, including its build. Setup used no owner option. Each suite compared the collected outcomes against its required IDs. Checks of file hashes and remaining isolated cluster directories followed each command. PostgreSQL teardown waits for exit, checks the stopped status and rejects a surviving PID or pending marker.

| Script | Result | Wall seconds |
| --- | --- | ---: |
| Setup.ps1 | Exit 0 | 30.87 |
| Check.ps1 -Suite Fast | 54 passed | 17.16 |
| Check.ps1 -Suite Integration | 104 passed | 356.96 |
| Check.ps1 -Suite Browser | 11 passed | 125.74 |
| Check.ps1 -Suite All · 1 | 169 passed | 547.84 |
| Check.ps1 -Suite All · 2 | 169 passed | 387.86 |
| Check.ps1 -Suite All · 3 | 169 passed | 432.02 |

**Result.** Setup and all six suite invocations exited 0. Each suite's passed case IDs matched its mandatory list exactly, with zero failed, missing, skipped or additional cases. All three full runs used the same 51 inputs and 169 required IDs. The 19 new cases passed in each full run. The All runs also passed formatting, lint, source typing, the TypeScript and Vite build and the architecture checks.

**Power-off between runs.** On 28 December the first All script finished successfully. At the owner's request the outer loop stopped before All 2. It counted one empty pause directory in scratch and exited nonzero deliberately. The directory was removed. A separate check found no remaining isolated cluster, test process or shutdown marker. On 29 December the working tree, all copied source files and the mandatory inventory matched the checkpoint before All 2 and All 3. No intervening suite failed. Each subsequent run reported zero leftover clusters and zero input differences. The final process and shutdown checks were clear. The pause did not exercise the owner's physical shutdown acceptance case.

## 10. Coverage and additional findings

| Scope | Candidate evidence | Outstanding |
| --- | --- | --- |
| T01, T02 | Fresh initialization, local sign-in, browser launch, revocation, deadline edges and refusal paths | Physical console and second-machine isolation |
| T03, T04 | Exact opening, known membership, missing marks, stale response and book scope, A/B switching | Synthetic revisions only |
| T05, T06 | Worker interruption, retained Stop, two sessions, rollback, replay, catalog outage and same-page recovery | Physical shutdown and owner walkthrough |
| T07 | Repeated Central hour, clock reversal, gap, expiry, storage failure | Only observed time changes |
| T08 | Fresh and staged copies, direct and cold contradictions, retained state and stopped-source comparison | Independent owner freshness comparison |
| T09 | Route, worker and resolver inventory, browser requests, runtime exclusions | Fixture scope only |
| ARCH1–7 | Fast source and architecture pairs, owner map and grants, v1 exchange, capability checks, forced order and observable workflows | Independent review of the identified build |

**Additional observations.** The dashboard could lose a separate portfolio message when starting a command. This was a Medium acceptance issue within R4-01. The corrected channel separation is exercised in R4_dashboard. Unknown instruments could also fail name lookup before the API returned a useful partial result. This was a Medium acceptance issue within R4-04. These are consequences of the reported causes and are included in their resolution. Staging from revision 4 is a compatibility requirement introduced by 005. The initial 409 test expectation and lint findings were verification corrections. Neither required changing a product rule.

**Optional maintenance.** The shared view definition is repeated in the new versioned migration so existing installations can advance in place. Compare future view revisions against the last accepted definition. A dedicated reducer test runner could make additional permutations cheaper if a future iteration already needs one. No such dependency was added. No new independent blocking issue was identified in the exercised scope.

## 11. Focused engineering self-review

| Question | Answer and supporting evidence |
| --- | --- |
| 1. Contradictory status or obsolete feedback? | No in the exercised transitions. One reducer supplies current state, dialog and feedback. R4_dashboard checks unknown, clear, stopped, denied review and retained portfolio error. |
| 2. Can a delayed result overwrite newer evidence? | The held poll, delayed review, older generation and superseded ticket cases did not. The transport cancels pending reads, the reducer rejects stale reviews and only the required reread resolves a conflict. |
| 3. Does historical session time leak into health or verification? | No in the two-client trace. The final guarded sample supplies both observations. |
| 4. Can expired authority return on rewind? | No for observed expiry. T02, R2_01, R3_deadline_edges and R4_observation_time retain denial after rewind or catch-up. |
| 5. Can contradictory histories pass recovery? | The specified contradictions fail. Sequence, session, book, fixture and worker evidence are checked at their appropriate boundaries. Unrecorded events and an internally consistent older copy remain outside that guarantee. |
| 6. Can incomplete fixture membership produce verified totals? | No for the defined revisions and exercised damage. The API and Chrome withhold the two totals and retain reliable lines and cash. |
| 7. Can attempts exceed provable bounds? | The tested first-tick and interval contradictions fail. Exact expiry succeeds. No finite first-tick bound is inferred for an unknown prefix. |
| 8. Do architecture checks discriminate correctly? | Yes for the paired examples. The full Fast suite also exercises prior target syntax, cycles, layer direction, aliases and unsupported SQL. |
| 9. New dependencies or unnecessary coupling? | No new packages, owner edges or online catalog calls. Cross-owner reconciliation is confined to the isolated bootstrap drill. |
| 10. Are earlier repairs retained? | The original 150 Chrome-only cases remain mandatory. Their results establish regression evidence only for those scenarios. |
| 11. Supported verification environment? | Yes. All project setup and verification ran under Windows PowerShell 5.1. Chrome was the only browser used. |
| 12. Is the result simpler? | Status transitions now have one source, validation reuses existing fixture and interval data and the read path uses a single guarded sample. There is more test code, a versioned view and explicit transition logic. Network cancellation remains separate from UI state. |

## 12. Handoff

The changed project documents are this new report, `README.md`, `STATUS.md`, `docs/iterations/00 - Requirements Traceability.md` and `docs/iterations/01 - Application Foundation.md`. Section 3 lists the implementation and test changes. No historical report, architectural assessment or design document was changed for this remediation.

Submit this exact working-tree inventory for independent Review 05 under [the review procedure](../iterations/00%20-%20Development%20Standards.md#independent-review-procedure). No independent acceptance is claimed. The physical access and shutdown checks, independent restore comparison, reviewed checkpoint and owner walkthrough remain outstanding. M0 stays open and Iteration 02 remains in planning. No owner installation, real account, external service, commit or push was used.
