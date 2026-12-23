# 19 · Tax and financial reporting

**AMI** · Design draft 0.2 · 23 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Operating costs](18%20-%20Operating%20Cost%20Management.md) · [Next · Deployment](20%20-%20Deployment%20and%20Infrastructure.md)

A position can have a reliable market value and an unknown acquisition cost. Show the position in the portfolio immediately. Identify exactly which units need records before estimating the gain on a sale. This distinction matters on the first day with the owner's existing Kraken holdings.

The reporting service reads the [portfolio ledger](06%20-%20Investment%20and%20Portfolio%20Management.md) and [reconciled events](11%20-%20Database%20and%20Data%20Structures.md). It produces financial statements, trade previews and US tax preparation exports. It cannot submit trades, elect lots at a broker, file a return or change the underlying ledger. The design implements PF-01, PF-07, MD-05, UX-03, OP-02, OP-03 and OP-04. Account coverage and year-specific rules remain subject to D4.

## 1. Select the account, period and evidence

| View | Inputs | What the owner can rely on |
| --- | --- | --- |
| Portfolio at a point in time | Verified holdings, receivables, debt, commitments, marks and FX | Equity, exposure, available funds and the age of each input. Missing basis affects gain calculations. |
| Performance over a period | Opening and closing equity, intervening flows, trading costs and the operating ledger | Investment result, cost-inclusive owner result and benchmark coverage on aligned intervals |
| Proposed sale or rebalance | Current inventory, eligible lot evidence, bounded execution assumptions and versioned tax assumptions | Estimated proceeds and gain by lot, unresolved quantity and sensitivity to assumptions |
| Tax preparation | Reconciled real activity, acquisition records, adjustments and issuer or broker statements | A reproducible set of supporting schedules with exceptions and a comparison to reported amounts |

Freeze a report ID, revision, account alias, product, book, period, reporting currency, ledger cutoff, rule version and generation time. Store instants in UTC. Financial periods use America/Chicago with an inclusive start and exclusive end. Preserve original statement dates, trade dates, settlement dates and source offsets. Derive the tax date under the applicable product and year rule. Flag a year-boundary disagreement for review.

Select a single authoritative real history for each account, product and interval. The observed book and a future execution book can describe the same fill. Record the handover boundary, reconcile overlaps through [canonical event IDs](10%20-%20Kraken%20Integration.md) and quarantine conflicts. A consolidated report joins authorized results by reference without moving entries between books. For each real account interval, record the source book, boundary, revision and native event links. Carry forward remaining lot history exactly once. If two books use different local IDs for the same event, resolve the native identity or flag the overlap before totaling either copy. Exclude every paper book from real tax exports. Give simulated statements a persistent **PAPER** label, including filenames and rows.

## 2. Build the lot record

1. **Import.** Record source, native event and revision IDs, coverage dates, account, instrument, signed units, consideration, fee asset, USD valuation and links to the original postings. Match trades, ledgers and dated statements. History preceding an opening snapshot explains balances already there.
2. **Reconstruct.** Create a lot for each supported acquisition. Preserve original and remaining units, acquisition instant, basis currency, conversion evidence, adjusted USD basis and source. Represent an unexplained opening balance with an unresolved lot. Today's mark cannot supply its purchase price.
3. **Allocate.** Link each disposal to one or more lot slices within the correct custody account. Record the method, version, evidence of any broker instruction, units, allocated basis, proceeds, charges and adjustments. Committee ownership is an attribution field. A mandate transfer cannot create a sale or reset acquisition dates.
4. **Reconcile.** Require identified slices plus any explicitly unresolved quantity to sum to the fill quantity. Preserve the unresolved proceeds and fee allocation even if the lot cannot yet be identified. Remaining units, including encumbered units, must match inventory. Allocate fees once using full decimal precision and conserve any rounding remainder in the last applicable slice. If matching fails, preserve the financial event and isolate the unresolved tax calculation.
5. **Correct.** A revised statement or corrected fee creates a linked revision. Recompute the affected lots and downstream disposals in order. Publish a difference report identifying changed figures and superseded exports. A corrected statement alone never creates another execution.

| Condition | Reporting behavior |
| --- | --- |
| Missing acquisition date or basis | Retain known proceeds. Leave affected term or gain fields null with a reason. Show known subtotals, excluded units and excluded proceeds. |
| Transfer with evidence of common ownership | Match both legs, carry supported lot history and check transfer charges separately. Unmatched ownership or valuation stays unresolved. |
| Exchange of assets or fee in another asset | Preserve each leg, USD valuation source and fee units. Require a supported classification for each leg before calculating a complete result. |
| Split, distribution, dividend or reward | Preserve record, effective and payment dates where supplied. Track cash or units and classification separately. Reconcile revised issuer data before finalizing affected lots. |
| Short, derivative or complex hedge | Keep cash flows, position changes, financing and settlement visible. Require product-specific treatment before deriving taxable amounts. |

