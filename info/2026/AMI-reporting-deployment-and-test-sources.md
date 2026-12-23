# AMI · Reporting, deployment and test references

Direct links checked 23 December 2026. This supplement accompanies designs 19–22. Verify the applicable tax year, product and software version before implementing a rule. A reference supplies no evidence of the owner's private account permissions.

## [19 · Tax and financial reporting](../../docs/design/19%20-%20Tax%20and%20Financial%20Reporting.md)

| Source | Use in AMI |
| --- | --- |
| [IRS · Digital asset transaction FAQs](https://www.irs.gov/individuals/international-taxpayers/frequently-asked-questions-on-digital-asset-transactions) | Cash transaction costs, basis, disposals, transfers and identification of broker-held units. Use questions 52–56 for cash costs. Read the general identification guidance alongside the dated relief below. |
| [IRS · Notice 2026-20, sections 3–5](https://www.irs.gov/pub/irs-drop/n-26-20.pdf) | Check covered dates, custody, timing of identification, standing orders and differences between taxpayer and broker records. |
| [IRS · Form 1099-DA broker reporting](https://www.irs.gov/businesses/small-businesses-self-employed/form-1099-da-broker-reporting) | Determine what the broker may report for covered and noncovered assets. |
| [IRS · Instructions for Form 1099-DA, PDF](https://www.irs.gov/pub/irs-prior/i1099da--2026.pdf) | Check the reporting-year fields and exceptions. This link pins the archived 2026 edition. |
| [Kraken · Tax forms FAQ](https://support.kraken.com/articles/360001184966-tax-forms-frequently-asked-questions) | Match the account's actual digital asset statements to transaction records. |
| [Kraken Securities · 2025 tax year FAQ](https://support.kraken.com/articles/kraken-securities-faq-2025) | Historical example of stock and ETF reporting and corrections. Confirm the current edition separately. |
| [IRS · Publication 550](https://www.irs.gov/publications/p550) | Securities basis, matching and wash-sale review. Check the applicable tax year. |
| [IRS · Instructions for Form 8949](https://www.irs.gov/instructions/i8949) | Reconcile reported amounts, calculated amounts and adjustments. This is a moving link to the published edition. |
| [Tennessee Department of Revenue · Hall tax repeal](https://revenue.support.tn.gov/hc/en-us/articles/360057828631-HIT-3-Hall-Income-Tax-Repealed-Beginning-January-1-2021) | Prevent use of an obsolete state tax assumption. |
| [OWASP · CSV injection](https://owasp.org/www-community/attacks/CSV_Injection) | Validate untrusted text and test spreadsheet-safe exports. |

## [20 · Deployment and infrastructure](../../docs/design/20%20-%20Deployment%20and%20Infrastructure.md)

| Source | Use in AMI |
| --- | --- |
| [DigitalOcean · Droplet setup](https://docs.digitalocean.com/products/droplets/getting-started/recommended-droplet-setup/) | Review the proposed host configuration if this provider is selected. |
| [DigitalOcean · Applied firewall rules](https://docs.digitalocean.com/products/networking/firewalls/how-to/view-rules-for-droplet/) | Inspect effective network access across attached firewalls. |
| [Python · zoneinfo](https://docs.python.org/3/library/zoneinfo.html) | Validate time-zone data availability on Windows and Unix, including repeated local times. |
| [PostgreSQL · SQL dump and restore](https://www.postgresql.org/docs/current/backup-dump.html) | Plan cross-platform migration, restore order and cluster-wide objects separately from physical backups. |
| [PostgreSQL · Continuous archiving and recovery](https://www.postgresql.org/docs/current/continuous-archiving.html) | Plan base backups, transaction log continuity and restoration of separate configuration. |
| [PostgreSQL · pg_verifybackup](https://www.postgresql.org/docs/current/app-pgverifybackup.html) | Verify physical backup integrity and identify limitations that still require a restore drill. |

## [21 · Testing and acceptance](../../docs/design/21%20-%20Testing%20and%20Acceptance%20Criteria.md)

| Source | Use in AMI |
| --- | --- |
| [PostgreSQL · Transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) | Exercise concurrent reservations and retry of a failed transaction. |
| [NIST · US daylight saving time](https://www.nist.gov/pml/time-and-frequency-division/popular-links/daylight-saving-time-dst) | Check the dates in the Central time fixtures for 2026. |

The [development roadmap](../../docs/design/22%20-%20Development%20Roadmap.md) derives its sequence from the [owner interview](../../docs/AMI%20-%20Requirements%20Interview.md) and [requirements](../../docs/design/01%20-%20Software%20Requirements%20Specification.md). See the [original source register](market-research-sources.csv) for market data and research references.
