# I02 · Kraken integration · Remediation 01

**30 December 2026 · Codex implementation and self-review · Synthetic scope only**

## 1. Executive summary

[Independent Review 01](02%20-%20Kraken%20Integration%20Review%201.md) found twelve blockers despite 186 passing cases. This candidate addresses all twelve and both advisories. The principal change is that a worker and a recovery drill must explain an observation using the same retained inputs. Account consent can no longer hold up Stop while waiting for those inputs. Financial interpretation stays in Portfolio.

The dispositions below are implementation conclusions. Focused independent review, owner walkthrough and acceptance remain open. M0 remains conditionally accepted. M1 remains open. **I02-T10 is blocked.**

## 2. Original candidate identity

Both candidates use the uncommitted working tree over `0598c110edcfcfa3ccc21a2976f57b34da9d8b39`. The original specification was 0.6. The original 63 implementation files, including eight untracked inputs, hashed to `A06525109128BF5B8816DAA7B0BE375B06E49004E51D7DEB1FDB44DA648FBEF7`. The 186-entry inventory hashed to `5ECDA437C249497EA65DCDB795FD262B190B75F61129D6AACB31B8E4F4B63B06`. All hashes here are SHA-256.

Before editing, I matched the original inputs to Review 01. I used its direct P1–P6 reproductions on that candidate as the before evidence. The original report remains byte-identical at `3FE26CC69C808922AA0FF8222DF21F40AF07FC06BD818793D8C518445240C9AD`. Its passing suite and failed review concern the original build only. The earlier I01 checkpoint remains `cbd8f68dc92186c666e2da59de37f1ce565e3d9b`.

## 3. Consolidated root causes

1. **Time and authorization were separated from their decisions.** Python admitted dates Chrome could not display. Confirmation sampled time before a blocking lookup, holding the session needed by Stop. The browser treated receipt of a preview as proof that its revision was still current.
2. **Example answers stood in for evidence.** Product identity omitted terms. A worker's local checks did not bind the next claimant. A single order dictionary stood in for reconciliation. Earlier purchases skipped identity checks and missing exposures could resemble confirmed zeros.
3. **Continuity relied on incidental structure.** The worker sorted opaque tokens, admission compared action labels and recovery trusted linked rows. None of those checks established whether two claims described the same economic comparison.

## 4. Architectural impact

