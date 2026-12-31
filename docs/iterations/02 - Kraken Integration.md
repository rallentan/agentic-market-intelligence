# I02 · Kraken integration

**Implementation specification 0.8 · 30 December 2026** · [Owner acceptance](../reviews/02%20-%20Kraken%20Integration%20Owner%20Acceptance.md) · [Plan](00%20-%20Iteration%20Plan.md) · [Standards](00%20-%20Development%20Standards.md) · [Prerequisite · I01](01%20-%20Application%20Foundation.md)

**Owner outcome.** Open an observation view, see what Kraken reports, distinguish cash from commitments and identify which products or time periods need more evidence. If a refresh fails, the owner can still see the last verified state, its age and the cause of the gap.

I02 contributes to M1. It begins PF-01–PF-03, PF-06, PF-07, MD-08, AU-04, RK-05, UX-01, UX-03 and OP-01–OP-03. Use [Kraken integration](../design/10%20-%20Kraken%20Integration.md) for product boundaries, [portfolio management](../design/06%20-%20Investment%20and%20Portfolio%20Management.md) for accounting, [storage](../design/11%20-%20Database%20and%20Data%20Structures.md) for atomic updates, [security](../design/15%20-%20Security%20and%20Credential%20Management.md) for credentials and [acceptance](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md) for system-level evidence.

## 1. Scope and prerequisites

[M0 owner decision](../reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) permits synthetic fixtures and public market data. Begin with the reviewed I01 checkpoint `cbd8f68` and its authenticated context, Stop controls, worker, injected clock and isolated fixtures. Preserve the [backlog](../Backlog.md) restrictions on persistent deployment, real data and live operations.

**Current scope.** Use a synthetic observation book alongside the two paper books. Exercise account reads, permissions, statements and errors through injected inputs. Keep the mandatory suite offline with recorded public responses. Any separate public check needs verified rights, no cost and an isolated public-only path. Keep paid sources disabled until shared spending controls and authorization exist.

**Blocked scope.** Keep I02-T10 blocked until B01–B03 are resolved, D4 rights are verified and the owner authorizes the check. Do not provision private keys or import real statements. The private connection instructions below describe the later observation profile. Only its worker may resolve a configured read credential. Keep its storage and configuration separate from fixtures.

| Include now | Later work |
| --- | --- |
| On-demand spot REST discovery and account reads, bounded activity history, manual refresh and startup recovery | Continuous private streams, extended market history, trading strategies and order submission |
| Dated statement import for holdings and commitments, including conventional technology stocks and ETFs | Automated brokerage access where separately verified. No automatic substitution of tokenized products. |
| Stable IDs, quantities, source times, raw-unit precision, holds, fees, liability visibility and unknown-basis flags | I03 valuation and exposure, I04 prices and indicators, I05 drawdown, I18 tax schedules |
| Product coverage, server-side permission checks, last verified snapshot and explanations for discrepancies | Authority to place, validate, edit or cancel an order, move money, stake assets or change broker settings is excluded from this adapter. |

The existing account is already invested. Never seed a real book from the estimated $12,000 or from a paper opening balance. On first connection a limited, reconciled history can support a current snapshot. Show the verified interval and older gaps. Do not force a full tax history import before displaying current holdings.

### Architectural impact assessment

**Initial assessment · B · Integrative · Medium regression risk for the fixture path.** I02 connects a new source to an existing portfolio reader. A release that includes real observation capability requires high-risk review of credential handling and access enforcement. A change to session authority, stop semantics or the meaning of settled cash would require a new foundational assessment. Follow the [ownership map](../design/24%20-%20Domain%20Model%20and%20Bounded%20Contexts.md), [module interfaces](../design/25%20-%20Module%20Dependencies%20and%20Interfaces.md) and [commit boundaries](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md).

