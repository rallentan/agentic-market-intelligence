# I01 · M0 owner acceptance

**30 December 2026 · Conditionally accepted for development.** The owner authorized progression to I02 after a mixed walkthrough. M0 is closed for sequencing. The [backlog](../Backlog.md) records exceptions and the conditions for lifting restrictions. This decision applies only to M0.

[Independent verification 06](01%20-%20Application%20Foundation%20Regression%20Verification%206.md) passed R6-01 and reused the 176-case result. The reviewed input fingerprint is recorded in [status](../../STATUS.md). The subsequent Git checkpoint is `cbd8f68dc92186c666e2da59de37f1ce565e3d9b`. The owner observations below are separate from the automated evidence.

## Owner walkthrough

| Check | Owner observation |
|---|---|
| Portfolios | A showed $12,000 equity, $3,000 cash and $9,000 holdings. B showed $500 cash and no holdings. Adapter displayed None. |
| Control | Stop generation 1 persisted across portfolio switch and restart. WebOnly showed Worker Delayed and Stop worked. Cancel retained Stop, release cleared it and re-stop reached generation 4. |
| Shutdown | PostgreSQL logs indicated shutdown on three occasions. AMI reported pg_ctl errors and left pending markers. Logs and markers were preserved. Drills succeeded. No data loss was observed. The cause of the discrepancy is undetermined. |
| Recovery | Deployment ID, equity totals and stopped generation 4 matched. The drill did not separately report cash and holdings. Full independent comparison remains incomplete. |
| Isolation | No second device was used. Loopback access alone cannot establish isolation. |
| Usability | Dashboard understandable, with brief Unknown/loading states. |

Only the observations above are attested. Unreported manual steps remain unverified. Preserve existing safeguards and disputed installations offline. Use isolated synthetic fixtures and public market data for I02. No private credentials, real account reads, persistent operational deployment or live financial operations are authorized.
