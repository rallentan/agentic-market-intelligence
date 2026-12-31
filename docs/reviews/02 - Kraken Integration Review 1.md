# I02 · Kraken Integration · Independent Review 01

30 December 2026 · Codex, independent review session · Comprehensive technical review of specification 0.6

## 1. Executive summary

**FAIL. Six High and six Medium findings block acceptance. Two Low findings are advisory.** The recorded example reconciles exactly. Paper balances, the deployment Stop record and the original worker survived the exercised upgrade and restarts. All 186 mandatory tests passed in the matching handoff.

The independent checks found failures outside those assertions. Chrome lost the whole dashboard, including Stop, after accepting a statement date. A stalled confirmation delayed Stop and consumed an expired preview. Refreshes published contradictory financial evidence and reused pages after a source change. A stopped-copy drill accepted zero settled cash alongside $200 held and $2,749.90 available.

Keep this candidate available for diagnosis. Return the synthetic path for correction before the owner walkthrough or I03 handoff. No finding depends on live access, an outstanding I01 exception or completion of T10.

## 2. Candidate identity and review scope

| Item | Independently established |
| --- | --- |
| Reviewed I01 checkpoint | `cbd8f68dc92186c666e2da59de37f1ce565e3d9b` |
| Branch and I02 base | `main` at `0598c110edcfcfa3ccc21a2976f57b34da9d8b39`. No changes under backend, frontend or scripts between these two commits. The implementation is in the working tree. |
| Implementation SHA-256 | `A06525109128BF5B8816DAA7B0BE375B06E49004E51D7DEB1FDB44DA648FBEF7` |
| Mandatory inventory SHA-256 | `5ECDA437C249497EA65DCDB795FD262B190B75F61129D6AACB31B8E4F4B63B06` |
| Handoff log SHA-256 | `A908FDBBEA0719684007E2793C420E1A7E363C56FE717343E7A50C69E485FAD2` for the ignored local `.tools/i02-handoff-1.txt` |
| Input population | 55 tracked and 8 untracked. The latter are migration 006, bootstrap account and refresh, both Market Data files, Portfolio application, debt-v1 and AccountSources. Included all eight. |

