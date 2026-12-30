# Iteration 01 — Application Foundation Remediation 3

**27 December 2026 · Specification 0.7 · Implemented and self-reviewed by Codex · M0 open**

## 1. Executive summary

**Ready for independent Review 04 in the local fixture scope.** All six findings from the [27 December Review 03](01%20-%20Application%20Foundation%20Review%201.md), filed as “Review 1”, have corrections and passing regression evidence. None remain partially resolved or unresolved in that scope. The independent FAIL remains the last review decision. Only a new review and the isolated owner walkthrough can establish acceptance.

The implementation retains the four existing owners and PostgreSQL transactions. It centralizes authenticated time, makes Stop available independently of book loading and checks whether stored control and worker records can describe a possible history. Revision 004 is required. The [mandatory inventory](../../backend/tests/required.txt) increased from 103 to 152 cases. No account, owner installation, paid service, venue, messaging or submission adapter was used or added.

## 2. Build and baseline

The uncommitted working tree is based on `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. The implementation includes untracked files. Reviewing HEAD or a tracked diff alone would miss it.

| Inventory | Files | SHA-256 |
| --- | ---: | --- |
| Before changes, matching [Remediation 2](01%20-%20Application%20Foundation%20Remediation%202.md#4-verification-record) | 48 | `7194DB3845A81FB7F127C3503A3C5A90AED3D9C5DC1FE6A76660228FB8783D53` |
| Remediation 03 candidate and isolated verification copy | 49 | `FDB786FB10DA3CAFEEF35AC3B913807EFA8A8FB4A4173AE7097751D5F4CBF1C5` |
| Final required.txt, original bytes | 1 | `B51FC4A6F5FC527B957570CB67111526756107711B508AED5A94947EF75E2CA5` |

Reproduce the source inventory with `git ls-files --cached --others --exclude-standard -- backend frontend scripts` sorted by PowerShell `Sort-Object`. Compute each file's lowercase SHA-256 followed by two spaces and the repository-relative path with forward slashes. Join lines with LF in UTF-8 without a trailing newline and hash the result. Documentation, installed packages and generated files are excluded. Compared the candidate with the test copy by file and checked that the original 103 test IDs remain in order. Migrations 001–003 and the saved v1 exchanges are byte-identical to the baseline.

## 3. Findings and disposition

All results below are local. References point into the corrected build. The next sections describe the tests that distinguish the original behavior from the correction.

| Review 03 | Root cause | Correction and evidence | Disposition |
| --- | --- | --- | --- |
| H1 · High | A projection could sample a later time than Identity retained. A failed read could miss the final observation. | [Guard and queries](../../backend/src/ami/bootstrap/runtime.py#L29) retain observations across waits, refusal and rewind. [Read and deadline cases](../../backend/tests/test_integration.py#L1421) inspect session and control effects. | Resolved |
| H2 · High | The browser needed the book catalog to obtain session state before mounting Stop. | [Session query](../../backend/src/ami/bootstrap/api.py#L107) and [control strip](../../frontend/src/main.tsx#L397) work without the catalog. [Both browsers](../../backend/tests/test_browser.py#L448) confirmed three durable Stops under the barrier. | Resolved |
| H3 · High | A valid individual release window did not establish that the reviewed state was possible at issue. | [004](../../backend/migrations/004_history.sql) compares issuance with earlier events in that session. [Causal history cases](../../backend/tests/test_integration.py#L1564) check every consumer and valid ties. | Resolved |
| M1 · Medium | Outcome records and worker history agreed internally but were checked separately. | [Operations](../../backend/src/ami/modules/operations/infrastructure.py#L148) checks activity intervals. [Interval cases](../../backend/tests/test_integration.py#L1669) cover fresh, restarted and inherited activity. | Resolved |
| M2 · Medium | The checks depended on particular paths, names and SQL spellings. | [Fast gates](../../backend/tests/test_fast.py#L35) apply one layer matrix and check supported writes. Paired examples, actual grants and [outcome checks](../../backend/tests/conftest.py) passed. | Resolved within documented forms |
| L1 · Low | Guidance assumed a heartbeat already existed on a fresh web-only start. | [Walkthrough step 5](../../README.md#walkthrough) and [heartbeat cases](../../backend/tests/test_integration.py#L1721) agree on all four states. | Resolved |

## 4. Reproduction and follow-up

The tests below used disposable copies, controlled UTC and synthetic PostgreSQL data. Results are separate observations from overlapping selections of tests. They do not add to the mandatory case count.

| Stage | Observed result |
| --- | --- |
| Time and session baseline | Six of nine failed. Both read paths missed the review or session boundary, a failed read missed expiry and the session query was absent. The three ordinary deadline edges already passed. A second run anchored the clock change to receipt of database facts, independent of call count. All four time cases and both real catalog-outage cases failed on the baseline. |
| Browser baseline | The initial service-error scenario failed. Two early setup errors used the wrong viewport API. After correcting the harness, both browsers showed that the authenticated page lacked Stop during the catalog wait. |
| History, architecture and guidance | 18 failed and 10 passed in the combined selection. Three impossible release histories and five impossible worker histories were accepted. Nine forbidden import or write examples and the incomplete inventory were missed. Separate layer checks also exposed the infrastructure-to-presentation edge. L1 reproduced as a documentation discrepancy. Waiting after a minute was already correct. |
| Focused reruns | 27 time and session cases passed in 43.29 s, seven browser cases in 51.49 s and 28 history, migration and related cases in 106.01 s. Corrected a static-check false positive on a Windows permission argument by limiting SQL handling to statement forms. |
| Self-review | A control read held after fetching old facts returned 200 across a newer Stop. Failed navigation returned a service error without retaining expiry. The browser delivery test initially used a wait incompatible with the page policy. Switched to an observable DOM barrier. All 13 selected cases then passed in 27.55 s. |
| Final error-path probe | An injected PostgreSQL statement error during the final control comparison left the stored observation one minute behind. The new regression failed on that mismatch. A savepoint now isolates the comparison. The test checks durable time, continued Stop, expiry and denial after rewind. Nine affected cases passed in 22.94 s. |
| Assertion comparison | A review of the original checks found that the refactor initially omitted a shared-code restriction on generated identifiers. The new paired example failed while the adjacent example passed. Restored the original restriction, extended it to attribute access and kept the shared system clock available. All 44 Fast cases then passed. Only the Fast checks and required inventory changed from the 151-case build. |

## 5. Decisions and implementation

The [pre-implementation assessment](../iterations/01%20-%20Application%20Foundation.md#focused-repair-after-review-03) confirmed the [focused refactor](01%20-%20Application%20Foundation%20Architecture%20Assessment.md). Endpoint-specific fixes would leave the next projection with the same choice of clocks. Stronger isolation alone cannot restore a missing browser control or prove that two records agree. A second log or a coordination service would add operational work without recovering unrecorded facts.

### Time and concurrency

- [Identity](../../backend/src/ami/modules/identity/infrastructure.py#L81) retains the greatest observed session instant, records an in-session reversal and revokes on a time before authentication or at the exclusive session deadline. The [validity rule](../../backend/src/ami/modules/identity/domain.py) also bounds stored expiry by eight hours. A still-valid session can Stop after reversal. Release requires fresh authentication and a new review.
- [Queries](../../backend/src/ami/bootstrap/runtime.py#L98) validate, read facts without holding the session lock, then revalidate even when a fact read fails. Context and portfolio also compare book and version. A final one-row control comparison rejects a superseded deployment, generation or state. History verification stays outside this short read guard. Health uses the final retained instant for age. Neither health nor status samples a second authority clock. Source timestamps remain data.
- Sign-in, rotation and its audit commit together. Selection prepares the catalog and foreign key before final credential locking. The [command path](../../backend/src/ami/bootstrap/runtime.py#L29) orders session, deployment and applicable preview, then uses guarded time through audit and the final decision. A savepoint rolls back tentative effects while the outer transaction retains denial evidence. Replayed commands still require current authentication. A lost database connection cannot establish a commit.
- Tests exercise one microsecond before, at and after two minutes, ten minutes and eight hours, including health and control, confirmation, issuance and replay. Rewind after a reported deadline cannot restore the old authority. Tests inspect session state, receipts, audit and generation. Real lock waits, explicit events and independent connections exercise both logout and release orders, a stalled selection, audit rollback, disconnect, and an old control result overtaken by Stop. A timeout bounds a wait. Observed events establish order.

### Browser and command availability

[App](../../frontend/src/main.tsx#L911) obtains only the in-memory CSRF value for an existing session. Expiry requests sign-in. A service error shows unknown status and a retry. The new GET retains no-store and the existing cookie contract. Command origin and CSRF checks remain in place. [Polling](../../frontend/src/main.tsx#L364) allows one pending request per stream. Stop cancels a pending status poll. Book context, health and status progress independently. An unverified book prevents release review. Stop is also reachable inside the dialog.

The Chrome and Edge test holds the actual catalog lock for first authenticated render, reload and reconnect at 375 × 620. Each keyboard activation must show the matching generation and stopped state while a separate connection observes the same generation, one receipt and one audit per activation. Each blocked catalog request must fail before advancing. A separate retry restores Paper A. [Reverse delivery](../../backend/tests/test_browser.py#L527) holds a successful older response across Stop and a newer poll. It checks the display and stored observation after delivery. Reconnect never reconfirms release. A lost reply leaves state unknown until reread. The UI does not automatically resubmit a command. An intentional new press has a new ID.

### Control and worker histories

[Revision 004](../../backend/migrations/004_history.sql) retains the contiguous receipt generations, ordered audit positions, current context, session continuity and single consumption rules. The issuing session’s earlier maximum event time bounds preview issuance. A recorded backward step prevents a later release in that session. Equal timestamps, audit sequence gaps, repeated Stop, Stop after reversal and independent clocks across sessions remain valid. The shared view supplies startup, status, preview, command, replay, worker admission and recovery.

[Operations](../../backend/src/ami/modules/operations/infrastructure.py#L104) checks success and failure against closed intervals from each observation through the next previous-seen time or the final pulse. Short restarts also delimit activity. The inherited prefix excludes known gap interiors. An inherited pulse without a modern boundary gets one at the first new tick. Only recovery needs this worker-history check. Tests reject worker-only damage while a direct Stop still succeeds.

The observed worker state is **Waiting** without a pulse, **Current** for a nonnegative age under 15 seconds and **Delayed** at 15 seconds or for a future pulse. An unresolved failure takes precedence as **Failed**. The walkthrough distinguishes first start from interruption.

## 6. Regression coverage and independence

The [transition table](../iterations/01%20-%20Application%20Foundation.md#control-transitions) is the oracle. [The sequence test](../../backend/tests/test_integration.py#L1617) uses literal HTTP results, generations and stop states. It alternates two sessions, consumes a review, replays older commands, changes books, rejects reuse and changed terms, repeats Stop and releases with fresh terms. At each step it independently counts stored receipts and control audits and checks the resulting state. A deliberate sequence gap and earlier UTC in a different session must pass. Complementary fault tests introduce mutually inconsistent records directly into disposable databases so the normal writer cannot dictate the expected answer.

**Test sensitivity.** A separate throwaway source copy deliberately changed three comparisons. Marking a 15-second pulse current failed the guidance test. Excluding the last instant of an activity interval failed a valid endpoint. Requiring strictly later issuance failed a valid tied release. Each of the three tests failed at its expected assertion in the experiment and passed on the candidate. The first setup of this extra experiment omitted the built frontend and produced three setup errors. Those errors were excluded from the evidence. The candidate copy was never mutated.

**Compatibility.** The 49 additional cases comprise 22 Fast, 23 Integration and four Browser. Earlier route equality now includes exactly the additional session GET alongside the saved exchanges. The revision 2 upgrade test shares a populated fixture with revision 3 and expects destination 4. The legacy upgrade now also exercises a real worker outcome. Both reuse existing grant assertions. The worker retry test also asserts Failed after the delay threshold. Earlier contract values, substantive assertions, timeouts and test identities remain intact.

| Check | Evidence and limit |
| --- | --- |
| ARCH1–2 | File and nested-package checks cover workflows, public contracts, owner layers, relative imports, aliases, package exports, cycles, shared values, real clocks and generated IDs. Positive cases use public contracts, deterministic constructors and supplied values. |
| ARCH3 | The migrated owner map and effective API and worker grants are exercised in PostgreSQL. Static checks examine simple literal SELECT and the targets of INSERT INTO, UPDATE, DELETE FROM and TRUNCATE, including qualified, quoted and multiple truncate targets. Unsupported repository calls and nonliteral SQL require review. Bootstrap initialization has explicit exceptions for owner account, schema revision, control and audit. Review privileged role setup and migration SQL separately. |
| ARCH4–5 | Exact decimal and missing-value fixtures, prior v1 calls, identity, scope and stale-context tests remain. The assembled routes, worker job, service role names and browser traffic are checked for the local profile. |
| ARCH6 | Real database barriers, independent observed effects, browser delivery ordering, clock edges, failure injection, both Stop/release winners and recovery checks supplement the reference sequence. |
| ARCH7 | [Required IDs](../../backend/tests/required.txt) are matched to pytest call results. The runner rejects omissions, skips, expected failures and unregistered results. Four in-memory probes on the final Fast inventory omitted, skipped or marked the architecture test as an expected failure, or added an unregistered passing case. All four named the affected case and exited 1. Even 45 successful test bodies failed the last probe. Test errors and teardown failures also fail the script. |

The AST and SQL checks enforce the repository's conventions. They cannot prove arbitrary dynamic Python, indirection, driver wrappers, stored procedure effects or all SQL syntax safe. A shared API role still spans owners. Keep paired examples, grant checks, source review and the runtime tests together. No new parser, package, framework or generated model is needed.

## 7. Migration and recovery evidence

[Migration dispatch](../../backend/src/ami/bootstrap/migrate.py#L27) and [private staging](../../backend/src/ami/bootstrap/main.py#L54) support fresh installation and stopped revisions 1, 2 and 3. Operations replaces the view in place and advances the schema marker. Identity invalidates transient sessions. Existing foreign keys remove pending Policy previews. Policy’s generation and release rules remain authoritative. Portfolio data, history rows, legacy limits and view grants are preserved.

| Source or fault | Observed automated outcome |
| --- | --- |
| Empty | The isolated fixture installer applied 001–004, seeded A and B and started with the original fixture balances. Initialization retry and existing-installation checks remained in the suite. |
| [Revision 1](../../backend/tests/test_integration.py#L1139) | Staged an active restriction and completed job, compared original record fields and snapshot IDs, checked grants and sign-in, continued worker activity and drilled the stopped stage again. |
| [Revisions 2 and 3](../../backend/tests/test_integration.py#L291) | Each stopped source kept identical file hashes. Compared owner, control, receipts, audit, job, books, holdings, snapshots, pulse and boundaries. Verified removal of transient sessions and previews, runtime grants, synthetic sign-in, worker continuation and a new Stop at generation 2. |
| Interrupted migration | With required audit evidence missing on revision 3, the migration was rejected. Rollback preserved revision 3, the old view, session and pending review. |
| Control contradiction | Issuance before same-session activation or selection, or a reversal before a later release, produced unknown status, refused commands including replay, a withheld worker and failed verification. Startup admission was exercised with an instrumented listener. Stored generation 3 remained stopped with three receipts and zero job attempts. |
| Worker contradiction | Outcomes before fresh activity or between intervals, including a failed job, a short restart and an inherited gap, failed recovery. Valid endpoints passed. Stop remained available. |
| Cold copy | The [isolated drill](../../backend/src/ami/bootstrap/recovery.py) used a stopped copy, a separate port and a read-only transaction with no worker or web process. Valid evidence reconciled with the reference fixture. Separate disposable sign-in verified usability. |

**Reversal plan.** Follow the [runbook](../../README.md#data-and-recovery). Keep source and failed stage offline. Compare with independently retained deployment, latest generation, restriction and audit evidence. Return to matching binaries and an older verified copy only if no later history is lost. Otherwise preserve all evidence for forward repair. Never reseed to clear uncertainty.

## 8. Actual architectural impact and earlier findings

The C / High classification stands. The additional work found in self-review was localized to the final control comparison and denied navigation. The four ownership boundaries, lock order, PostgreSQL READ COMMITTED, fixed paper books and public v1 bodies remain. Explicit query and command paths replace inference from an optional request token. Fact projections have no independent authority clock. One polling helper removes overlapping refreshes. One view and one worker interval check avoid competing recovery implementations. Costs include a short final credential transaction, an extra control row comparison and a history scan. The scan has only fixture-scale evidence.

| Earlier recurring issue | Reassessment on this build |
| --- | --- |
| Original H1 · R2-02, R2-06 | Stalled reads and switches, stale publication, logout order and web-only operation remain covered. H2 extends progress through initial page load, reload and reconnect. |
| Original H2 and M4 · R2-01, R2-05 | Authentication, blocking waits, server and elapsed browser deadlines now include projection times, refused work, secondary statement failure, and delayed delivery. |
| Original H3 · R2-03 | Generation and context ordering, closure, unique consumption and idempotency are joined by the issuance lower bound and reversal rule. |
| Original M2 · R2-04 | Exact recovery, usable identity, serialized initial starts, history counts and gaps are joined by outcome coverage across all supported sources. |
| Original M8 · R2-08 | Layer, capability, grant and required-outcome checks now include nested and paired cases. Static enforcement limits remain explicit. |
| R2-07 and other retained cases | Connected and disconnected browser shutdown, restart, TLS, precision, application privileges, denied requests and the fixed fixture contracts remain in the mandatory suites. No regression observed in that scope. |

**Changed source.** Added `backend/migrations/004_history.sql`. Updated `backend/src/ami/bootstrap/{api,main,migrate,runtime}.py`, `modules/identity/domain.py`, `modules/operations/{infrastructure,public}.py`, `modules/policy/infrastructure.py` and `workflows.py` under the same AMI source root. Updated `frontend/src/main.tsx`, `backend/tests/{conftest,test_fast,test_integration,test_browser}.py` and `backend/tests/required.txt`. No script, package manifest or dependency lock changed.

**Documentation.** The runbook, status, iteration plan, I01 specification and traceability record identify the repair and open acceptance work. Designs 11 and 20 record the implemented history and staging behavior. Design 26 points to the current shared verification rules. Prior reviews and the architecture assessment are unchanged.

## 9. Verification record

**Environment.** Windows x64, Windows PowerShell 5.1 and PowerShell 7.6.9, Python 3.14.6, uv 0.13.15, Node 24.22.3, npm 11.6.2, PostgreSQL 17.12, Chrome and Edge 159. Fresh disposable source copies used locked, cached packages and a digest-checked npm archive offline. No owner initialization. PostgreSQL and browser checks ran outside the restricted shell because it prevents the temporary database service from starting. All credentials, books, certificates, profiles and clusters used by tests were synthetic and isolated.

**Final candidate.** Times below are local on 27 December 2026 (UTC−06:00). Elapsed seconds include script startup, build, the selected suite and teardown. Each All is a separate invocation on identical source bytes. Separate 150- and 151-case series were already running when the follow-up probes prompted new verification copies. Both earlier copies passed their individual suites and three combined runs. Those runs are excluded from the final count.

| Command | Shell | Start to finish | Elapsed | Passed | Exit | Cleanup |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `.\scripts\Setup.ps1` | 5.1 | Fresh offline setup | — | Build and PostgreSQL version passed | 0 | No service started |
| `.\scripts\Check.ps1 -Suite Fast` | 5.1 | 15:05:10–15:05:23 | 12.69 s | 44 | 0 | Confirmed |
| `.\scripts\Check.ps1 -Suite Integration` | 7.6.9 | 15:05:23–15:09:22 | 239.47 s | 97 | 0 | Confirmed |
| `.\scripts\Check.ps1 -Suite Browser` | 7.6.9 | 15:09:22–15:11:06 | 103.77 s | 11 | 0 | Confirmed |
| `.\scripts\Check.ps1 -Suite All` | 5.1 | 15:11:06–15:19:49 | 522.67 s | 152 | 0 | Confirmed |
| `.\scripts\Check.ps1 -Suite All` | 7.6.9 | 15:19:49–15:29:19 | 569.52 s | 152 | 0 | Confirmed |
| `.\scripts\Check.ps1 -Suite All` | 7.6.9 | 15:29:19–15:38:51 | 572.47 s | 152 | 0 | Confirmed |

All six test logs matched the expected case IDs exactly. Each All run passed all 152 required cases with zero failed, missing or skipped. Each combined run included formatting, lint, Python types, TypeScript build, 44 Fast, 97 Integration and 11 Browser cases, including Chrome and Edge. Each service teardown requires confirmed PostgreSQL exit before removal. Separate post-run checks found no remaining test-cluster directories, shutdown markers, test keys, temporary browser profiles or candidate PostgreSQL/Python service processes. Temporary scratch directories contained only the Node compile cache and, on browser runs, a diagnostic log. Removed the four disposable source and build trees after comparing the file hashes. Retained the verification logs outside the repository in the temporary evidence directories.

**Automated scope.** [I01-T01–T09](../iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence) and ARCH1–7 passed locally on this candidate. No mandatory automated check remains blocked. Earlier failures, test harness corrections and deliberately failing probes are recorded above. This result does not replace independent review.

## 10. Limits and readiness

- The availability guarantee starts with a valid session and functioning local service, session store and control persistence. New sign-in still needs a default book. No acknowledgement is possible while a required commit is uncertain. Browser reconnect was exercised with browser events, HTTP failure and lost replies.
- Session checks cover observed time. A reversal between samples is unknowable. Timestamps cannot order independent sessions. Historical records have no separate durable preview issuance sequence. A legacy prefix lacks some session and activity detail. A consistent copy cannot prove it is the newest one.
- Network acquisition of packages, physical console shutdown, a second-machine check, an owner sign-in and comparison with independently retained recovery evidence remain unverified here. The browser and database tests establish local fixture behavior only. No sender, production restore, live data or financial action was exercised.
- **Review 04** should independently reproduce the fingerprint and suites, vary the order of queries and commands, check durable effects and inspect a staged restore. Then complete the owner walkthrough on the reviewed isolated build and record the reviewed Git checkpoint. No commit or push was made. M0 remains open.
- **I02 remains planned.** Keep future intake outside authority locks, then recheck scope, claimant, lease, generation and revision at publication. The existing immutable observation, public contract, transaction and direct Stop boundaries remain suitable. I01 supplies no evidence of external account permissions or sender ordering.
