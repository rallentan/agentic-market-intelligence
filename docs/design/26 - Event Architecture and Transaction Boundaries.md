# 26 · Event architecture and transaction boundaries

**I01 · Revision 3 baseline · 26 December 2026.** The final credential check and durable time observation share one outer transaction. Put tentative business writes and audit in a savepoint. A rejection rolls back those writes before committing the security observation. A newly issued session has an additional outer issuance transaction so a failed sign-in publishes nothing. Book navigation prepares the catalog and protects its target before taking the final credential lock. Revalidate the context version at the write.

**AMI** · Design draft 0.4 · 28 December 2026 · [Interfaces](25%20-%20Module%20Dependencies%20and%20Interfaces.md) · [Database](11%20-%20Database%20and%20Data%20Structures.md) · [Next · Governance](27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md)

When a partial fill arrives, AMI must account for the units, fee, remaining commitment and evidence together. A performance chart can catch up afterward. This document defines how to keep those two kinds of work separate across retries, outages and restarts.

## 1. Choose the interaction by consequence

Apply [design 28](28%20-%20Concurrency%20and%20Consistency%20Strategy.md) for isolation, cross-workflow blocking and timing. Section 2 records how the I01 session and control decisions evolved through three reviews.

| Interaction | Use it for | Completion means |
| --- | --- | --- |
| Query | Inspect a book, a decision or a delivery | Return an authorized view with its source version and age. No implicit refresh or approval. |
| Command | Record a stop, confirm a preview, admit a job or reserve funds | Validate the caller and current state. Commit a result or return a reason. An accepted job can still be incomplete. |
| Synchronous check | Evaluate current risk, policy, configuration, authority, funds and order bounds | Use the applicable state at the operation boundary. Missing or outdated required evidence blocks the dependent operation. |
| Local transaction | Commit a coherent change involving one or several owners | All required state, uniqueness checks, audit and applicable durable work references succeed together. |
| External operation | Read a source, call a hosted model, transmit an authorized attempt or deliver a notification | Record the observed result or uncertainty. A database commit cannot establish what happened remotely. |
| Committed event | Inform another component of a fact that already happened | Allow independent, repeatable processing. Event delivery by itself grants no financial authority. |

Use the simplest mechanism that meets the requirement. I01 can perform a direct transaction and expose the audit result. It needs no general event dispatcher. I02 needs durable jobs, staging and verified checkpoints. Add an outbox or consumer checkpoint when a real downstream operation needs recovery.

## 2. Commit boundaries

The coordinating use case owns the transaction lifetime. Bootstrap supplies transaction-bound public operations implemented by each [record owner](24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md). A participant may validate or reject its change. Only the coordinator commits. Distinguish a denied action from an aborted transaction. A denial must leave the protected business state unchanged. If a final check observes expiry or clock reversal, commit the required security invalidation and denial evidence before returning a definitive refusal. An aborted transaction loses every pending change, including any invalidation within it. If persistence cannot be verified, withhold the affected authority until recovery. Never publish a success event from a failed transaction.

| Operation | Commit together | Outside that transaction |
| --- | --- | --- |
| Switch book | Session context version, selected authorized book and audit. Make old previews unusable by version. | Reload authorized display data. Existing work stays bound to its original scope. |
| Activate stop | Deployment restriction, incremented generation, command receipt and audit sequence | Recover a sanitized notification from the committed audit stream. No outbox insert on this path. |
| Release stop | Validate owner, expiry, current context and generation. Consume preview and commit the release, next generation, receipt and audit. | Reassess current restrictions. No queued attempt is revived. |
| Stage private reads | Normalized rows or quarantined evidence, page identity and the corresponding cursor for a complete page | Request another page after commit. Keep an invalid page from advancing the cursor. |
| Publish observations | Check source binding, claimant, unexpired lease, claim generation, capabilities and expected revision. Apply matched activity and post the snapshot, verified checkpoints, job outcome and audit together. | Refresh the view. A new verified revision requires fresh dependent risk checks. |
| Confirm an import | Revalidate and consume the preview. Commit accepted evidence, scoped holdings, new revision, receipt and audit. | Compare future updates against this scope. The import confers no order authority. |
| Confirm a trade | Bound confirmation and audit against the current request, policy, session and terms | Reclassify before reservation. A pending or confirmed request alone reserves no cash. |
| Reserve and prepare | Current checks, parent and slice bounds, one funding reservation, ready attempt and audit | Run final admission and sender checks. No network submission during reservation. |
| Admit attempt | Authority, generation and ownership checks, transition from ready to admitted and audit | Apply the final gate at the sender. A crash after admission requires proof of non-transmission or reconciliation. |
| Reconcile a fill | Canonical fill, economic postings, fee, lots, order progress, remaining reservation, book revision, audit and required outbox records | Compute secondary analytics, create statements and deliver notifications after commit. |
| Admit paid work | Check the project allowance and record one bounded reservation for the complete planned round | Call providers outside locks. Settle each verified charge against that reservation. Keep unresolved amounts reserved. |

