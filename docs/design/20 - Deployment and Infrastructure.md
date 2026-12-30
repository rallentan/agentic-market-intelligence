# 20 · Deployment and infrastructure

**I01 · Revision 3 baseline · 26 December 2026.** Revision 003 used the [stopped upgrade procedure](../../README.md#data-and-recovery) for revision 1 or 2. Keep the source intact and compare the staged installation with independently retained evidence. On shutdown signal the worker, allow four seconds for web draining, then join the worker and confirm database exit. A failed exit check requires preserving the affected installation offline.

**AMI** · Design draft 0.5 · 29 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Security](15%20-%20Security%20and%20Credential%20Management.md) · [Next · Acceptance](21%20-%20Testing%20and%20Acceptance%20Criteria.md)

The Windows installation lets the owner inspect the existing portfolio and rehearse decisions. The cloud installation must demonstrate continuous monitoring and recovery before any live route can be considered. Moving the database to a server grants no new authority. This design covers OP-01 through OP-05, RK-05, AU-04 and UX-03.

## 1. Runtime layout

Keep the [single application and PostgreSQL design](02%20-%20System%20Architecture.md). Build the React assets with the release and serve them from the FastAPI origin. Start with one web process and one worker on Windows. Keep stop handling in the authenticated control path. Run analyst calls with bounded concurrency outside request handlers, and give risk and reconciliation their own scheduling capacity.

| Component | Windows pilot | Unix-like cloud candidate |
| --- | --- | --- |
| Dashboard and control service | Owner-only loopback HTTPS with a locally trusted certificate. No LAN listener. | Private authenticated entry point over TLS with owner MFA. Restrict administration separately. |
| PostgreSQL | Local service with application roles and a separate migration identity | Private database connection, restricted roles and encrypted off-host backups. No public database listener. |
| Scheduling and research | Database jobs with UTC slots. Hosted models or deterministic test doubles. | Supervised research workers with provider budgets and bounded queues. Distinct service identities for privileged components. |
| Risk and reconciliation | Independent of model completion while PC and services are running | Separate supervised processes with reserved capacity and freshness checks at the dispatch gate |
| Execution | Simulator only. Exclude live submission code paths and credentials from the pilot package. | Simulator in the candidate. A future live sender has a separate identity and remains absent until authorized for its specific route. |
| Notifications | Recording transport for tests. Owner-configured webhook for current operational alerts. | Dedicated outbound worker and a separate availability check that can detect host loss |

