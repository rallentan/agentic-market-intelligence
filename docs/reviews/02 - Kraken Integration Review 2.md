# I02 · Kraken integration · Focused Independent Review 02

**FAIL · 30 December 2026 Central / 31 December UTC**  
Independent reviewer — Codex, separate from implementation and Remediation 01. Offline synthetic scope, specification 0.7.

## 1. Executive summary

**Ten of fourteen findings resolved. Four original blockers remain partially resolved.** Stop committed during a blocked statement write. Changed refresh inputs could not reuse old pages. Nonstandard quantities, references and holds reconciled exactly. The remaining failures affect the evidence the application calls verified.

- **I02-R1-02** — A receipt at the exclusive expiry committed after a clock reversal. The resulting database failed its own recovery check.
- **I02-R1-05** — Two buys were attributed to an open order reporting zero filled.
- **I02-R1-09** — Recovery accepted inconsistent retained financial inputs and a duplicate-import receipt pointing to revision 99 with only one revision present.
- **I02-R1-12** — A malformed permission response with all values false enabled the recorded reads.

The matching **195 passes** remain valid for the cases run. The independent counterexamples prevent owner acceptance and a verified I03 handoff. No separate new blocker or evidence of a wider architectural failure.

## 2. Candidate identity and baseline

Both working trees are based on `0598c110edcfcfa3ccc21a2976f57b34da9d8b39`. HEAD alone cannot identify either build. [Review 01](02%20-%20Kraken%20Integration%20Review%201.md#7-detailed-blocking-findings) §§7–8 supplies the original failures, under specification 0.6. Its file SHA-256 remains `3FE26CC69C808922AA0FF8222DF21F40AF07FC06BD818793D8C518445240C9AD`. [Remediation 01](02%20-%20Kraken%20Integration%20Remediation%201.md) supplies the claims checked here.

| Input | Original SHA-256 | Reviewed SHA-256 |
| --- | --- | --- |
| Source, 63 → 64 files | `A06525109128BF5B8816DAA7B0BE375B06E49004E51D7DEB1FDB44DA648FBEF7` | `04B8BB980865C84403D77941808196A55BCA5450D07CD498D89951C3A3BA0A28` |
| Inventory, 186 → 195 | `5ECDA437C249497EA65DCDB795FD262B190B75F61129D6AACB31B8E4F4B63B06` | `141449953FF86E26757C9E394B2CCF4FC11D2425B16AA2101D15FA1E4BEAC738` |

I used the Windows PowerShell 5.1 procedure in Remediation §12 before and after review. Sort the nonignored cached and untracked paths under backend, frontend and scripts. Hash the UTF-8 rows of lower-case file digest, two spaces and path joined with LF without a trailing LF. Hash the inventory file separately. Both reviewed digests matched [STATUS](../../STATUS.md#i02-verification) and remained unchanged. The first 186 inventory lines with final LF reproduce the prior inventory digest. The original source digest is historical.

The nine untracked inputs are 006 and 007, account and refresh bootstrap, Market Data public and infrastructure, Portfolio application, debt-v1 and AccountSources. I inspected these alongside the tracked code. Attributes, reports and local logs are outside that digest. This report is the sole review edit.

## 3. Scope and rationale

Applied the [development standards](../iterations/00%20-%20Development%20Standards.md#independent-review-procedure), both local engineering policies and [Design 21 decision rules](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md#independent-iteration-review). Checked [I02](../iterations/02%20-%20Kraken%20Integration.md) lines 75–95, 115–187 and 230–262 against the [traceability map](../iterations/00%20-%20Requirements%20Traceability.md#i02i06-planning-coverage), affected callers and [I03 inputs](../iterations/03%20-%20Portfolio%20Management.md#i02-input-mapping).

The changes to the order, receipt, source and replay contracts warranted adjacent tests of those guarantees. No comprehensive restart. Carry forward Review 01 §§12–16 for unaffected paper, deployment, isolation and owner boundaries. Prior execution on changed paths counts only as baseline evidence.

## 4. Verification evidence reused

I independently hashed `.tools/i02-remediation-1-all.txt` to `2D0416A7F98B93BCFB5DB4BECEA6A7893973B78591235D9C3A0852DAE198DC92`. I extracted complete PASSED node IDs and compared them case-sensitively with [required.txt](../../backend/tests/required.txt). **195 collected, 195 unique passes, zero missing, extra, duplicate, skipped, expected failures or failures.** Fast 56, Integration 123, Google Chrome 16. Formatting, lint, types and build passed.

Reused the 30 December `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File ./scripts/Check.ps1 -Suite All` result. The log confirms Win32 Python 3.14.6, pytest 9.2.0, Vite 7.3.8 and 631.88 s pytest time. Checked Desktop 5.1.26100.10248, embedded PostgreSQL 17.12, Chrome 159.0.8154.113, Node 24.22.3 and local npm 11.6.2 against the handoff and runner. Browser tests select Chrome.

**Exit 0, 638.60 s elapsed, offline npm settings and successful teardown** are corroborated handoff records. The transcript has no independent parent exit or per-cluster stop line. [Check.ps1](../../scripts/Check.ps1), `backend/tests/conftest.py:23–54,79–106` and `bootstrap/cluster.py:115–158` propagate failures, require stop, status 3 and no PID, and preserve uncertain clusters. Only the same 15 pre-existing 27 December directories remained. Evidence sufficient under the [frequency rule](../iterations/00%20-%20Development%20Standards.md#verification-frequency). I ran no suite, build or browser again.

## 5. Independent checks performed

I invoked Windows PowerShell Desktop 5.1 with `-NoProfile -NonInteractive -ExecutionPolicy Bypass`. From `backend` I supplied temporary probes on stdin to `.venv/Scripts/python.exe -B -u -` with `src` and `tests` on PYTHONPATH, `gates.local_only`, disposable cluster fixtures, synthetic clients, the application clock and separate API, worker and admin connections. Input was observed-read-v1 or S1. Database variations used independent template copies. §§6–7 give locations and precise mutations.

| Probe | Distinct evidence observed |
| --- | --- |
| P1 · Progress | Hold PostgreSQL SHARE on account_receipt. Wait for the confirmation INSERT in pg_stat_activity. Same-session Paper A switch returned 200 and Stop reached generation 1 **before** releasing the blocker. Confirmation then returned 409. Head, observed rows and account receipts all zero. |
| P2 · Source | Override RecordedKraken.recording one field at a time with the ordinary worker. Different decimal spellings failed before staging. False-valued permission map published the opening. |
| P3 · Continuation and identity | Alter the second ledger description of F1 to 0.05. Conflict retained head 1. Pause the next run after three pages. Resume with O1, its hold and availability coherently changed to 150, 150 and 2799.90 USD. Pin refused the changed comparison with exactly three pages and head 1. A fresh run with misattributed fills passed incorrectly. |
| P4 · Alternate replay | At 15:10 UTC on 22 December open, then advance one second per refresh. Prefix trade, fee and order IDs with X-, Q- and Y-. Use K9 and the quantities in §11. Heads 1, 2, 2. Check intact, individually altered and rolled-back inputs using verify. |
| P5 · Consent and recovery | Inject millisecond clock reversal through app_for. Separately confirm S1 twice from distinct previews, alter only the duplicate receipt, verify read-only and retry. Also check a committed input contradiction in another isolated database. |
| P6 · Pure boundaries | Checked offset conversion, precision, liabilities, restarted ledger continuation and missing registration in memory. No test or inventory writes. |

The sandbox initially prevented PostgreSQL startup (restricted-token errors 87/3). No application result credited. The external status check lacked directory access, with no matching process or listener. In the creating context, pg_ctl status returned 3, no PID. I confirmed the specific temporary path and removed it. Completed database probes ran outside the sandbox using the same isolated harness, exited 0 and confirmed directory removal. Product failures below were measured responses. Earlier directories were untouched.

## 6. Disposition matrix

Severity is the original impact rating. Blocking is the current decision. Backend paths below are relative to [backend/src/ami](../../backend/src/ami/). **A** = [Portfolio application](../../backend/src/ami/modules/portfolio/application.py), **R** = [Portfolio infrastructure](../../backend/src/ami/modules/portfolio/infrastructure.py), **O** = [Operations infrastructure](../../backend/src/ami/modules/operations/infrastructure.py). **I**, **F**, **B** refer to [Integration](../../backend/tests/test_integration.py), [Fast](../../backend/tests/test_fast.py) and [Browser](../../backend/tests/test_browser.py) test line numbers. UI paths are under [frontend/src](../../frontend/src/).

| Original | Severity | Disposition | Blocks | Requirement, correction, regression and boundary |
| --- | --- | --- | --- | --- |
| I02-R1-01 | High | RESOLVED | No | T07/T09. Permissive dates and uncontained render errors blanked Stop. A67–113, bootstrap/api.py:74–83, time.tsx:13–33 and AccountSources.tsx:115–129 validate, identify fields and isolate damage. I2671–2688, B1004–1021. P6 accepted leap day with +05:45 and six digits, refused +01:60 and UTC underflow. |
| I02-R1-02 | High | PARTIALLY RESOLVED | Yes | T07/T09. Moving waits before the final guard restored progress and ordinary expiry. I2695–2712, P1. Intermediate timestamps can still disagree with that decision, P5. |
| I02-R1-03 | High | RESOLVED | No | T05/T08/T09. Per-claim comparisons lost the original binding. A143–159, R466–478, bootstrap/refresh.py:54–77 and workflows.py:145–153 pin evidence and lock current terms. I2715–2795,2930 and P3 cover changed claimant inputs and late restriction. P6 rejected Boolean revision. Permission parsing is counted in 12. |
| I02-R1-04 | High | RESOLVED | No | T03/T04. Historical cutoff previously bypassed identity. A365–401 checks aliases and economics before separating acquisitions from new debits. I2855–2868,2913–2949 and P4 retain renamed opening history with no repeat debit. |
| I02-R1-05 | High | PARTIALLY RESOLVED | Yes | T03/T04/T06/T08. R247–268, A162–180,239–264,365–408 now validate both balances, positions, times and fees. I2895–2949, P3/P6. An order reference is still only syntax at the fill boundary. |
| I02-R1-06 | Medium | RESOLVED | No | T02. ID alone previously admitted wrong terms. A123–159, market_data/public.py:4–26 and migration 007:18–34 bind pair, alias, account, quote, status, lot and tick at intake and publication. I2782–2795,2925–2929, B971–973, P6 zero lot refused. Historical replay gap counted in 09. |
| I02-R1-07 | Medium | RESOLVED | No | T03/T06. A182–236, R257–268 replace literal O1 equality with itemized open USD reconciliation, unresolved details and prior-order retention. I2798–2886 and P4 cover multiple orders, partial and missing holds, a different single order and one deduction. Fill attribution counted once in 05. |
| I02-R1-08 | Medium | RESOLVED | No | T05/T08. A267–330 and R480–498 follow links instead of sorting. I2523–2577,2952 onward and F587–661 cover crashes, z→a, loops and expiry. P6 interrupted after a restarted prefix, reversed storage order and resumed only the pending token. |
| I02-R1-09 | High | PARTIALLY RESOLVED | Yes | T05/T07/T09, ARCH6. bootstrap/recovery.py:45–128 now replays completed jobs and checks source links. I2604–2664,2887–2892 reject impossible cash and broken links. P4/P5 show unchecked inputs and no-change receipts. |
| I02-R1-10 | Medium | RESOLVED | No | T05/T09. O216–237,249–280 and workflows.py:124–142 replace action-only matching with interrupted UUID and scoped receipts. I2715–2779 shows two waiting admissions, one run, two receipts and wrong or terminal targets refused. P3 exercised the eligible path. |
| I02-R1-11 | Medium | RESOLVED | No | T07. AccountSources.tsx:140–239,356–390 and control.ts:141–152 bound delayed responses and invalidate on revision or time. B939–1003 covers a newer head, held response, expiry and successful fresh consent. Portfolio.tsx:169–171 remounts on version change. |
| I02-R1-12 | Medium | PARTIALLY RESOLVED | Yes | T01/T08, ARCH4. R166–246,270–274 now interpret error envelopes and bound history options behind A47–50. F569–661 and I2380–2403 cover denied calls, retry and malformed pages. P2 exposed unverifiable scope passing through the same boundary. |
| I02-R1-13 | Low | RESOLVED | No | ARCH7. F277–290 checks registered I01 and I02 groups. P6 omitted the T01–T05 Integration registration in memory. The check raised I02. T10 remains separate. |
| I02-R1-14 | Low | RESOLVED | No | Checkout reproducibility. .gitattributes:2–11 and git ls-files --eol agree for all 64 inputs, 57 LF and 7 CRLF. api.py, operations/public.py and workflows.py now have LF rules and bytes. Future checkpoint comparison remains due. |

## 7. Remaining original blockers

### I02-R1-02 · High · Statement timing

[I02 lines 92, 158, 173](../iterations/02%20-%20Kraken%20Integration.md#statement-path) and [Design 28 §4](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence) require exclusive expiry and consistent evidence. In P5 issue S1 at 15:00 UTC. Supply the following confirmation samples in seconds after issue.

| Initial guard | Initial final sample | Tentative publication | Receipt | Final guard |
| ---: | ---: | ---: | ---: | ---: |
| 119.990 | 119.991 | 119.992 | 120.000 | 119.999 |

**HTTP 200, revision 1, duplicate false.** The durable receipt equaled expiry. Read-only verification immediately returned “Unverified observation source” without any database fault injection.

`workflows.py:132–141` samples publication and receipt outside Identity. `bootstrap/account.py:95–122` validates only the final guarded sample against the preview and session history. The one-millisecond reversal after the recorded deadline escapes that comparison. `bootstrap/recovery.py:54–59` correctly requires a strictly earlier receipt. The ordinary import can thus produce unrecoverable evidence.

Carry the tentative times through final validation. Require issue ≤ publication ≤ receipt ≤ final observation < expiry, retain applicable clock invalidation and roll back on disagreement. Keep the blocking writes ahead of the session guard. Retest P1, P5, strict equality and the successful just-before case with recovery.

### I02-R1-05 · High · Contradictory native activity

[I02 lines 144–146,165–169](../iterations/02%20-%20Kraken%20Integration.md#refresh-sequence) and [Design 10 lines 58–61](../design/10%20-%20Kraken%20Integration.md#4-bootstrap-and-recovery) require agreement across fills, orders and reservations. From the normal opening change every T1 and T2 trade description, including overlap, from order O2 to O1. Keep all amounts and fee links.

**Four pages, complete revision 2, 65 units, $2,949.90 settled and $2,749.90 available.** O1 still reported original $200, filled $0 and remaining $200 at 15:05 despite $50 of identified purchases. Direct verification also accepted revision 2.

A182–236 checks each order against its hold. A249 and A376–408 never compare unique buys with the matching order's reported execution. Both local sums can pass while the owner and I03 receive mutually incompatible commitments and fills. Compare known principal in the same currency against reported fulfillment for the same native ID. If attribution cannot be established, return a scoped discrepancy and retain the head. Allow consistent partial fills and separate orders. Do not infer missing history or charge fees twice.

### I02-R1-09 · High · Incomplete recovery validation

[Design 11 lines 20–24](../design/11%20-%20Database%20and%20Data%20Structures.md#i02-fixture-storage) requires verification of normalized inputs, results and statement receipts. Two paths skip relevant evidence.

1. **Inputs.** Starting with P4's completed incremental job, change one `observation_input.evidence` field at a time in rollback-only transactions. Cash of zero failed as expected. Adding `balances.credit_used = "120.00"` beside zero credit used in positions passed. Changing `scope.terms.base` to OTHER while retaining COINUSD and the same instrument also passed. The intact rollback passed. On a separate standard opening, commit just the extra credit field. A fresh read-only transaction accepted revision 1. R251–256 would refuse that balance shape and A123–134 checks the product when publishing. Recovery lines 108–126 call check_scope and reconcile without equivalent shape and identity checks. A replay can therefore certify evidence the worker could never accept. Share the normalized balance schema and validate retained base against the supported historical binding. Avoid retroactively imposing today's eligibility on old evidence.
2. **Receipts.** Import S1 and reimport it with a new preview and command. Both return revision 1, the second with duplicate true. Change only that receipt's outcome revision to 99. Read-only verification returned head 1. Retrying the original duplicate command returned **revision 99, duplicate true**. Recovery lines 49–60 start from published revisions, so a no-change receipt is never visited. O216–231 returns its stored outcome. Check confirmation receipts against preview, session, context, lifetime, base and identical prior statement for duplicates. Reject impossible outcomes while allowing genuine no-change imports.

These are isolated consistency tests. Neither failure requires knowledge of a fresher backup. Preserve the stopped source for forward repair.

### I02-R1-12 · Medium · Unverified recorded permission scope

[I02 lines 121–131](../iterations/02%20-%20Kraken%20Integration.md#3-adapter-and-permissions) requires refusal before ingestion when scope cannot be verified. In both GetApiKeyInfo responses replace the normal list with `{"funds":false,"orders":false,"trades":false,"ledger":false}`. Keep identity, revision and cost unchanged.

**Two staged pages, complete revision 1 and $2,800 available.** R210–220 converts the value directly to a set. For an object this retains the keys and discards every denial. This unsupported shape must establish no access. Require the recorded list of strings before comparing allowed rights, reject malformed scope before dependent reads and test a valid list alongside this case. The consequence is false synthetic coverage. No live access occurred.

## 8. Newly established blocking findings

None separately numbered. The new examples test the same timing, cross-record agreement, replay and provider interpretation obligations raised in Review 01. Each is counted once.

## 9. Advisory findings

- **I02-R2-01 · Low · Nonblocking.** P2 returned cash `"3000"` from Balance and `"3000.00"` from BalanceEx. R251–256 refused equal amounts with “Balance sources disagree”, zero pages and head 0. This fails conservatively. Compare validated full-precision decimal values where scale alone may vary, preserving source spelling.
- **I02-R2-02 · Low · Nonblocking.** README line 101 lists 55/116/15. Remediation 01 lines 148–184 interrupt the ID extraction example with duplicated §§10–13. Use the inventory counts and intact §12 fingerprint procedure. A later editorial correction would prevent copying a broken command. Historical reports remain unchanged.

## 10. Architectural consolidation and complexity

**B · Integrative, high regression risk**, consistent with the revised assessment. Designs 23–27 support this ownership split. Portfolio imports Market Data's public types and owns the comparison. Provider names, envelope, origin, request path and nonce handling stay in the adapter. Operations owns jobs and receipts. Bootstrap composes ports and transactions. Identity and Policy retain control authority. One worker, one database, no new module cycle, service or dependency found.

The immutable run input, restart flag and product read lock each solve a demonstrated continuity problem. Sharing the page walk and arithmetic reduces drift. The remaining drift is at admission to those rules, in receipt coverage and in separately sampled times. Correct those checks locally. No second financial model or coordinator is warranted. ARCH1–3, 5 and 7 retain supporting evidence. ARCH4 and 6 remain affected by §7.

## 11. Financial correctness

`modules/portfolio/domain.py:14–23` parses bounded decimal strings. A333–338 uses precision 40. P6 admitted 0.00000001 units and refused the ninth place, unknown credit, nonzero debt and an unmatched movement. Acquisition time and first page observation remain separate. Historical purchases and charges contribute provenance only. Mark and missing basis remain unknown.

P4's K9 was $20 less $2.75 filled, leaving $17.25 held. Availability opened at $2,982.75. Purchases of 0.125 × $16 and 3.25 × $12 cost $41 plus $0.10 fees. The reader returned 63.37500000 units, $2,958.90 settled and $2,941.65 available. Repetition added no revision. This confirms general arithmetic within the funded USD recording. It does not establish cross-record consistency in §7. No valuation, debt netting or unsupported product support assumed.

## 12. Concurrency and recovery

- **Consent** uses initial authentication, head, tentative work and final session lock. Stop uses session then deployment. P1 establishes progress through a later wait than I2697–2710. The handoff's eight-hour denial is reused supplementary evidence. P5 limits the timing conclusion.
- **Admission and publication** use head then active job. Publication also takes a shared product lock. O282–316 fences book, claimant, generation, base, scenario and deadline, including at finish. The head, revision and outcome share a transaction. I2454–2467,2475–2520,2583–2601 cover competing publication, claimant reuse and switch. Provider calls stay outside those locks. A failed comparison retains the prior dated head.
- **Continuation** uses durable feed links and one restart. P6 requested empty → `9/+=?` → expiry → empty → `3/+=?` interrupted. Resuming requested only `3/+=?`, ended with null cursor and F0/F1/F2. First page receipts survive overlap. Feed boundaries, receipt instants and publication times have distinct meanings. A fixed replay does not establish live endpoint timing.
- **Recovery** uses a stopped copy and read-only transaction at bootstrap/recovery.py:17–28. I2604–2664 supplies physical restart evidence. My new faults used the same verifier on disposable databases, without a second physical drill. A successful internal comparison cannot establish backup freshness.

## 13. Migration 007

[007](../../backend/migrations/007_intake.sql) lines 1–47 and the Design 11 owner map agree. Session purge invalidates outstanding consent. Compatible statements and unstarted work may survive. Running, paused or completed 006 refreshes, spot revisions and staged nonfailed work lack the binding and are deliberately refused. Failed diagnostics establish no holdings. I compared the 006 and 007 control views after substituting the schema version. They matched.

`bootstrap/main.py:54–85` stages a sibling and drills it. I300–482,1339–1376,2290–2291,2667–2668 support rollback on incompatible work, original file hashes, retained deployment and stopped generation, paper identities and balances, S1, grants, sign-in and saved v1 responses. The 006 statement test uses the current writer on schema 6. It establishes compatible normalized evidence only. No demonstrated rejection of a supported history. The staging policy matches the runbook, subject to the verifier limitations in §7. Keep uncertain copies offline. Never downgrade, clear Stop or reseed.

## 14. Dashboard

Reused Chrome evidence B888–1021 and inspected the actual render paths. AccountSources lines 251–306 separate last verified facts, actual held orders, failed attempt and gap details. Lines 392–405 separate capability, eligibility, pricing and route. time.tsx preserves the supplied HTML instant. Malformed stored dates receive local feedback and broken rows fall back to the source panel while keyboard Stop still commits. requests.ts:43–73 ignores aborted polls. Context remount, deadline and revision checks address known stale consent. The UI cannot warn about a contradiction the worker labels successful.

## 15. M0 restrictions

[M0 remains conditionally accepted](01%20-%20Application%20Foundation%20Owner%20Acceptance.md). [B01–B04 and B06](../Backlog.md), B05 complete and I01 advisories R5-06, R5-07, R6-02 and R6-03 retain their dispositions. M1 remains open. **I02-T10 remains BLOCKED**, excluded from this verdict. No owner installation, real credentials, financial account, external provider, paid service, Discord, order or money movement. Interactive shutdown, second-device isolation, independent restore freshness and real entitlements remain unverified.

## 16. Owner acceptance and I03 readiness

**Not ready.** T02 product separation and T09 control progress and fencing are supported. T01/T08 scope interpretation, T03/T04/T06 financial agreement, T05 replay and T07 consent and receipts remain affected. Keep the dated S1 scope and separate `backend/tests/debt-v1.json` example independent. I03 must not rely on these observations as verified inputs until the blockers close.

## 17. Remaining owner obligations

After independent clearance, perform the [isolated walkthrough](../../README.md#replay-the-i02-account-example). Inspect the hold, dated S1 and unknown bases, interrupt and identify the last trusted boundary, Stop, resume, verify both fills, repeat, check Paper A at $12,000 and demonstrate missing access or an unknown product. Record actual observations, owner decision and reviewed checkout bytes. At close reconcile I03, detail I04, extend through I07 and update status and traceability. D1 and D4 remain open. Any private comparison additionally requires B01–B03, verified D4 rights and separate owner authorization.

## 18. Decision and next action

**FAIL. Await owner direction for a focused correction of I02-R1-02, 05, 09 and 12.** Preserve the failing examples and valid counterparts. After executable changes, obtain one successful All result for the corrected candidate and independently verify the affected guarantees. No remediation, acceptance, checkpoint, planning update, I03 work or publication performed.
