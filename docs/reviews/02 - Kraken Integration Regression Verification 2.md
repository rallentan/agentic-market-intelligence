# I02 · Kraken integration · Independent Regression Verification 02

31 December 2026 Central · Codex, independent reviewer · [Specification 0.8](../iterations/02%20-%20Kraken%20Integration.md#remediation-02-implementation) · Offline synthetic fixture

## 1. Executive summary

**PASS for the reviewed scope.** All four remaining blockers and both advisories are resolved. No material regression established. The synthetic candidate is ready for the isolated owner walkthrough. Owner acceptance remains pending.

## 2. Candidate and scope

Reviewed the uncommitted tree over `0598c110edcfcfa3ccc21a2976f57b34da9d8b39`. Applied the [regression procedure](../iterations/00%20-%20Development%20Standards.md#independent-review-procedure) to [Review 02 §7 and §9](02%20-%20Kraken%20Integration%20Review%202.md#7-remaining-original-blockers). Carry forward §6 resolutions for I02-R1-01, 03, 04, 06, 07, 08, 10, 11, 13 and 14. The prior 195-case tree was uncommitted. Its behavior is historical evidence. I inspected the current paths and assertions against the recorded failures.

I applied the [Remediation 02 procedure](02%20-%20Kraken%20Integration%20Remediation%202.md#verification-procedure) in Windows PowerShell Desktop 5.1 before and after verification. Both candidate fingerprints matched and remained unchanged.

| Input | SHA-256 |
| --- | --- |
| 64 source inputs including all nine untracked files | `E5459811E239CA1BB742B74D1B641BED5359D87506AE7CB2BEE6D012CE458764` |
| [200 mandatory cases](../../backend/tests/required.txt) | `EBEAF4BA7B3936BD5352870B74B7AC19DEA19AFB22A46BCFB0890963F363EAEF` |
| First 195 IDs with final LF, matching Review 02 | `141449953FF86E26757C9E394B2CCF4FC11D2425B16AA2101D15FA1E4BEAC738` |
| Local .tools/i02-remediation-2-all.txt | `2F564185DBA18A18E314BD4650B611DCC73F3A4B655F4EAB2359C92E114C1F40` |

## 3. Independently validated and reused

Reused the 30 December `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ./scripts/Check.ps1 -Suite All` run. No suite rerun. The transcript shows successful formatting, lint, type checks and build, 200 collected and **200 unique passes** in 719.00 s of pytest time. Case-sensitive comparison found 56 Fast, 128 Integration and 16 Chrome, zero missing, extra, duplicate, skipped or failed. All five appended Integration IDs passed. Their pre-correction failures are reported by the implementer and consistent with Review 02. I did not independently execute the old build.

The log identifies Win32 Python 3.14.6, pytest 9.2.0 and Vite 7.3.8. Local checks corroborated Desktop 5.1.26100.10248, Python and pytest, embedded PostgreSQL 17.12, Google Chrome 159.0.8154.113, Node 24.22.3 and npm 11.6.2. Browser tests select Chrome.

Exit 0, 727.22 s elapsed, offline npm and successful shutdown are [handoff evidence](02%20-%20Kraken%20Integration%20Remediation%202.md#verification-results). The transcript omits parent exit and individual cluster stops. [Check.ps1](../../scripts/Check.ps1), [fixture gates](../../backend/tests/conftest.py#L23) and [cleanup](../../backend/src/ami/bootstrap/cluster.py#L115) propagate failures and require successful stop, status 3 and no PID. Only the 15 pre-existing 27 December cluster directories remained.

## 4. Independently executed checks

Windows PowerShell 5.1, backend virtual environment, Python `-B` on stdin with src and tests on PYTHONPATH and the local-only gate. Used observed-read-v1 and synthetic S1. The database probe used the disposable harness outside the restricted shell, separate connections, an injected clock and the local test client. Confirmed removal after shutdown.

- **Timing and progress.** Issued S1 at 15:00 UTC on 22 December. Held SHARE on account_receipt and observed the waiting insert in PostgreSQL. Stop reached generation 1 while confirmation remained blocked. Released the wait at +119.999999 s. Confirmation returned revision 1. Publication and receipt both persisted at +119.999998 s, before the +120 s deadline.
- **Historical duplicate.** Published spot revision 2, confirmed S1 again from a new preview, then advanced spot to 3. Retrying three minutes later returned the same duplicate result at base 2. No revision originated from the duplicate preview. The verifier returned head 3 under SET TRANSACTION READ ONLY.
- **Order attribution.** Renamed trade and fee references, split the buys across alpha and beta with $100 each originally open. Fulfillment of $20 and $30 yielded 65 units, $2,949.90 cash, $2,799.90 available and $0.10 fees. Two unique fills survived overlap and replay was identical. Swapping attribution with totals fixed produced a dispute for alpha, $30 known against $20 reported.
- **Recorded scope.** A reordered supported list passed. Four additional unsupported shapes stopped at the initial inspection.

## 5. Original blockers

All four are **nonblocking** on this candidate. Line references below identify reused assertions in [Integration](../../backend/tests/test_integration.py#L3004). Implementation conclusions also reflect static inspection.

| Finding | Disposition | Requirement and evidence |
| --- | --- | --- |
| I02-R1-02 · High | RESOLVED | T07/T09. [Final decision](../../backend/src/ami/bootstrap/account.py#L144) follows tentative work. Identity merges observed maxima and invalidation under the session lock. Final consent requires ordered evidence and exclusive expiry, bounded by the eight-hour session. Denial rolls back tentative effects and preserves invalidation. Lines 3004–3047 reject the original reversal with 409, head 0, no publication or receipt, retained maximum and working Stop. Lines 2695–2712 and §4 cover equality, adjacent success and contention. |
| I02-R1-05 · High | RESOLVED | T03/T04/T06/T08. [Portfolio](../../backend/src/ami/modules/portfolio/application.py#L191) uses unique principal per native order as a floor and checks the exact advance since a prior observation. Fees remain separate. Lines 3050–3098 reject zero, $49.99 and $50.01 against $50, retaining revision 1. Correct partial fulfillment passes without repeat debit. Lines 2798–2888 and §4 cover independent orders and alternate references. |
| I02-R1-09 · High | RESOLVED | T05/T07/T09, ARCH6. [Recovery](../../backend/src/ami/bootstrap/recovery.py#L80) shares balance, v1 product and completed reconciliation checks with publication. Lines 3101–3123 reject contradictory credit and changed base, pair or tick while preserving valid history after catalogue restriction. [Receipt validation](../../backend/src/ami/bootstrap/account.py#L75) checks preview, book, session, context, lifetime, base and exact outcome on recovery and retry. Duplicates require identical prior statement evidence through that base. Lines 3126–3177 reject revision 99 on both paths and inconsistent receipt fields on recovery. §4 confirms a later valid base. The drill performs read-only verification without job execution or publication. |
| I02-R1-12 · Medium | RESOLVED | T01/T08, ARCH4. [Recorded inspection](../../backend/src/ami/modules/portfolio/infrastructure.py#L210) requires a supported string list before dependent reads. Lines 3180–3205 and 2337–2344 cover the original denied object, incomplete, excessive, unknown and valid rights. §4 adds alternate inputs. The adapter uses local recordings only. No private transport or credentials introduced. |

## 6. Advisories

- **I02-R2-01 · Low · RESOLVED.** [Balance comparison](../../backend/src/ami/modules/portfolio/infrastructure.py#L250) validates scale and compares decimal values. Lines 3180–3205 accept equivalent cash and unit spellings. Lines 2930–2948 reject different units.
- **I02-R2-02 · Low · RESOLVED.** [README](../../README.md#verification) lists the correct counts and points to the complete extraction procedure used here. The interrupted historical example remains preserved. All four prior I02 report hashes were unchanged across this review.

## 7. Material regressions

None established within the affected guarantees. No scope expansion required.

## 8. Architectural impact

**B · Integrative, high regression risk**, consistent with the assessment and designs 23–28. The modular monolith retains Portfolio → Market Data public contracts, Identity time authority and Operations receipt ownership. Bootstrap coordinates one shared receipt check. Tentative writes precede the final session lock. Spot publication retains head, claim and product ordering. Shared reconciliation avoids a second stored balance or replay model. No new infrastructure, dependency, migration or control path was needed. Preserve uncertain evidence offline for forward repair.

## 9. Acceptance limits

[M0 conditional acceptance](01%20-%20Application%20Foundation%20Owner%20Acceptance.md) and [backlog](../Backlog.md) unchanged. B01–B04 and B06 remain open, B05 complete and four I01 advisories deferred. No owner installation, interactive shutdown, second-device isolation, independent restore freshness or actual account coverage verified. M1 remains open. **I02-T10 remains BLOCKED** pending B01–B03, D4 rights and separate owner authorization. It is outside the synthetic verdict.

## 10. Final disposition

**PASS.** Proceed to the [isolated owner walkthrough](../../README.md#replay-the-i02-account-example) at owner direction. Record observations, acceptance decision and reviewed checkpoint separately. No acceptance, private access, planning update or I03 work authorized by this review.
