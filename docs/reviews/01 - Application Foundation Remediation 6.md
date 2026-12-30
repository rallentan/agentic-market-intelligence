# Iteration 01 — Application Foundation · Remediation 06

30 December 2026 · Codex implementation and self-check · Regression verification under Software Review and Verification v1.0 · M0 open

## Decision and scope

**R6-01 corrected in the implementation. Independent regression verification is pending.** [Review 06 §3](01%20-%20Application%20Foundation%20Review%206.md#3-blocking-finding) classified this as Medium and blocking under [I01 §5](../iterations/01%20-%20Application%20Foundation.md#required-extensions-after-review-05), T08 and ARCH6. This correction affects one Operations recovery decision. The other Review 06 conclusions carry forward within their original scope.

## Cause and correction

A worker tick records the heartbeat and claims any due, incomplete opening job in one transaction. Failure renews the lease for 30 seconds. Success completes the job. An aborted transaction leaves no committed heartbeat. Recovery checked the failure’s activity interval and lease duration separately. An older pair could therefore pass with a heartbeat at its deadline. Review 06 demonstrated a retry at +31 instead of +60 on a deliberately damaged fixture.

[Operations](../../backend/src/ami/modules/operations/infrastructure.py#L144) now additionally requires `failed_at <= last_seen < lease_until` for an incomplete job with activity. Equality at the *current* deadline means a committed tick would have renewed or completed the job. The check uses the recorded pulse, so an offline interval alone cannot invalidate the lease. Both direct verification and the [stopped-copy drill](../../backend/src/ami/bootstrap/recovery.py#L27) already use this verifier.

No changes to scheduling, locking, transaction boundaries, Stop, inherited activity intervals, completed-job checks, migrations, dependencies or interfaces. Historical retry totals remain diagnostic. The check reconstructs no attempts.

## Regression evidence

I ran the following from `backend` with `PYTHONPATH` pointing to `backend/src` in Windows PowerShell 5.1, using only disposable PostgreSQL fixtures.

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q --tb=short tests/test_integration.py::test_R6_pending_lease
```

| Stage | Observed result |
| --- | --- |
| Before correction | Expected failure at the direct rejection assertion, line 2198. No RuntimeError was raised. The case stopped before the damaged cold drill. Review 06 independently recorded both incorrect acceptances. Exit 1, 17.97 s pytest, 22.30 s wall. |
| After correction | One pass including direct and cold rejection. Exit 0, 16.97 s pytest, 18.53 s wall. No new AMI temporary directories remained after either run. |

The [new case](../../backend/tests/test_integration.py#L2122) uses actual ticks with fixed UTC offsets and restores the missing mark before verification. Direct and stopped-copy checks accept the failure at 0 with pulse +29 and deadline +30, then a real restart and failure at +30 with deadline +60. Two branches start from the same stopped, renewed fixture.

- **Intact.** At +31 the job remains pending until +60. At +60 it completes. A +90 tick leaves the original completion, no lease and one verification audit.
- **Damaged.** Only the failure time and lease revert to 0 and +30. The heartbeat stays at +30 and the counter is untouched. Authenticated Stop commits stopped generation 1. Both verification paths reject the job evidence.

## Handoff evidence

All 55 implementation inputs were untracked on base `f815fa6171bcb23f461801c0dc6e1e38aa63621f`. I included the untracked files using the [Remediation 05 fingerprint procedure](01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint).

| SHA-256 | Reviewed baseline | Corrected candidate |
| --- | --- | --- |
| 55 inputs | `C9FE9F39AF313A166288BA652513F244B59E84D78516BF5C2F7D7975B1E45CE0` | `ADE00E2DAC2182AA327DD1B08CA1759470A905C1309EB10574E4AF9D5EFB88BA` |
| Mandatory inventory | `9F7881EE0F99DDDA127B267E75F6397CE05D40D989B820B246ADE97B4F494599` | `9B3AFDF283C11CBF7D2BD9FF9D20E0351C51AC91E1916723043198515BFAF0A0` |

The first 175 entries still hash to the original inventory. The single added ID is `tests/test_integration.py::test_R6_pending_lease`. Earlier assertions remain intact.

I ran `.\scripts\Check.ps1 -Suite All` once on the corrected candidate on 30 December 2026, 00:06:01–00:13:23 CST. Windows PowerShell Desktop 5.1.26100.10248, Google Chrome 159.0.8154.113, PostgreSQL 17.12, Python 3.14.6, pytest 9.2.0 and Node 24.22.3. Existing locked tools were available. No Setup or separate suite runs.

**176 passed in 431.63 s of pytest time, 441.60 s wall time. Exit 0.** Ruff formatting and lint, mypy, Prettier, TypeScript and the Vite build passed. I compared the emitted passing IDs with the inventory. Fast 54, Integration 108, Chrome 14. All 176 were unique with zero missing, extra, failed, skipped or expected-failure cases. PostgreSQL teardown required confirmed exit and PID removal. No new AMI temporary directories remained. The source and inventory hashes matched before and after the run.

## Files and next decision

Changed `backend/src/ami/modules/operations/infrastructure.py`, `backend/tests/test_integration.py`, `backend/tests/required.txt`, `STATUS.md`, `docs/iterations/00 - Requirements Traceability.md` and `docs/iterations/01 - Application Foundation.md`. Added this report. Historical reports remain unchanged.

The four advisories stay deferred. Review 06 labels them R6-02 (health warning), R6-03 (guide counts) and the carried R5-06 and R5-07 (time-zone and SQL checker limits). No advisory work was included.

The independent reviewer should match the candidate and inventory, reuse the handoff evidence and verify R6-01 and its immediate boundaries. Owner walkthrough, physical shutdown and restart, second-machine isolation, independent restore comparison, reviewed checkpoint and owner decision remain open. No owner installation, external account or paid service was used. I02 remains in planning.
