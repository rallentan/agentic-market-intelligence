# Iteration 01 — Application Foundation Remediation

24 December 2026 · Codex implementation verification · Windows x64 · Synthetic fixtures only

**M0 remains open.** The [independent review](01%20-%20Application%20Foundation%20Review.md) recorded FAIL. Its disposition and file are unchanged. This record covers four High, nine Medium and three Low findings in the requested order. “Locally resolved” means the identified path was corrected and its regression passed in the implementation environment. Each finding awaits independent reverification. Owner demonstration and selection of a reviewed checkpoint remain open.

The working tree derives from `f815fa6`. That commit alone does not contain the implementation. The 47 nonignored files under `backend`, `frontend` and `scripts` fingerprint as `B5C5520AA79F5C325404C1461AE16319179FF7DB309D3F7EBD72F6874731551D`. Compute SHA-256 over the UTF-8, LF-joined PowerShell `Sort-Object` path order from `git ls-files --cached --others --exclude-standard -- backend frontend scripts`. Each line contains lowercase file SHA-256, two spaces and the slash-separated path, without a terminal LF. Review SHA-256 remains `9A9C4E76E79BA44BF5F4B1A3AE0923517B056E52AF977B9F137760BEFCA3A6E2`.

## 1. Database isolation and operational reliability

### H4 · High · Locally resolved

**Assessment and cause.** Confirmed a separate inherited libpq address could select a different target despite the loopback host. A routing test intercepted the connection call before I/O. The former implementation reached it with ambiguous settings.

**Change.** [Connection.open](../../backend/src/ami/bootstrap/cluster.py) rejects five inherited routing settings and supplies the loopback host and numeric address. It checks effective address, port, role and database. Administrative sessions compare the reported data directory with the staged or isolated directory before privileged changes.

**Evidence and limit.** `test_H4_reject_inherited_routing` rejects each setting including alternate loopback. `test_H4_admin_path` rejects an incorrect directory against real disposable PostgreSQL. The three configured roles connect locally. This verifies destination selection in a trusted local installation. It does not protect against a compromised Windows account.

### M3 · Medium · Locally resolved

**Assessment and cause.** Confirmed the cleanup path could run while a timed-out server still owned files. The earlier three failures establish that 25 seconds was insufficient in those runs. They do not identify a unique cause for the shutdown latency.

