# 28 · Concurrency and consistency strategy

**I01 · Revision 3 baseline · 26 December 2026.** [Second remediation assessment](../iterations/01%20-%20Application%20Foundation.md#second-remediation--pre-implementation-assessment--26-december-2026) applies the strategy with PostgreSQL READ COMMITTED. An existing job row orders competing first heartbeats even before a pulse exists. Navigation can keep the existing context row because dependency waits precede its short publication lock. Stop takes no catalog lock. The recovery checks have the limits documented in [Review 03](../reviews/01%20-%20Application%20Foundation%20Review%201.md).

**AMI** · Design draft 0.4 · 29 December 2026 · [Principles](23%20-%20Software%20Architecture%20Principles.md) · [Commit boundaries](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) · [Impact assessment](27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md)

## 1. Default approach

**Run independent analysis concurrently. Serialize conflicting changes at the smallest shared business boundary.** Let agents, source readers and simulations work on immutable, versioned inputs. Return proposals to one authoritative workflow per operation. A result can be valid research even after it becomes too old to authorize an action.

Use the existing modular monolith and PostgreSQL. Multiple processes can invoke a workflow. One owner means one implementation of the rule, with the database enforcing the conflict across callers. Avoid a global command queue, a mutex per module, distributed locks or an event broker unless a measured need justifies revisiting this decision.

[Design 11](11%20-%20Database%20and%20Data%20Structures.md) defines the schema and financial lock order. [Design 26](26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md) defines commit groups and external effects. This document covers their interactions across [module owners](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md). The [focused assessment](../reviews/01%20-%20Application%20Foundation%20Architecture%20Assessment.md) informs the [I01 repair plan](../iterations/01%20-%20Application%20Foundation.md#focused-repair-after-review-03). [Review 02](../reviews/01%20-%20Application%20Foundation%20Review%202.md) records the gaps that prompted [second remediation](../reviews/01%20-%20Application%20Foundation%20Remediation%202.md).

**How to use this strategy.** Choose a mechanism in section 2. Trace possible waits in section 3. Check time, evidence and recovery in sections 4–5. Record the resulting test in the assessment using section 6.

## 2. Choose the simplest sufficient mechanism

| Situation | Default | Conflict outcome |
| --- | --- | --- |
| Dashboard query | Read one immutable revision. Bind book, mode, session and context version. Recheck access and context before returning private results. | Discard stale results on server and client. Leave direct Stop accessible to a valid session. |
| Edit based on a previous view | Conditional update using the expected revision. Require exactly one affected row. | Reject the stale edit. Return current state only to an authorized caller and request a new review. Never silently rebase consent. |
| Repeated command or incoming fact | Scoped unique key plus normalized terms. Save the receipt with the effects. | Return the prior receipt for identical terms and report current state separately. Reject or quarantine contradictory reuse. |
| Several records protect one limit | Lock the common guard row before calculating capacity. Require all writers to use it. Apply constraints and update in one short transaction. | Recalculate from current facts, then accept once or reject. |
| Slow or remote work | Read inputs, leave the transaction, compute, then publish conditionally. For leased work check claimant, lease validity, claim generation, scope and expected revision together at publication. | A replaced worker cannot publish even if it finishes last. Retain diagnostic evidence. |
| Derived metrics, reports and notices | Read committed facts with a per-consumer checkpoint and deduplication. Show source revision and age. | Catch up or rebuild without changing authoritative records or replaying external actions. |

### PostgreSQL isolation

- **`READ COMMITTED`** is the proposed default with the protections above. A series of queries may see different committed revisions. Bind related facts to an explicit revision wherever possible.
- **`REPEATABLE READ`** is an option for a short, read-only view that needs a consistent snapshot across queries and lacks a pinned revision. Recheck access and context against fresh state outside that snapshot.
- **`SERIALIZABLE`** is an option when several writers enforce a condition across rows without a common guard. Identify every participating writer and document how to retry the whole transaction safely. Always recheck authority at the decision point.

See the [PostgreSQL isolation reference](https://www.postgresql.org/docs/current/transaction-iso.html) linked from design 11.

## 3. Protect progress as well as correctness

Check the full wait chain, including connection pools, session bookkeeping, foreign keys, triggers, audit writes and queued work. A consistent lock order helps prevent cycles. It cannot ensure that Stop remains reachable.

| Scope | Contenders | Ordering rule |
| --- | --- | --- |
| Deployment | Stop, release, future sender and authority invalidation | Order transitions by committed control generation. At the final sender serialize the actual nonblocking transmission start with invalidation as in design 26. Never await a response under the gate. |
| Authentication | Sign-out, expiry, clock invalidation and authenticated mutations | Revalidate under a short shared synchronization protocol. If revocation wins, reject subsequent use. If Stop wins, later sign-out cannot undo it. |
| Navigation | Book selection and queries | Use a distinct context version. A stalled selection must not hold the credential or deployment resource required by Stop. |
| Book funding | Reservations, fills, cancellations and reconciliations | Follow design 11 within a book. Lock book control, parent, request, then funding rows in stable asset order. Count uncertain commitments once. |
| Project cost | Analyst rounds across all books | Reserve against one project allowance for the period before paid fan-out. Keep uncertain charges reserved. |
| Job | Scheduler, recovery and replacement workers | For recurring work identify the logical slot. For replaceable workers advance the claim generation on every takeover, even if the worker ID is reused. A lease is permission to attempt work, never order authority. |

**Book switch competing with Stop.** Resolve book eligibility and potentially blocking foreign-key dependencies before taking any short authentication lock needed for final publication. Separate navigation state from authentication state where a single row couples them. Keep the context update and its audit atomic. Revalidate the session, permission and expected context at the final write. Discard stale work. Do not retain an authentication lock while constructing a response or awaiting another book dependency.

For each operation that spans scopes, list the actual resource acquisition order and check it against its competitors. No path may hold a resource while requesting another in the reverse order. In particular, never wait for the dispatch gate while holding a lock its holder needs. When this cannot be shown, split preparation from publication and revalidate. Keep external requests, user input and model inference outside database locks. The final dispatch gate covers the nonblocking start of transmission only. Release it before waiting for a response.

Test Stop while unrelated work is **still blocked**. A longer timeout or a successful retry after the blocker disappears does not establish independence. Bound background concurrency and preserve request and database capacity for direct controls. If the authoritative store itself is unavailable, report unknown and withhold dispatch. Never acknowledge an uncommitted stop.

For a valid session, trace availability from [page load](12%20-%20Dashboard%20and%20User%20Experience.md#4-safety-and-failure-states) to a committed Stop and visible result. Verify the session independently of book loading. Bound concurrent refreshes so a stalled catalog cannot consume all request capacity. Include first render, reload and reconnect with the catalog still unavailable.

## 4. Time, order and evidence

- Use UTC instants for recorded deadlines, Central time for display and schedule interpretation, and a monotonic clock for elapsed waits within a process. Establish order with committed revisions and scoped sequences. A timestamp alone cannot resolve concurrent writes.
- **Separate observed time from deadline protection.** Identity samples UTC under the session guard. For each sample retain its effect on the session’s greatest observed time and any invalidation. The final sample supplies the actual observation for `health.now` and `control.verified_at`. The persisted maximum protects deadlines and detects reversals. Never substitute it for the actual sample. Apply the same authority rules to preview responses. Order observations by guard acquisition and sampling, independently of reply delivery. For Stop, release, identical receipt replay and preview, publish the final successful sample after guarded work. Preserve the original event, issue and expiry instants. The preview may expose its issue instant in an additive response header while preserving the v1 JSON.
- **Check after waits.** Validate access briefly, fetch facts outside the credential lock and revalidate session, applicable context and control generation before publication. Derive both time values from the same final sample. Projections never sample again. Preserve the source timestamp and revision. Calculate worker age as observed UTC minus the stored pulse. With a pulse and no unresolved failure, report Current only for `0 ≤ age < 15 seconds`. A negative age is Delayed. Absence means Waiting and an unresolved failure takes precedence.
- **Enforce exclusive deadlines.** At the point of use, equality means expired. In I01 the session ends eight hours after authentication. A release preview expires at the earliest of session expiry, ten minutes after authentication or two minutes after issue. Recheck after blocking work on commands, including receipt replay. Replay grants no new authority.
- Prefer a committed rejection outcome. Perform final checks before protected writes. Persist invalidation and safe denial evidence, commit, then translate the denial to an HTTP response. If tentative work exists, isolate and roll it back without losing the invalidation. Avoid a second transaction waiting on locks held by its caller. On persistence uncertainty, withhold authorization until verified recovery.
- Never decrease the stored session maximum when UTC moves backward. Once a session expires, a clock reversal cannot restore access. Once a preview expires, only a new review can authorize release. A time before authentication or at or beyond session expiry revokes the session. A backward jump within the valid interval blocks release until fresh authentication and a new preview. Preserve Stop for that still-valid session. No guarantee is claimed for reversals unobserved by the system.
- Expire a displayed review on either its local elapsed deadline or a trusted server observation at or beyond expiry. Discard delayed responses after a context, request or generation change. The server independently enforces the final check. Bound the browser deadline by both request start plus the original issue-to-expiry lifetime and receipt plus the remaining verified lifetime. Use the earlier deadline. This accounts for delivery delays without subtracting processing time twice.
- Verify the latest applicable session context **at the command's audit position**. A matching older context is insufficient. Enforce one consumption per preview, distinct from an identical receipt retry. Permit sequence gaps from aborted transactions. Check [issuance against its prerequisites](11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification). Apply the same history checks at startup, status, release, worker admission and recovery. Document legacy evidence limits. Internal consistency cannot prove backup freshness.

## 5. Recovery and retries

Retry a deadlock or serialization failure only for bounded, idempotent local work. Restart the whole transaction with fresh reads, the original logical identity and renewed checks. Stop at the operation deadline. Surface stale approvals, invalid inputs and permission denials without automatic resubmission.

On an unknown commit result, look up the scoped receipt before repeating work. For a possible venue send, reconcile native evidence first. Never embed transmission in a database retry loop. A late fill remains a fact after Stop. Apply it once with its fee, reservation adjustment, audit and required outbox records. Notification failures cannot reverse it.

During shutdown stop admitting background jobs, bound connection draining, reconcile or mark interrupted work and verify process exit before cleanup. Preserve diagnostics and storage on uncertainty. A web-only startup must not require a worker secret. Verify control history, fixture identities, owner identity and worker chronology on a stopped copy with jobs disabled. Rehearse sign-in separately on an isolated installation so the rehearsal cannot change the evidence under review.

## 6. Required evidence for a changed workflow

Add one short row per affected invariant to the existing iteration impact assessment. Reuse a prior row when the guarantees remain unchanged. No separate design artifact is needed per function.

| Invariant and competing paths | Decision point and lock order | Failure and retry | Deterministic test |
| --- | --- | --- | --- |
| I01 · Stop remains available during selection | Resolve book dependencies before final session validation on switch. Stop takes no book lock and commits generation, receipt and audit together. | Unknown on storage failure. Retain command ID on transport retry. | Pause book lookup and foreign-key validation separately. Verify Stop commits before releasing each barrier. Repeat from a browser reload and confirm the stored generation before unblocking. Race logout in both orders. |
| I01 · Expired authority stays invalid | Recheck after the last blocking wait. Commit the denial before returning it. | No release from a rewound clock | Start at +119 s, wait until +120 s, reject, rewind to +119.5 s and retry. For a private query, pause just before session expiry, resume at expiry and rewind. Repeat on health and control responses. Verify deadlines reported by either endpoint still bind after rewind. Reverse the arrival order of two valid responses. |
| I02 · Only current refresh publishes | Validate the current claim and lease before conditional publication of the expected revision in the same transaction. | Losing worker leaves verified balances unchanged | Pause A and let B take over. Reject A before B publishes, then retry A after B publishes. Verify one revision and unchanged paper books. |
| I12 · One funding limit covers concurrent orders | Lock shared funding before calculating capacity | Reject excess, keep uncertain funds reserved | Submit two requests individually affordable but jointly excessive. Reverse arrival order. Verify balances and unique receipts. |

Before coding, identify the protected state, competing actors, permitted outcomes, lock order, version checks and what must remain available. For defects first reproduce the reported ordering, then test one different ordering or entry point. Use independent PostgreSQL connections, observable barriers and controlled clocks. Use timeouts to detect failure, never sleeps to manufacture the expected ordering.

At close, record the original failure for a defect, durable state after each outcome, effect counts, recovery behavior and untested limits. Include the regression in the mandatory suite. Passing repeated suites cannot substitute for exercising the specific contention path.

[Return to the overview](00%20-%20Project%20Overview.md) · [Development standards](../iterations/00%20-%20Development%20Standards.md) · [Iteration plan](../iterations/00%20-%20Iteration%20Plan.md)