A single Unix host is a candidate starting point. Host loss can interrupt monitoring, the dashboard and the sender together. Before selecting a plan, measure CPU, memory, disk growth, database write latency, backup traffic and expected monthly charges during overlapping reviews. Test with provider calls stalled. Include the backup store and independent monitoring in [18's forecast](18%20-%20Operating%20Cost%20Management.md). If the host cannot sustain the controls within the approved budget, retain paper mode and present the shortfall.

For a DigitalOcean Droplet, use the [service setup guide](https://docs.digitalocean.com/products/droplets/getting-started/recommended-droplet-setup/) and inspect [all attached firewall rules](https://docs.digitalocean.com/products/networking/firewalls/how-to/view-rules-for-droplet/). Verify effective host and cloud rules from permitted and unpermitted networks, including IPv6 if enabled. Keep worker, database, diagnostics and development ports private. Route external requests only to approved services. A cloud provider or instance size has not been selected.

## 2. Package and configuration

A release manifest records application revision, locked dependencies, UI build, database migration range, time-zone data version, supported adapters, policy schema and test evidence. Separate deployable artifacts from runtime state.

| State | Location | Replacement rule |
| --- | --- | --- |
| Nonsecret settings | Versioned deployment configuration | Validate deployment ID, allowed environment, network bindings, time zone, endpoints and service identities before starting work. |
| Owner policy, stop generation, approvals and ledger | Authoritative database under [11](11%20-%20Database%20and%20Data%20Structures.md) | Read current versions on start. A new binary, default policy file or older backup cannot silently supersede controls. |
| Credentials | OS credential store on Windows, managed secret references in the cloud | Provision separately per identity and environment. Rotate on migration. Never copy into a release image or report. |
| Run-specific evidence | Book-scoped records and permitted summaries | Keep original timestamps, model versions, audit links and cost records. Apply retention rights to temporary data and recovery copies. |

Reject a mismatch between the permitted deployment scope and the stored book or route. A dashboard selection, model response, environment variable or feature toggle cannot enable live trading. The effective scope is the intersection of the installed capabilities, authenticated service identity, verified account rights and recorded owner authorization. Apply policy and freshness checks to every attempt inside that scope.

## 3. Startup, clock and shutdown

1. **Start restricted.** Bring up storage and the authenticated status and stop path. Withhold dispatch. Check schema compatibility, database writes, clock health, deployment identity, stop generation and active policy. If the database cannot confirm state, display “Stop status unknown” and keep the sender disabled.
2. **Establish ownership.** Exclude prior senders before giving any process access to dispatch. A job lease can allocate a research task. It cannot prove a previous sender has stopped. Keep the owner able to activate a stop while recovery runs.
3. **Reconcile.** Follow [10](10%20-%20Kraken%20Integration.md) from the last verified boundary. Overlap history, match external activity, account for every uncertain attempt and check current cash, inventory, debt and commitments. Rebuild risk coverage and refresh instrument rights. Report unresolved gaps by scope.
4. **Resume selectively.** Enable current observations and eligible paper work. Suppress stale notices, expire outdated requests and schedule fresh reviews. Missing analyst capacity can leave research incomplete while the monitor runs. A restored manual stop remains active until separately released. For a previously activated live route, restart with dispatch disabled. Verify the current activation scope, latest stop and policy versions, exclusive sender ownership and successful reconciliation before admitting fresh work. Recovery cannot grant new permissions or replay a queued order.
5. **Shut down deliberately.** Block new admissions, record the shutdown boundary and classify work as verified unsent, in flight or unresolved. Persist checkpoints and release only proven unused commitments. A forced interruption restarts at step 1. Never cancel an outstanding order solely because a process is stopping.

### Calendar behavior

Use UTC instants for recorded schedule boundaries, monotonic time for in-process waits and America/Chicago for reporting. Apply [design 28](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence) to worker age and authorization. Package or verify an IANA time-zone database on both operating systems. [Python zoneinfo](https://docs.python.org/3/library/zoneinfo.html) describes the fallback to the `tzdata` package on systems without system data. A failed zone lookup blocks affected schedules and reports. Never silently substitute a fixed Central offset.

| Schedule | Unique key within a continuing book and schedule | Recovery rule |
| --- | --- | --- |
| Hourly high-volatility review | Committee and UTC hour | Both repeated local hours can run. Never fabricate a spring hour or execute missed slots on wake. |
| Daily or weekly core review | Committee and applicable local date or week start | Run once per scheduled local period. Propose the first valid instant after a skipped local time and the earlier occurrence of an ambiguous time. Record the resolution. |
| Risk controls | Portfolio version and input event, with timers for staleness and peak expiry | Recalculate on relevant changes and timer expiry. Do not wait for the next scheduled review. |

Preserve the schedule identity and completed slot keys during handover. Record the deployment ID on each claim for auditing. A new host or worker cannot claim an already processed slot under a different deployment ID. Suppress missed or disputed slots and record gaps. Carry over real spending reservations, including unsettled requests, across host and book changes.

Record the clock source, last successful check and observed skew. If ordering or expiry cannot be established, suspend affected time-sensitive actions. Do not extend an approval after a clock correction. On wake, record the coverage gap even when the market did not move.

## 4. Observe failure from outside the failing component

System health shows the last successful cycle and data age for each component. A process heartbeat alone cannot establish usable account data. Include the affected scope, safe actions still available and the evidence needed to clear each incident.

| Signal | Immediate behavior | Recovery evidence |
| --- | --- | --- |
| Host heartbeat absent | An independent monitor can issue a minimal availability warning. The owner checks venue activity independently. | New authenticated heartbeat plus completed reconciliation and visible gap interval |
| Risk worker stalled or quote stale | Block dependent actions directly at the gate even if the last published risk status was normal. | Fresh marks, current policy and recomputed risk state |
| Storage full, audit write failed or sender ownership unclear | Disable dispatch. Retain unresolved amounts. Show confirmed stop state only when verifiable. | Successful durable write, exclusive ownership and reconciled attempt list |
| Model, budget or Discord outage | Keep controls and reconciliation running. Record skipped research or queue notices under [14](14%20-%20Discord%20Integration.md). | Restored service, current eligibility and no replay of stale work |
| Backup failure or excessive recovery gap | Escalate the gap, protect remaining copies and apply the recorded D5 continuity rule. | Verified replacement backup and a restore within the agreed targets |

Measure signal deadlines against predeclared per-service limits in the acceptance manifest. Missing limits prevent production evaluation of that service. The cloud availability check runs outside the AMI host and carries no account data or financial capability. Use only outbound, sanitized Discord delivery for owner alerts. Failure of both paths may leave the owner without a notification. The Windows pilot cannot offer continuous protection when asleep or powered off.

## 5. Backup, migration and rollback

Use a consistent database backup before migrations and retain encrypted copies outside the failure domain of the running database. For the cloud candidate, pair a base backup with continuous write-ahead log archiving. Preserve configuration and application versions separately as described in [PostgreSQL recovery guidance](https://www.postgresql.org/docs/current/continuous-archiving.html). Check compatible backup manifests with [pg_verifybackup](https://www.postgresql.org/docs/current/app-pgverifybackup.html) where applicable. Prove usability by restoring and comparing application records.

Measure the potential data-loss interval from the last verified recoverable point to the incident boundary. Record the actual missing records separately. A quiet period without writes can have zero lost records. Mark uncertain coverage unknown. Measure recovery time from incident onset to a verified, reconciled service with controls available. Record time to first status separately. D5 must specify allowed gaps, recovery time, drill frequency and retention. An acceptable infrastructure gap never excuses missing financial authority or a lost stop. If the latest control state cannot be established, remain restricted.

### Windows to cloud handover

1. Build an isolated cloud candidate with outbound side effects disabled. Verify private access, secret permissions, backups, timestamps and the approved cost forecast using fixtures.
2. Pause scheduling and block new sends on Windows. Keep reconciliation and the stop service available. Drain existing work and record unresolved attempts. Retire the old scheduler and outbound workers, including automatic restarts. Freeze routine writes and capture the verified boundary, book IDs, audit sequence, policy, stop generation, attempts, pending charges and notification states with the final backup.
3. Restore into the isolated target. Use a tested [logical export and import](https://www.postgresql.org/docs/current/backup-dump.html) for the Windows to Unix move. Recreate required roles and grants separately from a single-database dump. Verify roles, extensions, sequence values and timestamps on the target. Keep physical disaster recovery copies for compatible installations. Compare row counts and economic totals by book. Invalidate sessions, previews and unconsumed approvals. Keep historical decisions for audit. Void verified unsent attempts and release only their proven unused reservations. Working or disputed commitments remain active until reconciled. Do not copy OS credential blobs.
4. Keep both installations unable to dispatch. Provision fresh scoped credentials and retire old access. Start the target in observation and reconcile the gap. Before transferring control, serialize the final source checkpoint with stop activation. Close the source to further commands and capture its final control generation and audit sequence. Apply any source changes since the snapshot in order, including any stop. Verify the imported source sequence separately from the target's own new audit events. Never overwrite a stop on either installation. Keep any active stop latched until explicit release on the target. If either side is uncertain, keep dispatch disabled and report the gap. Give a resumed experiment an explicit gap record. Begin a new run if continuity cannot be demonstrated.
5. Verify the direct stop against the target and publish the active control endpoint. Require separate owner release of any active manual stop before resuming paper submissions. Confirm a single scheduler for the transferred books and one application notification sender. Record the cutover time and target deployment ID. Retain a protected rollback copy under the retention policy. Cloud acceptance and live activation remain separate decisions under [21](21%20-%20Testing%20and%20Acceptance%20Criteria.md).

For a failed release, freeze new work and isolate the failed instance. Revert the binary only against a compatible schema. Otherwise restore separately or apply a tested forward repair. Reconcile all activity since the recovery point, including commands and spending. Never restore an old “running” flag over a later stop. If the old host might still transmit, prevent its access and verify exclusion before resumption.

## 6. Recovery rehearsal

### I01 isolated fixture

Record three separate conclusions for each rehearsal. The [data rules](11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification) define the checks for the local fixture.

| Assurance | Evidence and limit |
| --- | --- |
| Structural integrity · required | Required records exist with valid identities, scope, cardinalities and references. Reject missing or conflicting evidence. |
| Semantic consistency · required | Check control transitions, bootstrap order, books, balances, worker activity intervals, outcomes, current lease and completion audit. Reject contradictions in these records. Identify inherited limits. The synthetic job’s diagnostic retry total requires no historical proof. |
| Authenticity and freshness · independent comparison | Compare with evidence retained outside the restore. I01 covers the designated fixture comparison only. An internally consistent copy alone cannot establish origin or exclude a later Stop. |

Report the first two results separately from the external comparison. An unavailable comparison leaves freshness unverified and the owner recovery step open. A mismatch fails the comparison. Keep the candidate isolated and preserve restrictions until resolved. Do not require reconstruction of events the fixture never recorded.

For [revision 004](../../backend/migrations/004_history.sql), rehearse fresh initialization and separate upgrades from stopped revisions 1, 2 and 3. The [staging command](../../README.md#data-and-recovery) accepts all three versions. Preserve the original offline. On a private copy, verify the source version, apply the migration transaction, check the new version and effective grants, and invalidate transient sessions and previews. Keep jobs disabled during verification.

If the shared view changes, use a new versioned migration. Rehearse fresh creation and every supported staged upgrade, including from revision 004. Preserve historical migrations, grants, identities and latest restrictions. Record the actual upgrade paths with the implementation evidence.

Apply [the I01 history checks](11%20-%20Database%20and%20Data%20Structures.md#i01-history-verification). Compare the owner record, deployment, latest stop generation and restriction, both books and exact balances, receipts, audit and worker activity with independently retained evidence. An internally consistent older copy cannot establish freshness. Rehearse sign-in on a separate disposable copy. Reject contradictions, preserve uncertain installations offline and repair forward if a newer history exists. Never reset a restriction to make an upgrade pass.

### Later sender rehearsal

Use the simulated `INT-125` branch with a $125.25 reservation. Interrupt the sender after transmission and before acknowledgement. Record a manual stop, then restore an older copy that predates the stop in an isolated environment. The old copy lacks proof of current authority. In the success branch, supply a verified, continuous control history through the incident boundary from outside the restored snapshot. Treat an incomplete history, including a missing final generation, as the separate uncertainty branch. Keep dispatch disabled, recover the newer control record from verified evidence and reconcile the repeated `F70` event.

Expect one 70-unit fill and one $0.14 fee. Preserve $55.11 until cancellation of the remainder is confirmed. After cancellation show $109.86 delegated cash and a persistent stop. If newer control evidence is unavailable, display uncertainty and permit no dispatch. Also activate a stop between the migration snapshot and handover. Verify zero sends, a retained stop on the target and no repeated paid calls for a slot already completed on Windows. Repeat with a failed notification transport and a stalled analyst. Neither can replay the order or block the direct stop.

[Continue to 21 · Testing and acceptance criteria](21%20-%20Testing%20and%20Acceptance%20Criteria.md)