The [pre-implementation assessment](../iterations/02%20-%20Kraken%20Integration.md#remediation-01--pre-implementation-assessment--30-december-2026) raised fixture risk to high. Actual impact remained **B · integrative**. Typed inputs and storage additions are additive. Coordinating consent, claims, product checks and replay is integrative. Session authority, control generation, exact money and the paper v1 contract are preserved foundational guarantees. No new service, process, dependency, private peer import or financial authority.

| Decision and owner | Contention and decisive check | Failure and retry |
| --- | --- | --- |
| Identity and Portfolio authorize an import | Short initial authentication, then observation head and tentative preview, revision and receipt work. Lock the same session last. Recheck CSRF, book, version, clock and exclusive expiry while the head is held. | Roll back tentative effects on denial. Retain session invalidation. New consent needs a fresh preview. An authorized retry of the same successful command returns its receipt. |
| Operations admits and resumes | Head → active job → final session. Bind resume to the interrupted UUID. A pending continuation has its own command receipts. | Two eligible commands share work. A different job ID or new resume after completion fails. No extra claimant or queue. |
| Portfolio stages and publishes, Operations fences the writer | Validate the claim for pin and page writes. Publish under head → current job → shared product row. Verify base, claimant, generation, deadline and current terms. Recheck the claim at finish. | Reclaimed work cannot commit a stale result. Comparison failure leaves the earlier head. A fresh run must verify changed evidence. Stop needs none of these locks. |
| Bootstrap verifies recovery | Stopped source, isolated copy, read-only database transaction. No worker, account queries to a provider or web service. | Reject inconsistent history. Leave uncertain sources offline. Independent freshness comparison remains an owner gate. |

## 5. Finding dispositions

Each row links the observed defect to the change and its regression. Test names use the suffix after `test_I02_R1_` unless otherwise indicated. P numbers refer to the review probes.

| Finding | Disposition | Before, correction and evidence |
| --- | --- | --- |
| I02-R1-01 | Resolved | P3's compact date removed the dashboard. Require extended offset-bearing instants, retain source spelling, isolate bad timestamps and contain source rendering failures. `consent_progress` and `consent_and_stop` exercise invalid dates, six fractional digits, damaged stored rows and keyboard Stop. |
| I02-R1-02 | Resolved | P2 blocked Stop and consumed consent at expiry. `consent_progress` observes the preview read waiting at +119 s. At +120 s same-session Stop commits before release. Confirmation returns 409 with no import or receipt. A fresh attempt at +119.999999 s succeeds. |
| I02-R1-03 | Resolved | P1, P2 and P5 mixed claims, accepted null revision and ignored a late restriction. Pin the run's source and comparison. `resume_and_binding` keeps the three original pages on replacement failure, then verifies a fresh run. `publication_rechecks_product` restricts COIN while the worker waits on the head. `contradictions` covers missing revision. |
| I02-R1-04 | Resolved | P1's T0 conflicts escaped the fill map. Keep canonical acquisition and fee references with original and observed times. `contradictions` rejects conflicting opening and overlapping history. `varied_economics` keeps one earlier acquisition with zero repeat debit. |
| I02-R1-05 | Resolved | P1 admitted contradictory coin quantities, invalid fills and unaccounted credit. Compare both native balances. Validate IDs, instants, precision, liabilities, charges and movements. `contradictions` retains revision 1 across all variations. `varied_economics` reconciles fractional units. |
| I02-R1-06 | Resolved | P1 accepted EUR as USD. Match typed pair, base, quote, increments, status and source terms. `contradictions` rejects EUR, restricted status and changed tick. `consent_and_stop` checks separate eligibility and route labels. Existing T02 distinguishes same-symbol products. |
| I02-R1-07 | Resolved | P5 required the literal $200 order. Match itemized USD holds to native open commitments and deduct once. A missing lookup leaves the amount unresolved. `varied_economics` covers two orders, partial fulfillment and a missing $100 order. `contradictions` covers an opening gap and unequal amounts. |
| I02-R1-08 | Resolved | P5 sorted the token `a` before `z`. `opaque_restart` follows start → z → a → end after a crash with no repeated trade request. `recorded_protocol` covers looping, expiry, a changed replay and the one-restart limit. T05 page boundaries still test both sides of commit. |
| I02-R1-09 | Resolved | P4 accepted $0 settled alongside $200 held and $2,749.90 available. Extended `test_I02_T05_T07_cold_copy` accepts the intact copy and refuses this alteration. `varied_economics` and `opaque_restart` reject missing and cyclic links. Restore compares changed and unchanged results. |
| I02-R1-10 | Resolved | P6 returned one 409 for identical pending work. `resume_and_binding` observes both blocked requests, two receipts for one job, and refusal for absent, wrong or finished targets. T05 and T09 retain publication and takeover checks. |
| I02-R1-11 | Resolved | P3 displayed obsolete consent. `consent_and_stop` uses two sessions, a held response and an injected time advance. Newer revision, late delivery and expiry each remove Confirm. A current preview still imports. |
| I02-R1-12 | Resolved | P5 could stage results with a provider error. `recorded_protocol` checks origin, method, path, nonce, frozen bounds, individual trades, cursor mode, empty success, malformed pages and errors alongside data. T01 and T08 retain denied operation, limited read, retry and paid-source checks. |
| I02-R1-13 | Resolved | ARCH7 now links registered integration and browser groups for I01 and I02 T01–T09. Omitting the grouped I02 T06/T08 registration in memory triggered the I02 assertion. T10 stays separate. |
| I02-R1-14 | Resolved | Removed the three conflicting CRLF overrides. The Windows working bytes and effective checkout rules agree for all 64 inputs. The future reviewed checkpoint still requires a byte comparison. |

## 6. Corrective changes and affected files

Backend paths below are relative to [backend/src/ami](../../backend/src/ami/).

- [Account commands](../../backend/src/ami/bootstrap/account.py), `bootstrap/api.py`, [workflows](../../backend/src/ami/workflows.py) and the observation store handle consent, field errors, admission and publication. [AccountSources.tsx](../../frontend/src/AccountSources.tsx), `Portfolio.tsx`, `main.tsx`, `time.tsx` and `control.ts` localize failures, display actual commitments and share expiry arithmetic.
- [Market Data contracts](../../backend/src/ami/modules/market_data/public.py) and its infrastructure own the catalogue. [Portfolio contracts](../../backend/src/ami/modules/portfolio/public.py), [application](../../backend/src/ami/modules/portfolio/application.py) and [infrastructure](../../backend/src/ami/modules/portfolio/infrastructure.py) separate typed reader and observation data, recorded requests, persistence and economic rules.
- [Operations](../../backend/src/ami/modules/operations/infrastructure.py) and its public contract own receipts, claims, reasons and continuation admission. [Refresh bootstrap](../../backend/src/ami/bootstrap/refresh.py) composes them with the reader. [Recovery](../../backend/src/ami/bootstrap/recovery.py), `bootstrap/main.py`, `bootstrap/migrate.py` and [007](../../backend/migrations/007_intake.sql) cover the schema transition and verification.
- [Fast](../../backend/tests/test_fast.py), [Integration](../../backend/tests/test_integration.py), [Browser](../../backend/tests/test_browser.py), the [mandatory inventory](../../backend/tests/required.txt) and [Git attributes](../../.gitattributes) carry the regression and checkout evidence. See the [runbook](../../README.md#replay-the-i02-account-example), [iteration record](../iterations/02%20-%20Kraken%20Integration.md#remediation-01-implementation), [traceability](../iterations/00%20-%20Requirements%20Traceability.md#i02i06-planning-coverage) and [future input mapping](../iterations/03%20-%20Portfolio%20Management.md#i02-input-mapping).

## 7. Simplifications and self-review

- Replaced fixture equality, separate treatment of historical identities and sorted cursor processing with native identities, one deterministic comparison and one link traversal. The page walk is shared by restart and restore. Recovery calls the ordinary reconciliation function. It has no independent cash formula.
- Kept the existing book head, active-job uniqueness, session guard, savepoint, receipt and claim generation. A resume uses the interrupted job ID and existing receipts. No second coordinator, lock service or control strip.
- Retained a single append-only input record because neither the old pages nor their result held the pre-publication comparison or capability version. Updating the published result alone would make recovery circular. A single restart flag separates the two chains without overwriting the first. The shared product lock avoids granting the worker catalogue updates.
- Reused polling and centralized preview lifetime arithmetic. One cancellable deadline callback removes consent between polls. The source error boundary prevents malformed display data from taking down Stop. No extra polling loop or background retry.

## 8. Engineering tradeoffs

This reader handles one recorded funded spot pair, individual buys, USD fees and itemized USD holds. The itemization and capability revision are synthetic evidence. No claim is made about the shape of a real provider response. The adapter simulates a fixed origin and request metadata, a success/error envelope, nonce and bounded rate responses. Backoff is represented without sleeping. There is no network client, real authentication, paid-source path or credential material.

A changed comparison, unsupported exposure, unresolved commitment or statement collision preserves the last dated facts. These small recordings require a fresh run or correction review for such changes. The reader supports up to ten pages per chain and one restart per feed. Replaying immutable prefixes and full historical comparisons costs more reads as history grows. This keeps a small dataset inspectable and avoids a second set of checkpoints. The diagnostic gap describes the first blocking discrepancy. Confirmed zero is explicit and scope-limited. Unavailable marks and basis remain unknown. The dashboard displays Central and UTC times at browser precision while the API preserves the original offset and up to six fractional digits.

## 9. Regression and verification evidence

All fixture commands used Windows PowerShell Desktop 5.1.26100.10248 from the repository root, local dependencies and isolated Windows PostgreSQL 17.12. Chrome 159.0.8154.113 was the only browser. Python 3.14.6, pytest 9.2.0, Node 24.22.3, npm 11.6.2 and Vite 7.3.8. No setup, private access, external provider requests or owner profile.

### Focused development checks

For the selectors below the exact pytest invocation in each PowerShell process was the following, replacing `<file>` and `<selector>` with each row's values. Fast, Integration and Browser denote `test_fast.py`, `test_integration.py` and `test_browser.py`.

```powershell
Set-Location backend
$env:PYTHONPATH="$PWD/src"
& .venv/Scripts/python.exe -m pytest -p no:cacheprovider -q --tb=short tests/<file> -k "<selector>"
exit $LASTEXITCODE
```

| File | Selector | Result or correction |
| --- | --- | --- |
| Fast | `ARCH1 or ARCH3 or ARCH7 or I02` | The boundary check flagged dictionary `copy` as a storage method. Replaced it with explicit construction. Four passed without relaxing the check. |
| Integration | `I02_T01 or I02_T07 or I02_T06 or I02_T05_page or I02_T09 or M8_ARCH3` | Early development probe. Complete terminal output unavailable. No pass credited from this invocation. |
| Integration | `I02_R1 or I02_T05_T07_cold_copy or I02_T01_T02_T03_T04_T05` | Six passed at that stage, including the blocked preview and cold-copy check. |
| Browser | `I02` then `I02_R1` | Existing case passed. Chrome blocked the new test's string evaluation under CSP. Used a response promise instead. Corrected case passed without a policy change. |
| Integration | `I02_R1_varied or I02_R1_contradictions or I02_R1_opaque or I02_T06_T08` then `I02_R1_contradictions` | Three passed. EUR failed at the earlier scope check. Corrected the expected reason, kept refusal and unchanged-head assertions. Passed. |
| Fast | `I02_R1 or ARCH7` | Two passed. Removed a loop closure flagged by Ruff. |
| Integration | `I02_upgrade_005 or I02_R1_006_upgrade` then `I02_upgrade_005 or I02_R1_resume_and_binding` | 006 carried a valid statement forward. The new 005 test reselected the initial book and advanced its version. Matched the saved request order. Both follow-up cases passed. |

The formatter and static checks used the following commands on changed files. Initial typing diagnostics covered statement rows, optional cursors and nested hold data. The final handoff checked the entire source and tests. The normal script invocation was initially blocked by local PowerShell execution policy. Process-only execution was used for the script calls. No machine setting changed.

```powershell
Set-Location backend
$targets=@('src/ami/bootstrap/account.py','src/ami/bootstrap/api.py','src/ami/bootstrap/main.py','src/ami/bootstrap/refresh.py','src/ami/bootstrap/recovery.py','src/ami/bootstrap/migrate.py','src/ami/modules/operations','src/ami/modules/portfolio','src/ami/modules/market_data','src/ami/workflows.py','tests/test_fast.py','tests/test_integration.py','tests/test_browser.py')
& .venv/Scripts/ruff.exe check --fix @targets
& .venv/Scripts/ruff.exe format @targets
& .venv/Scripts/mypy.exe src
exit $LASTEXITCODE
```

```powershell
node frontend/node_modules/prettier/bin/prettier.cjs --write frontend/src/AccountSources.tsx frontend/src/Portfolio.tsx frontend/src/time.tsx frontend/src/control.ts frontend/src/main.tsx
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ./scripts/Npm.ps1 run build
```

Additional focused evidence used `git ls-files --eol --cached --others --exclude-standard -- backend frontend scripts`. The three affected files are LF with LF attributes. The negative ARCH7 check used `.venv/Scripts/python.exe -B -` in backend with `src` and `tests` on PYTHONPATH. It loaded the actual check via `run_path("tests/test_fast.py")` and patched `Path.read_text` in memory only to omit the `::test_I02_T06_T08` line from the inventory. The check raised `AssertionError("I02")`.

**Additional isolated boundary check, outside the inventory.** From `backend` with `$env:PYTHONPATH="$PWD/src;$PWD/tests"`, ran a temporary PowerShell here-string through `& .venv/Scripts/python.exe -B -u -` with the test harness's local-only audit hook and disposable cluster, environment and client fixtures. Confirmed S1. In a rollback-only transaction, changed the confirmation receipt's reported revision to 99. The verifier refused the altered receipt and accepted revision 1 after rollback. At +8 hours less one second previewed a commitments-only S2. Held an exclusive table lock on `account_receipt`, observed confirmation waiting in PostgreSQL, advanced the clock to +8 hours and released the blocker. HTTP 401, session revoked, one earlier revision and receipt retained. Exit 0. This checked a different wait and deadline from the mandatory +120 s case.

The varied recording used two USD commitments of $50 and $100, one partly filled. The opening reconciled to $2,850 available. The next purchases of 1.5 units at $12 and 3 units at $10 plus $0.09 total fees produced 64.5 units, $2,951.91 settled and $2,801.91 available. Repetition produced no extra revision. Removing the second order left its $100 unresolved. The standard fixture still produces 65 units, $2,949.90 settled and $2,749.90 available.

### Final handoff command

```powershell
$env:npm_config_offline="true"
$env:npm_config_update_notifier="false"
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ./scripts/Check.ps1 -Suite All
```

The parent PowerShell timed the child with `[Diagnostics.Stopwatch]::StartNew()`, captured its streams via `*>&1 | Tee-Object -FilePath .tools/i02-remediation-1-all.txt` and propagated `$LASTEXITCODE`. The log is local and ignored.

**One full run · exit 0.** 30 December 2026, 17:47:44.681–17:58:23.286 UTC−06:00. Elapsed 638.60 seconds, including 631.88 seconds in pytest. Ruff format and lint, mypy, Prettier, TypeScript and the Vite build passed. The 195 collected node IDs all passed.

| Suite | Required | Passed | Failed | Skipped | Missing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fast | 56 | 56 | 0 | 0 | 0 |
| Integration | 123 | 123 | 0 | 0 | 0 |
| Browser | 16 | 16 | 0 | 0 | 0 |
| **All** | **195** | **195** | **0** | **0** | **0** |

The [local log](../../.tools/i02-remediation-1-all.txt) hashes to `2D0416A7F98B93BCFB5DB4BECEA6A7893973B78591235D9C3A0852DAE198DC92`. Retain it locally with this candidate. The original 186 inventory lines, joined by LF with a final LF, still reproduce the original inventory digest. Nine new IDs follow. No extra, duplicate, skipped, failed or expected-failure results. The before and after input digests both matched §12. No second All run.

```powershell
$cases = @(Get-Content -LiteralPath backend/tests/required.txt -Encoding UTF8)
$log = Get-Content -LiteralPath .tools/i02-remediation-1-all.txt
$ids = @($log | ForEach-Object { if ($_ -cmatch '^(tests/.+) PASSED\s+\[\s*\d+%\]

## 10. Migration and recovery

[006](../../backend/migrations/006_observation.sql) was demonstrably used on disposable installations. No persistent adoption is documented. The owner installation was deliberately left uninspected. Keeping 006 intact avoids assuming it was never applied. [007 and its ownership map](../design/11%20-%20Database%20and%20Data%20Structures.md#i02-fixture-storage) preserve earlier history and revoke live sessions on the staged copy. Fresh installations and staged upgrades use schema 7.

A compatible normalized 006 statement can survive. Unbound 006 spot revisions, running, paused or completed work, or staged nonfailed pages cannot be upgraded safely. The staged transaction refuses them. A disposable rollback test preserves revision 6 and the session. The valid upgrade additionally checks retained evidence, unchanged source bytes, paper identities and balances, deployment, stopped generation, grants and sign-in. Earlier callers retain their original request and response obligations. Existing tests now expect schema 7, specify the interrupted UUID and pass the current product check to publication. Stale-claim tests fail if that check is reached.

Keep both copies stopped on uncertainty. Use matching binaries for isolated recovery. Disable intake and withhold the worker while diagnosing an incompatible candidate. Preserve the latest history for forward repair. Do not downgrade, erase evidence, recreate the database or clear the stop. The read-only drill establishes internal consistency against retained facts. It cannot determine whether a complete but older backup is the latest.

## 11. Remaining limitations and advisories

The two I02 advisories are addressed. [M0 backlog](../Backlog.md) B01–B04 and B06 and the earlier R5-06, R5-07, R6-02 and R6-03 advisories retain their dispositions. B05 remains completed. A clean disposable shutdown does not settle the owner's interactive issue. No independent backup comparison, second device, real credential, account, statement, public feed, real venue behavior, model call, paid operation, order, notification or persistent deployment was exercised. The owner walkthrough is outstanding.

## 12. Corrected candidate and inventory

[Specification 0.7](../iterations/02%20-%20Kraken%20Integration.md) on the base in §2. Use Windows PowerShell 5.1 and the [documented method](01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint). The byte inventory includes all nonignored tracked and untracked inputs under backend, frontend and scripts. The nine untracked inputs are migrations 006 and 007, account and refresh bootstrap, both Market Data files, Portfolio application, debt-v1 and AccountSources. Preserve them with the tracked edits. Documentation, ignored builds, local logs and Git attributes are outside this digest.

```powershell
$files = @(git ls-files --cached --others --exclude-standard -- backend frontend scripts | Sort-Object)
$rows = @($files | ForEach-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_).Hash.ToLowerInvariant() + "  " + $_ })
$sha = [System.Security.Cryptography.SHA256]::Create()
[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($rows -join "`n")))).Replace("-","")
$sha.Dispose()
(Get-FileHash backend/tests/required.txt).Hash
```

| Input | Count | SHA-256 |
| --- | ---: | --- |
| Implementation | 64 | `04B8BB980865C84403D77941808196A55BCA5450D07CD498D89951C3A3BA0A28` |
| Mandatory inventory | 195 | `141449953FF86E26757C9E394B2CCF4FC11D2425B16AA2101D15FA1E4BEAC738` |

## 13. Readiness for focused independent review

Ready for focused independent remediation review in the synthetic scope. Match both hashes and the local log before reusing the handoff run under the [verification frequency rules](../iterations/00%20-%20Development%20Standards.md#verification-frequency). Focus on the altered consent ordering, delayed responses, changed bindings, financial variants, interruption and recovery evidence. Verify the corrections independently. No owner policy exception is requested. Acceptance remains the owner's decision after review and walkthrough. Private comparison still requires B01–B03, D4 rights and separate authorization. No closure, rolling planning update, I03 implementation, commit or push was performed.
) { $Matches[1] } })
Compare-Object -ReferenceObject $cases -DifferenceObject $ids -CaseSensitive
$ids | Group-Object -CaseSensitive | Where-Object { $_.Count -ne 1 }
$ids | Group-Object { $_.Split(':')[0] } | Select-Object Count,Name
Get-ChildItem -LiteralPath $env:TEMP -Directory -Filter 'ami-isolated-*' | Group-Object { $_.CreationTime.Date }
```

