# AMI implementation status

**30 December 2026 · M0 conditionally accepted · I02 ready for restricted development**

[Independent verification 06](docs/reviews/01%20-%20Application%20Foundation%20Regression%20Verification%206.md) passed R6-01. The [owner decision](docs/reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md) closes M0 for sequencing. PostgreSQL logs showed shutdown despite three interactive errors and retained markers. No data loss was observed. Second-device isolation and independent restore comparison remain incomplete.

**Implementation evidence.** The [focused case](backend/tests/test_integration.py#L2122) failed before correction and passed afterward. The 55 inputs including untracked files hash to `ADE00E2DAC2182AA327DD1B08CA1759470A905C1309EB10574E4AF9D5EFB88BA`. One `.\scripts\Check.ps1 -Suite All` run passed all 176 mandatory cases in 431.63 s (441.60 s wall time). Fast 54, Integration 108 and Chrome 14. Exit 0, zero missing, failed or skipped cases. PostgreSQL shutdown and temporary cleanup passed. See the [handoff evidence](docs/reviews/01%20-%20Application%20Foundation%20Remediation%206.md#handoff-evidence) for the inventory and environment.

**Next.** Reviewed I01 checkpoint `cbd8f68dc92186c666e2da59de37f1ce565e3d9b` reproduces all 55 verified inputs. Begin [I02.1](docs/iterations/02%20-%20Kraken%20Integration.md#5-implementation-work-and-reference-data) by pinning paper reader and recovery examples, then verify an isolated upgrade from migration 005. Keep fixture tests offline. Only verified no-cost public data is eligible for separate external checks. Follow the [backlog](docs/Backlog.md) gates. No private account access, persistent operational deployment or live operations. Four advisories remain deferred.

## I01 planning handoff

**30 December 2026 · Planning complete.** [Checklist](docs/iterations/00%20-%20Development%20Standards.md#7-rolling-planning-window-checklist) applied at conditional M0 acceptance. I02 implementation and tests have not started.

- [x] **Handoff.** Compared the reviewed paper reader, opening identities, audit and single-job recovery checks with [I02 compatibility requirements](docs/iterations/02%20-%20Kraken%20Integration.md#i01-compatibility-and-recovery). B05 closed. Carry B01–B04, B06 and the four deferred advisories.
- [x] **Whole project.** Reviewed the [delivery sequence](docs/iterations/00%20-%20Iteration%20Plan.md#2-delivery-sequence). Dependencies and milestone outcomes remain unchanged. M1 requires permitted account evidence beyond fixtures.
- [x] **Next five.** [I02–I06](docs/iterations/00%20-%20Iteration%20Plan.md#3-near-term-work-boundaries) have entry conditions, scope, exclusions and handoffs.
- [x] **Next two.** Updated I02 and detailed [I03](docs/iterations/03%20-%20Portfolio%20Management.md). Matched the observation replay, coverage gaps and independent debt example.
- [x] **Current.** I02.1–I02.6 specify ordered work and expected evidence. Preserve I01 authorization, Stop, paper identities and recovery.
- [x] **Readiness.** Cross-checked designs and [traceability](docs/iterations/00%20-%20Requirements%20Traceability.md#i02i06-planning-coverage). No planning gap blocks synthetic work. I02-T10 remains blocked. D1 and D4 assumptions remain provisional. At I02 close, review I03, detail I04 and extend through I07.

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
