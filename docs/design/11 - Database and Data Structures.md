# 11 · Database and data structures

**I01 · Revision 3 baseline · 26 December 2026.** [Migration 003](../../backend/migrations/003_consistency.sql) retains the legacy generation boundary. Portfolio supplies a book key check, identity revokes transient sessions and operations owns the evidence view, single consumption index and worker history metadata. Reconcile every session event in sequence and match commands to consecutive receipt generations. Allow unused audit sequence numbers. Carry a direct revision 1 pulse forward as a baseline. Count later restart and gap entries with the pulse in the same transaction.

**AMI** · Design draft 0.6 · 29 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Kraken](10%20-%20Kraken%20Integration.md) · [Next · Dashboard](12%20-%20Dashboard%20and%20User%20Experience.md)

PostgreSQL stores financial facts, decision evidence, policy versions and durable operational state for the FastAPI application and its workers. React clients receive authorized views through the application. They never write directly to tables. This is a proposed logical schema with illustrative constraints, not an applied migration.

### I02 fixture storage

[Migration 006](../../backend/migrations/006_observation.sql) establishes synthetic intake. [Migration 007](../../backend/migrations/007_intake.sql) adds the retained comparison inputs required by [Remediation 01](../reviews/02%20-%20Kraken%20Integration%20Remediation%201.md). The registered observation book has one head revision. Immutable records represent changes to a single scope. To read revision N, use the latest spot evidence and each accepted statement through N. One successful import or changed spot publication advances the head once. Replaying identical data leaves it unchanged.

| Owner | Objects and access |
| --- | --- |
| Market data | `instrument` contains typed fixture IDs, aliases, allowed sources, account eligibility, pricing, routing and versioned spot pair terms. Both runtime roles can read. Only the worker may call `hold_product` to lock the selected row for shared reading through publication. Neither runtime role can edit terms. |
| Portfolio | `observation`, `observed_revision`, `statement_preview`, `staged_page`, `observation_input`. API publishes confirmed statements, worker publishes spot results. Both have insert-only revision access and column-limited head updates. API owns preview intake. Only the worker can insert and read normalized inputs and staged pages. |
| Operations | `refresh`, `account_receipt`, `read_budget`. API admits and resumes work and writes command receipts. Worker owns claim completion, scoped failure details in `refresh.gap`, nonce and rate accounting. Operations maintains `schema_revision` and `control_history` with the existing control checks. Original opening job remains independently verified. |
| Identity | Upgrade revokes transient sessions. Historical session evidence can reference a registered observation identity. |

Portfolio pins one immutable comparison per run before the first page. The foreign key to Operations' refresh supplies the book and base. Normalized evidence includes source revision, account, pair, lot and tick, fixed bounds, granularity, cash, units, order holds and exposure coverage. Each feed starts at the empty cursor. Follow the returned token within that run, feed and restart flag. A null next token ends a chain. After expiry, keep the original prefix and allow one fresh chain on identical bounds. Overlapping evidence must agree. Claim generation fences writes across workers without making page identities depend on a claimant.

The stopped-copy drill uses a read-only transaction. Preserve valid unfinished chains without publishing. Verify revision links, statement receipts and the normalized statement rules. Recompute each completed refresh, including unchanged results, through the [same Portfolio code](../../backend/src/ami/modules/portfolio/application.py) as the worker. Match all derived facts with the stored version. A failed attempt's diagnostic rows do not establish balances. Control history remains independent. The drill checks consistency of retained records. It cannot prove external truth or recover omitted history.

**Transition from 006.** Preserve paper identities, exact balances, deployment, control generations, receipts, audits and compatible statement evidence. The session purge also invalidates old previews. A stopped 006 copy with any spot revision, running, paused or completed refresh, or staging for nonfailed work lacks verifiable binding. Refuse the staged transaction. Keep the source offline and unchanged for forward repair. An unstarted queue entry has no evidence to mix. It must bind before staging. Never downgrade an active database, invent source terms or silently discard an observation.

## 1. Identity and isolation

A **book** is one accounting boundary for one account alias and mode. The observed account, each paper run and any later live execution ledger use distinct book IDs. The two mandates within a portfolio are attribution labels inside the same book. They do not duplicate wealth.