**Change.** [Cluster lifecycle](../../backend/src/ami/bootstrap/cluster.py) records pending shutdown before startup, allows 120 seconds for fast stop and checks both controller status and PID absence. Cleanup refuses uncertain trees and preserves diagnostics. Tests create isolated databases from the same clean template and drop them per case. The [drill](../../backend/src/ami/bootstrap/recovery.py) uses the same guarded cleanup. The [runbook](../../README.md#interrupted-initialization-or-shutdown) covers surviving processes and markers.

**Evidence and limit.** `test_M3_uncertain_cluster_preserved` injects a controller failure and a leftover marker. Both preserve the directory and fail the operation. `test_I01_T08_cold_copy` exercises real starts, shutdown and restart. Full runs below include teardown. A real outage beyond the bound still requires operator diagnosis.

### M6 · Medium · Locally resolved

**Assessment and cause.** Confirmed reusable service passwords and a TLS private key were protected only by directory permissions. The web startup unnecessarily opened an administrator connection. No cross-user disclosure was demonstrated.

**Change.** [Secret storage](../../backend/src/ami/bootstrap/secrets_store.py) uses user-scoped DPAPI. The [TLS key](../../backend/src/ami/bootstrap/tls.py) uses encrypted PKCS#8. Only initdb needs a transient password file under the private ACL. [Startup](../../backend/src/ami/bootstrap/main.py) checks the schema with the API role. Explicit setup, migration, drills and tests retain administrative access. A stopped legacy profile upgrades on a private copy with rotated credentials.

**Evidence and limit.** `test_M6_protection_and_runtime_role`, `test_ARCH3_legacy_upgrade`, the TLS launcher and cold-copy tests exercise protected files, role logins, rotation and recovery. Recovery depends on the matching Windows identity and its DPAPI material. Web and worker still share that identity. An interrupted initdb and old backups require sensitive handling.

## 2. Emergency stop, authorization and audit

### H1 · High · Locally resolved

**Assessment and cause.** Reproduced the lock conflict by suspending the repository inside an authenticated GET. A transaction-long session write lock blocked a Stop from the same browser. A delayed network reply alone cannot reproduce it.

**Change.** [HTTP authentication](../../backend/src/ami/bootstrap/api.py) and [transaction setup](../../backend/src/ami/bootstrap/runtime.py) keep the time observation short, read without a long-lived session row lock and revalidate session and book version before returning data. Mutations still lock authority and serialize deployment control.

**Evidence and limit.** In `test_H1_stalled_projection` Stop returns 200 before the projection resumes. Switching books rejects the old result with 409 and logout rejects it with 401. A genuinely unavailable database still yields unknown status.

### H2 · High · Locally resolved

**Assessment and cause.** Confirmed upper deadlines alone allowed an expired row to become valid again after UTC went backwards. There was no preview issue instant. The old DST setup also placed the request before sign-in.

**Change.** [Identity](../../backend/src/ami/modules/identity/infrastructure.py) commits observed expiry or pre-authentication invalidation separately from the protected action. A backward jump inside the session persists a release block while leaving authenticated Stop available. [Policy](../../backend/src/ami/modules/policy/domain.py) checks sign-in, last observation, issue order, session expiry, ten-minute recency and the two-minute preview deadline. A fresh sign-in is required after reversal.

**Evidence and limit.** `test_H2_clock_reversal` and `test_H2_before_login` exercise expiry, rewind, restoration and repeated requests. `test_I01_T05_T07_worker` traverses the repeated Central hour with increasing UTC. The system can detect observed discontinuities only. No external time authority was introduced.

### H3 · High · Locally resolved

**Assessment and cause.** Confirmed deployment equality alone allowed a false clear and a successful worker tick when durable evidence disagreed. The inconsistent rows require injected storage damage in these tests.

**Change.** The operations-owned [control history view](../../backend/migrations/002_remediation.sql) checks revision, bootstrap, deployment, unique contiguous receipt generations, ordered transitions, matching owner events and new confirmation evidence. [Policy](../../backend/src/ami/modules/policy/infrastructure.py) compares this derived state with the actual flag and generation. Startup, worker, commands and recovery share the check. A contradiction withholds work and release. The service reports unknown where the schema is usable. Unsupported revisions fail startup.

**Evidence and limit.** Seven `test_H3_contradiction` variants cover changed flag, removed receipt or events, inconsistent context and wrong revision. Each denies status and release, and prevents job attempts. `test_H3_parallel_identical` verifies one generation and one audit effect. Coherent replacement of the entire history requires independent evidence to detect. There is no automatic control repair.

### M7 · Medium · Locally resolved

**Assessment and cause.** A consumed preview lost the review context. A worker insert could use the owner default. Existing receipts identified the action but lacked the complete authorization basis.

**Change.** [Workflows](../../backend/src/ami/workflows.py) and [operations](../../backend/src/ami/modules/operations/infrastructure.py) retain a non-bearer session UUID, book, context version, sign-in instant and release issue and expiry instants. The command reference links receipt, preview ID, generation and deployment. Migration 002 confines worker inserts to verification events, restricts columns and validates actor and event by role. Preview consumption, control, receipt and audit share one commit.

**Evidence and limit.** `test_M7_evidence` denies worker-originated Stop evidence, forces a release audit failure and successfully retries the same preview. The evidence survives logout. The effective grant and forced-order tests cover both roles and both serializations. Upgrade marks the legacy generation boundary. It cannot reconstruct evidence absent from revision 1.

## 3. Financial precision and recovery integrity

### M1 · Medium · Locally resolved

**Assessment and cause.** The importer compared formatted projections. Sub-cent differences could disappear, and unrestricted numerics admitted special values. The two original portfolios did not demonstrate a display error, although converting all money to binary numbers was unnecessary.

**Change.** [Decimal validation](../../backend/src/ami/modules/portfolio/domain.py) accepts plain decimal strings with at most 12 integer digits, two fractional digits for USD and eight for positive quantities. Database constraints check unrounded numeric bounds and scale. [Fixture comparison](../../backend/src/ami/modules/portfolio/infrastructure.py) uses raw normalized decimals, instrument, kind, source, timestamp and balances. Projection uses a local decimal context. The [dashboard](../../frontend/src/main.tsx) formats whole cents with BigInt. Only the visual allocation percentage uses Number.

**Evidence and limit.** `test_M1_exact_source_and_database` rejects sub-cent replay, excess unit digits, NaN, infinity, invalid signs and overflow. It accepts an equivalent amount and a minimum quantity with a zero mark. T03 and the v1 examples preserve missing marks and cash. These are fixture-specific limits.

### M2 · Medium · Locally resolved

**Assessment and cause.** Equal equity concealed offsetting changes. An audit count could not establish the presence of bootstrap or the consistency of the verification job.

**Change.** Worker and [recovery](../../backend/src/ami/bootstrap/recovery.py) use the same exact opening verifier. A restricted manifest captures original book and snapshot IDs. The drill checks both fixture labels and all source terms, control evidence, the single permitted job and its lease, completion, pulse and verification event.

**Evidence and limit.** `test_M2_exact_worker_and_recovery` rejects nine alterations including offsetting debt and cash, changed quantities at equal value, changed ID and missing bootstrap. The worker reports failure on the altered opening and Stop remains available. T08 compares copies and rejects missing control. The manifest is internal, so the operator must independently verify freshness and the last restriction. Production recovery remains unverified.

## 4. Dashboard safety and usability

### M4 · Medium · Locally resolved

**Assessment and cause.** A delayed review response could reopen obsolete terms. No lifecycle invalidation covered a newer command, failed control poll or elapsed deadline. The server already refused stale confirmations.

**Change.** [Dashboard](../../frontend/src/main.tsx) invalidates pending requests and open reviews on authority changes, commands, cancellation or lost verification. It matches session context, deployment and generation, accounts for request time, closes at expiry and checks again on confirmation. The server independently validates the actual preview.

**Evidence and limit.** `test_M4_M5_L2_chrome` holds a response until a newer Stop succeeds, returns a failed poll and shortens one real preview response to test expiry. The stale dialog stays closed or disappears. The injected UI deadline does not test server time. H2 and T06 test that separately. Changes in other views become visible through polling.

### M5 · Medium · Locally resolved

**Assessment and cause.** At 568 × 260 the modal clipped Stop while the background was inert. A direct locator action could hide this failure. The initial full-visibility assertion failed.

**Change.** [Dialog layout](../../frontend/src/styles.css) gives the terms a scrollable region and keeps actions visible. Opening explicitly focuses Cancel. Escape restores focus and Stop stays reachable by keyboard and pointer.

**Evidence and limit.** The Chrome test checks full intersection, hit testing, click, Tab order and Escape at reduced height. The Edge walkthrough activates Stop from the dialog by keyboard. This covers the tested CSS viewports and browser engines. It is not an exhaustive zoom or assistive-technology audit.

### L1 · Low · Locally resolved

**Assessment and cause.** Confirmed that owner launch uses Chrome. Historical verification used Edge. Chromium’s SPKI exception permits a matching key through certificate errors and does not enforce exclusive pinning against normally trusted chains.

**Change.** [Open.ps1](../../scripts/Open.ps1) retains the separate key-specific Chrome profile. Its headless verification path uses an isolated check profile and a loopback test port. Setup checks both installed browsers. The launcher, trust scope and renewal instructions now agree.

**Evidence and limit.** `test_L1_chrome_launcher_and_tls` rejects an ordinary profile and a wrong key, checks expiry and renewal, then runs the launcher with temporary LOCALAPPDATA under Windows PowerShell 5.1. Headless Chrome loads the dashboard. The interactive owner profile and system trust store were untouched.

### L2 · Low · Locally resolved

**Assessment and cause.** Abbreviations alone obscured the UTC instant. The singleton heartbeat overwrote short restart history and retained just the most recent long gap.

**Change.** The dashboard shows Central time, numeric offset and UTC, control verification time and worker start and outcome. Operations appends worker start and gap boundaries independently of the 15-second delayed threshold.

**Evidence and limit.** `test_L2_worker_boundaries` records an initial start, a four-second restart and two delayed gaps. Chrome distinguishes the repeated 01:30 with UTC−05 and UTC−06 and checks outcome and verification labels. The dashboard summarizes current evidence. The database retains the sequence from migration onward.

## 5. Architecture enforcement and compatibility

### M8 · Medium · Locally resolved

**Assessment and cause.** Narrow string matches and source test names missed concrete layer violations, nested domains, clock aliases and later migrations. A skipped test could still yield exit 0. Invalid layer samples reproduced the escapes. The earlier grant and rollback tests remain useful.

**Change.** [Fast checks](../../backend/tests/test_fast.py) evaluate package and layer direction, relative imports, clock access, import cycles, forbidden transports, all migration owner maps and literal writes including multiline and qualified SQL. Integration compares effective table and column privileges, tests a cross-book foreign key, inventories mounted methods, tests credential scope and proves unknown work stays unclaimed. [Test guards](../../backend/tests/gates.py) restrict Python socket destinations and track required outcomes. [Check.ps1](../../scripts/Check.ps1) selects a suite and [pytest hooks](../../backend/tests/conftest.py) compare call results with the [required case inventory](../../backend/tests/required.txt). Browser restart assertions compare the displayed selection and generation to PostgreSQL.

**Evidence and limit.** `test_M8_layers`, `test_M8_sql` and `test_M8_outcome_and_egress` exercise invalid samples. Two separate Fast probes deselected and forcibly skipped `test_ARCH1_ARCH2` respectively. Both named the missing case and exited 1. `test_M8_ARCH3_effective_privileges` and `test_M8_ARCH5_capabilities` exercised the migrated roles and assembled profile. `test_M8_ARCH6_forced_order` held the deployment lock for each ordering. `test_M8_ARCH6_disconnect_after_control_update` closed the database connection after the state write and verified rollback before retry. Static checks target the code patterns in use. Dynamic SQL, native libraries and browser traffic require separate review. The Python hook covers test processes only.

### M9 · Medium · Locally resolved

**Assessment and cause.** The API accepted unrecognized fields where no body was declared. Saved subsets could miss changed units, nulls, timestamps and scope. The fixed single-snapshot implementation cannot retrieve history. That storage change belongs to I02.

**Change.** Module result types, [workflow contracts](../../backend/src/ami/workflows.py) and FastAPI response models specify v1 shapes. The projection reader accepts an optional exact snapshot reference and preserves the one-argument caller. The preview and sign-out endpoints allow the original empty request and refuse unexpected fields. [Saved v1 exchanges](../../backend/tests/contracts-v1.json) cover all ten method/path pairs, full results, rejection examples and an unavailable mark. The older examples remain tested.

**Evidence and limit.** `test_M9_reject_unknown_body` verifies 422 and unchanged state. `test_M9_ARCH4_v1` exercises explicit and implicit reads, stale context, wrong snapshot, health, previews, receipts, replay and logout. T03 compares the full missing-mark example. Dynamic IDs bind to the isolated database or session. Historical storage and selection of multiple revisions remain deferred.

### L3 · Low · Locally resolved

**Assessment and cause.** Publishing the final path before setup committed left a partially initialized directory after interruption. Refusing an existing installation was correct.

**Change.** [Initialization](../../backend/src/ami/bootstrap/main.py) applies the ACL to a private sibling, initializes there and renames only after successful installation and confirmed shutdown. The final path remains protected against overwrite. [Setup.ps1](../../scripts/Setup.ps1) checks Node compatibility, Chrome and Edge before dependency installation. The runbook distinguishes a new failed stage from a pre-existing installation and documents safe retry and upgrade.

**Evidence and limit.** `test_L3_first_install_retry` injects a failure, checks preservation, retries, drills the result and refuses another initialization. `test_ARCH3_legacy_upgrade` preserves an existing generation-1 Stop on a rotated copy. The clean offline setup check below exercises installed prerequisites. Abandoned stages require private handling. A pre-existing incomplete final directory is never auto-reset.

## 6. Verification record

All runs used the same implementation and case inventory. The [Fast](../../backend/tests/test_fast.py), [Integration](../../backend/tests/test_integration.py) and [Browser](../../backend/tests/test_browser.py) suites contain 15, 47 and 3 collected cases respectively. Each All invocation ran Ruff format and lint, mypy, Prettier, TypeScript, Vite and pytest. PostgreSQL shutdown and cleanup were inside the verification boundary.

**Development observations.** Focused negative tests failed before the corresponding changes. PostgreSQL startup under the restricted process token required normal Windows process permissions. Only temporary clusters were started. A browser test’s secondary HTTP client could not reuse Chrome’s certificate exception. The expiry test now changes the lifetime in the page after the real HTTPS response. An initial full command stopped before collection when pytest rejected a relative cache path with a parent component. The script now supplies an absolute path under the ignored tools directory. The final series started from zero after this correction.

**Setup.** Windows PowerShell 5.1 ran `.\scripts\Setup.ps1` in an isolated source copy using offline caches and the SHA-512-verified npm archive. Locked uv sync, clean npm install, frontend build and PostgreSQL 17.12 version check passed. The temporary copy was removed. Fresh network acquisition was unrun.

**Consecutive full commands.** Each shell ran `-NoProfile -File .\scripts\Check.ps1 -Suite All` from the repository root on 24 December 2026. Times are in seconds.

| Run | Shell | Pytest | Whole command | Passed | Skipped | Exit | New AMI temp directories after exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Windows PowerShell 5.1 | 104.31 | 109.26 | 65 | 0 | 0 | 0 |
| 2 | PowerShell 7.6.9 | 118.57 | 129.55 | 65 | 0 | 0 | 0 |
| 3 | PowerShell 7.6.9 | 111.13 | 118.20 | 65 | 0 | 0 | 0 |

Each exit followed PostgreSQL shutdown checks and temporary directory cleanup. A separate before/after comparison of `ami-*` directories under TEMP found no new retained directory. The deliberate shutdown-failure test removes its synthetic marker only after verifying preservation.

## 7. Architectural impact and disposition

The [impact assessment](../iterations/01%20-%20Application%20Foundation.md) remains C / High. No peer import or new runtime dependency was needed. Identity owns session timing. Policy owns release eligibility and deployment state. Operations owns evidence and the read-only history view. Portfolio owns opening identity and valuation. The history view is an explicit dependency between storage records. It checks the fixture history on use, so performance at larger history sizes has not been established. Static ownership rules and runtime grants complement each other because the API role spans multiple owners.

See the decisions for [storage](../design/11%20-%20Database%20and%20Data%20Structures.md), [Windows credential protection](../design/15%20-%20Security%20and%20Credential%20Management.md) and [transaction boundaries](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md). Rollback requires stopped services, preservation of the failed copy, latest independently verified restriction and matching binaries. Keep services offline if freshness is uncertain. Never reseed or downgrade over later history.

[Traceability](../iterations/00%20-%20Requirements%20Traceability.md) records the nine local cases and twelve supported requirement IDs. No broader financial acceptance is claimed. No owner installation, real credentials, venue, paid service or external sender was used. The owner walkthrough, physical second-machine check, production recovery and independent reverification were unrun. **Iteration 01 remains open.** No I02 work, commit or push was performed.
