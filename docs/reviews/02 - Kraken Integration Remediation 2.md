# I02 · Kraken integration · Remediation 02

30 December 2026 Central · Specification 0.8 · Codex implementation and self-review · Offline synthetic fixture

## Executive summary

[Independent Review 02](02%20-%20Kraken%20Integration%20Review%202.md#7-remaining-original-blockers) resolved ten of fourteen original findings. This correction addresses the four remaining blockers and both new advisories. The five new regression cases reproduced failures on the previous implementation. Independent regression verification remains open.

**All 200 mandatory cases passed in one final run, exit 0.** The correction keeps the existing transactions and clock samples. Publication and recovery now check the same evidence for confirmed statements, retained balances, instrument terms and order fulfillment. A malformed permission object cannot authorize recorded reads. No migration, added dependency, extra timer or owner installation change.

## Candidate identity

Both candidates are uncommitted working trees over `0598c110edcfcfa3ccc21a2976f57b34da9d8b39`. All hashes in this record are SHA-256. I matched the reviewed build before editing.

| Build | Source, 64 inputs | Mandatory inventory |
| --- | --- | --- |
| [Remediation 01](02%20-%20Kraken%20Integration%20Remediation%201.md), reviewed by Review 02 | `04B8BB980865C84403D77941808196A55BCA5450D07CD498D89951C3A3BA0A28` | 195 · `141449953FF86E26757C9E394B2CCF4FC11D2425B16AA2101D15FA1E4BEAC738` |
| Remediation 02 | `E5459811E239CA1BB742B74D1B641BED5359D87506AE7CB2BEE6D012CE458764` | 200 · `EBEAF4BA7B3936BD5352870B74B7AC19DEA19AFB22A46BCFB0890963F363EAEF` |

Keep the nine untracked inputs with the tracked edits. They are migrations 006 and 007, account and refresh bootstrap, both Market Data files, Portfolio application, debt-v1 and AccountSources. The first 195 inventory lines joined by LF with final LF reproduce the earlier digest. Lines 196–200 append five Integration cases. No change to prior case IDs.

## Findings and regression evidence

Dispositions are implementation conclusions. References below use [backend/src/ami](../../backend/src/ami/) and [test_integration.py](../../backend/tests/test_integration.py). The new test names start with `test_I02_R2_`.

### I02-R1-02 · Resolved · Confirmation timing

**Before.** Review 02 P5 and `confirmation_clock` (line 3004) supplied +119.990, +119.991, +119.992, +120.000 and +119.999 seconds after issue. The old code sampled publication and receipt outside Identity's time history. It returned 200, advanced to revision 1 and retained a receipt exactly at expiry. Review 02 observed that recovery then refused this evidence.

**Correction.** [Account bootstrap](../../backend/src/ami/bootstrap/account.py#L107) uses Identity's existing clock checks for tentative observations. [Identity](../../backend/src/ami/modules/identity/infrastructure.py#L60) merges their maximum and any invalidation with the same session under the final lock. A concurrent request's later maximum cannot be lost. No clock sample was added. The head, tentative revision, receipt and evidence check precede the session lock needed by Stop. A successful new publication requires issue ≤ publication ≤ receipt ≤ final observation < expiry.

**After.** HTTP 409, head 0, zero observations and no account receipt. The maximum stayed at +120, reversal protection persisted, verification succeeded and Stop returned 200. Existing `I02_R1_consent_progress` also verifies Stop during a blocked preview read, refusal at equality and acceptance one microsecond earlier.

### I02-R1-05 · Resolved · Native order fulfillment

**Before.** Review 02 P3 and `order_principal` (line 3050) associated both buys with the open order reporting zero fulfilled. The hold balanced in isolation. The job completed because the fill map never informed commitment reconciliation.

**Correction.** [Portfolio](../../backend/src/ami/modules/portfolio/application.py#L191) groups the already deduplicated purchases by native order in the bound instrument and account. Multiply units by USD price with decimal precision. Known principal is a lower bound when history is partial. For an order present at the last verified boundary, previous fulfillment plus subsequent unique principal must equal closing fulfillment. New historical evidence at or before that boundary cannot add another debit. Fees are reconciled separately. A conflict reports the order, USD amount, reported fulfillment and disputed status.

**After.** $0, $49.99 and $50.01 against $50 of purchases each failed and preserved revision 1. Correct $50 fulfillment left $150 held, $2,799.90 available and $0.10 in fees. A second $50 advance on replay failed. An unchanged replay completed at revision 2 and verified. Existing `I02_R1_varied_economics` covers unrelated orders and pre-existing partial fulfillment.

### I02-R1-09 · Resolved · Retained inputs and no-change receipts

**Financial inputs.** Review 02 P4/P5 showed that the adapter's field check and current product check were absent from replay. The old verifier accepted additional credit used. [Portfolio's common checks](../../backend/src/ami/modules/portfolio/application.py#L143) require exactly the supported balance fields with validated scales and the [Market Data v1 terms](../../backend/src/ami/modules/market_data/public.py#L15) for the retained instrument. The positive source revision remains variable. Only the worker checks current catalogue eligibility. [Recovery](../../backend/src/ami/bootstrap/recovery.py#L80) checks the retained scope and unfinished balance shape and reuses full reconciliation for completed jobs.

`retained_binding` (line 3101) restricted the current product and removed current terms. Revision 1 remained recoverable. Separately adding $120 credit used to the balances or changing the retained base, pair or tick failed verification. Rolling back the isolated changes restored a valid result.

**Receipts.** Starting from published revisions omitted successful no-change imports. P5 and `confirmation_replay` (line 3126) reproduced a retry returning success for a fabricated revision 99. [One read-only check](../../backend/src/ami/bootstrap/account.py#L75) starts from confirmation receipts. It checks book, session, context, preview lifetime and original base. New imports require exact publication, evidence, order of timestamps and outcome. A duplicate must match an identical statement through its base and report that base without another publication. Recovery still rejects orphan revisions. API confirmation checks the single command, including on retry, before the final authorization decision.

The test advanced the head to 2 and time beyond preview expiry. Both changed and duplicate receipts with fabricated outcomes returned 409 and failed recovery. Repaired receipts returned their original revision 1 with the correct duplicate flags. Mismatched session, context, expiry and duplicate flag each failed recovery. A legitimate retry grants no new consent.

### I02-R1-12 · Resolved · Provider permissions

The old adapter applied set conversion to arbitrary permission objects. In P2 and `provider_inputs` (line 3180), a map containing four false values caused 15 dependent reads. [RecordedKraken.inspect](../../backend/src/ami/modules/portfolio/infrastructure.py#L210) now requires a list of strings before checking the exact supported rights. The denied map, missing right and non-string entry each stopped after GetApiKeyInfo with no publication. The ordinary supported list still reached the opening comparison. Existing denial, cost and rotation tests remain registered.

### Advisories

- **I02-R2-01 · Resolved.** The same provider test now accepts `3000` and `3000.00`, and `60.00000000` and `60`, across Balance and BalanceEx. [The adapter](../../backend/src/ami/modules/portfolio/infrastructure.py#L250) compares values after validating USD and unit precision. A real difference still fails. The extended evidence retains its spelling.
- **I02-R2-02 · Resolved.** [README](../../README.md#verification) now reports the current counts. The extraction example in Remediation 01 was interrupted at line 148 by duplicated sections. Use the complete procedure below. To check that historical log, substitute `.tools/i02-remediation-1-all.txt` and use the matching 195-case inventory. Earlier reports remain byte-identical.

## Architectural impact and tradeoffs

Actual impact matched the [pre-implementation assessment](../iterations/02%20-%20Kraken%20Integration.md#remediation-02--pre-implementation-assessment--30-december-2026). **B · Integrative, high regression risk.** Portfolio uses Market Data's public contract. The adapter interprets provider structures. Operations still owns receipts. Bootstrap coordinates the cross-table consistency read without writing either owner's tables. Identity retains time authority and its earlier callers omit the optional interim argument. The Stop path, paper v1, worker claim and product locks, module graph, grants and schema 007 are unchanged.

The explicit v1 pair contract is limited to this recording. A new recording with different product terms would require its own versioned support. The receipt check adds a database read before the final guard. This is small for a personal fixture and avoids a second stored outcome or separate recovery rule. No attempt was made to reconstruct unrecorded history. On uncertainty keep intake and worker offline and preserve the stopped source and evidence for forward repair. Do not downgrade, erase history or reset control.

## Focused development checks

Windows PowerShell Desktop 5.1, backend directory, `$env:PYTHONPATH="$PWD/src"`. Used `& .venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q --tb=short <files> -k "<selector>"`. All database checks used the isolated harness outside the sandbox because of the restricted-token startup failure documented in Review 02. No owner setup.

| Stage | Files under tests and selector | Outcome |
| --- | --- | --- |
| Five new tests before application edits | test_integration.py · `I02_R2` | Five expected failures in 24.30 s, 123 deselected, exit 1. Each reproduced the corresponding review failure. |
| Initial correction | test_fast.py and test_integration.py · `I02_R2 or I02_R1_consent_progress or I02_R1_contradictions or I02_R1_varied or I02_T07 or ARCH1 or ARCH3` | 14 passed in 79.45 s, 170 deselected, exit 0. |
| After adding prior-order delta checks and checking unfinished balances | test_integration.py · `I02_R2_order_principal or I02_R2_confirmation_clock or I02_R1_varied_economics or I02_R1_opaque_restart` | Four passed in 33.07 s, 124 deselected, exit 0. |

Ran Ruff format and check on the seven edited Python files and `.venv/Scripts/mypy.exe src`. Initial mypy diagnosed an untyped value from iterating the balance TypedDict. Explicit typed field reads fixed it. Ruff and mypy then passed. No standalone component suites.

## Verification procedure

Use Windows PowerShell 5.1 from the repository root. Exclude ignored builds and logs from the source inventory. Include untracked inputs. The source digest joins rows without a final LF.

```powershell
git rev-parse HEAD
$files = @(git ls-files --cached --others --exclude-standard -- backend frontend scripts | Sort-Object)
$files.Count
git ls-files --others --exclude-standard -- backend frontend scripts
$rows = @($files | ForEach-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_).Hash.ToLowerInvariant() + "  " + $_ })
$sha = [System.Security.Cryptography.SHA256]::Create()
[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($rows -join "`n")))).Replace("-","")
(Get-FileHash backend/tests/required.txt).Hash
$cases = @(Get-Content -LiteralPath backend/tests/required.txt -Encoding UTF8)
[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($cases[0..194] -join "`n")+"`n"))).Replace("-","")
$sha.Dispose()
Get-ChildItem -LiteralPath $env:TEMP -Directory -Filter 'ami-isolated-*' | Group-Object { $_.CreationTime.Date } | Select-Object Count,Name
"cases=$($cases.Count)"
$cases|Group-Object { $_.Split(':')[0] } | Format-Table Count,Name
```

The final handoff command captures the ignored local transcript. For independent verification on matching bytes, compare the evidence before considering another run under the [frequency rule](../iterations/00%20-%20Development%20Standards.md#verification-frequency).

```powershell
$p='.tools/i02-remediation-2-all.txt'
if(Test-Path -LiteralPath $p){throw 'Preserve prior transcript'}
$env:npm_config_offline="true"
$env:npm_config_update_notifier="false"
Get-Date -Format o
$watch=[Diagnostics.Stopwatch]::StartNew()
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ./scripts/Check.ps1 -Suite All *>&1 | Tee-Object -FilePath $p
$code=$LASTEXITCODE
$watch.Stop()
Get-Date -Format o
"exit=$code elapsed=$($watch.Elapsed.TotalSeconds)"
(Get-FileHash -LiteralPath $p).Hash
exit $code
```

To compare exact logged case IDs without executing the suite, use the following. The difference, duplicate and nonpassing lists should be empty.

```powershell
$p = '.tools/i02-remediation-2-all.txt'
(Get-FileHash -LiteralPath $p).Hash
$cases = @(Get-Content -LiteralPath backend/tests/required.txt -Encoding UTF8)
$log = Get-Content -LiteralPath $p
$ids = @($log | ForEach-Object {
    if ($_ -cmatch '^(tests/.+) PASSED\s+\[\s*\d+%\]\s*$') { $Matches[1] }
})
Compare-Object -ReferenceObject $cases -DifferenceObject $ids -CaseSensitive
$ids | Group-Object -CaseSensitive | Where-Object { $_.Count -ne 1 }
$ids | Group-Object { $_.Split(':')[0] } | Format-Table Count,Name
$log | Where-Object { $_ -cmatch '^tests/' -and $_ -cnotmatch ' PASSED\s+\[\s*\d+%\]\s*$' }
$log | Select-Object -Last 2
```

## Verification results

**One final All run, exit 0.** 30 December 2026, 19:02:56.109–19:15:03.329 UTC−06:00. Elapsed 727.22 s including 719.00 s in pytest. Windows PowerShell Desktop 5.1.26100.10248, Python 3.14.6, pytest 9.2.0, embedded PostgreSQL 17.12, Google Chrome 159.0.8154.113, Node 24.22.3, npm 11.6.2 and Vite 7.3.8. Used installed local dependencies and offline npm settings. Ruff format and lint, mypy, Prettier, TypeScript and the build passed.

| Suite | Required | Passed | Failed | Skipped | Missing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fast | 56 | 56 | 0 | 0 | 0 |
| Integration | 128 | 128 | 0 | 0 | 0 |
| Chrome | 16 | 16 | 0 | 0 | 0 |
| **All** | **200** | **200** | **0** | **0** | **0** |

The [local transcript](../../.tools/i02-remediation-2-all.txt) hashes to `2F564185DBA18A18E314BD4650B611DCC73F3A4B655F4EAB2359C92E114C1F40`. The check above confirmed 200 unique passing IDs with zero case-sensitive differences, extras or nonpassing test lines. Both candidate fingerprints matched before and after. The log stays local and ignored.

PostgreSQL shutdown and temporary cleanup succeeded. [The harness](../../backend/src/ami/bootstrap/cluster.py#L115) requires successful stop, status 3 and no PID before clearing the pending marker. No teardown failure or preserved diagnostic directory. Before focused checks, before All and after All, only the 15 pre-existing 27 December disposable directories were present. The working-tree check found no added credentials, database or generated build output. Earlier reports were preserved. No commit or push.

## Limitations and handoff

**Ready for independent regression verification** of the four corrections on matching bytes. No remaining blocker or new owner policy decision identified by self-review. Reuse the matching All evidence under the verification policy. Check the decision times, comparable principal, receipt replay, historical terms and malformed permissions. The isolated owner walkthrough, acceptance decision and reviewed checkpoint remain separate.

M0 remains conditionally accepted. [B01–B04 and B06](../Backlog.md) and prior I01 advisories retain their dispositions. B05 remains complete. No owner installation, interactive shutdown, second-device isolation, independent backup freshness, actual entitlements or real financial data were verified. No external financial, private, paid, order or Discord operations occurred. **I02-T10 remains BLOCKED** pending B01–B03, verified D4 rights and separate authorization. M1 remains open. No I03 work or rolling planning update.