| Field | Expected impact |
| --- | --- |
| New modules | Introduce `market_data` for product identity and verified capabilities. Kraken reads and the statement parser are portfolio intake adapters. Keep the source-specific transport outside the domain. |
| Modified modules | Extend `portfolio` with scoped observations and reconciliation, `operations` with refresh job handling, and bootstrap, workflows and the dashboard with the new observation paths. Use I01's authorized context to select a permitted book. |
| Expected unaffected behavior | I01 authentication, session expiry, book isolation, manual stop and release semantics, and both fixture snapshots. Stop remains usable during a stalled read. |
| New interfaces | Product discovery and capability lookup, `AccountObservationReader`, statement preview and confirmation, and explicit refresh and status operations. Unknown access blocks the affected read. Interrupted publication leaves the verified revision intact. |
| Changed interfaces | Extend the snapshot view with coverage, commitments and acquisition gaps. Keep I01 response semantics for paper books. A query never triggers a private read. Preserve unknown values and test the prior client. |
| Database migrations | Market data owns product IDs, aliases and capabilities. Portfolio owns staged pages, private checkpoints, observed commitments, source aliases, imports, revisions and gaps. Operations owns refresh leases and receipts. Upgrade an I01 copy and verify both books and the control generation. |
| Dependencies | Permit `portfolio` application code to use `market_data.public`. Bind the recorded read adapter and normalized statement parser in bootstrap. Record and lock any additional dependencies after reviewing the actual need. |
| External effects | Recorded transport only in fixtures. In the separately configured observation profile, use authorized, verified no-cost reads only until spending controls exist. No trading, transfers or notification delivery. |
| Concurrent operations | A replaced worker cannot publish. Validate the current claim under lock before a conditional update of the expected book revision. Reject stale candidates without changing verified balances. Test both takeover orders in I02-T09 under [design 28](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md#6-required-evidence-for-a-changed-workflow). |
| Regression suite | Include the automated coverage of all nine I01 cases in the single handoff run alongside [architecture checks](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md). Exercise I02-T01–T09 with recorded responses. Track the separately authorized I02-T10 independently. |
| Rollback | Disable new refreshes, quiesce workers and remove access to the read credential. Keep published revisions, pending work, checkpoints, control state and audit. Test I01 fixtures in their isolated profile. Run an older build on observation storage only after compatibility is proven. Otherwise keep that profile offline pending repair. |

### I01 compatibility and recovery

These constraints come from the I01 checkpoint. Change the observation path without relaxing the paper guarantees. Map every new table to an owner and test grants on a fresh installation and an isolated upgrade from migration 005.

| Existing constraint | I02 decision | Evidence |
| --- | --- | --- |
| [Paper schema](../../backend/migrations/001_foundation.sql) keys snapshot by book. The [reader](../../backend/src/ami/modules/portfolio/public.py) assumes known cash, debt and commitments. | Retain paper v1 semantics. Give observations distinct immutable revisions and an explicit current pointer by scope. Use a typed observation result that preserves unknown amounts. Do not coerce an empty first refresh into a funded paper snapshot. | T03, T05 and T06 read old and new boundaries independently. Existing paper clients and saved I01 response examples still pass. |
| [Portfolio verification](../../backend/src/ami/modules/portfolio/infrastructure.py) expects exactly Paper A and B. [Recovery](../../backend/src/ami/bootstrap/recovery.py) checks session audit books against opening identities. | Register permitted synthetic observation identities separately. Keep both paper identities and their exact opening checks. Scope context choices and audit verification to their registered identities. Preserve the original paper default. | T07 and T09 restore after a synthetic import and book switch. Accept registered histories. Reject unknown audit books, an extra unregistered book and damaged paper openings. |
| [Worker verification](../../backend/src/ami/modules/operations/infrastructure.py) expects one opening job. | Preserve the opening job and its heartbeat and lease rules. Track refresh claims separately with explicit type, book and scope. Reject unexpected jobs. A stopped-copy drill must never execute work. | T05 and T09 verify an interrupted refresh in a cold copy, recover once on isolated restart and retain the I01 obsolete-lease rejection. |

### Contention and failure evidence

Follow [design 28](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md). Use controlled clocks, independent connections and barriers. Keep remote waits outside transactions and never hold a session lock while waiting for a book or worker.

| Invariant and competing paths | Decision and order | Failure and check |
| --- | --- | --- |
| Refresh admission versus retry, switch or Stop | Resolve book dependencies first. Bind a unique scoped command and coalesce matching work. Recheck session and context after waits before committing admission. | T09 pauses admission while Stop commits. A stale request creates no work. An already admitted job stays bound to its original book. |
| Refresh takeover versus publication | Serialize publication on the book guard, then claim, then scoped revision. Recheck capability, unexpired claim generation and base revision under lock. A takeover never takes these locks in reverse. | T05 interrupts either side of a page commit. T09 replaces a paused claimant. Reject both stale completion orders and preserve the last verified state. |
| Statement confirmation versus another import or refresh | Use the same book guard before the preview and revision. Recheck owner context, expiry and base before consuming the preview. Commit receipt and import together. | T07 races confirmation against a competing publication in both orders. Reject stale consent. An identical authorized retry returns the original receipt without another posting. |

### Actual impact · 30 December 2026

The following initial candidate was superseded by [Remediation 01](#remediation-01-implementation).

**B · Integrative, medium fixture risk.** One modular monolith, one PostgreSQL deployment and the existing web and worker entry points. No dependency or toolchain changes. The only new direct peer import is Portfolio application → Market data public catalogue. [Workflows](../../backend/src/ami/workflows.py) compose Portfolio and Operations contracts. Bootstrap binds an in-memory recording, database adapters, request guards and worker transactions. No financial posting, control authority or real credential handling was added.

- [Migration 006 and ownership](../design/11%20-%20Database%20and%20Data%20Structures.md#i02-fixture-storage) preserve paper opening identity and the v1 reader. A request header opts the dashboard into the observation choice. The default paper context remains compatible with the saved caller. The account panel has its own polling, feedback and confirmation state.
- [Refresh processing](../../backend/src/ami/bootstrap/refresh.py) takes a generation-specific claim, stages each recorded feed with its cursor, then publishes only after comparison. API mutations lock the observation head and outstanding work before final session validation. The refresh outcome, new revision and head commit together. A failed worker cannot update the replacement claim. Recover using a stopped copy and the revision 006 build. To withhold intake, run web-only and avoid issuing new work. Keep any incompatible database offline. Do not downgrade in place.
- **Fixture limits.** All product IDs, rights, provider responses and fees are examples. No real HTTP adapter, account credentials, arbitrary broker files, real cost, network timing or external entitlement checks. The recorded rate scenario tracks bounded delays without sleeping. Publication supports one fixed spot history and a distinct dated statement per scope. Ambiguous changes require review. A holdings statement establishes no availability. Exposure and gains belong to I03.
- **Initial evidence.** See [Review 01](../reviews/02%20-%20Kraken%20Integration%20Review%201.md) for results and exceptions. The walkthrough in the [runbook](../../README.md#replay-the-i02-account-example) still requires owner observation.

### Remediation 01 · pre-implementation assessment · 30 December 2026

[Review 01](../reviews/02%20-%20Kraken%20Integration%20Review%201.md) failed the 63-input A0652510 candidate. **B · Integrative, high regression risk.** New recorded evidence and product fields are additive. Connecting intake, continuation, confirmation and recovery is integrative. Emergency Stop progress, the meaning of money and the shared session and control protocols are foundational guarantees to preserve. Changing any of those guarantees requires reassessment. Keep the current owners, sole Portfolio → Market Data public edge, one worker, one database and current tools. No changes to the I01 caller contract or real access.

| Root cause and owners | Planned decision, competing operations and failure | Regression evidence |
| --- | --- | --- |
| 01, 02, 11 · Dashboard and Portfolio accept different time formats. Account work waits inside Identity's guard. | Validate one offset-bearing date format. Isolate source rendering. Use the existing revision poll and deadline observations. Resolve account work tentatively under head → active job before the final session lock. Recheck session, context, base and deadline before commit. Roll back stale work and preserve observed invalidation. | Delayed preview, changed revision and invalid stored date in Chrome. Stop must commit while confirmation waits. Switch, strict expiry, duplicate and valid adjacent confirmation. |
| 03–07, 12 · Recording outputs, product terms and financial decisions are mixed. | Market Data owns typed product terms. Normalize the small recorded response envelope at the adapter. Pin verified scope and fixed query before staging. Portfolio reconciles identities, cash, native units, holds, charges and provenance once. Under head → current claim → catalogue check current terms and base before atomic publication. Keep all provider reads outside writes. | Contradictory and fractional variants, changed source across claims and at publication, malformed time, denied products, multiple orders and provider errors. Preserve the prior revision on failure. |
| 08–10 · Cursor sort, unbound resume and structural-only recovery omit essential evidence. | Operations uses the existing head and active-job uniqueness to bind continuations to one paused job. Portfolio follows opaque links under the current generation with bounded restart. Use the same deterministic replay on a read-only copy. Reject ambiguous chains or inconsistent receipts and economics. | Two waiting resumes, takeover, cursor expiry, unordered links, damaged and intact stopped copies, fresh and staged upgrades. |
| 13–14 · Handoff safeguards | Extend the existing case linkage and match checkout bytes without revising the I01 checkpoint. | Compare mandatory inventory, checkout attributes, protected cases and final fingerprints. |

**Storage and reversal.** 006 was used on disposable installations. No persistent adoption is documented. Do not inspect the owner's installation. Preserve 006, add a versioned migration with the owner map and refuse unverifiable earlier spot evidence on the staged copy. Preserve the original, all receipts, paper openings, control and worker history. Keep uncertain copies stopped for forward repair, without downgrade or reseeding. Reuse Review 01's direct reproductions. Run focused checks and one successful final All. Keep M0 exceptions, T10 and M1 unchanged.

### Remediation 01 implementation

**B · Integrative, high risk, as assessed.** The [remediation record](../reviews/02%20-%20Kraken%20Integration%20Remediation%201.md) maps all findings and commands. The modular monolith, owners, dependency graph, processes, I01 paper contract and control authority remain unchanged. [007](../design/11%20-%20Database%20and%20Data%20Structures.md#i02-fixture-storage) adds one worker-only input table, product and gap fields, a protected product read and a restart discriminator. Use stopped disposable copies and matching binaries. Refuse incompatible 006 spot evidence and preserve it for forward repair. Withhold the worker and new intake to isolate a fault.

- **Consent.** Authorize the request, release the short session guard and resolve account work under the head. The import, revision and receipt are tentative until the same authenticated session, CSRF, book, version and exclusive deadline pass the final check. Stop can commit while account reads or writes wait. Denial rolls back the tentative change. A consumed command ID with identical authorized terms returns its existing result.
- **Source and comparison.** The [recorded adapter](../../backend/src/ami/modules/portfolio/infrastructure.py) maps closed reads to synthetic requests and validates error envelopes. [Market Data](../../backend/src/ami/modules/market_data/public.py) supplies product and account terms. [Portfolio](../../backend/src/ami/modules/portfolio/application.py) consumes normalized evidence and follows each feed's links. For this recording a changed closing observation or changed query requires a fresh comparison. No automatic moving window or live call. A missing order, financing detail or ambiguous movement keeps the prior dated revision. Job diagnostics can identify the affected order, asset, amount and status.
- **Serialization.** Admission and equivalent resumes use head → pending job → final session. Staging locks the current claim before the page write. Publication uses head → claim → shared product row and checks base, claimant, lease, generation and terms. Another claim cannot publish from a stale generation. Failed comparisons never advance the head. [Recovery](../../backend/src/ami/bootstrap/recovery.py) uses the same page walk and financial comparison on retained inputs.
- **Historical verification.** The 195 cases passed on the Remediation 01 candidate. [Review 02](../reviews/02%20-%20Kraken%20Integration%20Review%202.md) then found the four remaining blockers below.

### Remediation 02 · pre-implementation assessment · 30 December 2026

[Review 02](../reviews/02%20-%20Kraken%20Integration%20Review%202.md) found four partial corrections on 04B8BB98. **B · Integrative, high regression risk.** Preserve the ten resolved findings, paper v1, Stop, public module graph, schema 007, grants and existing session and claim protocols. No new process, lock or financial authority.

- **T07/T09, ARCH6.** Identity and account bootstrap must retain the effects of tentative confirmation times through the final guarded decision. Keep head → tentative work → session order. Roll back invalid imports and receipts together. Exercise reversal at expiry, valid adjacent consent, retries and Stop during a wait.
- **T01–T06/T08, ARCH4.** Validate permission lists in the recording adapter before dependent reads. Portfolio compares typed decimal balances, matches known principal by native order and validates normalized inputs for both publication and recovery. Preserve the previous revision on contradiction. Exercise partial fulfillment, duplicates, gaps, malformed rights, equivalent scales, damaged bindings and subsequent catalogue restrictions.
- **T05/T07, ARCH3/6.** Check Operations confirmation receipts against Portfolio previews and revisions in both recovery and authorized replay, including no-change outcomes. Preserve legitimate historical results after the head advances. Exercise intact, corrupted and restored evidence.

Run focused checks then one final All. On uncertainty withhold intake and the worker, keep the original and evidence offline for forward repair and preserve control history. No downgrade or reseed. M0 restrictions and blocked T10 continue.

### Remediation 02 implementation

**B · Integrative, high regression risk, as assessed.** Codex implemented and self-reviewed the [four corrections](../reviews/02%20-%20Kraken%20Integration%20Remediation%202.md). Existing module owners, public peer direction, worker, schema 007, control path and paper v1 remain. Identity's optional merge preserves earlier callers. No migration or change to persistent authority.

- **Confirmation.** Keep the effects of the existing publication and receipt samples through the final session check. For a new publication require issue ≤ publication ≤ receipt ≤ final observation < expiry. On reversal reject consent and preserve Identity's invalidation. Stop remains independent of tentative statement work. Check each receipt against its preview and exact result on command replay and recovery. Duplicate statements must already exist at the preview base. Return that base on an authorized retry even after later publications.
- **Recording.** Require a list of supported permission strings. Compare common cash and unit values at validated decimal precision. The recorded v1 instrument and pair terms apply to historical comparisons. The worker also checks current eligibility before collecting and publishing. A later restriction leaves valid history intact.
- **Orders.** Compare each open USD order with unique principal by native reference. Known purchases give a minimum where earlier activity is missing. For an order already observed, the change in fulfillment must equal new principal over the verified interval. Fees remain separate. A contradiction retains the prior revision and a scoped gap.

**Verification.** Codex self-review. One Windows PowerShell 5.1 `./scripts/Check.ps1 -Suite All` run passed 200 mandatory cases, exit 0, including isolated PostgreSQL cleanup. See [current verification](../../STATUS.md#i02-verification) for candidate identity and limits. No known synthetic blocker remains in self-review. Independent regression verification passed. [Owner acceptance](../reviews/02%20-%20Kraken%20Integration%20Owner%20Acceptance.md) records the successful walkthrough. T10 stays blocked. No real entitlement or independent backup freshness was verified.

## 2. What the owner sees

Add an authenticated **Account sources** panel to the portfolio page. Provide a read-only refresh, a dated statement preview and a discrepancy list. Use a separate observation book for the account. Never apply a refresh to a paper book even if another tab changes the selected view. Imported statements require the owner to confirm the exact account, scope, as-of time and preview version before publication.

```text
AMI   OBSERVATION · Account A                     Trading unavailable
Scope            Source           State                 As of (Central)
Spot balances    Kraken read      Last verified         22 Dec 2026 09:00 CST
Open orders      Kraken read      Last verified         22 Dec 2026 09:00 CST
Ledger history   Kraken read      Refresh interrupted   Through 09:00 CST
Stocks and ETFs  Statement        Dated import          21 Dec 2026 15:00 CST

Refresh incomplete. Showing the previous verified spot snapshot.
Two imported lots lack acquisition costs.                      [Inspect gaps]
```

This is a synthetic screen example. Show each source's mode, product, coverage interval, last attempt, last verified boundary and unresolved reason. Expose a clear empty state before a first successful refresh. A verified empty response, unavailable access and a failed request must look different. Show native quantities and supported cash figures. Leave an unsupported combined valuation unavailable.

## 3. Adapter and permissions

Implement named read methods on a fixed Kraken service origin. Permit only the documented method and path for each registered operation. Some private reads use POST. Enforce the operation allowlist at the transport boundary. Reject arbitrary paths and redirects outside the approved service. Keep private traffic out of the browser and disable request-body logging.

| Read method | Official contract | Result and restriction |
| --- | --- | --- |
| Inspect credential | [GetApiKeyInfo](https://docs.kraken.com/api-reference/account-data/get-api-key-info) | Check the configured identity and returned scope before account ingestion. Retain only an opaque reference, check time, permitted capabilities and outcome. The response can contain sensitive identifiers. |
| Resolve instrument | [Assets](https://docs.kraken.com/api-reference/market-data/get-asset-info) and [AssetPairs](https://docs.kraken.com/api-reference/market-data/get-tradable-asset-pairs) | Store venue asset IDs, aliases, pair, base, quote, increments, status and supported product. A public listing alone cannot verify this account. |
| Observe balances | [Balance](https://docs.kraken.com/api-reference/account-data/get-account-balance) and [BalanceEx](https://docs.kraken.com/api-reference/account-data/get-extended-balance) | Require funds query. Normalize balance, credit, credit used and trading holds without adding the two responses. Preserve the provider's balance scope. |
| Observe open commitments | [OpenOrders](https://docs.kraken.com/api-reference/account-data/get-open-orders) and [OpenPositions](https://docs.kraken.com/api-reference/account-data/get-open-positions) | Require open orders and trades query. Record remaining units, holds and any position exposure. Flag unresolved collateral and financing separately. |
| Resolve prior order | [QueryOrders](https://docs.kraken.com/api-reference/account-data/query-orders-info) | Use verified status-specific query access when available. Retain an unresolved commitment if the terminal outcome cannot be established. |
| Observe fills | [TradesHistory](https://docs.kraken.com/api-reference/account-data/get-trades-history) | Require closed orders and trades query. Request individual fills with `consolidate_taker=false`. Pin that choice across pages and recovery. Keep trade IDs distinct from order IDs. The `ledgers` option is deprecated. Match against the independent ledger feed. |
| Observe movements | [Ledgers](https://docs.kraken.com/api-reference/account-data/get-ledgers-info) | Require ledger query. Match cash and asset movements with existing fills and fee links. |

Use a dedicated read-only key with only the necessary query permissions. Reject an overprivileged key, an unknown permission or a key whose scope cannot be verified. For missing query permissions, disable the dependent feeds and expose the gap. Never infer full account coverage from one successful read. Follow [Kraken key security](https://support.kraken.com/articles/api-key-security), [Spot REST authentication](https://docs.kraken.com/exchange/guides/rest/authentication) and [rate limits](https://support.kraken.com/articles/206548367-what-are-the-api-rate-limits-). Recheck documentation and account scope when implementing or changing the integration.

Serialize authenticated requests for each key. Allocate a strictly increasing nonce per key and preserve the last issued value across process restarts and clock reversals. A retried read has a fresh nonce and the same logical work ID. Enforce one shared rate budget, finite timeouts, bounded retries and provider backoff. Stop retrying a permissions or configuration error. Do not weaken authentication to work around a failure.

**Account capability check.** Distinguish visible holding, eligible account, price coverage and order route. [Kraken Pro onboarding](https://support.kraken.com/articles/unlock-stocks-trading-on-kraken-pro) lists Tennessee. Confirm the specific brokerage account independently. Keep xStocks disabled for the stated US profile under the [xStocks restrictions](https://support.kraken.com/articles/xstocks-faq). An unsupported or ambiguous position remains visible as unresolved. Do not treat an absent derivative, margin, reward or brokerage feed as proof of zero exposure.

## 4. Data and reconciliation contract

Use immutable inputs for each refresh. Extend the I01 records through versioned migrations. Preserve native aliases and decimal strings at the adapter boundary. Keep source evidence and normalized facts distinct.

| Record | Required fields and invariant |
| --- | --- |
| Source capability | Book, product, operation, account alias, credential reference if used, status, evidence, checked time and validity. A prior restriction survives a public symbol refresh. |
| Refresh job | Server-assigned run, command ID, owner, book, context revision, product scope, fixed time bounds, start, state and sanitized reason. Repeating one request returns its existing job. |
| Staged page | Run, feed, fixed query identity, request cursor, returned cursor, normalized rows and received instant. Persist rows and cursor together. |
| Journal event and aliases | Book, account, venue, product, native event type and ID, instrument, signed units, consideration, fee asset, effective and observed times. Link multiple descriptions to one economic event. |
| Commitment | Native order, original and filled units, remaining quantity, hold asset and amount, status, source and last confirmation. Retain unresolved amounts until verified. |
| Verified snapshot | Scope, revision, input IDs, boundary per feed, units, commitments, liabilities, basis coverage and exceptions. Replace the published pointer only after the comparison succeeds. |

### Owner commands

Extend I01’s authenticated API under `/api/v1`. Supply `X-AMI-Observations: fixture` on the context query and switch for the full selector. Use the returned observation book ID and context version in account commands. GETs require `version`. Sources also accepts a historical `revision` for published facts. Job status is current. Refresh and confirmation require a UUID `command_id`. Only `scenario=resume` requires and accepts `resume_id`, the UUID of the interrupted job. Distinct equivalent pending commands receive separate receipts for that same job. An unrelated ID or a new resume after completion is refused. The only selectable recording scenarios are the closed set in [the request model](../../backend/src/ami/bootstrap/account.py). Resolve the book from the authorized session. Require the expected context version on each command. Reject paper targets, changed or expired previews and stale contexts before creating work.

| Operation | Result |
| --- | --- |
| `GET /account/sources` | Capabilities, current coverage, published revision and gaps for the selected account |
| `POST /account/refresh` | Admit authorized work for the selected book and return a job ID. The worker checks recorded scope, permissions and cost before collecting balances. |
| `GET /account/refresh/{id}` | Authorize the original account and report progress, failure reason or verified revision. Never return private request payloads. |
| `POST /account/import-preview` | Validate a bounded statement and display the scope, candidate changes, omissions and errors. No ledger mutation. |
| `POST /account/import-confirm` | Consume a one-use preview and recheck its base revision in the same transaction as the import. An identical command retry returns the original result. |

### Refresh sequence

1. **Admit.** Authorize the current observation book and bind the job to it. Coalesce overlapping refreshes for the same scope. Record claimant, expiry and a claim generation that advances on each takeover. Perform source requests outside database transactions. A stop must remain usable during all reads. An active stop does not prevent reconciliation.
2. **Bound.** Use the previous verified boundary with overlap, or establish a dated starting snapshot and explicit history start. Capture opening balances and orders, record clock precision and freeze query bounds. For a first snapshot, history already reflected in the opening quantities supplies provenance only. For a refresh, apply only unmatched changes since the last verified state. If a closing observation includes later activity, reconcile a follow-up window before publishing. The endpoints do not share a single atomic instant.
3. **Stage.** Read trades and ledgers independently. For their documented cursor mode, set `with_cursor` and follow each feed's `cursor.next` until absent. Ignore `count` as a completion signal. A repeated cursor, provider error in a successful HTTP response, malformed page or interruption leaves the affected feed incomplete. Restart an expired cursor from the same bounded query with deduplication. An interrupted page cannot advance the cursor. Pin the account, product, filters and granularity. Start a new bounded query if any change. A follow-up window gets its own cursors and overlaps the previous window.
4. **Match.** Use native IDs and explicit cross-references. A matching amount and timestamp can suggest a link but cannot establish one. A repeated ID with conflicting economics creates a discrepancy. Stage one proposed posting per economic fill and charge. Publish only at step 6. Activity predating a seeded snapshot explains its history without adding it again.
5. **Compare.** Re-read balances, orders and positions. Account for changes during collection using an overlapping follow-up query when necessary. If concurrent activity, an unavailable liability or an unexplained delta prevents agreement, retain the prior verified boundary and explain the gap. Never advance it simply because pagination finished.
6. **Publish.** In one transaction verify the original scope, current claimant, unexpired lease, claim generation, capabilities and expected book revision. Publish matched changes, audit, job outcome, new snapshot and verified checkpoints together. A competing commit invalidates the stale candidate. A changed account binding or revoked source requires fresh authorization and a new run. A browser book switch cannot redirect admitted work or cause the old response to replace the new view. Expose independent dated statement coverage separately. On restart, recover from persisted state without republishing duplicates.

[Extended Balance](https://docs.kraken.com/api-reference/account-data/get-extended-balance) distinguishes trading availability from holdings. Its reported trade holds cover spot non-margin orders. Preserve any credit and borrowing separately. Verify holds against working commitments without subtracting the same hold twice. For a cash-only balance with no credit or borrowing, compute available cash as balance less reconciled holds once. Do not derive margin availability from this cash-only example. [Balance](https://docs.kraken.com/api-reference/account-data/get-account-balance) already reflects pending withdrawals. Do not count borrowed credit as settled cash. If the available amount is ambiguous, display it as unknown.

### Statement path

**Source times.** Use an actual calendar instant in extended form `YYYY-MM-DDTHH:mm:ss`, optionally followed by one to six fractional digits and always by `Z` or a signed `HH:MM` offset. Compare instants in UTC. Keep the original offset and precision in evidence and the HTML time value. The Central and UTC displays use browser precision. Report a malformed input by line and field. Isolate bad stored data to the sources panel. Preview eligibility ends at the earlier of issuance plus two minutes and session expiry. Discard superseded and late reviews using the observed revision, server times and elapsed request time. Server checks remain authoritative.

Accept a versioned, documented import layout with stable source identifiers and explicit product scope. Map supported broker exports through a preview. Show unmapped columns and excluded rows. Reject ambiguous dates, duplicate conflicting identities, unsupported number formats, missing units or wrong accounts before publication. A malformed row blocks its declared import scope. Present invalid fields and line numbers without echoing confidential content. Preserve permitted normalized evidence and source references. Keep raw documents out of the repository, model prompts and notifications.

Store the statement's effective date separately from the import date. Do not infer a sale from a missing symbol in a partial statement. A newer snapshot for one scope cannot erase another scope. Resolve API and statement overlaps by the verified coverage boundary and [event identity rules](../design/19%20-%20Tax%20and%20Financial%20Reporting.md). Keep unresolved differences visible. Reimporting the same statement is idempotent.

**Holdings example.** The offline API accepts normalized JSON rows using the columns shown below, all as strings. Bind them to `account=synthetic-securities`. Use a single statement S1 or S2, one scope (holdings or commitments) and 1–100 rows. The dashboard supplies S1 internally. Confirmation carries the preview UUID and `confirm=import`. No raw file upload is provided. These are normalized preview rows in AMI's proposed import format. A parser for a particular broker export must map the original columns and verify the account separately. The scope is holdings only. The absence of commitments in this example proves nothing about open orders.

```csv
version,statement_id,source_row,as_of,scope,kind,instrument_id,units,basis_usd
1,S1,1,2026-12-21T15:00:00-06:00,holdings,stock,fixture:protected-share,10,
1,S1,2,2026-12-21T15:00:00-06:00,holdings,etf,fixture:tech-fund,20,
```

Bind the file revision, authenticated book and account, source statement ID, row identity, mapped values, import scope and expiry to the preview. Treat the two blank basis values as unknown. Repeating the same rows cannot add units again. Changed content under the same source identity needs an explicit correction and comparison to the previous revision.

## 5. Implementation work and reference data

| Task | Work | Review evidence |
| --- | --- | --- |
| I02.1 | Pin I01 reader and restore examples. Extend schema, context, product identity, read capabilities and staged jobs using the compatibility table above. | Verify ownership and grants, new install and upgraded I01 copy, mixed-book restore and refusal of unregistered identities. Preserve both fixtures and the control generation. |
| I02.2 | Implement the read operation allowlist, secret reference, rate coordinator and recorded-response transport. | A synthetic overprivileged key stops before balance reads. No permitted request can change venue state. |
| I02.3 | Normalize assets, balances, positions, commitments and dated securities imports. | Statement preview and synthetic spot responses reproduce the opening fixture below. |
| I02.4 | Stage bounded history, resolve aliases, deduplicate fees, compare closing observations and publish immutable revisions. | Interrupt, restart and race two refreshes. Verify prior revision survival, the expected winner and one publication. Export synthetic replay inputs for I03. |
| I02.5 | Add source status, refresh and import preview to the authenticated dashboard. | Inspect holdings by scope and reproduce the interrupted-refresh screen. |
| I02.6 | Rehearse adapter disablement, isolated restart and restore. Use one final All run under the [verification rules](00%20-%20Development%20Standards.md#verification-frequency). | Map observed results to cases, blocked checks, independent review, owner walkthrough and the I03 handoff. |

### Synthetic observation fixture

Install only in an isolated test deployment. This example uses invented assets and venue IDs. Reuse I01 instrument identities for comparison in a new book. No paper balances or permissions are copied. The fixture below supplies an opening balance and subsequent activity.

```json
{
  "fixture": "observed-read-v1",
  "scope": "synthetic-spot",
  "as_of": "2026-12-22T15:00:00Z",
  "cash_usd": "3000.00",
  "held_usd": "200.00",
  "coin_units": "60",
  "fills": [
    {"order": "O2", "id": "T1", "units": "2", "price_usd": "10.00", "fee_usd": "0.04"},
    {"order": "O2", "id": "T2", "units": "3", "price_usd": "10.00", "fee_usd": "0.06"}
  ]
}
```

The opening refresh ends at 15:00 UTC. For the incremental refresh use T1 at 15:01 UTC, T2 at 15:02 UTC and a comparison boundary at 15:05 UTC on the same date. The $200 hold belongs to a different, still-open order O1. No credit or debt exists. O2 completes after the opening instant. Supply synthetic native fee references. Match them using explicit aliases, never price and timestamp alone. Both buys settle in USD for this example. A duplicated T1 and matching fee ledger lines appear in the overlapping window. Serve the last ledger page only after the interrupted-refresh test resumes.

| State | Settled USD | Held USD | Available USD | Coin units |
| --- | ---: | ---: | ---: | ---: |
| Opening verified state | 3,000.00 | 200.00 | 2,800.00 | 60 |
| Interrupted second page, display prior verified state with warning | 3,000.00 | 200.00 | 2,800.00 | 60 |
| Complete comparison after both fills | 2,949.90 | 200.00 | 2,749.90 | 65 |
| Repeated recovery with no new events | 2,949.90 | 200.00 | 2,749.90 | 65 |

The two distinct fills cost $50 principal and $0.10 in fees. The observation fixture has no current market mark. Its order prices must never replace an independent valuation. Separately import 10 shares and 20 ETF units from a dated synthetic statement without acquisition cost. The quantities are known, the two cost bases are unresolved and the scope carries its own timestamp. In a separate negative test, provide an unsupported position and confirm incomplete aggregate coverage.

### Handoff to [I03 · Portfolio management](03%20-%20Portfolio%20Management.md)

Use the [input mapping](03%20-%20Portfolio%20Management.md#i02-input-mapping) for the corrected synthetic contract. Publish `observed-read-v1` with the coin ID `fixture:large-coin`, the distinct O1 hold, T1/T2 fee references, previous and current revision IDs, and feed boundaries. Supply the dated S1 statement separately. Preserve the difference between holdings-only and complete coverage. A synthetic scope may explicitly confirm zero debt and other charges. A missing feed cannot. Carry acquisition references, fee currency, balances, unresolved holds, effective and observed times, and any identified external movements through the public reader. Test these inputs without requesting prices. Supply the separate I03 `debt-v1` quantities and liability inputs without altering the spot example. I03 owns independent valuation marks.

## 6. Acceptance cases and demonstration

| Case | Challenge | Expected evidence | Supports |
| --- | --- | --- | --- |
| I02-T01 | Missing key, excessive permission, unknown permission and valid limited query key | Only permitted reads run. Scope errors remain explicit. No key data appears in logs or UI. | PF-02, AU-04, OP-01 |
| I02-T02 | Share, ETF, similarly named token and a restricted product | Four distinct identities. No automatic substitution. Account and route checks remain separate. | PF-02, PF-03 |
| I02-T03 | Opening observation with an existing hold and an earlier historical purchase | $3,000 cash, $2,800 available, 60 units. No second debit or repeated acquisition. | PF-01, PF-07 |
| I02-T04 | T1 repeats, T2 shares its order ID and fees also appear in ledger responses | Two fills and two economic fees totaling $0.10. Final verified cash $2,949.90 and 65 units. | PF-01, UX-03 |
| I02-T05 | Interrupt the second ledger page after trades finish. Restart twice. | Prior snapshot remains labeled. Publication occurs once after successful comparison. Neither restart changes final amounts. | PF-06, OP-01 |
| I02-T06 | Return a conflicting alias, unknown liability or vanished open order without final evidence | Show unresolved amounts, continuing commitments and coverage gaps. Never imply that funds have been freed. | PF-01, PF-06, UX-03 |
| I02-T07 | Preview the dated statement, change books before confirming, then retry correctly and reimport | Stale preview fails. One accepted import. Both missing bases remain unknown. Statement and Central reporting dates remain distinguishable. | PF-03, PF-07, AU-04, OP-02 |
| I02-T08 | Inject a provider error under HTTP success, rate limit, repeated cursor, malformed number, rotated key and a paid source without spend authority in separate runs. | Retry only eligible reads within bounds. Recheck rotated permissions. Admit no paid call without authorization. Preserve the verified snapshot. | PF-06, OP-01, OP-03 |
| I02-T09 | Race refreshes, switch to paper, activate stop and inspect outbound traffic | No retargeted or duplicated updates. Paper unchanged. Stop recorded independently. Only recorded observation operations. Zero external requests in the fixture profile. | MD-08, RK-05, UX-01 |
| I02-T10 | Separate authorized account check, when available | Compare an independently dated account view by scope. Record differences and verified rights without retaining private payloads. Otherwise mark blocked. | PF-01, PF-02, OP-01 |

**Architecture checks.** In Fast, enforce the permitted dependency direction and keep venue payloads out of public types. In Integration, run I01's saved reader examples against the upgraded schema. Verify $3,000 settled and $2,800 available in I02-T03. Exercise the same adapter contract against recorded success, denied access and interrupted pages. In I02-T09, read a saved snapshot while refresh is paused. Verify zero additional venue requests, an unchanged revision until publication and an independent stop. In Browser, display the original fixture and the new coverage gaps. Run All with the recording transport. Keep real account checks separate.

**Order and recovery checks.** In I02-T05, crash once before committing a page and once after committing it. Resume from the last durable cursor in each run. The snapshot stays at 60 units until both feeds reconcile. In I02-T09, first verify concurrent equivalent requests coalesce. Pause a worker before publication, expire its lease and admit a replacement. In one run resume the old worker before the replacement publishes, while the expected snapshot revision is still current. In another run resume it after publication. Reject the stale claim in both runs, including when the claimant ID is reused. Only the winning revision is visible. Repeat with a book switch and verify that no account data reaches the other view.

**Owner walkthrough.** Open Account sources in the synthetic environment. Review the USD hold, inspect the statement preview and confirm it. Interrupt the ledger response and identify the last trustworthy timestamp. Resume, verify both fills and repeat the refresh. Switch to I01 paper A and confirm that its $12,000 never changed. Show how an absent credential or unknown product is reported.

- [x] Run I01 regression plus I02-T01 through I02-T09 with synthetic data. Record the [candidate and observed results](../../STATUS.md#i02-verification).
- [x] Record [Independent Review 01](../reviews/02%20-%20Kraken%20Integration%20Review%201.md) and [Remediation 01](../reviews/02%20-%20Kraken%20Integration%20Remediation%201.md).
- [x] Record [Focused Independent Review 02](../reviews/02%20-%20Kraken%20Integration%20Review%202.md) and [Remediation 02](../reviews/02%20-%20Kraken%20Integration%20Remediation%202.md).
- [x] Record independent regression verification, owner walkthrough, decision and reviewed Git revision `f0d2ba91388976a38cef54bc72bcb9c4db5e220a`.
- [x] Record I02-T10 separately. **Blocked under M0.** If blocked, preserve the verified fixture scope and leave private API coverage unverified. After clearance, a separately permitted dated statement can support M1 for its covered scope.
- [x] Check the assembled fixture for excluded operations, disclosure, unauthorized network calls and cross-book effects. Evidence applies only to exercised cases.
- [x] Record actual impact, compatibility and rollback evidence. Investigate any change to I01 session or control behavior before close.
- [x] Give I03 the immutable snapshot, as-of and coverage fields, commitments, liability state, gaps, acquisition evidence and fixture versions. Use the separate [debt-v1 input](../../backend/tests/debt-v1.json).
- [x] Complete the [rolling planning window](00%20-%20Development%20Standards.md#7-rolling-planning-window-checklist). Reconcile I03 with actual inputs, detail I04 and advance the near-term table through I07. Update [traceability](00%20-%20Requirements%20Traceability.md) and `STATUS.md`. Preserve unresolved D1 and D4 decisions.

See the [completed I02 planning checklist](../../STATUS.md#i02-planning-handoff).

[Return to the iteration plan](00%20-%20Iteration%20Plan.md) · [Review integration design](../design/10%20-%20Kraken%20Integration.md)
