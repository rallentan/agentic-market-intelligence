# 11 · Database and data structures

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Kraken](10%20-%20Kraken%20Integration.md) · [Next · Dashboard](12%20-%20Dashboard%20and%20User%20Experience.md)

PostgreSQL stores financial facts, decision evidence, policy versions and durable operational state for the FastAPI application and its workers. React clients receive authorized views through the application. They never write directly to tables. This is a proposed logical schema with illustrative constraints, not an applied migration.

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

Use a common lock order for transactions touching the same objects. Acquire the book control row first, then parent and request rows, then funding rows in asset order. Never hold these locks while waiting for model calls, owner input or network responses.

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

## Acceptance fixtures

- **PF-01, MD-02, MD-08.** Opening two paper runs from one observed snapshot creates isolated books. A fill or loss in one changes neither other book.
- **MD-06, MD-07, UX-03.** Follow `EV-125-01` to `REV-125`, three first-pass assessments, `INT-125`, policy `P7`, the authority record and fill `F70`. A revised fact leaves the original review intact.
- **AU-02, AU-03.** Two simultaneous $100 requests compete for $180. Only one can reserve. An attempt from one book cannot satisfy the foreign key for a different book's fill.
- **RK-05.** Pause after admission but before transmission. Activate stop, then resume the sender. Expect no transmission even after owner release. A fresh attempt needs a new control generation.
- **RK-05, OP-05.** Interrupt processing after transmission begins and before the reply. Restart with the stop active. Recover one execution and fee, no second submission and a notification retry independent of the ledger.
- **PF-07.** The $70 fill at $1 plus a $0.14 fee and canceled remainder reconcile to $109.86 delegated cash, 70 units, no reservation and $11,999.86 portfolio equity at an unchanged mark.

[Continue to 12 · Dashboard and user experience](12%20-%20Dashboard%20and%20User%20Experience.md)
