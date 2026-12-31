# I04 · Market data

**Implementation specification 0.1 · 31 December 2026** · Planned · [Plan](00%20-%20Iteration%20Plan.md) · [Standards](00%20-%20Development%20Standards.md) · [Traceability](00%20-%20Requirements%20Traceability.md)

**Owner outcome.** Select a technology share, ETF or crypto asset and trace its USD price and indicator to dated observations. Move the review cutoff and see why a correction, an unfinished interval or an unavailable source changes the answer.

## 1. Entry and limits

Begin after [I03](03%20-%20Portfolio%20Management.md) supplies tested mark requests, conversion examples, history and explicit gap responses. Retain [I02 identities](../../backend/src/ami/modules/market_data/public.py), historical terms and the observation reader. Reconcile this specification with actual I03 contracts before coding. I04 contributes to M1 and leads PF-03 under [design 21](../design/21%20-%20Testing%20and%20Acceptance%20Criteria.md).

Use deterministic recordings in the isolated fixture. [M0 restrictions](../Backlog.md) continue. Before any separate public connection establish D4 rights, no cost, allowed retention and permitted use. Unknown terms block that source. Keep account access, paid feeds, hosted models, order routes and background trading absent. No source registration grants access. Keep D1 eligibility and freshness rules versioned and provisional.

Cover discovery, identity, dated quotes, FX, session calendars, bars, liquidity evidence, corporate actions, issuer overlap and reproducible indicators. Defer risk decisions to I05, cost controls to I06, filings and sentiment ingestion to I07 and strategy evaluation to later iterations. Keep a missing feed visible.

## 2. Contracts and display

