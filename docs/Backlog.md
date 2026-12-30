# AMI backlog

## Open items from [M0 acceptance](reviews/01%20-%20Application%20Foundation%20Owner%20Acceptance.md)

I02 may proceed with synthetic fixtures and public market data. Resolve B01–B03 and record evidence before introducing private Kraken credentials or real account access. These checks alone grant no financial authority. Keep private observation case I02-T10 blocked until the gates and its own prerequisites are satisfied.

| ID | Priority | Work and closure evidence |
|---|---|---|
| B01 | High | Reconcile interactive pg_ctl errors and retained shutdown markers with PostgreSQL logs. Before persistent operation, demonstrate that an ordinary interactive shutdown reports its confirmed outcome correctly and that uncertain shutdown still preserves evidence. Retain existing markers and logs for diagnosis. |
| B02 | High | Verify local-only access from a second device with confirmed LAN connectivity while local Chrome works. Record the result. A certificate warning means the service was reached. |
| B03 | Medium | Before relying on recovery for real data, complete the independent comparison in [I01 section 6](iterations/01%20-%20Application%20Foundation.md#6-owner-walkthrough-and-completion), including cash and holdings separately, control, audit and worker evidence and disposable sign-in. Use existing evidence where sufficient. |
| B04 | Low | Review brief Unknown/loading displays during normal transitions. Retain accurate uncertainty and actionable status. Cosmetic changes are optional. |
| B06 | Evidence | Reconcile remaining unreported I01 manual steps against section 6 before claiming full owner coverage. Record only observed outcomes. |

The four deferred advisories R5-06, R5-07, R6-02 and R6-03 retain their original dispositions in [Review 05](reviews/01%20-%20Application%20Foundation%20Review%205.md) and [Review 06](reviews/01%20-%20Application%20Foundation%20Review%206.md).

## Completed

**B05 · Reviewed checkpoint.** Commit `cbd8f68dc92186c666e2da59de37f1ce565e3d9b` preserves the independently verified I01 candidate. All 55 staged inputs matched the reviewed working files after checkout filters.