Lock only records needed for the operation. Follow [design 11](11%20-%20Database%20and%20Data%20Structures.md) for the book, parent, request and funding order. Keep the deployment stop independent of book locks. Operations spanning a dispatch boundary must use the same exclusive gate as the stop. Do not acquire the gate while holding a lock the gate owner needs. A database retry starts from current state and cannot repeat a previous network send.

### Immediate restrictions and delayed consumers

A committed portfolio, mark or policy change can invalidate the last risk assessment. At every admission and dispatch compare required versions and freshness against current authoritative facts. Withhold dependent work until a valid assessment exists. A slow analytics worker cannot extend yesterday's authority. A confirmed reduction in the drawdown limit must enforce the new restriction immediately. Recompute before permitting further dispatch, even when no committee is running.

### I01 session and control decisions

**First remediation, 24 December 2026.** A short observation transaction records session time before processing. Portfolio queries release the initial lock before projecting and recheck access and context afterward. Policy locks deployment control and consults a read-only history view owned by operations. Deployment transitions commit with their receipts and nonsecret confirmation evidence. Revocation invalidates dependent previews. Use a separate session correlation ID and exclude cookies and their digests from the audit. Migration 002 invalidates outstanding sessions and preserves earlier audit evidence.

**Requirements from Review 02, 26 December 2026.** The initial observation cannot capture expiry during a later wait. Apply the denial rule above at the final check, including before returning private data. A blocked selection must not retain a resource needed to validate Stop. A matching historical context alone cannot prove current authority. Use [design 11](11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification) for the evidence checks and [design 28](28%20-%20Concurrency%20and%20Consistency%20Strategy.md) for the competing operations and tests. On contradictory control evidence report unknown and withhold dependent work.

**Decision after Review 03.** Select the query or command workflow explicitly. On private reads Identity owns the [ordered time observations](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence). Commit the updated session maximum and any invalidation before releasing a private response. Query projections receive the actual final guarded time from the same sample. Keep portfolio I/O outside the credential lock. For Stop and release, lock session then deployment, followed by the applicable preview. Policy checks eligibility and Operations records the outcome. On rejection roll back tentative effects before persisting invalidation. On uncertain commit, withhold confirmation and reconcile by command ID.

## 3. Stop and transmission ordering

The decisive point is the actual start of transmission. In I01 the stop has no sender to race. In I12 use a controllable simulated transport to demonstrate both orders below. Require the same guarantee at the last real sender before any later activation.

```text
Stop wins       ready → admitted → stop committed → stale generation rejected
Send wins       ready → admitted → transmission starts → stop committed → reconcile
Unknown         ready → admitted → sender lost → reconcile before any further attempt
```

Serialize stop activation, authority invalidation and the nonblocking start of transmission across all senders. Check ownership, authority, expiry, policy, risk and the current generation at the final boundary. A queue that can transmit later must enforce the check there. Release the gate before waiting on an external response. If exclusive ownership cannot be demonstrated, keep dispatch disabled.

A stop prevents subsequent transmissions, including emergency submissions. It leaves previously sent orders subject to their actual venue state. Reconcile late fills. Release only verified unused amounts. Handling of resting orders remains D2. Recovery of the rolling drawdown measure cannot release a manual stop.

## 4. Facts, audit and delivery

The durable audit trail records who requested a change, what was checked, the resulting state, instant, object revision, reason and correlation. It is mandatory for controlled changes. A domain event describes an accepted fact for a specified consumer. A delivery record tracks one attempt to communicate it. These have separate identities even when written together.

For recoverable asynchronous work, write the business change and the required outbox entry in the same PostgreSQL transaction. An ordinary outbox write failure rolls back a posting that requires it. Retain the prior reconciliation boundary and retry from durable source evidence. An unavailable Discord endpoint after commit has no effect on that posting.

