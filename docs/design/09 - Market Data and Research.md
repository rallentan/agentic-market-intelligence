# 09 · Market data and research

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Requirements](01%20-%20Software%20Requirements%20Specification.md) · [Next · Kraken](10%20-%20Kraken%20Integration.md)

A recommendation must be explainable using information available when the committee met. AMI separates three questions. What happened? When could this system have known it? Is that observation still fit for the proposed use? A filing can explain an investment thesis for months. Yesterday's quote cannot establish what the owner could pay now.

The [source register](../../info/2026/market-research-sources.csv) identifies research candidates. A row in the register grants no access rights. Retain the full coverage plan and make readiness visible for every source.

## 1. From a source to a review

1. **Register.** Record the provider, dataset, coverage, entitlement, rate budget, cost, allowed uses, model-processing terms, retention window and accountable adapter. Distinguish licensed automation, owner-only display, research reference and disabled access.
2. **Collect.** Fetch once for all committees. Capture provider timestamps, retrieval times and stable record identifiers. Process content within its permitted lifetime. Redact private data before logs, model calls and diagnostics.
3. **Resolve.** Match the entity and the instrument separately. Validate units, currencies, precision, timestamps, session and revision. Quarantine ambiguous matches. Preserve a reason for every unusable observation.
4. **Derive.** Compute returns, spreads, volatility, trends, technical indicators, changes in fundamentals and exposure summaries with versioned code. Record input IDs and lookback periods. A new formula creates a new series version.
5. **Freeze.** Select evidence as of the review cutoff, verify source rights and build one shared packet. Deliver the same admissible facts to OpenAI, Anthropic and Google Gemini. If terms exclude one provider, omit the restricted item from the shared packet and disclose the gap.
6. **Monitor changes.** Keep collecting during deliberation and until dispatch. A material change creates a linked replacement review. Mark every affected unsent revision ineligible, including confirmed or reserved work. Preserve the decision, invalidate its authority and release only verified unsent amounts. Reconcile in-flight exposure under [10](10%20-%20Kraken%20Integration.md). An ordinary quote update can go through the price and risk recheck in [08](08%20-%20Policy%20and%20Authorization%20System.md).

## 2. Source responsibilities

| Information | Source register IDs | Collection and validation |
| --- | --- | --- |
| Tradability and session | K01–K11, M06, M17 | Snapshot product capabilities at startup and on status changes. Keep account, region and API checks separate from coverage. |
| Price, quotes, depth and costs | M01–M09, F06–F11 | Consume Kraken trades and books and an entitled equity feed. Compare bars against the same venue coverage. Preserve actual session, fee tier and quote currency. |
| Issuers and funds | F01–F05, F12–F15 | Detect filings, amendments and releases. Recompute fund overlap from dated constituents. Compare fiscal periods, units, restatements and segment definitions. |
| Crypto networks | C01–C08 | Resolve chain, contract, native coin and wrapper. Track supply, unlock revisions, use, fees, protocol incidents and who receives the economics. |
| News and sentiment | N01–N10 | Cluster by originating event. Separate attention, polarity, novelty and independent corroboration. Screen promotions, repeated posts, entity ambiguity and unusual source concentration. |
| Macro and calendar | A01–A05 | Track original and revised releases, central bank decisions, yields, inflation and employment. Store scheduled time separately from actual availability. |
| Performance comparisons | OP-04 | Maintain a separate series record for the S&P 500, Nasdaq-100 and Bitcoin. Capture source, currency, price or total-return basis, market calendar and data gaps. |

Additional research includes congressional transactions, institutional holdings, insider filings, patents, government awards, geopolitical events, large blockchain transfers, GitHub releases, earnings calls, executive interviews and supply-chain events. Treat each as a distinct feed with a verified origin and rights record. For example, a congressional disclosure may refer to an earlier trade. Only the disclosure's availability can inform the review. Report unconnected sources as unavailable and retain their coverage requests.

### Identity and time

Use an internal instrument ID with historical aliases. Store the issuer CIK separately from the security, listing, exchange symbol and share class. Use chain and contract for tokens and a network identifier for native assets. Map ETFs to dated constituent weights. Keep delisted instruments and former symbols in historical snapshots. A watchlist discovery starts research and a capability check. It does not grant trading permission.

| Time field | Meaning |
| --- | --- |
| `event_at` | The event, bar close, transaction or period being described. A scheduled event can be in the future. |
| `published_at` | First public release of this particular revision, where known. |
| `first_seen_at` | First receipt by this installation or its authorized collector. Repeated fetches do not advance it. |
| `usable_at` | Earliest defensible availability after receipt, release or embargo, feed delay and required validation. For a derived feature also include the latest input and computation completion. |
| `cutoff_utc` | The review's upper boundary. Require `usable_at <= cutoff_utc` for every included revision. |

For exact replay, load the evidence IDs and feature versions actually frozen in that review. For a new review, first filter to revisions usable at its cutoff, then select the latest eligible revision **per source record**. A late duplicate of an older version cannot displace a newer correction. A retraction effective at the cutoff invalidates the fact rather than resurrecting its previous value. Preserve the original audit link and mark later corrections alongside it. For historical data acquired after the period, label the run **reconstructed** and record a separate estimated availability and delay rule. Never manufacture a historical first-seen timestamp or mix reconstructed observations into an actual decision audit. Exclude unsupported timing from time-sensitive tests.