**Shutdown and cleanup.** The [cluster harness](../../backend/src/ami/bootstrap/cluster.py) required successful PostgreSQL stop, status 3 and no PID before removing its pending marker. No shutdown or teardown error. The before and after checks each found only the 15 pre-existing 27 December disposable directories. No 30 December directory remained. Earlier directories and the owner installation were left untouched. `git status --short --untracked-files=all` and `git diff --check` showed no added build output, credential file or whitespace error. The Git warnings for line-ending conversion outside the implementation inventory do not affect §12.

## 10. Migration and recovery

[006](../../backend/migrations/006_observation.sql) was demonstrably used on disposable installations. No persistent adoption is documented. The owner installation was deliberately left uninspected. Keeping 006 intact avoids assuming it was never applied. [007 and its ownership map](../design/11%20-%20Database%20and%20Data%20Structures.md#i02-fixture-storage) preserve earlier history and revoke live sessions on the staged copy. Fresh installations and staged upgrades use schema 7.

A compatible normalized 006 statement can survive. Unbound 006 spot revisions, running, paused or completed work, or staged nonfailed pages cannot be upgraded safely. The staged transaction refuses them. A disposable rollback test preserves revision 6 and the session. The valid upgrade additionally checks retained evidence, unchanged source bytes, paper identities and balances, deployment, stopped generation, grants and sign-in. Earlier callers retain their original request and response obligations. Existing tests now expect schema 7, specify the interrupted UUID and pass the current product check to publication. Stale-claim tests fail if that check is reached.

Keep both copies stopped on uncertainty. Use matching binaries for isolated recovery. Disable intake and withhold the worker while diagnosing an incompatible candidate. Preserve the latest history for forward repair. Do not downgrade, erase evidence, recreate the database or clear the stop. The read-only drill establishes internal consistency against retained facts. It cannot determine whether a complete but older backup is the latest.

## 11. Remaining limitations and advisories

The two I02 advisories are addressed. [M0 backlog](../Backlog.md) B01–B04 and B06 and the earlier R5-06, R5-07, R6-02 and R6-03 advisories retain their dispositions. B05 remains completed. A clean disposable shutdown does not settle the owner's interactive issue. No independent backup comparison, second device, real credential, account, statement, public feed, real venue behavior, model call, paid operation, order, notification or persistent deployment was exercised. The owner walkthrough is outstanding.

## 12. Corrected candidate and inventory

[Specification 0.7](../iterations/02%20-%20Kraken%20Integration.md) on the base in §2. Use Windows PowerShell 5.1 and the [documented method](01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint). The byte inventory includes all nonignored tracked and untracked inputs under backend, frontend and scripts. The nine untracked inputs are migrations 006 and 007, account and refresh bootstrap, both Market Data files, Portfolio application, debt-v1 and AccountSources. Preserve them with the tracked edits. Documentation, ignored builds, local logs and Git attributes are outside this digest.

```powershell
$files = @(git ls-files --cached --others --exclude-standard -- backend frontend scripts | Sort-Object)
$rows = @($files | ForEach-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_).Hash.ToLowerInvariant() + "  " + $_ })
$sha = [System.Security.Cryptography.SHA256]::Create()
[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($rows -join "`n")))).Replace("-","")
$sha.Dispose()
(Get-FileHash backend/tests/required.txt).Hash
```

| Input | Count | SHA-256 |
| --- | ---: | --- |
| Implementation | 64 | `04B8BB980865C84403D77941808196A55BCA5450D07CD498D89951C3A3BA0A28` |
| Mandatory inventory | 195 | `141449953FF86E26757C9E394B2CCF4FC11D2425B16AA2101D15FA1E4BEAC738` |

## 13. Readiness for focused independent review

Match both hashes and the local log before reusing the handoff run under the [verification frequency rules](../iterations/00%20-%20Development%20Standards.md#verification-frequency). Focus on the altered consent ordering, delayed responses, changed bindings, financial variants, interruption and recovery evidence. Verify the corrections independently. No owner policy exception is requested. Acceptance remains the owner's decision after review and walkthrough. Private comparison still requires B01–B03, D4 rights and separate authorization. No closure, rolling planning update, I03 implementation, commit or push was performed.