The owner can submit dated evidence from Trade history. The ledger service applies confirmed corrections and the reporting service reads the new revision. Show the affected periods and preview the change. Require [dashboard confirmation](08%20-%20Policy%20and%20Authorization%20System.md) for a manual financial correction. Keep the original broker value alongside the accepted interpretation.

## 3. US reporting rules and limitations

Use a versioned rule set keyed by tax year, jurisdiction, product and account type. Record the source edition and date checked. The US account is registered in Tennessee. Registration alone cannot establish the owner's tax residency or complete filing obligations. The [Tennessee Department of Revenue](https://revenue.support.tn.gov/hc/en-us/articles/360057828631-HIT-3-Hall-Income-Tax-Repealed-Beginning-January-1-2021) dates the Hall income tax repeal to 2021. Do not carry that historical charge into a 2026 estimate.

- **Digital assets.** Compare each relevant Form 1099-DA line with the underlying transactions. The [IRS broker guidance](https://www.irs.gov/businesses/small-businesses-self-employed/form-1099-da-broker-reporting) distinguishes covered assets from holdings acquired before 2026 or transferred in, for which basis may be absent. Check the [2026 instructions](https://www.irs.gov/pub/irs-prior/i1099da--2026.pdf) and [Kraken tax FAQ](https://support.kraken.com/articles/360001184966-tax-forms-frequently-asked-questions) against the actual statement. Store whether basis was reported separately from whether AMI can substantiate it.
- **Digital asset lot identification.** Check the transaction date, custody account and contemporaneous evidence. The [IRS digital asset FAQs](https://www.irs.gov/individuals/international-taxpayers/frequently-asked-questions-on-digital-asset-transactions) describe broker instructions and the default ordering rule. For qualifying sales, dispositions and transfers of broker-custodied units from 1 January 2025 through 31 December 2026, apply [IRS Notice 2026-20, sections 3–5](https://www.irs.gov/pub/irs-drop/n-26-20.pdf). Specific units may be identified in the taxpayer’s own records by the transaction instant, or by a sufficiently specific standing order recorded before it. Check any applicable Rev. Proc. 2024-28 prerequisites. Keep the timely broker-instruction path available. After 31 December 2026, disable this temporary rule. Check the guidance in force for each later period.
- **Evidence and fallback.** Retain the identification method, effective time, source creation time, import time and evidence reference. An earlier record imported later can support a selection. A choice first made after the transaction cannot retroactively establish it. Preserve reported and substantiated basis separately and explain differences. Route conflicting instructions or uncertain eligibility to review. When the default applies, match the earliest acquired units of that asset in the account first, using original acquisition dates. Leave allocations unresolved if missing history could change that order.
- **Stocks and ETFs.** Reconcile disposal and distribution records separately. Use the [Kraken Securities 2025 FAQ](https://support.kraken.com/articles/kraken-securities-faq-2025) as historical context and validate the actual reporting year's documents. Screen loss sales for potentially substantially identical securities acquired from 30 days before through 30 days after the sale, including the sale date, under [IRS Publication 550](https://www.irs.gov/publications/p550). Keep the forward window open across year-end. Flag activity outside AMI's visibility and uncertain matches. Avoid applying this securities rule indiscriminately to every token.
- **Year-specific mappings.** Preserve broker proceeds, reported basis and adjustments separately for [Form 8949 reconciliation](https://www.irs.gov/instructions/i8949). Verify the edition for the year being exported. If the final mapping is unavailable, supply neutral schedules and flag the missing mapping. Never fill a new year's boxes by copying a prior layout.

### Tax-aware recommendations

Compare holding and trading over the same horizon. Show the expected pre-tax difference after execution costs, the change in recognized gains or losses and the assumptions used for any incremental tax estimate. If an applicable rate, loss usability, classification or lot choice is uncertain, show a range or omit the tax estimate. Do not convert a possible loss into an assured tax saving. Feed a supported incremental estimate into [the rebalance comparison](06%20-%20Investment%20and%20Portfolio%20Management.md) once. Keep modeled tax separate from cash paid and the [operating budget](18%20-%20Operating%20Cost%20Management.md).

## 4. Worked reconciliation

Continue the [INT-125 paper example](05%20-%20Deliberation%20and%20Decision%20Protocol.md) after cancellation. Fill `F70` acquired 70 units at $1 with a $0.14 USD fee. In this separate continuation, a new eligible decision sells 25 units at $1.20 with a $0.06 USD fee. Settlement is immediate for the fixture. The remaining units are marked at $1.20, all other marks are unchanged and there are no external flows or operating expenses. The example assumes qualifying cash transaction costs under [IRS questions 55 and 56](https://www.irs.gov/individuals/international-taxpayers/frequently-asked-questions-on-digital-asset-transactions).

| Check | Calculation | USD |
| --- | --- | ---: |
| Opening lot basis | 70 × 1.00 + 0.14 | 70.14 |
| Basis sold | 25 × 1.002 | 25.05 |
| Net proceeds | 25 × 1.20 − 0.06 | 29.94 |
| Realized gain | 29.94 − 25.05 | 4.89 |
| Remaining basis | 70.14 − 25.05 | 45.09 |
| Unrealized gain on remaining units | 45 × 1.20 − 45.09 | 8.91 |
| Delegated cash | 109.86 + 29.94 | 139.80 |
| Closing equity | 11,820.00 + 139.80 + 54.00 | 12,013.80 |

For example, the paper disposal schedule contains the following row. The display IDs are synthetic. Acquisition and sale dates are one day apart for this continuation.

```csv
report_id,revision,scope,mode,row_id,disposal_id,lot_id,instrument_id,acquired,sold,units,gross_usd,sale_fee_usd,basis_usd,adjustment_usd,term,gain_usd,status
PAPER-R1,1,fixture,PAPER,D25-1,D25,F70-L1,fixture:token-usd,2026-12-22,2026-12-23,25,30.00,0.06,25.05,0.00,short,4.89,resolved
```

The $13.80 change equals $4.89 realized plus $8.91 unrealized. Both fees are already reflected. The original 55 canceled units never entered inventory. Repeating either fill leaves the result unchanged. With unknown acquisition cost, the same cash and marked equity remain visible while the two gain figures become unavailable.

## 5. Delivery and acceptance

Produce an authenticated download from Trade history. Provide a versioned JSON manifest and typed CSV schedules in UTF-8. Include a data dictionary with units, precision, null semantics and grouping keys. Every row carries report ID, revision, scope, mode and a stable row reference. Join each disposal slice to its sale event and acquisition lot within that scope. A blank required amount means unknown and requires an exception link. A numeric zero means a verified zero. Compute gain as gross proceeds less allocated sale fees and adjusted basis plus any signed gain adjustment. Never deduct costs already incorporated in those values. Use opaque IDs for private links. Keep free-form source strings out of spreadsheet cells and use allowlisted labels and validated decimal fields. Test with [OWASP CSV injection examples](https://owasp.org/www-community/attacks/CSV_Injection).

| File | Row grain and required fields |
| --- | --- |
| `activity.csv` | One posting with canonical event, type, instrument, time, quantity, currency, fee link and correction reference |
| `lots.csv` | One lot with acquisition evidence, original and open units, basis, method and resolution status |
| `disposals.csv` | One row per matched slice or unresolved portion with disposal, lot if known, instrument, dates, quantity, allocated proceeds and fees, basis, adjustment, term, gain and status |
| `income.csv` | One income event with classification, gross value, withheld amounts, net value, units and source |
| `reconciliation.csv` | One comparison between an imported statement line or aggregate and matched AMI totals. Record unmatched items on either side. |
| `exceptions.csv` | One unresolved issue with affected record, reason, missing evidence and effect on totals |

**Mixed-basis test.** In a separate sale of 10 units for $100 with a $1 fee, six identified units have $48 basis and four identified units lack basis. Allocate $60 and $0.60 to the first slice. Show its $11.40 gain as a known subtotal. Keep $40 gross and $0.40 fee on the second slice with a blank gain. Net proceeds are $99. Total gain stays unavailable. If verified evidence later establishes $32 basis for the second slice, a new revision shows $19 total gain.

Record row counts, reconciled totals, unresolved counts and any omitted scopes in the manifest. Mark an incomplete package **Provisional** on screen and in the manifest. Never send these files to Discord or model providers. Recheck access at download and audit creation and retrieval.

Acceptance requires identical economic totals on repeat export, no paper activity in real schedules and a visible exception for a transferred lot lacking basis. Rehearse a corrected statement, a loss sale spanning New Year and a second feed reporting `F70`. Trace each changed subtotal to its source without mutating a previously issued report.

[Continue to 20 · Deployment and infrastructure](20%20-%20Deployment%20and%20Infrastructure.md)