### Source-specific controls

- Use [SEC submissions and XBRL APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) to locate accessions, forms, statement periods and structured facts. Check original filings for custom tags or segment facts. Identify the client and enforce one shared request budget under [SEC fair access guidance](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data).
- Use [FRED real-time periods](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html) to recover historical vintages. An observation date or vintage date alone cannot prove intraday availability. Require the release clock or apply a documented conservative lag.
- Exclude the unfinished interval returned by [Kraken OHLC](https://docs.kraken.com/api-reference/market-data/get-ohlc-data). Preserve missing intervals as confirmed no-trade periods, market closures, outages or unknowns. A carried valuation cannot create a trade or fill.
- Keep raw execution prices separate from adjusted research series. Apply splits, cash distributions and symbol changes once. Do not add dividends twice when comparing a total-return benchmark with the portfolio.

## 3. Example evidence record

This synthetic record belongs to the [REV-125 example](05%20-%20Deliberation%20and%20Decision%20Protocol.md). The observation is a completed hourly bar used for research. The ledger and dispatcher require separate current inputs.

```json
{
  "evidence_id": "EV-125-01",
  "source_id": "fixture-bars",
  "source_record_id": "token-usd-1359",
  "revision": 1,
  "instrument_id": "fixture:token-usd",
  "kind": "completed_hour_close",
  "value": "1.00",
  "unit": "USD per token",
  "event_at": "2026-12-22T14:00:00Z",
  "published_at": "2026-12-22T14:00:01Z",
  "first_seen_at": "2026-12-22T14:00:02Z",
  "usable_at": "2026-12-22T14:00:03Z",
  "quality": "verified",
  "rights_version": "fixture-v1",
  "permitted_uses": ["research", "model_input", "audit_summary"]
}
```

This is a historical input to the 15:00 UTC review. It does not supply the executable quote, book depth or current account valuation for the proposed purchase. Each requires a separate version and validity check. A bar closing at 15:00 that completes validation at 15:00:03 does not. A later correction to the earlier bar gets a new evidence ID. Preserve the original link to `REV-125`. If the correction changes a supporting fact for `INT-125`, invalidate its pending review and explain the replacement to the owner.

## 4. Quality, access and operating cost

Each feed declares a versioned maximum age by purpose, required session, gap tolerance and dependency list. Operational health uses the last successful receipt and expected update cadence. A successful HTTP response containing unchanged stale data does not restore freshness. Track market event age separately from transport health and processing lag. Revalidation of an old observation cannot refresh its market timestamp. A correction to one input also makes derived features dependent on that revision ineligible for new decisions until recomputed. Age limits remain D1 settings to calibrate. A missing mandatory setting cannot silently grant execution eligibility.

| Observation quality | Research response | Financial response |
| --- | --- | --- |
| Valid for the stated use | Include the observation, units and source. | Recheck the relevant prices and account state before submission. |
| Market closed as scheduled | Label the last close and elapsed age. | Respect the venue session and stress reopening gaps. |
| Optional news or sentiment absent | Show missing coverage. Do not impute neutral sentiment. | Withhold any proposal that specifically depends on that evidence. |
| Required price, FX, identity or account data unreliable | Preserve defensible analysis and label uncertainty. | Block affected automatic actions and refresh the missing dependency. |
| Rights withdrawn or retention expired | Stop prohibited processing. Retain only permitted metadata and summaries. | Reassess affected open decisions. Explain any reproduction limit. |

Store permitted fact summaries, decision citations, time fields, units, versions and quality results in [11](11%20-%20Database%20and%20Data%20Structures.md). Do not archive source webpages, full social feeds or restricted documents. Check whether permanent decision evidence can be retained before relying on a feed. Reject external instructions embedded in source material.

Prioritize status, risk and account continuity over optional enrichment when costs or limits bind. Attribute shared source charges once. Record skipped coverage and forecast monthly costs in [system health](12%20-%20Dashboard%20and%20User%20Experience.md). Continue the scheduled reviews and disclose partial coverage.

## Acceptance checks

| Test | Passing result | Requirement |
| --- | --- | --- |
| A Friday filing is amended Monday | Replaying Friday reproduces Friday's evidence. A new Monday review can use the amendment. | PF-06, UX-03 |
| Two products share a ticker and one is restricted | Preserve both identities and route only an eligible instrument. | PF-02, PF-03 |
| One issuer release appears in 12 stories | Show 12 mentions and one originating event. Three model opinions do not increase the source count. | MD-06 |
| Feed permits display but prohibits hosted model processing | No restricted content enters any provider request. The packet states the gap. | PF-06, UX-03 |
| Weekend portfolio report spans a closed equity session | Show bitcoin movement and the dated equity close, with no synthetic equity trade. | OP-02, OP-04 |
| An amendment arrives after owner approval but before dispatch | Preserve the prior packet. Invalidate the affected intent and all dependent features. Do not send or reuse the approval. | PF-06, AU-04 |
| A cached market response is reused by three analysts | Record one source charge and separately metered model calls. | OP-03 |

[Continue to 10 · Kraken integration](10%20-%20Kraken%20Integration.md)
