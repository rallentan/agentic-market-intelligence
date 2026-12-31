# AMI implementation status

**31 December 2026 · I02 accepted · Offline synthetic scope**

[Owner acceptance](docs/reviews/02%20-%20Kraken%20Integration%20Owner%20Acceptance.md) followed successful independent regression verification and the owner walkthrough. Reviewed checkpoint `f0d2ba91388976a38cef54bc72bcb9c4db5e220a`. Next, begin [I03.1](docs/iterations/03%20-%20Portfolio%20Management.md#4-ordered-work-and-evidence) on isolated synthetic data.

**M0 remains conditionally accepted. M1 remains open. I02-T10 is blocked.** [B01–B04 and B06](docs/Backlog.md) retain their dispositions. B05 stays complete. Private comparison requires B01–B03, D4 rights and separate owner authorization. Only offline synthetic data and disposable installations were used. Implementation verification did not use the owner installation or real accounts.

## I02 planning handoff

**31 December 2026 · Ready for I03.** [Planning checklist](docs/iterations/00%20-%20Development%20Standards.md#7-rolling-planning-window-checklist) complete. No I03 code or test results yet.

- [x] **Handoff.** Matched revision 007 observation history, source boundaries, fee links, holdings, commitments and current gap semantics to I03. Keep debt-v1 separate. M0 restrictions carry forward.
- [x] **Whole project.** Reviewed I01–I23 sequencing. No milestone or dependency changes. I03 defines the mark interface before I04 supplies feeds.
- [x] **Next five.** [I03–I07](docs/iterations/00%20-%20Iteration%20Plan.md#3-near-term-work-boundaries) have explicit entry conditions, scope, exclusions and handoffs.
- [x] **Next two.** [I03](docs/iterations/03%20-%20Portfolio%20Management.md) and [I04](docs/iterations/04%20-%20Market%20Data.md) each define architecture, protected behavior, 12 cases, owner demonstration and exit checks.
- [x] **Current.** I03.1–I03.6 specify ordered work and evidence. Begin with pinned revision replay and injected marks. Preserve paper answers, Stop and historical evidence.
- [x] **Readiness.** Reconciled the [matrix](docs/iterations/00%20-%20Requirements%20Traceability.md#i03i07-planning-coverage) with designs and the accepted contracts. D1 and D4 remain provisional. No planning gap blocks offline I03. At I03 close advance through I08 and detail I05.

## I02 verification

[Specification 0.8 and impact](docs/iterations/02%20-%20Kraken%20Integration.md#remediation-02-implementation) · [Traceability](docs/iterations/00%20-%20Requirements%20Traceability.md#i03i07-planning-coverage) · [Owner walkthrough](README.md#replay-the-i02-account-example)

**Actual impact.** B · Integrative, high regression risk, as assessed. Preserve tentative time observations through final session validation. Check statement receipts at their original base for both replay and recovery. Reconcile known principal against native order fulfillment, validate retained v1 terms independently of current eligibility and require recorded permission lists. Decimal balance comparisons tolerate equivalent scales. No schema, control path, dependency or paper contract change. Preserve uncertain evidence offline for forward repair.

**Candidate.** Working tree over `0598c110edcfcfa3ccc21a2976f57b34da9d8b39`. The [Windows PowerShell fingerprint procedure](docs/reviews/02%20-%20Kraken%20Integration%20Remediation%202.md#verification-procedure) includes nine untracked inputs. SHA-256 for 64 files is `E5459811E239CA1BB742B74D1B641BED5359D87506AE7CB2BEE6D012CE458764`. The 200-case inventory hashes to `EBEAF4BA7B3936BD5352870B74B7AC19DEA19AFB22A46BCFB0890963F363EAEF`.

**Handoff.** Windows PowerShell Desktop 5.1, offline npm, disposable PostgreSQL and Google Chrome. `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ./scripts/Check.ps1 -Suite All`. **200 passed · exit 0** in 727.22 s elapsed, 719.00 s of pytest time. Fast 56, Integration 128, Chrome 16. Zero missing, extra, skipped or failed. Both fingerprints matched before and after. Confirmed shutdown and temporary cleanup. See the [execution record](docs/reviews/02%20-%20Kraken%20Integration%20Remediation%202.md#verification-results) for the local log identity and limitations. No independent restore freshness, interactive shutdown, second-device or private account assurance.

### Remediation 01 · superseded by Review 02

<details>
<summary>Historical synthetic evidence for the 195-case build</summary>

**Actual impact.** B · Integrative, high regression risk. Portfolio shares recorded reconciliation with read-only recovery. Market Data owns product terms and Operations binds resumes to one interrupted job. Account commands finish potentially blocking work before final session validation. Stop stays available during that work and localized source-rendering failures. [Schema 007](docs/design/11%20-%20Database%20and%20Data%20Structures.md#i02-fixture-storage) adds retained inputs and preserves paper and control history. Unbound 006 spot work requires offline forward repair. Persistent adoption was neither assumed nor inspected.

**Candidate.** Working tree over `0598c110edcfcfa3ccc21a2976f57b34da9d8b39`. [Fingerprint procedure and inventory](docs/reviews/02%20-%20Kraken%20Integration%20Remediation%201.md#12-corrected-candidate-and-inventory) include nine untracked inputs. SHA-256 for 64 files under backend, frontend and scripts is `04B8BB980865C84403D77941808196A55BCA5450D07CD498D89951C3A3BA0A28`. The 195-case inventory hashes to `141449953FF86E26757C9E394B2CCF4FC11D2425B16AA2101D15FA1E4BEAC738`.

**Handoff.** Windows PowerShell Desktop 5.1 with network-free npm settings, isolated PostgreSQL and Google Chrome. `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ./scripts/Check.ps1 -Suite All`. **195 passed · exit 0** in 638.60 seconds elapsed, 631.88 seconds of pytest time. All 56 Fast, 123 Integration and 16 Browser IDs matched exactly, with zero missing, extra, failed or skipped. Formatting, lint, type checks and build passed. Both fingerprints matched before and after the single All run. PostgreSQL shutdown was confirmed with no new disposable directories remaining. See [commands, probe results and log identity](docs/reviews/02%20-%20Kraken%20Integration%20Remediation%201.md#9-regression-and-verification-evidence).

Review 02 failed that build despite the passing inventory.

</details>

### Original I02 candidate · superseded by Review 01

<details>
<summary>Historical synthetic evidence for the 186-case build</summary>

**Candidate.** Working tree based on `0598c11`. Windows PowerShell 5.1 [input fingerprint procedure](docs/reviews/01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint) including untracked inputs. 63 files under backend, frontend and scripts. SHA-256 `A06525109128BF5B8816DAA7B0BE375B06E49004E51D7DEB1FDB44DA648FBEF7`. Inventory SHA-256 `5ECDA437C249497EA65DCDB795FD262B190B75F61129D6AACB31B8E4F4B63B06`.

**Implementation checks.** Focused privilege, architecture, I01 reader, migration 005, reconciliation, Chrome walkthrough, rollback, interrupted page and Stop checks passed during development. Corrected a missing dictionary type annotation before handoff. No previous full-suite result was substituted for I02.

**Handoff run.** Windows PowerShell 5.1, Python 3.14.6, disposable PostgreSQL, Google Chrome. `powershell.exe -NoProfile -NonInteractive -File ./scripts/Check.ps1 -Suite All` ran once. Ruff, mypy, Prettier, TypeScript and the build passed. **186 passed in 501.77 seconds of pytest time. Exit 0.** All 55 Fast, 116 Integration and 15 Browser IDs matched the mandatory inventory exactly, with zero missing, extra, failed or skipped. PostgreSQL shutdown and fixture cleanup completed. The input fingerprint matched before and after the run. Local output is in ignored `.tools/i02-handoff-1.txt`.

| Case | Evidence on isolated synthetic data | Limit |
| --- | --- | --- |
| T01–T02 | Allowlisted reads, missing, excessive and unknown permissions, denied non-read method, distinct share and token, separate ETF and restricted products | Simulated capabilities only |
| T03–T04 | 60 units, $3,000 settled and $2,800 free. Overlapping fills and fee entries result in 65 units, $2,949.90 settled and $2,749.90 free. | One fixed spot window and USD fees |
| T05 | Interrupted ledger, rollback before page commit, injected failure after durable staging, replacement generation and repeat replay. Stopped-copy drill checks registered source links. | Does not resolve owner B01 or B03 |
| T06–T08 | Conflicting aliases, unverified debt and unresolved commitment keep previous facts. Preview checked for context, expiry, competing publication, duplicate confirmation and reimport. Rejected malformed amounts, changed capability, repeated cursor, provider failure, exhausted rate retries and paid source. | Normalized example rows and simulated rate delays |
| T09 | Replaced claimant rejected before and after winning publication, Stop during admission, paper books unaffected. Browser and test process local traffic checks. | No second-device isolation claim |
| T10 | Blocked separately from mandatory inventory | No private coverage |

**Additional contention probe.** In a separate disposable database, two simultaneous refresh POSTs with distinct command IDs waited behind a locked observation head. Observed both API waits in PostgreSQL. Stop completed while both were blocked. After release both returned one job ID. One worker pass produced revision 1. Previewing a synthetic commitments-only S2 without confirming left that revision unchanged. Paper A showed $12,000. Stopped drill and temporary cleanup passed.

</details>

## I01 checkpoint and conditional acceptance · historical evidence

[Independent verification 06](docs/reviews/01%20-%20Application%20Foundation%20Regression%20Verification%206.md) passed R6-01. The [owner decision](docs/reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) closes M0 for sequencing. PostgreSQL logs showed shutdown despite three interactive errors and retained markers. No data loss was observed. Second-device isolation and independent restore comparison remain incomplete.

**Implementation evidence.** The [focused case](backend/tests/test_integration.py#L2122) failed before correction and passed afterward. The 55 inputs including untracked files hash to `ADE00E2DAC2182AA327DD1B08CA1759470A905C1309EB10574E4AF9D5EFB88BA`. One `.\scripts\Check.ps1 -Suite All` run passed all 176 mandatory cases in 431.63 s (441.60 s wall time). Fast 54, Integration 108 and Chrome 14. Exit 0, zero missing, failed or skipped cases. PostgreSQL shutdown and temporary cleanup passed. See the [handoff evidence](docs/reviews/01%20-%20Application%20Foundation%20Remediation%206.md#handoff-evidence) for the inventory and environment.

**Previous handoff.** Reviewed I01 checkpoint `cbd8f68dc92186c666e2da59de37f1ce565e3d9b` reproduces all 55 verified inputs. Begin [I02.1](docs/iterations/02%20-%20Kraken%20Integration.md#5-implementation-work-and-reference-data) by pinning paper reader and recovery examples, then verify an isolated upgrade from migration 005. Keep fixture tests offline. Only verified no-cost public data is eligible for separate external checks. Follow the [backlog](docs/Backlog.md) gates. No private account access, persistent operational deployment or live operations. Four advisories remain deferred.

## I01 planning handoff

**30 December 2026 · Planning complete.** [Checklist](docs/iterations/00%20-%20Development%20Standards.md#7-rolling-planning-window-checklist) applied at conditional M0 acceptance. Implementation had not started at that boundary.

- [x] **Handoff.** Compared the reviewed paper reader, opening identities, audit and single-job recovery checks with [I02 compatibility requirements](docs/iterations/02%20-%20Kraken%20Integration.md#i01-compatibility-and-recovery). B05 closed. Carry B01–B04, B06 and the four deferred advisories.
- [x] **Whole project.** Reviewed the [delivery sequence](docs/iterations/00%20-%20Iteration%20Plan.md#2-delivery-sequence). Dependencies and milestone outcomes remain unchanged. M1 requires permitted account evidence beyond fixtures.
- [x] **Next five.** [I02–I06](docs/iterations/00%20-%20Iteration%20Plan.md#3-near-term-work-boundaries) have entry conditions, scope, exclusions and handoffs.
- [x] **Next two.** Updated I02 and detailed [I03](docs/iterations/03%20-%20Portfolio%20Management.md). Matched the observation replay, coverage gaps and independent debt example.
- [x] **Current.** I02.1–I02.6 specify ordered work and expected evidence. Preserve I01 authorization, Stop, paper identities and recovery.
- [x] **Readiness.** Cross-checked designs and [traceability](docs/iterations/00%20-%20Requirements%20Traceability.md#i03i07-planning-coverage). No planning gap blocks synthetic work. I02-T10 remains blocked. D1 and D4 assumptions remain provisional. At I02 close, review I03, detail I04 and extend through I07.

## Fifth remediation · historical evidence

**[Remediation 05](docs/reviews/01%20-%20Application%20Foundation%20Remediation%205.md) was submitted to Independent Review 06.** Codex implemented and self-reviewed [specification 0.9](docs/iterations/01%20-%20Application%20Foundation.md). [Review 05](docs/reviews/01%20-%20Application%20Foundation%20Review%205.md) failed the Remediation 04 candidate.

**Final candidate.** The 55 source inputs, including untracked files, hash to `C9FE9F39AF313A166288BA652513F244B59E84D78516BF5C2F7D7975B1E45CE0`. The [inventory](backend/tests/required.txt) retains all 169 prior IDs and adds six. One `.\scripts\Check.ps1 -Suite All` run passed all 175 mandatory cases in 377.75 s (385.58 s wall time). Fast 54, Integration 107 and Chrome 14. Exit 0, zero missing, skipped or failed cases. Shutdown and temporary cleanup passed. Windows PowerShell 5.1 and Google Chrome. The [execution record](docs/reviews/01%20-%20Application%20Foundation%20Remediation%205.md#11-verification-results) includes the initial sandbox startup failure, its cleanup and focused before-and-after evidence. No unresolved automated blocker.

**Actual impact.** Isolated health and portfolio feedback from the Stop verdict. Command responses publish final guarded time. The preview issue instant travels in an additive header. Incomplete holdings remain distinct from cash only. The disconnect test witnesses the interruption. The owner retired historical retry-capacity checks only for opening verification. Current leases, outcomes, completion and audit remain mandatory. R5-06 and R5-07 remain tooling advisories. No new dependency, table, migration or module edge. Stopped upgrades 1–4 to 005 and saved v1 JSON exchanges passed.

Review 06 subsequently found R6-01 in this build. See the [evidence matrix](docs/iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence).

## Fourth remediation · historical evidence

**[Remediation 04](docs/reviews/01%20-%20Application%20Foundation%20Remediation%204.md) was submitted to Independent Review 05.** Codex implemented and self-reviewed all seven findings against specification 0.8. [Review 04](docs/reviews/01%20-%20Application%20Foundation%20Review%204.md) failed the earlier build. The [evidence matrix](docs/iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence) separates independent decisions from automated results. I02 remains in planning.

**Verified candidate.** The 51 inputs, including untracked files, hash to `ED95D996B8DBDDD0BB82C6F25B350B000E7E7AF2DB20C40D436C912C4B4F2038`. Preserve the working tree. No commit or push. The 169 mandatory cases retain all 150 Chrome-only baseline cases. The [execution record](docs/reviews/01%20-%20Application%20Foundation%20Remediation%204.md#9-verification-record) covers Setup, Fast (54), Integration (104), Browser (11) and three consecutive All passes (169 each in 547.84, 387.86 and 432.02 seconds). Windows PowerShell 5.1 and Google Chrome only. Required IDs matched in each suite. Shutdown and cleanup checks passed. Offline setup used cached packages.

**Impact.** One dashboard reducer coordinates control state. Guarded observations supply actual time separately from session deadlines. Revision 005 checks bootstrap order. Portfolio checks holding membership. Isolated recovery checks retained books and worker retries. No new runtime dependencies, tables or owner edges. Existing HTTP v1 exchanges, direct Stop and staged upgrades from revisions 1–4 passed in isolated fixtures.

Review 05 subsequently failed that candidate. Its results are historical.

## Third remediation · historical evidence

**Remediation 03 · 27 December candidate.** Codex corrected all six [Review 03 findings](docs/reviews/01%20-%20Application%20Foundation%20Review%201.md) within the isolated fixture. The [report](docs/reviews/01%20-%20Application%20Foundation%20Remediation%203.md) records the reproductions, changes, self-review, limits and [source fingerprint](docs/reviews/01%20-%20Application%20Foundation%20Remediation%203.md#2-build-and-baseline). The build includes untracked files based on `f815fa6`. No commit, owner setup or external account access.

**Automated results.** Fresh offline `.\scripts\Setup.ps1` passed with locked cached packages. `.\scripts\Check.ps1 -Suite Fast` passed 44, Integration passed 97 and Browser passed 11. All passed 152 cases three consecutive times across Windows PowerShell 5.1 and PowerShell 7.6.9, including Chrome and Edge. Zero missing, skipped or failed mandatory cases. All final runs exited zero with confirmed shutdown and cleanup. See the [execution record](docs/reviews/01%20-%20Application%20Foundation%20Remediation%203.md#9-verification-record) and [I01-T01–T09 evidence](docs/iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence).

**Actual impact.** The [focused repair](docs/iterations/01%20-%20Application%20Foundation.md#focused-repair-after-review-03) retained the four owners. Identity retains the time used by private reads and commands. The authenticated dashboard can reach Stop while book loading is unavailable. [Revision 004](backend/migrations/004_history.sql) checks control history against prior session events and revokes transient sessions. Recovery checks worker outcomes against observed activity. Fresh creation and staged upgrades from stopped revisions 1, 2 and 3 passed on disposable fixtures. The original v1 exchanges and first 103 cases remain.

The preceding automated results apply to the Remediation 03 inventory only. Review 04 supersedes the earlier handoff recommendation.

## Independent review · 27 December 2026

**Review 03 · FAIL.** The [27 December review](docs/reviews/01%20-%20Application%20Foundation%20Review%201.md) is filed as “Review 1”. The reviewer confirmed one complete run of 103 cases, then reported six findings beyond that coverage (three High, two Medium and one Low). T02, T05, T06 and T08 failed on that [earlier inventory](docs/reviews/01%20-%20Application%20Foundation%20Remediation%202.md#4-verification-record). The [architectural assessment](docs/reviews/01%20-%20Application%20Foundation%20Architecture%20Assessment.md) informed the third remediation.

The [first review](docs/reviews/01%20-%20Application%20Foundation%20Review.md) led to [16 corrections](docs/reviews/01%20-%20Application%20Foundation%20Remediation.md). [Review 02](docs/reviews/01%20-%20Application%20Foundation%20Review%202.md) found ten resolved and six partially resolved. The [second remediation](docs/reviews/01%20-%20Application%20Foundation%20Remediation%202.md) addressed the eight Review 02 findings locally.

## Second remediation · 26 December 2026

`.\scripts\Check.ps1 -Suite All` passed all 103 required cases three consecutive times across Windows PowerShell 5.1 and PowerShell 7.6.9. Both browsers passed. All three processes exited zero with confirmed database shutdown and temporary service cleanup. [Execution record](docs/reviews/01%20-%20Application%20Foundation%20Remediation%202.md#4-verification-record).

Codex implemented corrections for R2-01 through R2-08 and reassessed H1, H2, H3, M2, M4 and M8. See the [pre-change assessment and actual impact](docs/iterations/01%20-%20Application%20Foundation.md#second-remediation--pre-implementation-assessment--26-december-2026) and [reproduction, test and recovery evidence](docs/reviews/01%20-%20Application%20Foundation%20Remediation%202.md). The required inventory adds 38 cases to the original 65. No owner installation or real data was used. No independent sign-off is claimed.

**Checks carried forward.** Independent verification precedes physical console shutdown, second-machine isolation, an isolated owner walkthrough and comparison against independently retained recovery evidence.

## First remediation · 24 December 2026

Only synthetic credentials, browser profiles and disposable PostgreSQL clusters were used. The owner installation was untouched. The tested environment included Python 3.14.6, PostgreSQL 17.12, Node 24.22.3, Windows PowerShell 5.1, PowerShell 7.6.9, Google Chrome and Microsoft Edge.

| Check | Result |
| --- | --- |
| `.\scripts\Setup.ps1` | Passed offline in a fresh temporary source copy under Windows PowerShell 5.1 with locked dependencies and a verified npm archive. No owner initialization. |
| Required-case negative probes | Deselecting or forcibly skipping the import check each exited 1 and identified the missing case. |
| `.\scripts\Check.ps1 -Suite All` | Three consecutive successful runs, each with all 65 required cases, no skips and exit 0 including database shutdown and temporary cleanup. See [run times and prior failures](docs/reviews/01%20-%20Application%20Foundation%20Remediation.md#6-verification-record). |

See the [acceptance cases](docs/iterations/01%20-%20Application%20Foundation.md#5-acceptance-cases), [case-by-case traceability](docs/iterations/00%20-%20Requirements%20Traceability.md#i01-local-evidence) and [required tests](backend/tests/required.txt). The original review observed three unsuccessful combined exits despite passing test bodies. The 24 December reruns included teardown.

## Independent review · 26 December 2026

[Review 02](docs/reviews/01%20-%20Application%20Foundation%20Review%202.md#5-execution-record) repeated the individual suites and three complete runs. Each complete run passed 65 cases with a clean exit. Independent probes exposed failures outside that inventory. See the [second remediation assessment](docs/iterations/01%20-%20Application%20Foundation.md), [cause analysis](docs/reviews/01%20-%20Application%20Foundation%20Remediation%202.md) and the proposed [concurrency strategy](docs/design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md). The documentation review did not change application behavior or resolve those findings.

## Handoff boundaries

- The four owners remain independent. [Workflows](backend/src/ami/workflows.py) compose public contracts. [Bootstrap](backend/src/ami/bootstrap/runtime.py) injects the transaction, clock and adapters. The [v1 exchanges](backend/tests/contracts-v1.json) protect earlier callers and the single authorized snapshot per book.
- The [original schema](backend/migrations/001_foundation.sql) and [revision 2 migration](backend/migrations/002_remediation.sql) use explicit SQL and psycopg. Revision 2 revokes sessions and previews during upgrade and preserves prior restrictions and receipts. [Revision 3](backend/migrations/003_consistency.sql) accepts staged upgrades from stopped revision 1 or 2 sources, strengthens ordered evidence and records worker history counts. [Revision 4](backend/migrations/004_history.sql) replaces the history view while retaining evidence and grants. [Revision 5](backend/migrations/005_bootstrap_order.sql) requires bootstrap first in audit sequence. Stage stopped revisions 1–4 on a separate copy. See [staged upgrade and recovery](README.md#data-and-recovery). User-scoped DPAPI requires a recoverable Windows identity. The worker and API use separate database roles under that identity.
- The [launcher](scripts/Open.ps1) uses a dedicated Chrome profile with a key-specific certificate exception. The backend validates certificate dates. The current browser harness targets Chrome only. No system trust root was installed.
- The verified scope ends at the local fixture. Physical second-machine testing, production restore, fresh network installation, real accounts and a sender race were unrun. No venue, paid service, messaging or submission capability was added.

For the next review confirm the working-tree fingerprint, including untracked inputs, and follow the [verification frequency rules](docs/iterations/00%20-%20Development%20Standards.md#verification-frequency). After independent approval, follow the [owner walkthrough](docs/iterations/01%20-%20Application%20Foundation.md#6-owner-walkthrough-and-completion) on an isolated installation and record the reviewed revision.