Follow [market data and research](../design/09%20-%20Market%20Data%20and%20Research.md) and the [valuation boundary](03%20-%20Portfolio%20Management.md#3-contracts-and-architectural-impact).

1. **Resolve.** Match venue, product, stable instrument, listing or network, units, pair and currency. Preserve aliases with their effective periods. Track issuer and dated fund weights separately. Discovery adds a research candidate only. Preserve distinct visibility, pricing, account eligibility and routing flags. Never infer private rights from a listing.
2. **Collect.** Normalize each permitted source record once. Retain source, dataset, native identity, revision, rights version, event time, release when known, first receipt, validation and usable time. Use UTC instants and exact decimals with units. Validate bid and ask order, nonnegative volume, positive price and FX, bar extrema and expected interval. Preserve conflicts as gaps. No local webpage archive.
3. **Select.** Bind the request to exact instrument, product, units, quote and reporting currencies, cutoff and eligibility version. Require usable time no later than cutoff, including release, embargo, receipt and validation. Select latest eligible revision per source record before choosing the mark. A retraction removes eligibility. Keep historical input IDs for replay. Label reconstructed data separately. Never apply a future correction to a frozen result.
4. **Return.** Supply price, USD conversion direction and rate, effective and usable instants, source revision IDs, quality and gaps. Respect the requested session and freshness rule. A closed market may provide a labeled prior close when explicitly allowed. No inferred trade, fill or fresh quote. Distinguish no trades, closure, outage and unknown interval. Expose spread and depth with units and age or state why unavailable.
5. **Derive.** Compute indicators from contiguous completed eligible bars using versioned formulas, input IDs and lookback. Include computation completion in usable time. Preserve raw prices separately from adjusted research series. Apply split or distribution effects once. Portfolio retains ownership of inventory and valuation. Never rewrite its ledger from a price adjustment.

Add a keyboard-accessible details view to the existing portfolio screen. Show instrument, source, Central and UTC times, session, mark, conversion, indicator inputs, age and any excluded evidence. A failed collection keeps the previous result dated and marks current coverage incomplete. Reading the dashboard never initiates collection. Stop stays accessible.

## 3. Architectural impact

**B · Integrative · Medium risk** under [design 27](../design/27%20-%20Architecture%20Governance%20and%20Complexity%20Management.md). Reassess if the I03 contract, financial meaning or access authority must change.

- Extend Market Data in the modular monolith. It owns source adapters, instruments, aliases, eligibility, calendars, raw observations, actions, derived features and provenance. Extend its public interface without importing Portfolio. The Portfolio application consumes the existing mark contract. Bootstrap injects recordings. Workflows coordinate any Operations work through public interfaces. Keep [dependency direction](../design/25%20-%20Module%20Dependencies%20and%20Interfaces.md) and pure calculations. No new service or library assumed.
- Record table ownership and grants in a versioned migration from the actual supported I03 schema. Use scoped unique source keys and immutable revision links. Verify fresh and populated upgrades, prior readers, paper balances, I02 receipts, I03 valuations and control history. Preserve [transaction boundaries](../design/26%20-%20Event%20Architecture%20and%20Transaction%20Boundaries.md).
- Disable new intake on rollback. Retain historical inputs, rights and publication boundaries. Restore into an isolated copy and replay a frozen indicator. Use earlier binaries only with compatible storage. Otherwise keep the copy offline for forward repair.

| Competing paths | Decision and order | Failure and deterministic check |
| --- | --- | --- |
| Two collectors, retries or revoked rights | Fetch outside locks. Check applicable rights then take the series guard in stable key order. Verify current claim if leased and expected cursor. Commit records, provenance and checkpoint together. | Pause A, let B publish first, resume A. Reject stale advancement. An identical retry preserves first receipt. A conflicting same revision cannot replace verified data. |
| Correction during feature computation | Pin input revisions, compute outside locks, check series heads in key order before publishing feature and links atomically. | Reverse both orders. Preserve replay of older inputs. Reject stale promotion and recompute for the new head. |
| Read during source failure or book switch | Bind one authorized valuation and its referenced inputs. Recheck context before returning book data. No session or control lock across collection. | Pause collection, switch books and issue Stop before resuming. Reject stale UI output. |

Use the clock and database barriers from [design 28](../design/28%20-%20Concurrency%20and%20Consistency%20Strategy.md). Record actual impact, deviations, rollback evidence and untested limits at handoff.

## 4. Ordered implementation

| Task | Deliverable | Expected evidence |
| --- | --- | --- |
| I04.1 | Pin I03 callers, extend discovery and source rights | T01–T02 identity and permission checks, fresh and upgraded schema |
| I04.2 | Normalize quotes, FX, calendar and action records | T03–T05 dated marks, conversions and gaps |
| I04.3 | Select revisions and compute completed-bar indicators | T06–T08 verified inputs, cutoff and correction replay |
| I04.4 | Publish through existing workflows and recover | T09–T10 race, rollback and isolated restore evidence |
| I04.5 | Expose details and package downstream fixtures | T11–T12 owner-visible behavior and handoff |

## 5. Acceptance cases

Use synthetic hourly USD closes of 100, 102 and 104 ending at 13:00, 14:00 and 15:00 UTC on 22 December 2026. All three and their derived feature are usable by 15:02. A forming interval ending 16:00 currently shows 150. A corrected third close of 107 becomes usable at 15:10. These values illustrate the contract and must remain replaceable.

| Case | Challenge | Expected result | Supports |
| --- | --- | --- | --- |
| I04-T01 | Discover a new eligible research identity and a restricted token sharing a share alias. Include the original share, ETF and coin. | Preserve distinct IDs. Only the eligible candidate advances. Reproduce I03’s $3,600 issuer overlap with dated 20% ETF weight. No extra equity or route. | PF-02, PF-03 |
| I04-T02 | Display-only, expired, unknown and paid rights | Enforce each use independently. No unauthorized acquisition, model export or charge. Report the gap. | PF-06, OP-03 |
| I04-T03 | Two units at EUR 40, rate 1.25 USD/EUR, then wrong direction or expired rate | I03 receives inputs for $100. Refuse unmatched direction or stale conversion. Quantity survives. | PF-03, RK-01 |
| I04-T04 | Weekend crypto update, closed equity session, missing depth, crossed quote and feed outage | Crypto advances independently. Distinguish dated close and missing liquidity. No fabricated trade or eligible crossed quote. | MD-03, OP-02 |
| I04-T05 | Replay a two-for-one split on a raw $100 pre-split close | Adjusted comparison close $50 once. Raw $100 preserved. Repeating the event causes no posting. | PF-06 |
| I04-T06 | Three-close arithmetic mean at 15:02, then remove the middle interval | Mean 102. Exclude 150. Missing interval makes the three-bar feature unavailable. | PF-06 |
| I04-T07 | Replay at 15:09:59, exactly 15:10 and after recomputation | Third close 104 then 107. Revised mean 103 only after computation completes. Original replay remains 102. | PF-06, UX-03 |
| I04-T08 | Deliver a stale duplicate, retract the correction and supply a mock filing revision usable tomorrow | No rollback to an older fact. Retraction yields a gap. Tomorrow’s revision is absent today. | PF-06 |
| I04-T09 | Race publication and corrections per section 3. Interrupt before commit and retry. | One coherent checkpoint, no mixed feature inputs or duplicate charge. | PF-06, OP-03 |
| I04-T10 | Upgrade populated I03 and restore offline | Frozen values, source links and gaps reproduce. Earlier books and Stop generation unchanged. | RK-01, UX-03 |
| I04-T11 | Inspect an indicator by keyboard during delayed intake. Switch books and press Stop. | Correct context and timestamps, visible gap, independent Stop and no leaked prior book data. | UX-01 |
| I04-T12 | Supply complete and truncated price histories and a single source reused by two consumers | Same evidence IDs, one acquisition, visible coverage bounds and explicit missing intervals. No risk verdict. | RK-01, OP-03 |

**Owner demonstration.** Find the colliding symbol, inspect the supported share and its ETF overlap, then trace 102 to the three completed closes. Advance the cutoff, inspect the correction and reopen the original replay. Disable the FX source and inspect the missing total while retaining quantities. Switch to Paper A and demonstrate Stop.

## 6. Completion

- [ ] Verify T01–T12, ARCH1–ARCH7 and affected earlier contracts under the [verification policy](00%20-%20Development%20Standards.md#verification-frequency). Record any unavailable external evidence separately.
- [ ] Record migration and recovery results, actual impact, traceability, independent review, owner decision, limitations and reviewed checkpoint.
- [ ] Give I05 complete and gapped histories with session, FX and flow boundaries, I06 dated sample inputs and I07 versioned cutoff selection with rights and revision examples.
- [ ] Update status and the rolling window to I05–I09. Detail I06 alongside I05.