- Every financial row has `book_id`. Scope primary and foreign keys by book, including requests, policy bindings, reservations, attempts and postings. Derive the active book and mode from authorized server context. Reject mismatched path or payload IDs.
- An experiment opens a new paper book by copying a verified snapshot once and recording provenance. Use an explicit import record for the source-to-target relationship. Carry no authority, jobs, unresolved orders or live credentials across. Represent any opening commitments as labeled simulation inputs.
- Share eligible public instrument metadata and evidence by immutable IDs. Keep account-specific observations and private material bound to the entitled account. Verify rights on both reads and model exports. Keep secret values outside the application database.
- Use internal UUIDs for durable IDs, provider IDs as text and short labels such as `INT-125` for human navigation. Store instants as `timestamptz`, reporting dates as `date` with the applicable zone, and the original provider offset where relevant. Retain clock precision needed to order same-time events.
- Use finite PostgreSQL `numeric` values for money, prices and quantities with explicit currency or asset units. Validate precision and sign per instrument. Reject NaN and infinities. Exchange financial decimals with the browser as strings. Round only at defined settlement, exchange or display boundaries. See [PostgreSQL numeric types](https://www.postgresql.org/docs/current/datatype-numeric.html).

## 2. How the records connect

```mermaid
erDiagram
    BOOK ||--o{ SNAPSHOT : contains
    SNAPSHOT ||--o{ REVIEW : anchors
    REVIEW ||--o{ REVIEW_EVIDENCE : cites
    EVIDENCE ||--o{ REVIEW_EVIDENCE : supports
    REVIEW ||--o{ ASSESSMENT : records
    REVIEW ||--o{ DECISION : concludes
    DECISION |o--o{ INTENT : proposes
    INTENT ||--|{ INTENT_REVISION : versions
    INTENT_REVISION ||--o{ RISK_ASSESSMENT : requires
    INTENT_REVISION ||--o{ AUTHORITY : evaluates
    POLICY_VERSION ||--o{ AUTHORITY : governs
    AUTHORITY ||--o{ RESERVATION : covers
    AUTHORITY ||--o{ ATTEMPT : controls
    ATTEMPT ||--o{ FILL : receives
    FILL ||--o{ POSTING : explains
```

The diagram follows a committee trade. A hold has no intent. An intent has exactly one origin, either a committee decision or an owner instruction prepared through the dashboard. An owner draft can be evaluated before confirmation. Only the confirmed instruction can supply owner authority. A single authority record belongs to one intent revision and one policy version. External account activity may have no AMI attempt. Preserve these origins explicitly without inventing a review, approval or execution.

### Reference, evidence and research

| Relations | Required keys and facts |
| --- | --- |
| `instrument`, `instrument_alias`, `capability` | Product class, underlying, chain or listing, venue symbols, currency, increments and validity interval. Version account-specific route checks independently. |
| `source`, `rights_version`, `evidence` | Dataset, usage flags, native record and revision IDs, instrument, event/public/first-seen/usable times, units, quality, citation and permitted summary. Unique source, dataset, native key and revision within its visibility scope. |
| `feature`, `feature_input` | Instrument, value, definition version, calculation completion, input evidence IDs and lookback. A recalculation keeps earlier versions addressable. |
| `review`, `review_evidence`, `assessment` | Committee, cutoff, snapshot, policy, prompt, roster, method and expiry. Retain failed attempts. Allow one accepted answer per decision key, provider and round. |
| `decision`, `objection`, `outcome` | Result including hold or abstention, rationale, competing views, revisions, horizon, assessment links and forecast scoring. Store hypothetical and realized outcomes separately. |

### Portfolio, policy and execution

| Relations | Required keys and facts |
| --- | --- |
| `book`, `mandate`, `snapshot`, `snapshot_line` | Account alias, mode, source, cutoff, state revision, positions, mark quality, debt, commitments, equity and mandate attribution. Store immutable snapshot lines for each decision. |
| `journal_event`, `posting`, `lot`, `lot_disposal` | Economic origin, native aliases, signed asset quantities, cash, charges, dates, basis and resolution state. Link corrections to originals. Missing lot basis stays null with a reason. |
| `policy_version`, `control_state`, `risk_block` | Confirmed terms, version lineage, actor, active version, deployment-wide master stop and generation, book-level restriction causes and clearance evidence. Preserve manual stop independently of policy rollback. |
| `intent`, `intent_revision`, `risk_assessment` | Parent purpose and origin, size bounds, instrument, proposed children, portfolio and rule versions, horizon, before/after losses, forecast families and validity. |
| `approval_request`, `authority`, `reservation` | Scope, actor or mandate, request status, expiry, confirmed terms, reviewed and rechecked snapshots, reason, reserved asset and remaining amount. No reservation for an unanswered request. |
| `attempt`, `venue_order`, `fill`, `event_alias` | Slice and attempt IDs, internal client ID, venue references, unknown and terminal states, canonical executions, quantities and fees. Multiple observed IDs may identify the same economic event. |

### Operations and accountability

Keep `job` and `lease` records for scheduled work, `feed_page` for staged pages and cursors, `feed_checkpoint` for verified reconciliation boundaries, `cost_event` for actual and estimated spend, and `outbox` for pending notifications. Store conversation and draft IDs separately from approvals. Bind owner previews to the authenticated session, current context version, book, expiry and underlying terms. Check those bindings atomically at confirmation. A book switch increments the context version and invalidates outstanding previews for that session without canceling previously accepted commands. An `audit_event` captures the actor, command, object version, prior state, result, reason, instant and correlation ID. Maintain one immutable sequence of revisions per object. Never rely on chat history as the authority record.

## 3. Example database invariants

The following excerpt shows the identity pattern for order attempts and canonical AMI fills. The full migration must also connect the book, authority, parent, instrument and audit records. The canonical fill key represents a reconciled venue or simulator execution. An external fill belongs in the separate external-event intake path.

```sql
CREATE TABLE dispatch_attempt (
    book_id uuid NOT NULL,
    attempt_id uuid NOT NULL,
    client_ref text NOT NULL,
    authority_id uuid NOT NULL,
    parent_id uuid NOT NULL,
    slice_no integer NOT NULL CHECK (slice_no >= 0),
    state text NOT NULL CHECK (state IN
        ('ready', 'admitted', 'unknown', 'working', 'closed', 'void')),
    created_at timestamptz NOT NULL,
    PRIMARY KEY (book_id, attempt_id),
    UNIQUE (book_id, client_ref)
);

CREATE UNIQUE INDEX one_active_attempt_per_slice
    ON dispatch_attempt (book_id, parent_id, slice_no)
    WHERE state IN ('ready', 'admitted', 'unknown', 'working');

CREATE TABLE matched_fill (
    book_id uuid NOT NULL,
    route_id text NOT NULL,
    execution_key text NOT NULL,
    attempt_id uuid NOT NULL,
    quantity numeric NOT NULL CHECK (quantity > 0 AND quantity < 'Infinity'::numeric),
    price numeric NOT NULL CHECK (price > 0 AND price < 'Infinity'::numeric),
    executed_at timestamptz NOT NULL,
    PRIMARY KEY (book_id, route_id, execution_key),
    FOREIGN KEY (book_id, attempt_id)
        REFERENCES dispatch_attempt (book_id, attempt_id)
);
```

The execution key includes the source's native uniqueness scope. Enforce a separate alias constraint for each native identifier. If an existing key arrives with different economics, quarantine the discrepancy rather than dropping it as a duplicate. Keep the parent and slice identity stable across retries and reauthorization. The [partial unique index](https://www.postgresql.org/docs/current/indexes-partial.html) prevents overlapping attempts even if the authority ID changes. Only use `void` for a verified unsent attempt. Use `closed` for a reconciled terminal result. An unknown attempt stays active. For every new slice, lock the parent and check all prior fills plus outstanding and proposed commitments against its authorized quantity and principal bounds. The index alone cannot enforce those sums.

Use [composite constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) for identity and referential integrity. Totals spanning several rows, such as available capital or aggregate child quantity, require a transactional check. A row constraint cannot validate the whole book.

## 4. Transaction boundaries and concurrency

| Command | Commit together | Failure handling |
| --- | --- | --- |
| Ingest a private event | Durable page or event, native key, association or unresolved record and download cursor. Commit each reconciled economic posting once. Publish a new verified snapshot and checkpoint together only after complete comparison | Replaying a page reuses known keys. An ambiguous event blocks the affected scope. An interrupted page cannot advance the verified boundary. |
| Confirm a request | Lock the current request and policy, verify authenticated owner and expiry, store confirmation and audit result | A repeat returns the prior result. A changed revision is superseded. No funds move on confirmation. |
| Reserve an intent | Recheck risk, policy and stop. Lock the funding rows, assert complete capacity, reserve principal and fees, and create a bounded ready attempt. | Competing workers cannot spend the same funds. An expired lease requires revalidation, never an automatic resend. |
| Admit dispatch | At the dispatch gate verify current control generation and terms, claim one ready attempt as admitted and record the decision | Only the dispatch gate can begin transmission. Admission alone does not prove the attempt was sent. A crash at the send boundary leaves an unresolved result until reconciled. |
| Reconcile execution | Post a new fill and fee once, update lots and reservation, advance ledger version and append audit and outbox records | Duplicate delivery posts nothing twice. Confirmed unused balances are released. Ambiguous amounts remain unavailable. |
| Activate stop | Persist the deployment-wide stop and increment its generation in a short transaction independent of provider calls and the selected book | All older ready work is immediately ineligible. Reconcile outstanding attempts before releasing disputed funds. |

Within one book, acquire the relevant financial locks in a common order. Start with book control, then parent and request rows, then funding rows in asset order. The deployment stop must remain independent of book locks, including indirect waits through a session or foreign key. For operations spanning scopes, apply [design 28, section 3](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#3-protect-progress-as-well-as-correctness). Never hold these locks while waiting for model calls, owner input or network responses.

### Ordering stop and transmission

The [dispatch gate](08%20-%20Policy%20and%20Authorization%20System.md) is the only component allowed to start transmission. Serialize stop activation, authority invalidation and the actual start of each send through one gate for the controlled scope. This ordering must cover every worker. A process-local lock in each worker cannot provide it.

1. Store a ready attempt with the control generation that authorized it. Admission reserves the attempt for the gate. It does not give a worker permission to send later.
2. At the last boundary before transmission, reject stale generations, invalid authority and lost gate ownership. Keep the gate exclusive through the nonblocking start of transmission. A queue handoff that can transmit later requires this same check at the final sender. Release the gate before waiting for any response.
3. If the stop wins, persist the stop and advance its generation before acknowledging success. An admitted but verifiably unsent attempt becomes void. If the send wins, display it as in flight and reconcile it. A restart must never treat an ambiguous admitted attempt as ready.
4. Require exclusive ownership across restarts. If the previous sender cannot be ruled out or control state cannot be verified, disable dispatch. A database lease timeout alone never proves the old sender has stopped.

After a deadlock or serialization failure, retry only a bounded, idempotent database operation with a fresh read. Never repeat a network submission as part of a database retry. See [PostgreSQL locking](https://www.postgresql.org/docs/current/explicit-locking.html) and [transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html).

## 5. Reads, retention and recovery

Index evidence by instrument, usable time and revision. Index decisions by book and cutoff, open requests by book and expiry, and outstanding attempts by book and state. Index the delivery queue by next attempt time. Use stable IDs to break timestamp ties. Dashboard views report the source revision and freshness. The write service rechecks canonical state instead of trusting a view.

Retain permanent decision records and permitted summaries. Do not save raw webpages, credentials or unrestricted prompt dumps. Restrict short-lived vendor material according to [09](09%20-%20Market%20Data%20and%20Research.md). Audit deletion of expiring content while retaining permitted references and any resulting reproduction limitation.

Version migrations. Before a destructive schema change, restore a backup into an isolated database and compare balances, lots, restrictions, open requests and unresolved attempts. Start a restored instance with workers and dispatch disabled. Recheck the account and current stop status before resuming. Never replay historical outbound actions during a restore.

### I01 migration 002 · 24 December 2026

The fixture accepts plain nonnegative USD decimal strings with up to 12 integer digits and two fractional digits. Unit counts must be positive with up to eight fractional digits. PostgreSQL checks the unrounded scale and bounds. Use the exact source terms for replay and restoration, then round only the display projection. These are fixture limits. A later instrument specification needs its own precision decision.

Migration 002 maps session timing to identity, preview issuance to policy, receipt history, audit correlation and restart evidence to operations, and opening IDs and decimal constraints to portfolio. Capture existing book and snapshot IDs in the restricted opening manifest. Compare them with the original records and check every source field against the fixture. Recovery must verify control history and the job, heartbeat and worker audit together. A consistent copy still needs an independent latest-control comparison. Apply changes in one transaction and keep the original offline installation until the isolated upgrade has been verified.

### Verification required after Review 02

[Review 02](../reviews/01%20-%20Application%20Foundation%20Review%202.md) found that migration 002 alone does not establish the following guarantees. For post-migration commands compare the recorded context with the latest applicable event for that session at the command's position in the audit sequence. A prior visit to the same book cannot justify an obsolete version. Reject evidence that two releases consumed one preview. Preserve receipt replay, gaps left by aborted transactions and the documented limits of legacy records.

A restore must also check the owner record, reconcile worker restarts with recorded boundaries and reject reversed gap intervals. Rehearse sign-in on a separate isolated copy after read-only verification. Never invent pre-migration records to meet a later constraint. See [design 28](28%20-%20Concurrency%20and%20Consistency%20Strategy.md) for failure handling.

### I01 history verification

[Review 03](../reviews/01%20-%20Application%20Foundation%20Review%201.md) exposed two histories that passed separate checks even though their events could not have occurred together. Apply the following rules in the [I01 repair plan](../iterations/01%20-%20Application%20Foundation.md#focused-repair-after-review-03). [Revision 004](../../backend/migrations/004_history.sql) replaces the shared view in place and invalidates pending sessions and reviews. The view also rejects a later release in a session with a recorded clock reversal. A reversal alone does not invalidate a Stop. Keep migrations 001–003 unchanged.

**Control history.** Operations owns the shared verification view and schema marker. Policy defines the release rules. Use the same result for startup, status, preview, commands, replay, worker admission and recovery.

**Required after [Review 04](../reviews/01%20-%20Application%20Foundation%20Review%204.md).** Require exactly one bootstrap event for the deployment with the expected actor and reference. Its audit sequence must precede every dependent event, including sign-in and worker verification. Gaps and equal UTC timestamps are valid. Verify this order in the shared control check without reading the book catalog.

1. Establish the immediately preceding stopped generation by receipt generation and audit sequence. For each release with modern evidence, check that the issuing session was open and that the applicable book and context version could already exist when the preview was issued. Retain the latest-context and single-consumption checks above.
2. Require issuance at or after the greatest earlier recorded event time in the issuing session, including the activation when it belongs to that session. Require `issued ≤ release time < expiry` and the [original lifetime bounds](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence). Equal timestamps are valid when sequence order permits. This lower bound applies to release. A valid session can still activate Stop during a clock reversal.
3. Compare generations across sessions using sequence order. Wall time alone cannot order different sessions. A consumed preview has no separate durable issuance sequence. State that limit and honor the legacy generation boundary. Never infer missing issuance events. Contradictory control history yields unknown status, withheld dependent work and a failed restore.

**Worker history.** Operations checks job, pulse and audit agreement against the recorded activity intervals. For each boundary the interval starts at `observed` and ends at the next boundary’s `previous_seen`, or at the last pulse’s `last_seen` for the final interval. Both endpoints count. Reject an inverted interval, an outcome before the first observation on a fresh install, or a recorded success or failure between intervals. For an inherited prefix use only the preserved baseline and known gaps. A gap excludes its interior and permits its recorded endpoints. These checks establish possible activity without requiring a log of every tick. Inconsistent worker evidence fails recovery and leaves direct Stop independent of worker health.

**I01 opening job · owner revision after Review 05.** Enforce the 30-second failure lease across restarts. Allow retry at equality. Check the singleton job, heartbeat, recorded outcomes, lease, completion and matching worker audit. A success after a failure must respect that lease. Never reclaim completed work. Keep basic evidence of activity, including a positive counter after work begins. The historical number of retries is diagnostic. Do not reconstruct it or calculate capacity across intervals. This exception applies only to synthetic opening verification. Financial attempts, reservations, transaction receipts, audit and reconciliation require authoritative evidence.

**Book identity and completeness.** During isolated recovery, match every modern book reference in session audit evidence to a retained opening identity for this deployment. Cross-check those identities against the actual fixture books and snapshots. Respect documented legacy omissions. Keep this join out of Stop and online control verification.

On each read of a known fixture revision, Portfolio checks the returned instrument identities against that revision’s existing fixture definition before publishing verified totals. A count alone misses substitutions. Missing, duplicate or unexpected lines make the affected totals unavailable with a reason. Preserve reliable facts, including cash and known quantities. Distinguish a missing mark from an absent holding. A cash-only revision legitimately has no lines. This read check never schedules another opening job or delays Stop.

## Acceptance fixtures

- **PF-01, MD-02, MD-08.** Opening two paper runs from one observed snapshot creates isolated books. A fill or loss in one changes neither other book.
- **MD-06, MD-07, UX-03.** Follow `EV-125-01` to `REV-125`, three first-pass assessments, `INT-125`, policy `P7`, the authority record and fill `F70`. A revised fact leaves the original review intact.
- **AU-02, AU-03.** Two simultaneous $100 requests compete for $180. Only one can reserve. An attempt from one book cannot satisfy the foreign key for a different book's fill.
- **RK-05.** Pause after admission but before transmission. Activate stop, then resume the sender. Expect no transmission even after owner release. A fresh attempt needs a new control generation.
- **RK-05, OP-05.** Interrupt processing after transmission begins and before the reply. Restart with the stop active. Recover one execution and fee, no second submission and a notification retry independent of the ledger.
- **PF-07.** The $70 fill at $1 plus a $0.14 fee and canceled remainder reconcile to $109.86 delegated cash, 70 units, no reservation and $11,999.86 portfolio equity at an unchanged mark.

[Continue to 12 · Dashboard and user experience](12%20-%20Dashboard%20and%20User%20Experience.md)