The working tree and inventory match [STATUS](../../STATUS.md#i02-verification). I reviewed the new files, changed and unchanged callers, earlier migrations, grants, fixtures, tests, client, scripts, runbook and handoff documents. The source hash excludes documentation, build output, ignored dependencies and the review. I repeated both fingerprint checks at close with the same results. The report is the sole project edit.

The first delivery connects a new module, durable jobs, account intake and owner commands across existing boundaries. This warrants comprehensive review under the [standards](../iterations/00%20-%20Development%20Standards.md#independent-review-procedure) and [Design 21](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md#independent-iteration-review). I used the contributor guide, README, status, backlog, interview, plan, traceability, I01 0.9, [I02 0.6](../iterations/02%20-%20Kraken%20Integration.md), [I03 0.1](../iterations/03%20-%20Portfolio%20Management.md), the M0 decision and Regression Verification 06. Relevant designs were 00–02, 06, 09–12, 15, 20–28. Both local organizational standards were available and consulted. The interview governs owner choices. The I02 synthetic limits govern this verdict.

## 3. Verification methodology

Initial file and shell inspection identified a PowerShell 7 host. I explicitly invoked Windows PowerShell Desktop 5.1.26100.10248 for fingerprinting and all fixture verification. I checked `git status --short --untracked-files=all`, `git rev-parse HEAD`, the checkpoint comparison, `git ls-files --eol` and the [documented hash procedure](01%20-%20Application%20Foundation%20Remediation%205.md#3-implementation-baseline-and-source-fingerprint). This equivalent PowerShell uses the file bytes on disk, Windows sorting, two spaces, UTF-8 and LF separators without a final newline.

```powershell
$files = git ls-files --cached --others --exclude-standard -- backend frontend scripts | Sort-Object
$rows = $files | ForEach-Object {
    (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash.ToLowerInvariant() + '  ' + $_
}
$sha = [System.Security.Cryptography.SHA256]::Create()
$bytes = [Text.Encoding]::UTF8.GetBytes(($rows -join "`n"))
[BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-', '')
$sha.Dispose()
(Get-FileHash -LiteralPath backend/tests/required.txt -Algorithm SHA256).Hash
```

I derived balances from independent decimal sums and expected outcomes from the current scope, authorized context, strict deadlines, visible wait order, generation and original revision. I used four kinds of evidence throughout.

- **Reused** means I checked the matching run, its assertions and supporting record. I did not execute that run.
- **Reproduced** means I observed the result on this candidate using independent inputs, barriers or a different entry point. Injected cases use the project's recording interface or isolated database faults. They do not describe a live provider or a normal owner action.
- **Inspection** means the conclusion follows from a code, schema, contract or documentation path. It carries no claim of dynamic execution.
- **Unverified** identifies remaining limits. I treated a gap alone as inconclusive unless a mandatory rule or concrete risk was established.

## 4. Existing evidence validated and reused

The handoff command was `powershell.exe -NoProfile -NonInteractive -File ./scripts/Check.ps1 -Suite All`. I reused it once under the [frequency rules](../iterations/00%20-%20Development%20Standards.md#verification-frequency). No full or component suite was rerun.

| Suite | Required | Distinct logged passes | Difference |
| --- | ---: | ---: | ---: |
| Fast | 55 | 55 | 0 |
| Integration | 116 | 116 | 0 |
| Google Chrome | 15 | 15 | 0 |
| Total | 186 | 186 | 0 |

I extracted each verbose pytest node ID ending in PASSED with a progress percentage and compared case-sensitively with [required.txt](../../backend/tests/required.txt). All 176 earlier IDs remain in order. Ten were appended. No duplicate, missing, extra, skipped, expected-failure or failed case. The log records 186 collected and passed in 501.77 s, Ruff formatting and lint, mypy, Prettier, TypeScript and Vite success. The built asset names and lengths agree. Python 3.14.6 and pytest 9.2.0 are in the log. Local checks found Python 3.14.6, Node 24.22.3, PostgreSQL 17.12 and Google Chrome 159.0.8154.113. The runner requires Desktop PowerShell, the browser harness selects Chrome and the database harness uses the pinned local installation.

Exit 0 and cleanup are attested in STATUS, consistent with the complete transcript, the [runner](../../scripts/Check.ps1), [pytest gate and fixture teardown](../../backend/tests/conftest.py) and [cluster checks](../../backend/src/ami/bootstrap/cluster.py#L115). A failed pytest exit raises, teardown errors affect the run, shutdown requires controller status 3 and no PID, and uncertain directories are retained. No isolated directory from that 30 December run was present. The 15 pre-existing matching directories dated 27 December were untouched. The transcript itself has no separate shell exit or per-cluster shutdown lines. I did not witness the handoff teardown. I also credit STATUS’s separate two-admission barrier observation as reported supplementary evidence.

## 5. Independent checks performed

I ran temporary probes from `backend` through `powershell.exe -NoProfile -NonInteractive` with `src` and `tests` on PYTHONPATH and the probe text on stdin to `.\.venv\Scripts\python.exe -B -u -`. I used the local-only audit hook, synthetic sign-in, application routes, worker entry point, production migrations and separate administrative, API and worker connections to disposable clusters. I used the build from the matching run. The Chrome check used a temporary HTTPS server on loopback, the fixture certificate pin, an isolated browser context and a local-only page route. No project test file or inventory was edited.

| Probe | Setup and evidence |
| --- | --- |
| P1 · Source variations | Changed individual recorded fields through the injected reader factory. Inspected returned facts, staged rows, durable jobs and revisions. Included conflicts within opening history, across the overlap and across a resumed claim. |
| P2 · Guard order | Started at 22 Dec 2026 15:00 UTC. Used independent PostgreSQL blockers, `pg_stat_activity`, `pg_blocking_pids`, worker and API futures and a controlled clock. Forced both publication orders, preview and session edges, competing confirmations, switch, capability change and worker takeover. |
| P3 · Owner view | Used Google Chrome with the keyboard at 1250 × 900. Reviewed the rendered page, request destinations, visible controls and status, then a second authorized synthetic statement and reload. |
| P4 · Upgrade and recovery | Built a stopped 005 fixture with both paper openings. Staged 006. Applied the saved v1 caller to the upgraded database. Ran opening, S1 and interrupted refresh, read-only drills, separate physical restarts, explicit resume, replay and an isolated damaged fork. |
| P5 · Adapter and cursor | Compared ordered and restarted page consumption, malformed or contradictory records, alternate valid quantities, provider failure signals and durable nonce deltas. |
| P6 · Contention and boundaries | Paused two resume requests, then separately delayed a worker past the replacement commit. Checked expiry after a wait, exact statement precision, zero versus missing basis and an independent commitments statement. |

One preliminary P2 diagnostic used an unescaped percent in a psycopg query. It stopped after the wait observation. I verified directory removal, corrected only the temporary diagnostic and completed the interrupted check. A local Windows connection-reset callback appeared during browser polling. The workflow continued, the subsequent page exception was observed on import and reload, and the server exited. All completed probe processes exited zero, including probes that reported product failures. The PostgreSQL shutdown checks and directory removal succeeded. I removed the temporary synthetic screenshot after inspection. These are diagnostic observations, outside the 186-case count.

## 6. Findings and severity summary

| Severity | Blocking | Advisory | IDs |
| --- | ---: | ---: | --- |
| Critical | 0 | 0 | — |
| High | 6 | 0 | 01–05, 09 |
| Medium | 6 | 0 | 06–08, 10–12 |
| Low | 0 | 2 | 13–14 |
| **Total** | **12** | **2** | |

| Area | Blocking findings | What the owner or next caller can encounter |
| --- | --- | --- |
| Controls and confirmation | 01, 02, 11 | Missing Stop controls, a blocked Stop request or obsolete consent |
| Intake and publication | 03–07, 12 | Mixed sources, contradictory balances, missing acquisition evidence or unverified terms |
| Restart and competing requests | 08–10 | An unusable valid cursor, an accepted inconsistent restore or a conflicting resume reply |

High denotes loss of a core guarantee in the fixture. Medium denotes a bounded violation of a specified behavior or interface. No real financial harm was observed. The IDs below are independent of earlier I01 review numbers.

## 7. Detailed blocking findings

Paths below use [bootstrap](../../backend/src/ami/bootstrap/), [modules](../../backend/src/ami/modules/) and [workflows.py](../../backend/src/ami/workflows.py) relative to `backend/src/ami`. Client files are under [frontend/src](../../frontend/src/), tests under [backend/tests](../../backend/tests/) and 006 denotes [006_observation.sql](../../backend/migrations/006_observation.sql). Line numbers refer to the fingerprinted tree.

### I02-R1-01 · High · Blocking · An accepted date removes the entire dashboard

**Rule and location.** T07, T09, I01-T05, UX-01, OP-02, Designs 12 and 28. `bootstrap/account.py:49–63`, `modules/portfolio/application.py:36–69`, `AccountSources.tsx:57–78,238–253`, `time.tsx:13–26`, `main.tsx:378–405`.

**Expected and observed.** An accepted date must render unambiguously. A source display failure must leave Stop reachable. In P3, after confirming ordinary S1, a second synthetic client submitted S2, scope commitments, one share row with blank basis and basic ISO date `20261221T150000-0600`. Preview and confirmation succeeded, advancing the head to 3. Chrome reported “Invalid time value”. The body had zero text and the Stop button count fell to zero. Reload produced the same exception and empty page. The database still showed stopped generation 1. The built-in S1 button alone does not generate this date.

**Cause and consequence.** Python accepts a wider ISO grammar than the client date parser. The server preserves the raw value as the display contract. Formatting an invalid instant throws through the dashboard. An accepted, persisted row can prevent the owner from using controls or switching books.

**Correction and regression.** Validate a documented timestamp format or supply a canonical instant while preserving source offset and precision. Render unsupported historical dates as a local source error. Test ordinary and basic ISO input through the API and Chrome, rejection before publication where applicable, reload of existing evidence and keyboard Stop.

### I02-R1-02 · High · Blocking · Confirmation waits under the session lock and uses an old deadline check

**Rule and location.** T07, T09, AU-04, RK-05, I02 lines 54–62 and Designs 15, 26, 28 §§3–4. `bootstrap/account.py:78–101`, `bootstrap/runtime.py:29–65`, `workflows.py:123–139`, `modules/portfolio/infrastructure.py:289–317`, `modules/identity/infrastructure.py:60–66,93–117`.

**Expected and observed.** Resolve slow dependencies before final session validation. At equality a preview is expired. In P2 I issued S1 at +0, held an exclusive table lock on `statement_preview` in an independent transaction and began confirmation at +119 s. PostgreSQL showed the preview SELECT waiting. At +120 I started Stop on the same session. The blocker chain was Stop → confirmation → test lock. Stop had not completed. After release both returned 200. One statement was published with time +119 and its receipt was created at +120, exactly the expiry. One Stop receipt and audit followed. This wait required a controlled database stall.

**Cause and consequence.** The head and active jobs are prepared first, but the preview lookup still occurs inside the final session guard. The workflow samples time before that lookup. The guard checks session and Policy deadlines after tentative work, with no pending statement deadline. This can accept stale consent and delays emergency control behind unrelated account work.

**Correction and regression.** Resolve the immutable preview and other blocking book dependencies while holding the book guard, before locking the session. Check the intended session, context, base and expiry at consumption and the final guarded sample. Roll back tentative effects on expiry while retaining identity observations. Verify Stop completion with the blocker still held, refusal at +120, success immediately before, no stale receipt and the +8 h session case. P6 accepted +119.999999 s without a stall and correctly rolled back a session-expired confirmation.

### I02-R1-03 · High · Blocking · A refresh loses its source binding across claims and publication

**Rule and location.** T01, T05, T08, T09, I02 lines 61, 117–119 and 138–143, Designs 25–26. `modules/portfolio/application.py:19–33,162–182`, `bootstrap/refresh.py:18–71`, `workflows.py:142–149`, `modules/operations/infrastructure.py:277–305`, `006:41–55,71–75`.

**Expected and observed.** Pin the source version and scope for a run. A changed binding requires new source verification and a new run. Check current capabilities under the publication guard. Three independent paths failed.

- P1 paused after both trade pages and the first ledger page under source revision 1. On resume both capability reads returned 2. The old pages were reused and revision 2 published with 65 coins.
- P2 held the observation head until the worker waited to publish. The isolated administrator changed the coin capability to restricted in the blocking transaction. Its commit released the worker. Sources then reported both restricted COIN and a newly completed revision 1.
- P5 returned a null capability revision on both checks. The opening completed. The built-in rotation during one invocation correctly failed.

**Cause and consequence.** The comparison covers only two local samples within one worker call. The job and pages retain no capability version. Publication checks claim and head without consulting current product eligibility. Consistent permissions within the replacement call cannot establish continuity with older pages.

**Correction and regression.** Persist a non-null verified binding and fixed query identity per run, compare on continuation, and revalidate the local capability version in the transaction that advances the head. Reject changed sources without mixing evidence. Keep remote work outside locks. Exercise all three cases plus unchanged continuation and verify prior head, job outcome and page provenance.

### I02-R1-04 · High · Blocking · Earlier purchases bypass identity checks and disappear from the reader

**Rule and location.** T03, T04, T06, PF-01, PF-07, I02 lines 120, 139–143 and 206, Designs 10 §4 and 11. `modules/portfolio/application.py:87–125,133–158`, `modules/portfolio/infrastructure.py:206–235,247–275`.

**Expected and observed.** Earlier purchases explain the opening without another debit. Contradictory economics under one native identity must be reported. In P1 the opening trade page contained T0 twice with the same order, instant, unit and F0, at $10 and $11. Both rows were durable. The job completed with 60 coins, no fills and no specific conflict. In a separate incremental run, changing the previously seen T0 price to $20 also completed. The reader exposed a generic basis gap and no T0 acquisition reference.

**Cause and consequence.** Earlier trades pass fee checks and then take an early continue before entering the canonical identity map. The next run seeds only economic fills. As a result, a disputed acquisition can be described as reconciled and I03 cannot recover its provenance through the public reader.

**Correction and regression.** Validate and retain canonical identities for historical evidence separately from whether a quantity was already reflected. Carry the reference, effective and observed instants and coverage exception into the revision. Test identical and contradictory T0 records within and across runs. Require no repeat purchase, no F0 debit and no advancement on conflict.

### I02-R1-05 · High · Blocking · Contradictory balances and malformed financial records can be verified

**Rule and location.** T03–T04, T06, T08, PF-01, PF-06, I02 lines 99–103, 120–122 and 139–145, Designs 06 and 10. `modules/portfolio/application.py:72–110,117–158,168–182`, `modules/portfolio/infrastructure.py:180–200,206–235`, `bootstrap/refresh.py:41–45`.

**Expected and observed.** Compare every overlapping native amount within its declared scope, validate fill identity and event time and distinguish verified zero from an omitted or disputed fact. P1 varied one recorded path at a time.

| Input | Observed publication |
| --- | --- |
| Balance reports 62 coins, BalanceEx reports 60, USD agrees | Complete revision 1 with 60 coins and $2,800 free |
| T1 lacks its order and carries time `2026-12-22T15:01:99Z` in both overlapping descriptions | Complete revision 2 with the invalid instant and no T1 order reference |
| Position evidence adds $150 credit used alongside reported zero credit and debt | Complete revision 1, the contradictory field survived in liabilities and $2,800 was still available |

The last variation probes an unmodeled borrowing field in a synthetic dictionary. The first two use the recording's own existing fields and independently establish the defect.

**Cause and consequence.** Only cash is compared across the two balance methods. String comparisons stand in for parsed instants, and a fill need not carry an order. Positions are checked against selected literals. Receivables and charges are always set to zero and movements to an empty list. A fixed fixture can declare these values, but the reader gives consumers no way to distinguish those constants from observed coverage. Invalid data can acquire a verified boundary and usable-looking availability.

**Correction and regression.** Normalize the supported shape and units, require native IDs and valid instants, reconcile common fields and reject or mark unsupported contradictory exposures. Source confirmed zeroes explicitly from the versioned recording. Preserve its limited scope. Check each variation with a prior revision, plus the valid fractional case in §11. Require an explicit reason and an unchanged head on failure.

### I02-R1-06 · Medium · Blocking · Product identity is checked without the corresponding product terms

**Rule and location.** T02, PF-02–03, I02 lines 98, 109 and 117, Design 10 §§2–3. `006:4–15`, `modules/market_data/infrastructure.py:1–8`, `modules/portfolio/application.py:28–33,162–168`, `modules/portfolio/infrastructure.py:178–179`, `AccountSources.tsx:285–292`.

**Expected and observed.** Keep visibility, account eligibility, price coverage and routing distinct. Resolve pair, base, quote, increments and status before treating the amounts as USD. P1 changed the AssetPairs quote to EUR while leaving the instrument ID unchanged. Intake still published the USD opening. Chrome showed distinct TECH kinds and a restricted token, but only one capability label per product. It gave no independent account-eligibility result.

**Cause and consequence.** The catalogue stores an alias, kind and single mixed-purpose string. Discovery compares only the internal coin ID. A matching ID can conceal incompatible terms. The absence of any submission route protects this fixture from execution, but cannot establish correct product coverage.

**Correction and regression.** Carry the small set of recorded pair terms and separate capability states through Market Data's contract, including explicit unverified or disabled states. Verify agreement at intake. Test a changed quote, restricted status and wrong increment alongside the valid pair and same-symbol share/token. Keep actual entitlements blocked.

### I02-R1-07 · Medium · Blocking · Commitment matching and gap reporting depend on the literal O1 example

**Rule and location.** T03, T06, PF-01, UX-03, I02 lines 89, 100–101, 121, 145 and 206, Design 10 §4. `modules/portfolio/application.py:72–88,133–158`, `modules/portfolio/infrastructure.py:189–200`, `bootstrap/refresh.py:73–81`, `AccountSources.tsx:174–209`.

**Expected and observed.** Reconcile a supported cash hold once and retain known unresolved commitments, amounts and reasons. P5 changed the only USD hold and O1 remaining amount together to $150 with $3,000 settled and $2,850 available. The reconciled counterpart failed as “Unresolved open commitment”. A vanished order before the first success left no spot and only a reason. P3's unsupported position produced a combined liability-or-position warning. The preceding verified $200 hold remained correctly dated.

**Cause and consequence.** The comparison requires exact equality to a single $200 dictionary. The recording supplies no original or filled quantity or separate hold reference beyond the O1 key. QueryOrders is registered but unused. On discrepancy, only the generic reason reaches job status. The view names O1 directly. A supported changed amount cannot reconcile and an unresolved item cannot be identified independently of the old snapshot. This limits I03’s ability to withhold just the unsupported availability.

**Correction and regression.** Derive the hold from the supported commitment evidence. Return a scoped discrepancy with known reference, amount, units and confirmation status alongside the prior verified facts. Model an unresolved outcome when terminal evidence is unavailable. Check $200, consistent $150, mismatched amounts, vanished O1 and an unsupported position. Preserve the historical amount and never assert a newly free balance on a gap.

### I02-R1-08 · Medium · Blocking · Restart sorts opaque cursor values

**Rule and location.** T05, T08, PF-06, I02 lines 119, 140 and 225, Design 10 §4. `modules/portfolio/infrastructure.py:319–329`, `bootstrap/refresh.py:18–48,73–84`, `006:71–75`.

**Expected and observed.** Follow each durable request-to-next link in provider order. In P5 a valid three-page trade chain used empty → `z` → `a` → end. I interrupted the worker at the first ledger request after all three trade commits. At +30 s generation 2 read empty, `a`, `z`, failed “Invalid checkpoint” and retained revision 1. The same chain without interruption completed at 65 coins.

**Cause and consequence.** SQL orders by the opaque input token and the loop pops from that sorted list. The two-page recording masks this dependency. A valid checkpoint becomes unusable after restart. Inspection also found no separate handling to restart an expired cursor on the same fixed query. A repeated cursor is caught only after the offending page has been staged.

**Correction and regression.** Traverse by exact input token from the start, validating links and detecting loops before advancing. Preserve query identity and support bounded restart of an expired cursor with deduplication. Test the nonmonotonic chain, pre- and post-commit interruptions, a repeated token and explicit expiry. Assert exact requests, durable cursor and one final publication.

### I02-R1-09 · High · Blocking · Recovery accepts an impossible verified balance

**Rule and location.** T05, T09, I02.6, ARCH6, Design 20 §6 structural and semantic checks, Design 28 §5. `bootstrap/recovery.py:13–63`, `modules/portfolio/infrastructure.py:94–115,247–275`, `006:24–29,41–55`.

**Expected and observed.** A read-only recovery check must reject internally contradictory financial evidence. P4 first drilled a valid stopped copy with opening, S1 and incremental spot. On a fork only, I changed revision 3's settled USD from $2,949.90 to $0.00, preserving $200 held, $2,749.90 available, job links and all other fields. Both direct read-only verification and the stopped-copy drill accepted revision 3, generation 3 stopped, audit count 14. The paper values remained correct in both reports.

**Cause and consequence.** Recovery checks gapless revision counts, selected source links, job state and receipt existence. It does not reconcile the spot payload with the recorded hold, available cash or staged economics. It similarly has no check of page continuity or equality between a statement receipt's reported revision and its publication. A damaged copy can look suitable for resumption and seed the next calculation. The exercised fault used an isolated administrative copy. Ordinary runtime roles cannot edit old revisions.

**Correction and regression.** Apply the same deterministic financial and identity checks read-only to retained revisions and their required source links. Verify that a resumable page chain and receipt outcome fit the recorded run. Reject this one-field change in both paths while accepting the intact, paused and no-change cases. Do not contact a source, execute jobs or require an independent freshness comparison for this internal contradiction. B03 remains separate.

### I02-R1-10 · Medium · Blocking · Equivalent resume requests do not coalesce

**Rule and location.** T05, T09 and I02 lines 60, 118, 138 and 225. `modules/operations/infrastructure.py:216–244,255–275`, `workflows.py:123–139`, `006:55–60`.

**Expected and observed.** Equivalent requests admitted against the same paused refresh should resolve to one run. In P6 I queued two distinct command IDs with the same session, context, book and resume terms behind the locked head. Both waits were visible while the refresh was paused. The first response was 200 with the original ID. The second was 409 “Another refresh is pending”. Only one resume receipt existed. Processing completed once at revision 2. There was no double debit.

**Cause and consequence.** The first resume changes paused to queued while retaining the original interrupt scenario. The next request compares “resume” to “interrupt” and treats it as different work. One caller receives a spurious conflict with no receipt for the shared action.

**Correction and regression.** Bind a continuation to the specific interrupted run or generation and recognize equivalent pending continuations. Preserve refusal of unrelated work. At the two-request barrier require two authorized receipts for the same job, identical retry results, no extra claim or publication and rejection of a continuation when no eligible run exists.

### I02-R1-11 · Medium · Blocking · Known stale statement consent stays actionable in Chrome

**Rule and location.** T07, AU-04, Design 12 §4 stale or superseded requests and Design 28 §4. `AccountSources.tsx:88–120,125–156,249–269`.

**Expected and observed.** A newer published revision invalidates the review. Disable confirmation, explain the change and offer a fresh preview. In P3 the browser held S1 at base 0. Another authorized session published the opening. The browser already showed the resulting $2,800 available from revision 1, yet Confirm import remained enabled. It took another press to receive HTTP 409. A new preview succeeded. The server prevented this stale import.

**Cause and consequence.** Poll success updates data without comparing the preview base or deadline. The button only checks whether a request is pending. Another tab's work can leave obsolete terms presented as actionable. Expiry is printed without a local expiry transition.

**Correction and regression.** Invalidate on a confirmed newer revision or deadline, including late preview responses. Show a local explanation with a fresh review action. Retain independent server validation. Use two sessions and keyboard navigation to exercise the observed ordering, expiry, a valid unchanged preview, and an unaffected Stop strip.

### I02-R1-12 · Medium · Blocking · The recorded boundary bypasses required provider and contract checks

**Rule and location.** T01, T08, I02.2, I02 lines 35–38, 93–107, 140 and 223, Designs 23–25 and ARCH4. `modules/portfolio/public.py:44–60`, `modules/portfolio/application.py:162–182`, `modules/portfolio/infrastructure.py:132–235`, `bootstrap/refresh.py:18–71`, `bootstrap/account.py:103–141`, `test_fast.py:68–147,565–581`.

**Expected and observed.** A recorded provider error under transport success must be evaluated at the adapter boundary before staging. Use the narrow typed observation and query contracts specified for I02. The built-in provider scenario directly raises the expected refusal. In P5 I instead supplied the normal successful trade page with a nonempty recorded `error` list through the recording method. It was staged and opening revision 1 completed. This only demonstrates the behavior of the synthetic interface. The project defines no modeled response envelope in which to test the actual provider decision.

**Cause and consequence.** The generic operation string and dictionary pass venue names and page keys into Portfolio and bootstrap. There is no recorded request mapping for method, origin, path, bounded filters, cursor mode or unconsolidated fills to verify. The interface exposes no typed account facts beyond an outer dictionary shape. A caller cannot tell which validations happened. The Fast check restricts imports but cannot distinguish a venue-shaped payload in a plain dictionary. Replacing the recording would require reconstructing these hidden assumptions across the reader, pagination, application and views.

**Correction and regression.** Keep the closed operation allowlist and local-only transport. Represent only the needed synthetic request terms and success/error envelope. Validate there, then supply typed normalized pages and observations to the owning use case. Exercise success, error alongside rows, malformed page, scope denial, interruption and rate retry through that same seam. Check stable bounds and granularity, fresh nonces, no invalid page advance, and public contract separation in Fast. No real HTTP client, key, signing, production retry timing or venue call is needed.

## 8. Advisory findings and technical debt

### I02-R1-13 · Low · Advisory · Coverage registration has an I01-only safeguard

**Basis and evidence.** ARCH7, `test_fast.py:277–286,456–471`, `conftest.py:76–106`, `required.txt:177–186`. The present inventory is complete. The case-name check scans only I01, and the minimum inventory size is still 150. Inspection shows that deleting an I02 test and its inventory line together could remove a case without failing that particular safeguard. This does not invalidate the matching 186 results.

**Small change and regression.** Extend the existing case linkage to T01–T09 for I02. Demonstrate a missing mapped case and a valid grouped case. Keep T10 separately blocked. Avoid a second inventory or another test runner.

### I02-R1-14 · Low · Advisory · A later checkout can change the byte fingerprint

**Basis and evidence.** Handoff reproducibility, `.gitattributes:5–11`, `STATUS.md:11`. The expected working bytes match. `git ls-files --eol` reports LF working files with CRLF checkout attributes for `bootstrap/api.py`, `modules/operations/public.py` and `workflows.py`. In memory only, replacing LF with CRLF in just those three inputs produced `5C8853A8D1D55A3C2D8AC644D091AADFC0C72742F09618A994E60C9A068281CF`. This hash is an in-memory projection only.

**Small change and regression.** At the eventual checkpoint, compare checked-out bytes with reviewed bytes and record the actual hash and any approved line-ending decision. Preserve the I01 checkpoint. Do not normalize the candidate during review or silently reuse verification for a changed build.

The four I01 tooling advisories retain their prior disposition. No new framework, distributed lock, event broker or generalized financial ledger is needed to resolve these findings.

## 9. Requirements and acceptance criteria compliance matrix

The verdict covers the named exercise and its associated obligations. For clarity, T01’s named permission combinations and T04’s two-fill arithmetic both **PASS** in isolation. The source and identity checks required to accept those results on injected inputs fail as detailed below. The same distinction applies to the other successful scripted paths. A single defect may affect several cases and is counted only once.

| Case and basis | Required result | Verified behavior and limitation | Verdict |
| --- | --- | --- | --- |
| I02-T01 · PF-02, AU-04, OP-01 | Restrict reads to known, limited authority. Refuse unknown scope and avoid disclosure. | Fast and Integration deny missing, unknown and excessive access. P5 measured one inspection for missing or unknown, no publication. No live credential exists. Unverifiable revision and source changes can pass, findings 03 and 12. | **FAIL** |
| I02-T02 · PF-02, PF-03 | Distinct products, separate eligibility and route evidence, no substitution. | Migration, tests and P3 distinguish TECH stock/token, ETF and OTHER. No submission adapter. P1 exposed a mismatched quote and missing separate capability facts, 06. | **FAIL** |
| I02-T03 · PF-01, PF-07 | Reconcile the opening once and retain purchase history and unique holds. | Opening totals match in the suite and P3. P1 published conflicting history and quantities. P5 exposed the literal hold, 04–05 and 07. | **FAIL** |
| I02-T04 · PF-01, UX-03 | Deduplicate fills and fee descriptions using valid native identities and timing. | The two-fill, two-fee replay passes exactly, including P4. The intake also accepts a T1 without order and with impossible time. Earlier conflicting identities escape comparison, 04–05. | **FAIL** |
| I02-T05 · PF-06, OP-01 | Recover both sides of page commit, preserve the prior boundary, publish once after verified comparison. | Reused rollback and post-stage cases. P4 verified actual restarts. P1, P5, P6 and damaged recovery expose 03, 08–10. | **FAIL** |
| I02-T06 · PF-01, PF-06, UX-03 | Retain restrictions and expose discrepancies without inferring release or zero debt. | Named alias, liability and vanished examples fail safely with previous facts. Other contradictions publish or lack scoped evidence, 04–05 and 07. | **FAIL** |
| I02-T07 · PF-03, PF-07, AU-04, OP-02 | Authorize exact dated terms once, reject stale consent and distinguish missing basis. | Switch, receipt, duplicate, ordinary expiry, dates and reimport examples work. P2 and P3 establish 01–02 and 11. | **FAIL** |
| I02-T08 · PF-06, OP-01, OP-03 | Bound retries and costs, refuse bad responses and changed source, retain old evidence. | Named negative scenarios retain the head. P1 and P5 exposed gaps in source continuity, validation and cursor handling, 03, 05, 08 and 12. | **FAIL** |
| I02-T09 · MD-08, RK-05, UX-01 | Coalesce equivalent work, fence replacements, isolate books, preserve Stop and stay offline. | Paper isolation, normal coalescence, replacement orders and local traffic supported. P2, P3 and P6 establish independent control, publication and continuation failures, 01–03 and 10. | **FAIL** |
| I02-T10 · PF-01, PF-02, OP-01 | Separately authorized, rights-verified account comparison. | No private access attempted. B01–B03, D4 and owner authorization outstanding. Outside the synthetic verdict. | **BLOCKED** |

I03 calculations, I04 market sourcing, production authentication, live execution, sender ordering and external account comparison are outside this implementation. The applicable later tasks are **DEFERRED**. A live sender race is **NOT APPLICABLE** to the assembled fixture.

## 10. Architectural compliance assessment

**B · Integrative is appropriate.** The new peer and capability consume existing book, worker and transaction facilities in one modular monolith. The I01 meaning of settled cash, deployment Stop and session authority was intended to stay fixed. The initial medium fixture forecast agrees with Design 27. Actual regressions in access to Stop, confirmation timing and persistent evidence call for high scrutiny of those paths. A redesign of shared authority or cash semantics would require reassessment. The finding severity does not by itself turn this change into a foundational redesign.

**Actual dependencies.** Inspection of imports across all five modules and the Fast graph shows one direct peer edge, `portfolio.application → market_data.public`. Design 25 permits that edge and, for the implemented contexts, Policy could consume Portfolio but does not. Identity, Operations and Market Data consume no peer implementation. Workflows import public Identity, Policy, Portfolio and Operations contracts with shared values. Bootstrap wires their concrete adapters, the catalogue and the worker. No new dependency package, private peer import, module cycle, cross-owner repository write or order transport was found.

**Responsibilities.** Portfolio owns observation publication, statements, paper data and reconciliation. Market Data reads the instrument register. Operations manages claims, read budget, job states and receipts. Identity and Policy retain the existing session and control decisions. The public workflow coordinates the base, current lease and participant writes without SQL. The grant to insert a revision is shared by API and worker. The distinction between statement and spot writers relies on application wiring. The effective-grant tests establish that configured boundary, without claiming row-level enforcement by PostgreSQL.

**Design tradeoffs.** The injected clock, factory and small transaction-bound objects let the reviewer vary a single response without a new service. The reference arithmetic is deterministic. There is real business behavior behind the recordings. Pure amount parsing and the existing paper projection are reusable. The public observation type, however, names only a few outer fields. Nested dictionaries hide required IDs, units and timing. The application interprets venue operation strings, bootstrap owns page traversal, cursor limits and synthetic interruption decisions, and persistence mixes preview storage with expiry, overlap and duplicate rules. Market Data has too little information to certify the terms of an observation. These are concrete coupling costs in 02–08 and 12. For example, adding an opaque third page changed restart behavior even though claim handling was untouched.

Keep the current module boundaries. A small typed, normalized input and one Portfolio validation path shared by publication and recovery would address the demonstrated split. Let bootstrap supply adapters and transactions. Keep scenario selection in the recording and let Operations continue to own contention. No need for speculative providers or broader infrastructure. This applies SOLID's responsibility, substitution and dependency rules while retaining the simple composition required by Designs 23–25.

| Architecture check | Assessment |
| --- | --- |
| ARCH1 · Import direction | **PASS.** The added edge is specific to Portfolio application and Market Data public. The layer, private-import and cycle checks remain. Bootstrap is reviewed separately. |
| ARCH2 · Domain isolation | **PASS** for the implemented domains. No new framework, clock or I/O dependency there. Decimal inputs and time are supplied explicitly. The existing bounded analysis limits remain. |
| ARCH3 · Data ownership | **PASS** for declared tables, repository writers and effective grants. The owner list adds Market Data. The added SQL exception is the exact read-only transaction setting. See §13. |
| ARCH4 · Compatibility | **PASS** for v1, including upgraded saved calls. **FAIL** for the new typed observation and recording contract, 03–07 and 12. |
| ARCH5 · Capability exclusion | **PASS** for the inspected fixture. Exact route inventory, resolver, recording-only calls and browser evidence agree. No claim about the future observation profile. |
| ARCH6 · Invariants and recovery | **FAIL.** Transactional head and lease fencing work in the exercised orders. Findings 01–05 and 07–10 break control availability, financial consistency or recovery. |
| ARCH7 · Critical workflows | **FAIL** for the owner-visible and durable discrepancies demonstrated above. All registered IDs did run. The independent registration advisory is 13. |

## 11. Financial correctness assessment

I treated the opening as already settled. The earlier T0 explains history. O1 is a separate USD hold. Neither the earlier purchase nor its fee changes opening cash. O2 identifies one order with two distinct fills. Count T1/F1 once despite overlap and count T2/F2 despite the shared order ID.

| Boundary | Settled USD | Held USD | Available USD | Coin units | New economic fees USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Opening, 15:00 UTC | 3,000.00 | 200.00 | 2,800.00 | 60 | 0.00 |
| Interrupted before comparison | 3,000.00 | 200.00 | 2,800.00 | 60 | None published |
| Closing, 15:05 UTC | 2,949.90 | 200.00 | 2,749.90 | 65 | 0.10 |
| Restart and identical replay | 2,949.90 | 200.00 | 2,749.90 | 65 | 0.00 additional |

At 15:01 and 15:02 the principal is 2 × $10 + 3 × $10 = $50. Fees are $0.04 + $0.06 = $0.10. Cash is $3,000 − $50 − $0.10. Free cash is that balance less $200 once. Units are 60 + 2 + 3. Independent decimal calculations, reused tests and P4 agree. The spot mark was null. Fill prices remain consideration, and no paper quote enters the spot valuation. No new mandate funds or combined valuation were produced.

**Evidence beyond the example.** P5 changed both descriptions of T1 to 1.50000000 units, kept T2 at three units and supplied $2,954.90 settled. The worker returned 64.50000000 units and $2,754.90 available. This distinguishes actual deduplication and arithmetic from returning a predetermined closing result. Conversely, the instrument, date bounds, O1 terms, supported fee asset, zero receivables and charges, absence of movements and acquisition-gap label are embedded assumptions. Findings 04–07 separate failures of the underlying rule from the permitted fixed USD window.

**Statements.** P6 rejected zero units, NaN and a ninth fractional digit at line 2, accepted eight digits and rejected a duplicate source row at line 3. A documented zero basis remained the string `0.00` beside null, with one gap. The original S1 has two unknown bases. S2 with a three-share commitment retained both scopes. Inspection shows changed content under the same statement ID or scope is refused for correction review. The supported one-statement-per-scope limit is documented. Row validation reports a line for some failures, but lacks the requested field detail and schema errors collapse to a generic 422 (`bootstrap/api.py:74–76`). Include sanitized field and line identification with the validation correction in 01. No raw broker export was assessed.

## 12. Concurrency, consistency and recovery assessment

The server uses short transactions at the default isolation for commands. The source query takes a read-only repeatable-read snapshot of the job, catalogue and chosen revision, then rechecks the session and context outside it. Earlier revisions retain original facts while job state is current. Commands validate the observation book and version, take the head then active refresh locks, and invoke the final guard. The guard isolates tentative effects in a savepoint. P2 exposes the remaining wait in 02.

The worker claims by conditional update, increments the generation and sets a 30-second deadline. A page transaction locks and validates the claim before inserting both rows and cursor. Publication takes the head, validates the claim, checks base, conditionally updates the head and inserts evidence, then validates again when finishing. A refusal aborts those changes. Error completion separately checks the claim. Provider reads occur outside the write transactions. The read budget serializes nonce allocation through a durable row. Serial allocation alone does not establish external transport order.

| Competing operations | Observed decision and durable result |
| --- | --- |
| Ordinary request, retry, concurrent equivalent request | Reused tests and the separate handoff barrier show one active job and original job ID. Same ID must match session, version, terms and book. Continuations diverge under contention in 10. |
| Admission versus switch, expiry and Stop | Reused T09 holds the head, commits Stop and switches to B before releasing the waiter. No job follows. P2 crossed +8 h behind that head and received 401, no session and no job. |
| Reader and Stop versus pending publication | P2 held the head and observed the worker waiting. Reads returned revision 0 and running status. Nonce stayed 12. Stop committed before release in both publication orders. |
| Publication before statement | The worker queued on the head first. It completed revision 1. Confirmation returned 409. Zero confirmation receipts. |
| Statement before publication | Confirmation queued first, returned 200 and stored one receipt at revision 1. Worker recorded failed with changed observation and no result. No spot revision slipped through. |
| Switch before confirmation and the converse | P2 switched to B while confirmation waited. Stale request returned 409 with no publication. In the converse, the confirmed revision remained and B showed $500. |
| Concurrent confirmations and replay | Two different commands for one preview gave 200 and 409. Retrying the successful command returned 200. One revision and one receipt. A new preview for identical rows is a no-change result in the suite. |
| Statement expiry versus session expiry | P2 and P6 distinguished the failed two-minute statement check from the working eight-hour guard. Crossing the session deadline during the preview lookup returned 401 and left zero sessions, receipts and revisions. |
| Takeover before old completion | P2 paused a real worker at publication. No claim at +29. At +30 the same worker ID took generation 2. Both publication waits were visible at revision 0. A switch to B preceded release. Only generation 2 completed revision 1. Paper B stayed $500. |
| Old completion after winner | P6 paused generation 1 at its final source response. At +30 Stop succeeded and generation 2 with the same claimant committed revision 1. Releasing the old call left one revision and the winner's outcome unchanged. |
| Interruption and restart | The suite shows rollback before a staged page commit and retained trade pages after commit. P4 verified physical restarts and the durable nonce progression in §13. P5 demonstrates the limit for opaque cursor order. |

The original deployment audit stays separate. For intake, immutable revisions with source IDs, command receipts and mutable job outcomes supply the trace. I did not require control-audit rows for unrelated account activity. Those links do not establish the missing capability, page and semantic evidence in 03, 08 and 09. No arbitrary delay or repetition quota determined an ordering.

## 13. I01 compatibility and migration assessment

**Preserved behavior.** The earlier migration files are unchanged. I compared the full `control_history` definitions in 005 and 006. Substitution of the schema version alone made the definitions equal. Migration 006 revokes transient sessions, with old release previews removed by cascade, and registers the observation UUID at revision zero. It leaves both paper opening identities, control generations, deployment history and the original job intact. A staged upgrade requires fresh sign-in. Existing session semantics on a running deployment continue through the Identity guard. The earlier client sees the two paper choices by default. A session already observing receives the selected observation context even without the optional header. The paper reader refuses observation context.

**Ownership and access.** Design 11 lines 9–20 and 006 agree. Market Data owns instrument. Portfolio owns observation, observed_revision, statement_preview and staged_page. Operations owns refresh, account_receipt and read_budget. Identity owns transient session revocation. Both roles can read catalogue and revisions, insert revisions and update only the head's revision column. Only the API owns preview and receipt writes. Only the worker stages pages and maintains the budget. API refresh updates are limited to state and reason. Existing paper access and deployment controls remain separate. The effective privilege checks cover actual columns and roles on fresh and upgraded storage.

**Reused migration evidence.** `test_integration.py:271–422,1154–1210,1268–1320,1870–1871,2227–2228` covers stopped upgrades 1–5, including the populated 005 case, original directory preservation, rollback on missing Stop evidence, revoked sessions and previews, heartbeat history, control and role checks. The 005 test signs in and exercises another Stop. The saved v1 test normally runs on a fresh schema. I closed that particular evidence gap by running it on the staged copy in P4. The registered observation is checked separately in `modules/portfolio/infrastructure.py:94–115`. Existing unknown audit book, damaged opening, extra book, bootstrap and R6 lease checks remain applicable. The original job continues to take the job before the pulse and checks its own lease and completion audit.

**Independent recovery trace.** On a separate 005 installation initialized with paper data, P4 preserved both original snapshot IDs and balances. All 19 exchanges in `contracts-v1.json` matched after staging. Opening spot became revision 1 and S1 revision 2. The paused drill showed generation 3 stopped, revision 2 and 10 audit records. Restart while paused left nonce 20 and no publication. Explicit resume completed revision 3 with nonce 31. Another physical restart left both unchanged. A new no-change replay moved nonce to 45 while holding revision 3. Historical requests for 0, 1 and 2 returned those revisions. The completed cold drill found $12,000 and $500, stopped generation 3 and 14 audit records.

The drills use a separate copy, a read-only transaction and no worker. Structural checks reject selected missing links. **Semantic recovery fails** on the internally contradictory spot in 09. Authenticity and freshness remain independently unverified under B03. No reason was found to reverse Regression Verification 06's original lease decision.

**Rollback.** Keep the latest stopped evidence and source copy. The documented forward repair on compatible binaries is appropriate. An older application cannot safely interpret 006 by assumption. Web-only withholds the worker but still permits authenticated statement writes and queuing. It is suitable for a controlled inspection only with those actions withheld. Keeping the profile stopped is the reliable way to freeze all intake. I did not perform a downgrade, persistent cutover or owner restore.

## 14. Dashboard and owner experience

Chrome showed distinct fixture and observation labels, trading unavailable, separate spot and securities sections, a recognizable paper selector and an independent Stop strip. Keyboard sign-in, selection, product expansion, preview, import, refresh, Stop and return to Paper A worked in P3. The rendered page retained S1, the prior dated balance and the failed source reason alongside a verified Stop. No account panel remained on Paper A. The browser observed 39 page requests, all beneath the local HTTPS origin, with zero intercepted external requests. This is evidence about that page and run.

The opening displayed 09:00 CST on 22 December with numeric offset and UTC. S1 displayed 15:00 CST on 21 December, or 21:00 UTC. The UI clearly marked holdings only, the two missing bases and unverified open orders. Price and total valuation were unavailable. The ordinary interruption and resume display, including $2,749.90 after recovery, is reused Chrome evidence. P3 added unsupported coverage, concurrent invalidation and keyboard operation.

The API supplies revision history and published instants. The panel shows the latest facts, last attempt and previous verified spot on failure. It does not provide a historical revision picker or display the separate import instant. I02 specifies historical API access. I did not impose an I03-style time navigator. Product details show aliases and kinds, without the stable IDs described by the README. “Refresh requested” can remain under a later failed job. The job state and control status were still explicit. Findings 01, 06–07 and 11 address the consequential presentation gaps. No general accessibility certification or owner usability approval is claimed.

## 15. Test quality and coverage assessment

| Evidence | Strength and limit |
| --- | --- |
| `test_fast.py:565–581` | Verifies the closed operation set, access refusal and three attempts with simulated delays of 1 and 2 seconds. The constant nonce double cannot prove monotonic allocation. Scenarios and expected backoff originate in the same small recording. No raw response-to-error decision is tested. |
| `test_integration.py:2261–2338` | Uses real API, roles, PostgreSQL, retained spot and previous revision. The catalogue dictionary keyed by kind overwrites one of two crypto entries. The failure loop accepts almost any non-budget reason. A final nonce above ten cannot prove per-operation behavior. P5 measured one reservation for missing, unknown or paid configuration, eight total for rate exhaustion and twelve for within-call rotation. |
| `test_integration.py:2364–2407` | Exercises switch, changed base, retry, reimport and expiry at entry. Calls are sequential. It omits a wait inside the final guard and alternate timestamp encodings. P2, P3 and P6 distinguish these cases. |
| `test_integration.py:2410–2448,2511–2529` | Reuses worker identity and tests head contention. The stale publication call supplies empty facts and an already expired lease. That rejection cannot isolate the generation check. A later third claim publishes. P2 and P6 used real workers and retained outcomes in both orders. |
| `test_integration.py:2451–2508,2532–2585` | Useful rollback, saved-page counts, invalid source-link rejection and a stopped-copy restart. The after-commit hook interrupts after a complete feed. The cold case queues resume before shutdown, then calls the worker twice on one restart. P4 separately restarted while paused and after completion. P5 varied token order. |
| `test_browser.py:888–937` | Real Chrome, HTTPS and rendered values. Uses direct worker invocation and mouse actions. It observes the page origin but does not inspect all product facts, stale preview invalidation, imported date variants or worker process supervision. P3 complements these checks. |
| Prior architecture and compatibility tests | Import and write checks retain paired valid and invalid samples. Route additions and grants are explicit. The retained-book comparison filters the newly registered label, with separate exact registration checks. Gate coverage is bounded as documented in Design 27. |

The test inventory is correctly registered for this candidate. Negative findings rest on observed behavior or a specific missing mandatory contract, independent of test count. No evidence from the private check was counted.

## 16. M0 restriction compliance

**PASS for the observed synthetic boundary.** The inspected assembly uses the recorded reader, no financial network transport, no real key resolver, no order submission, cancellation, funding, model, paid service or Discord path. No external financial service was contacted. All data, statements and local accounts used in verification were invented. No owner installation was inspected or modified. No deployment, publication, push, commit, remediation or change to project tests and specifications occurred.

The [owner decision](01%20-%20Application%20Foundation%20Owner%20Acceptance.md) remains effective. [B01–B04 and B06](../Backlog.md) remain deferred in their approved scopes. B05 is complete. R5-06, R5-07, R6-02 and R6-03 remain advisory and deferred. The persistent blank dashboard, statement contention and observation-specific restore defect are new I02 behavior. They are distinct from historical loading flashes, interactive shutdown reporting or external restore comparison. T10 remains **BLOCKED**. M1 stays open.

## 17. Documentation accuracy

STATUS accurately identifies the candidate and execution totals. The local traceability rows describe passed fixture tests. They cannot establish the combined case verdict in §9. The I02 assessment accurately forecasts the single peer edge, worker separation, synthetic transport and fixed scope. Its statements about source continuity, short final authority checks, complete observation handoff and recovery require qualification by findings 02–09 and 12. The README walkthrough is reproducible for its principal amounts and restrictions. Product IDs are available in the API but absent from the expanded product list. The UI term “Missing permission” selects a missing recording credential. Unknown and excessive permissions are separately exercised through tests.

Design 11 explicitly permits a compact fixture with matched fills in revision evidence. No separate production journal is required here. The checkpoint, independent verdict, owner decision and rolling-window records are separate obligations. Existing status, backlog, design and iteration documents were preserved.

## 18. Iteration 03 handoff readiness

**Not ready for acceptance as the I03 input contract.** [I03 §1 and §3](../iterations/03%20-%20Portfolio%20Management.md) can use the nominal replay, with the following limits.

| Input | Available and remaining gap |
| --- | --- |
| Revisions and selection | Immutable runtime inserts, one current head and reads through revision N. History retains each publication timestamp. The current job is separate. Missing source semantics and the drill defect limit confidence in restored inputs. |
| Scope and identity | Distinct coin, share, ETF, token and restricted IDs, USD and the synthetic book. Effective dates and spot boundaries exist. The statement account is fixed by request validation but falls out of the returned statement facts. Eligibility, aliases, query terms and capability lineage are incomplete. |
| Acquisitions and fees | T1/T2 carry F1/F2, USD and effective times on the ordinary path. Two S1 unknown bases remain distinct from zero. T0 acquisition evidence and per-event receipt times are unavailable through the public view. Staged page receipt time and revision publication time are different facts. |
| Commitments | O1 and held USD represent one restriction. S2 can supply separate dated commitments. Current unresolved quantities and last confirmations are not represented independently of the prior verified state. |
| Liabilities, receivables and external flows | The standard recording declares no debt. Null debt refuses publication. Zero charges, zero receivables and empty external movements are constants. Do not infer verified absence outside that recording or treat an omitted position as zero. |
| Valuation | Spot mark remains null. Independent $50 I03 reference marks imply $6,000 opening and $6,199.90 closing for spot only. The older S1 cannot establish simultaneous combined coverage. |
| Separate debt input | [debt-v1](../../backend/tests/debt-v1.json) has its own synthetic-aligned scope, $3,000 settled, one $200 commitment, $2,800 reported available, $500 debt and three quantities. With I03's independent marks, 10 × $300 + 20 × $150 + 60 × $50 = $9,000. Equity is $11,500 and free USD $2,800. No debt enters I02. These calculations check input separation only. |

I03 should consume explicit evidence or explicit gaps once the reader is corrected. I did not require implementation of valuation, attribution, exposure, tax accounting or risk management here.

## 19. Remaining owner acceptance requirements

After a corrected candidate passes independent verification, the owner retains the isolated walkthrough and decision. Inspect the hold, scope and gaps, confirm the dated statement, identify the interrupted boundary, resume and inspect both fills, repeat, check paper isolation and Stop, and demonstrate missing access or an unknown product. Record observed limits and the reviewed Git checkpoint. Complete the next planning window, reconcile I03, detail I04, extend through I07 and update status and traceability at the appropriate handoff.

Keep B01–B03, verified D4 rights and separate owner authorization as prerequisites to any private check. Preserve D1 and D4 as open decisions. Broader M1 evidence still requires a permitted dated account view and the later portfolio, exposure and risk work. Simulated evidence grants no production or real-account assurance.

## 20. Recommended next action

Await owner direction on remediation. Prioritize dashboard and Stop availability and statement deadlines, then source binding, financial validation, cursor recovery and restore consistency. Address the remaining bounded contract and usability failures in the same review scope. Retain each failing example beside a valid counterpart and assert committed effects. For a changed candidate, take one successful final All result and request a focused independent remediation review of the blockers, affected callers and shared guarantees. Expand only if changes to shared semantics warrant it.

## 21. Final disposition

**FAIL · 12 blocking findings · 2 advisory findings.** The matching 186-test result remains valid evidence for the paths it exercised. The independently demonstrated violations block technical acceptance of the authorized synthetic implementation. T10 remains separately blocked. M0's conditional decision is unchanged and M1 remains open. No remediation has begun.