**Stop exception.** Record the stop and its audit event without waiting for the notification queue. The recovery task in [14](14%20-%20Discord%20Integration.md) derives missing notices from committed stop transitions using the same logical uniqueness key. If the control write itself fails, show unknown status and prevent dispatch. The owner must never see a successful stop based on a queued notification.

### Illustrative internal event

```json
{
  "event_id": "evt-paper-f70-1",
  "event_type": "FillReconciled",
  "schema_version": 1,
  "scope": "book",
  "book_id": "paper-A",
  "mode": "paper",
  "aggregate_id": "INT-125",
  "aggregate_revision": 4,
  "correlation_id": "REV-125",
  "causation_id": "receipt-F70",
  "occurred_at": "2026-12-22T15:06:00Z",
  "recorded_at": "2026-12-22T15:06:02Z",
  "payload": {"fill_ref": "F70", "snapshot_ref": "S2"}
}
```

The labels, revision and times are synthetic. Use scoped durable IDs in implementation. For deployment-scoped facts supply deployment identity and control generation instead of a book. A consumer must have permission to resolve a reference. Never forward an internal envelope to Discord or a model. Render a minimal recipient-specific projection.

| Fact | Producer | Allowed subsequent work |
| --- | --- | --- |
| `StopActivated` | Policy, recorded in the stop audit | Operations derives a notice. The restriction already applies. |
| `SnapshotPublished` | Portfolio | Invalidate cached views and request current risk evaluation. A missing evaluation blocks affected dispatch. |
| `DecisionRecorded` | Agents | Present the evidence and schedule evaluation. A suggestion still needs constraint and authority checks. |
| `FillReconciled` | Execution with committed portfolio effects | Read the exact resulting revision for scoring, reporting or an eligible notice. |
| `ChargeAdjusted` | Costs | Refresh the expense projection and mark affected reports for review. No new provider request. |

The names form a proposed vocabulary. Do not create event classes, subscribers or tables in advance of usage.

## 5. Retry and recovery contract

1. Claim due work under a bounded lease. For local effects, deduplicate by consumer, scope and event ID in the same transaction as the derived update. An event key protects a consumer. Separate native execution and posting constraints protect the ledger.
2. Handle reordering per aggregate. Ignore a verified duplicate. If the same identity has different content, quarantine it. On a version gap, reload the authoritative state or recover missing facts before applying dependent deltas. Never use arrival time to decide which stop or financial revision wins.
3. Keep consumer progress separate from source ingestion. A checkpoint cannot pass an unprocessed required event. A crashed worker may encounter the same item again. Rebuilding a projection may write only the target projection and its progress.
4. Preserve schema version and original evidence. Accept a compatible addition only after contract tests. Isolate unknown or incompatible versions and flag their impact. A correction is a new fact referencing the prior event. Do not edit historical results in place.
5. For external effects, record attempts and uncertain outcomes. Apply bounded notification retries under [14](14%20-%20Discord%20Integration.md), cost reconciliation under [18](18%20-%20Operating%20Cost%20Management.md) and financial reconciliation under [10](10%20-%20Kraken%20Integration.md). A notification timeout can lead to a repeated message. An uncertain order cannot be resent on that basis.

## 6. Failure drills

| Injected failure | Evidence required |
| --- | --- |
| Crash before a staged page commits | Neither rows nor its next cursor survive. Resume safely from the previous page. |
| Crash after a page commits but before publication | The page remains available. No change in the owner-visible verified balance. |
| Lose a stop acknowledgement and retry the same command | Recover one receipt and the latest state independently. The retry cannot overwrite a later release or stop. |
| Outbox insert fails during the ordinary paper fill transaction | No partial debit, fee, lot or completed attempt. Reconcile once on retry. Repeat with an unavailable delivery worker after commit and retain all financial effects. |
| Deliver `F70` twice with different wrapper event IDs | One economic fill and fee, $109.86 settled and $55.11 still committed before confirmed cancellation. No second send. |
| Restore an older copy and replay projections | Unknown or newer control state keeps dispatch restricted. Zero external effects from replay. Historical approvals cannot authorize a new order. |

Run the drills with disposable storage, recording transports and the fixtures in [design 21](21%20-%20Testing%20and%20Acceptance%20Criteria.md). Preserve gate sequence, database revisions and effect counts. A passing projection test cannot establish the sender's ordering guarantee.

[Continue to 27 · Architecture governance and complexity management](27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md)
