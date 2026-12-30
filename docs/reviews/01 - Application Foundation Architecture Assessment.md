# I01 · Application Foundation · Focused architectural assessment

27 December 2026 · AMI · Specification 0.6 · **Recommendation for review** · M0 open

## 1. Decision

**Keep the modular monolith. Refactor the authenticated read path and the dashboard’s startup path. Tighten two existing recovery checks.** The four module owners, PostgreSQL transactions, explicit workflows and direct Stop command still fit the problem.

The clearest example is Stop. During the reported outage the server could commit a Stop, yet the owner who reloaded the page had no button to press. Another database lock would leave that failure intact. The owner needs a working authenticated control before the portfolio finishes loading.

Keep **I01 open and I02 in planning**. Reopen [T02, T05, T06 and T08](01%20-%20Application%20Foundation%20Review%201.md#compliance-matrix) for the next review. Treat the repair as **C · foundational, high regression risk** under [design 27](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md#1-classify-the-change). The changes touch authority, an owner-facing contract and interpretation of stored evidence. Make the three changes separately reviewable. Keep architecture checks and walkthrough wording as small follow-ups. No new service, runtime dependency, generic state machine or coordination infrastructure is justified.

### Evidence and limits

I traced the working tree, including untracked implementation files, against the [I01 contract](../iterations/01%20-%20Application%20Foundation.md#4-application-contract), [standards](../iterations/00%20-%20Development%20Standards.md), designs and five reports. I independently recomputed the [second remediation inventory](01%20-%20Application%20Foundation%20Remediation%202.md#4-verification-record). All 48 paths under `backend`, `frontend` and `scripts` together match SHA-256 `7194DB3845A81FB7F127C3503A3C5A90AED3D9C5DC1FE6A76660228FB8783D53`. Base `f815fa6` alone omits the implementation. Line references describe this working tree.

This is a static architectural assessment. Runtime findings come from the reports. I did not rerun suites, reproduce faults or access an installation. **R3** below means the 27 December report filed as [Review 1](01%20-%20Application%20Foundation%20Review%201.md). Its **FAIL** stands.

## 2. Why the failures recur

[Review 01](01%20-%20Application%20Foundation%20Review.md) reported 16 findings. [Remediation 1](01%20-%20Application%20Foundation%20Remediation.md) expanded coverage from 18 to 65 cases. [Review 02](01%20-%20Application%20Foundation%20Review%202.md#2-review-01-resolution-matrix) judged ten original findings resolved and six partial, and reported eight findings. [Remediation 2](01%20-%20Application%20Foundation%20Remediation%202.md) brought the suite to 103. [R3](01%20-%20Application%20Foundation%20Review%201.md#findings) found six issues, including three High. The findings overlap across rounds. Adding the counts would misrepresent the outstanding work.

| Guarantee | Earlier reviews and fixes | What R3 establishes |
| --- | --- | --- |
| Expired authority stays invalid | R1 H2 → R2-01 and R2-05. Commands retain invalidation after rollback. The browser observes server deadlines. | H1 · High. A time reported mid-read can escape the session’s record. |
| The owner can activate Stop | R1 H1 → R2-02 and R2-06. Reads and book changes release unrelated waits. Web-only startup works without a worker secret. | H2 · High. Reload still needs a catalog response before rendering controls. |
| A verified release has a possible history | R1 H3 → R2-03. Latest context, generation order and single consumption are checked. | H3 · High. A review can appear to predate the same session’s activation. |
| Restored work was possible | R1 M2 → R2-04. Owner, job, pulse and restart checks improved. | M1 · Medium. An outcome can predate worker activity. |
| Architecture checks catch forbidden changes | R1 M8 → R2-08. More invalid samples fail. | M2 · Medium. Other paths and statement forms still pass. |
| Walkthrough matches the product | First observation and lapsed observation are different states. | L1 · Low. Step 5 assumes a previous heartbeat. |

The recurring mistake is **testing one path as a substitute for the whole guarantee**. The earlier changes fixed real problems, including database isolation and shutdown. The next repair needs a short list of every place a decision is made, observed or reconstructed. Time checks at the start and finish can miss an independent sample between them. Two internally consistent tables can describe an impossible sequence. These failures require different corrections.

## 3. Bound the repair

### H1 · Let Identity retain every time that can affect authority

[Runtime](../../backend/src/ami/bootstrap/runtime.py#L28) locks the session, makes tentative changes inside a savepoint and [persists invalidation](../../backend/src/ami/modules/identity/infrastructure.py#L81) in the outer transaction. Keep that command behavior. On a GET, [runtime lines 64–70](../../backend/src/ami/bootstrap/runtime.py#L64) pass the raw clock to services between two guards. [Health](../../backend/src/ami/modules/operations/infrastructure.py#L38) returns `now` and [control status](../../backend/src/ami/modules/policy/infrastructure.py#L20) returns `verified_at`. The [browser](../../frontend/src/main.tsx#L393) uses both to end a review. Neither intermediate reading necessarily reaches Identity.

**Proposed contract.** Any server time used to grant, deny or display current authority belongs to the authenticated session’s ordered observations. Historical prices, heartbeat timestamps and fixture dates are facts about the data. They do not advance session time.

1. Make the private query and authenticated command paths explicit. Select the path by operation. Require a CSRF token for every command. Keep the transaction mechanics in bootstrap, session validity in Identity and release eligibility in Policy. Remove independent authority clocks from query projections.
2. On a query, validate briefly, fetch facts without the credential lock, then revalidate the same session and applicable scope under the short final guard. Use its retained time for the response and to compute heartbeat age. Preserve the data’s own observation time and generation. A finishing timestamp cannot make an old snapshot current. Discard stale results. If an intermediate authority sample is indispensable, it must also participate in the ordered guard.
3. On a command, recheck after blocking work before accepting the result. Commit rejection evidence despite rollback of tentative effects. Release the lock before transport. Distinguish the order of server decisions from the order in which replies arrive. Keep the browser’s elapsed timer and stale response handling.

[Session](../../backend/src/ami/modules/identity/domain.py#L4) and [release](../../backend/src/ami/modules/policy/domain.py#L6) deadlines remain exclusive. The session lasts eight hours. A preview ends at the earliest of issue plus two minutes, authentication plus ten minutes or session expiry. Equality expires it. A detected in-session rewind blocks release until new authentication and review, while a still-valid session retains Stop. Time outside session validity revokes that session. A failed persistence check grants no authority. No promise covers a reversal the system never observed.

### H2 · Make Stop reachable from a freshly opened page

[Startup](../../backend/src/ami/bootstrap/main.py#L87) needs the local service, TLS and supported store. Unknown control history withholds the worker. For an existing valid session, [App](../../frontend/src/main.tsx#L810) currently waits on [context](../../backend/src/ami/workflows.py#L45) for both the catalog and the CSRF token. On an outage it renders login. [GET control](../../backend/src/ami/bootstrap/api.py#L152) alone lacks the token needed to submit a command. Moving the button alone would leave it unusable.

#### Proposed path for an existing session

1. After the local page loads, use a small authenticated `GET /api/v1/session` returning only the CSRF value needed by this client. Reuse session validation, same-origin delivery and no-store responses. Keep the opaque cookie inaccessible to scripts. Preserve all nine existing exchanges and their response shapes. Add the new operation to the contract and route checks.
2. Extract a small control strip from [Dashboard](../../frontend/src/main.tsx#L361) and render it as soon as the session is verified. Request control status, health and book context independently. A slow catalog leaves the portfolio unavailable with a separate retry. Bound concurrent polls so requests cannot exhaust control capacity. Never gate Stop on health, navigation, an open dialog or a completed control poll. Require verified current context and state for release.
3. Keep the [direct command](../../backend/src/ami/workflows.py#L78) authenticated and origin- and CSRF-checked. Lock session then deployment, commit generation, receipt and audit together, then acknowledge. If a reply is lost, show **Stop status unknown** and query persisted state. Reuse the ID for a transport retry. A deliberate new press is a distinct command. Never reconfirm release on reconnect.

**Limits.** A rejected session requires sign-in. A service error leaves status unknown. [Fresh sign-in](../../backend/src/ami/bootstrap/runtime.py#L73) still selects a default book and [the schema](../../backend/migrations/001_foundation.sql#L20) requires one. I recommend limiting this change to the specified valid-session guarantee, including first render in another tab and reload. Supporting brand-new authentication through a complete catalog outage would require revisiting that coupling. An unavailable authoritative store cannot acknowledge a stop. Keep the existing unknown-state behavior and withhold dependent work.

### H3 and M1 · Check whether the recorded transitions were possible

**Control.** [Migration 003](../../backend/migrations/003_consistency.sql#L29) orders session events by audit sequence, checks receipt generations and validates individual release windows. [Policy](../../backend/src/ami/modules/policy/infrastructure.py#L61) consumes the preview and [Operations](../../backend/src/ami/modules/operations/infrastructure.py#L11) copies its times into the release audit. A valid window at consumption alone cannot establish that the reviewed generation existed at issuance. Startup, [status](../../backend/src/ami/modules/policy/infrastructure.py#L20), [worker admission](../../backend/src/ami/bootstrap/runtime.py#L91) and [restore](../../backend/src/ami/bootstrap/recovery.py#L27) share this check. One omitted relationship affects them all. R3 injected inconsistent evidence. There is no reported spontaneous loss of a committed Stop.

Keep one shared control verifier. For a modern release, require the immediately preceding generation to be a Stop. Check session continuity, the current book version and one-use preview identity. Within the issuing session, issuance must be at or after the recorded events required to establish that state, including the activating Stop when it belongs to this session. Use the maximum earlier recorded session time as a lower bound on issuance. A later rewind would have blocked release. Enforce `issued ≤ release time < expiry` and the original lifetime bounds.

For example, a Stop at 10:01 and a preview issued at 10:00 in that same session cannot justify a release at 10:01:30, even if the preview expires at 10:02. Equal activation and issuance times can be valid. Use sequence and generation for ordering. Preserve gaps from aborted writes and allow valid Stop during a clock reversal. A global ascending UTC rule across sessions would reject legitimate histories.

The stored release has no independent issuance sequence. Reject contradictions supported by the evidence and state what remains unprovable, especially across sessions and older revisions. If a future requirement demands proof of issuance order across sessions, retain a generation-bound issuance record prospectively. Avoid reconstructing missing facts or adding a second event log now.

**Worker.** [The writer](../../backend/src/ami/modules/operations/infrastructure.py#L50) uses one tick time for pulse, job outcome and success evidence. [Recovery](../../backend/src/ami/modules/operations/infrastructure.py#L99) compares outcomes with each other, then checks boundaries separately. Join those checks with a small Operations function. Each observed activity interval begins at a boundary’s `observed` and ends at the next boundary’s `previous_seen`, or at the final pulse’s `last_seen`. Require each recorded success or failure in the covered period to fit an interval. Permit endpoints. Reject outcomes before first activity on a fresh install and strictly inside a known gap. Treat the [inherited prefix](../../backend/migrations/003_consistency.sql#L16) separately and respect recorded gaps. This checks possibility without storing every tick.

### One transition table for the review and tests

These are observable outcomes for the existing owners. The table can live in the I01 impact assessment. No runtime state-machine library is needed.

| Starting condition and input | Required result | Evidence or failure |
| --- | --- | --- |
| Valid session, successful book switch | Advance context once and invalidate old reviews. Leave deployment unchanged. | Record selection with new context. Reject stale switches. |
| Clear or stopped at generation `g`, distinct valid Stop | Stopped at `g + 1`. Older reviews cannot clear it. | One receipt and audit in the same commit. A failed write leaves no partial effects. |
| Stopped at `g`, fresh preview | Stays stopped at `g`. Bind session, book version, deployment, generation and deadline. | Preview alone never authorizes release. |
| Confirm current preview once | Clear only the manual stop at `g + 1`. | Consume atomically. If another Stop won first, reject release. If Stop runs second it wins again. |
| Identical command replay after current authentication | Return historical receipt and separately verified current state. | No new generation or audit. Reject changed terms. |
| Revocation, expiry or detected reversal | Enforce the session rules above on reads, writes and retries. | Roll back tentative effects and retain invalidation. |
| Unverified control history or unknown commit | Show unknown until verified. Withhold dependent work. | Preserve stored restrictions. Reject inconsistent restore candidates. Reconcile uncertain replies by ID. |
| No pulse, tick, failure, retry, restart | Serialize on job then pulse. Failed work waits for its lease. Completed work stays complete. | Record actual boundaries. Impossible worker history fails the drill independently of direct Stop. |

### M2 and L1 · Keep the remaining fixes local

[Architecture checks](../../backend/tests/test_fast.py#L24) special-case the exact workflow path, selected attributes and [SQL forms](../../backend/tests/test_fast.py#L121). R3 found blind spots in the tests. It identified no corresponding cross-owner application write.

- Express [design 25’s allowed edges](../design/25%20-%20Module%20Dependencies%20and%20Interfaces.md#1-source-layout-and-import-direction) once for files and nested packages. Pair a rejected and allowed sample for nested workflow imports, infrastructure versus presentation, nondeterministic domain calls and database ownership. Resolve aliases and relative paths. Retain cycle and runtime assembly tests.
- Keep repository writes in an explicit, small set of SQL forms. Require every target to have the right owner. Flag an unsupported write for review. Keep migration exceptions explicit. Test effective runtime grants separately because one API role spans modules. Avoid building a SQL parser from additional regular expressions.
- Correct [walkthrough step 5](../../README.md#walkthrough). [Waiting](../../backend/src/ami/modules/operations/infrastructure.py#L38) continues until the first pulse. A prior pulse becomes **Delayed** at 15 seconds. An unresolved failure takes precedence. Test first startup and later interruption. No new worker state is needed.

## 4. Design revisions worth making

[Design 28 §§3–4](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md#3-protect-progress-as-well-as-correctness) already requires progress under contention, durable expiry, final checks and shared evidence validation. [Design 12 §4](../design/12%20-%20Dashboard%20and%20User%20Experience.md#4-safety-and-failure-states) already requires access to Stop. The gaps are the exact observation boundary, first render and the relationships between evidence sets. Revise these in place during remediation, with links from dependent documents.

| Priority and owner document | Proposed amendment |
| --- | --- |
| P0 · [28 §4](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence) | Define authoritative time to include values exposed by reads that can end a review. Name the session as the ordering scope. Link from [15 §2](../design/15%20-%20Security%20and%20Credential%20Management.md#2-deployment-and-owner-sessions) and [26 §2](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md#i01-session-and-control-decisions). |
| P0 · [12 §4](../design/12%20-%20Dashboard%20and%20User%20Experience.md#4-safety-and-failure-states) and [I01 §4](../iterations/01%20-%20Application%20Foundation.md#4-application-contract) | Extend Stop availability to initial load with a valid session, reload and reconnect. Specify minimal session retrieval, separate failures and the signed-out limit. |
| P0 · [11 §5](../design/11%20-%20Database%20and%20Data%20Structures.md#5-reads-retention-and-recovery) | Define possible preview issuance and worker activity intervals, valid ties and legacy coverage. Reference these from [20 §6](../design/20%20-%20Deployment%20and%20Infrastructure.md#6-recovery-rehearsal). |
| P1 · [I01 §§1, 5](../iterations/01%20-%20Application%20Foundation.md#architectural-impact-assessment) and [27 §4](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md#4-architecture-checks) | Add the missing path and counterexample to each affected case. Include browser startup in ARCH6. Require positive controls and explicit limits for ARCH1–3. Keep ARCH7 linked to executable outcomes. |

Retain the requirements, [system architecture](../design/02%20-%20System%20Architecture.md), [policy authority](../design/08%20-%20Policy%20and%20Authorization%20System.md#4-stop-races-and-failures), [principles](../design/23%20-%20Software%20Architecture%20Principles.md), [owners](../design/24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md#2-responsibility-and-write-ownership), import directions and [acceptance framework](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md). No additional design volume is needed. At the next documentation update link R3 from [status](../../STATUS.md), the [plan](../iterations/00%20-%20Iteration%20Plan.md), [traceability](../iterations/00%20-%20Requirements%20Traceability.md#7-first-two-iterations-and-open-decisions) and the I01 handoff. Their wording still anticipates independent review of remediation 2. Preserve prior reports and identify reviews by date and sequence.

## 5. Alternatives and delivery order

| Choice | Correctness and future fit | Complexity and maintainability | Regression, migration and effort |
| --- | --- | --- | --- |
| A · Patch each reported example | Can pass the six examples. Future read paths can still sample independent time or reintroduce a catalog dependency. | Lowest initial change. More exceptions to remember across owners. | Low initial effort, high recurrence risk. A changed history view still needs migration. |
| **B · Focused refactor** | One retained session observation path, an independent control strip and two explicit history relationships. Reusable by I02. | Removes duplicate authority decisions and a UI dependency. Adds one small query. | Moderate effort. High consequence, bounded change. Preserve existing callers and stage one view migration. |
| C · Redesign control and persistence | Service separation or event sourcing would still require the same decision rules and browser work. No demonstrated need for independent scaling. | Adds failure boundaries, replay semantics and operational responsibilities. | Highest effort and regression exposure. Requires wider data conversion and independent validation of the new baseline. |

**Choose B.** Keep PostgreSQL `READ COMMITTED` and short locks. Preserve [book preparation before the session lock](../../backend/src/ami/bootstrap/runtime.py#L83) and leave Portfolio’s fixture arithmetic, grants and paper-only scope unchanged. Stronger isolation cannot supply a missing UI control or evidence relationship. The history view is on the direct control path. Measure its cost with representative history before introducing a cache or additional projection.

### Repair in independently verifiable steps

Before coding, copy the agreed changes into the [existing impact assessment](../iterations/01%20-%20Application%20Foundation.md#architectural-impact-assessment), including the decision point, failure outcome and test for each. Keep the fixture boundary and all four owners. No real account or external action is involved.

1. **Time · H1 · T02/T06.** Start with a failing case and its allowed counterpart. Cover health and control responses, preview, command denial and session expiry. Use just before, equality and just after each deadline, followed by a rewind. Retain [blocked read and command tests](../../backend/tests/test_integration.py#L439). Check durable session state, generation, receipt and audit after rejection. Include overlapping reads returned in reverse order.
2. **Availability · H2 · T05.** With the catalog still blocked, load a fresh authenticated page and reload an existing one. Activate Stop with the keyboard, observe the acknowledgement and confirm the stored generation before releasing the barrier. Cover web-only mode, an invalid session, unavailable storage and a lost reply. Retain both logout orderings. Keep Stop usable inside the release dialog. Preserve the [v1 baseline](../../backend/tests/test_integration.py#L1130) and extend the [explicit route inventory](../../backend/tests/test_integration.py#L1217) separately.
3. **Recovery · H3/M1 · T06/T08.** Exercise inconsistent and valid histories through each actual consumer. Require unknown control status, denied release, withheld worker and failed restore on impossible control history. For worker-only damage, require a failed drill. Include tied timestamps, multiple sessions, repeated Stop, valid retries, interval endpoints, gaps and inherited activity.
4. **Regression and guidance · M2/L1 · ARCH1–3, T05/T07.** Require paired enforcement examples to behave correctly and the walkthrough to agree with both heartbeat histories. Keep previous coverage intact.

**Migration and reversal.** Plan revision 004. Operations owns the revised view and schema marker. Policy reviews the control rules. Identity invalidates transient sessions with their previews. Preserve 001–003. [Staging](../../backend/src/ami/bootstrap/main.py#L54) currently accepts revisions 1 and 2. Extend it to 3, update [migration](../../backend/src/ami/bootstrap/migrate.py#L25), version checks and grants, and rehearse empty installation plus populated upgrades from all supported revisions on isolated stopped copies. Preserve owner, books, exact balances, control generation, receipts, audit and worker evidence. Compare against independently retained evidence for freshness. Keep the source offline and unchanged. Reject inconsistent candidates. Once newer activity exists, preserve it and repair forward. Never downgrade over it or reseed to clear uncertainty.

### Verification proportional to the risk

Use the transition table as an independent test oracle. Enumerate short sequences with pytest and check properties after each step, including one effect per command and no release from a superseded review. Keep expected outcomes independent of production helpers. Use real PostgreSQL barriers for competing operations in both orders and fault injection at commit and response boundaries. A timeout detects failure. A sleep cannot prove the ordering.

Use a few deliberate code changes in mutation tests in a disposable copy to check that missing deadline, generation or interval conditions fail the suite. Defer a mutation pipeline and formal model checker. Reconsider bounded model checking if sender and Stop orderings in I12 become hard to enumerate. [Hypothesis stateful tests](https://hypothesis.readthedocs.io/en/latest/stateful.html) can generate longer action sequences when hand-written cases become unwieldy. Trial [Import Linter’s contracts](https://import-linter.readthedocs.io/en/stable/contract_types/) only if they replace custom graph logic and pass the same positive and negative examples. Keep AMI-specific SQL and runtime checks separate. Neither dependency is needed to start.

### Exit and later iterations

- **Local evidence.** Show the original failure and a different entry point or ordering for every finding. Preserve the [103 required cases](../../backend/tests/required.txt) and add the new regressions. Run Fast, Integration, Browser and All with zero missing, skipped or failed mandatory cases and verified shutdown. Retain the [three consecutive All runs across both shells](../iterations/01%20-%20Application%20Foundation.md#second-remediation--pre-implementation-assessment--26-december-2026) as a stability check. R3 independently recorded [one successful All run](01%20-%20Application%20Foundation%20Review%201.md#verification-record).
- **Independent decision.** Have a fresh reviewer verify the same identified build, including alternate paths, storage effects, upgrades and restore. Require T01–T09 and applicable ARCH1–7 to pass. Then complete the [isolated owner checks](01%20-%20Application%20Foundation%20Review%202.md#6-limits-owner-acceptance-and-i02-readiness), including physical shutdown, second-machine isolation and independent restore comparison. Record any outstanding limits, the reviewed checkpoint and the owner’s decision before closing M0.
- **Later work.** In [I02](../iterations/02%20-%20Kraken%20Integration.md#refresh-sequence), stage reads outside locks and check scope, claimant, expiry, claim generation and expected revision at publication. Reject a replaced worker before and after its successor publishes. Keep Stop independent of refresh. In I06–I10 parallel agents receive versioned inputs and submit proposals under one project allowance. In I11–I12 revalidate authority, serialize competing funding and dispatch decisions, and reconcile uncertain sends and late fills once. [Design 26](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md#3-stop-and-transmission-ordering) owns sender ordering. None of those future mechanisms belongs in this repair.
