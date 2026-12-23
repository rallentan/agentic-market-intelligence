# 14 · Discord integration

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Dashboard](12%20-%20Dashboard%20and%20User%20Experience.md) · [Next · Security](15%20-%20Security%20and%20Credential%20Management.md)

Discord tells the owner when AMI needs attention. It cannot approve, decline, stop, release, cancel or change a trade. The authoritative state is always available through the authenticated dashboard when the application is running. The local Windows installation cannot send alerts while the PC is off.

This design covers AU-04, AU-05, RK-02, RK-05, RK-06 and OP-05. Notification routing and retry defaults are implementation proposals. The owner's choices on financial authority remain unchanged.

## 1. Channel and event policy

Use an incoming Discord webhook for outbound delivery to an owner-selected private channel. AMI does not need a bot that reads messages, reactions, commands or direct messages. No inbound Discord listener is part of the deployment. Store the full webhook URL as a credential under [15](15%20-%20Security%20and%20Credential%20Management.md). A channel name or private-channel setting is not proof that only the owner can see a message.

| Priority | Trigger | What the owner needs to know | Delivery rule |
| --- | --- | --- | --- |
| Critical | Measured drawdown breach, proximity to liquidation, stop activated, uncertain submission or inability to verify the stop | Which control is active or uncertain and where to check outstanding exposure | Publish the transition immediately. Do not wait for the next committee meeting. |
| Warning | A leverage band is crossed, risk forecasts agree, reconciliation stalls, or a mandatory feed becomes unreliable | What needs investigation and which capabilities are affected | Group repetitions of the same unresolved condition. Send a new alert on escalation. |
| Review | A trade, policy, replenishment or influence change needs confirmation | A short reference, the review category and the expiration time | Notify once per actionable revision. Recheck that it is still pending before sending. |
| Operational | A provider is unavailable, the budget forecast changes materially, or monitoring resumes after downtime | Coverage lost or restored and the next scheduled review | Combine related notices. Surface individual failures in System health. |
| Informational | A scheduled summary or experiment report is ready | The report period and where to find it | Optional digest. Use a recording transport for historical and injected events. |

Record all crossed leverage bands, then notify at the highest severity for that transition. For example, a jump from 1.20× to 2.10× crosses three bands and produces one message. A separate position-level liquidation warning is still delivered. Repeated samples inside the same band do not produce additional messages. See [07](07%20-%20Risk%20Management.md) for rearming.

A drawdown alert and a protective order are separate events. A notice must never claim that AMI sold holdings just because it entered intervention. Similarly, a confirmed manual stop prevents new dispatch but may leave unresolved or resting orders.

## 2. What leaves the application

Use server-owned templates and a strict list of permitted fields. Include the environment, urgency, event category, opaque notification reference, incident time for alerts, relevant deadline for reviews and a plain instruction. Use America/Chicago with date and UTC offset for the owner. Store the original UTC instant for ordering and recovery.

Exclude account aliases, balances, quantities, holdings, trade values, tax data, source text, model output, owner messages, internal errors, credentials and approval tokens. Keep raw instrument names and provider errors out of templates. Do not include a localhost link that would open the wrong machine on a phone. The owner opens AMI independently and searches the displayed reference.

**Example.** Paper review `REV-125` produces parent `INT-125`. The $125 purchase exceeds the $120 threshold. The dashboard shows those figures and the full terms. Discord receives only the following illustrative payload.

```json
{
  "content": "[AMI PAPER] Review required · N-125\nA portfolio decision is waiting. Open AMI and select Pending reviews.\nExpires 22 Dec 2026 at 09:15 CST (UTC−06:00).",
  "allowed_mentions": { "parse": [] }
}
```

`N-125` is a display reference with no authentication value. Lookups require an authorized session. Scope a review to its originating book and a master stop to the deployment. It does not identify an account outside AMI. A delayed or copied message cannot extend the deadline. If the review expires, the dashboard shows the historical request and its disposition.

Use the [Discord webhook resource](https://docs.discord.com/developers/resources/webhook) with `wait=true` to request confirmation and a returned message. Constrain content to the documented limit and suppress all mentions using [allowed mentions](https://docs.discord.com/developers/resources/message). Render no buttons, user-supplied links or attachments. A provider acknowledgement establishes acceptance by Discord, not delivery to a device or confirmation that the owner read it.

## 3. Delivery and recovery

Ordinary transactions such as fill reconciliation write the event and its outbox entry together in [PostgreSQL](11%20-%20Database%20and%20Data%20Structures.md). No transaction calls Discord. **The master stop has a separate path.** Commit the stop, generation and audit event without touching the notification queue. A background task reads committed stop events and inserts missing notices using the same unique keys on every pass. If the queue fails, recover from the audit sequence. Acknowledge the stop only from persisted control state.

A delivery worker has read access to the minimal notification projection and write access to delivery state. It cannot call a trading adapter. Discord or sender outages leave financial controls and reconciliation running. A database failure that prevents the atomic posting of a fill and its outbox entry leaves reconciliation incomplete. Preserve the disputed amount, block dependent submissions and retry reconciliation from the verified boundary under [10](10%20-%20Kraken%20Integration.md).

1. Key each notice by logical destination ID, deployment or book scope, origin event ID, revision and kind. Keep the webhook secret and its version out of the key. Enforce uniqueness in the outbox. Reprocessing the same ledger event cannot create a second logical notice.
2. Claim due entries under a bounded worker lease. Prioritize urgent work. Before rendering, verify the current destination version, event state and remaining lifetime. A superseded request is closed locally as suppressed.
3. Record the attempt before sending. Recheck the lease, destination and eligibility immediately before each send, including after a rate-limit pause. Send outside the database transaction. Record the response class, confirmed message ID, retry time and sanitized failure reason only against the matching attempt.
4. Retry only notification work. Never call the producer's command, submit a trade or reconstruct a financial request to retry a message.
5. On restart, recover expired leases. Treat an interrupted send without a recorded outcome as uncertain. Do not let a late worker overwrite a newer result. Preserve the original reference on any retry. Do not promise exactly-once display after a network timeout.

| Result | Worker behavior |
| --- | --- |
| Confirmed response with message ID | Store acceptance time and ID. Close the delivery item. |
| Rate limited | Honor Discord's response headers and retry delay. Apply the relevant route or global pause. Do not hard-code request rates. |
| Timeout, interrupted response or success without a message ID | Mark delivery uncertain. An urgent active condition may be resent with the same reference and a possible-repeat label. Do not repeat a stale review. |
| Temporary service failure | Use bounded exponential backoff with jitter. Stop when the notice expires or the retry policy is exhausted. |
| Invalid payload | Quarantine the template version, show a sanitized diagnostic and require correction before retrying. |
| Invalid or revoked destination | Disable that destination and surface the problem locally. Do not repeatedly send a failing webhook or reroute private events automatically. |

Follow [Discord rate-limit guidance](https://docs.discord.com/developers/topics/rate-limits). Proposed retry policy allows five attempts per logical notification, including the first. Retry-after instructions take precedence over shorter local delays. Keep the underlying incident visible after exhaustion. Verify the destination again after rotation. Never forward the old backlog to a different channel. If a review closes during transmission, keep the delivery outcome and show its current disposition on lookup.

## 4. System health and acceptance

Show the last accepted notification time, oldest pending item, active delivery failures and count of suppressed notices by reason. A delayed critical message should state whether the incident remains active. When a resolved incident was never delivered, send a recovery summary with the original time range rather than a new alarm. Do not recursively send Discord alerts about Discord failures.

Use a local recording transport and synthetic references for these checks. No test requires posting to a real channel.

| Exercise | Expected evidence |
| --- | --- |
| Return a rate-limit response for N-125, then expire the review | Wait as instructed. Suppress the expired retry. The trade remains unapproved. |
| Lose the response after provider acceptance | Record uncertain delivery. Any duplicate carries the same reference. There is still only one business event. |
| Replay fill F70 and retry the related notification | One economic fill, one fee and no new submission. Delivery attempts remain separate. |
| Include a mention, remote link or confidential value in a source title | None of it reaches the outgoing payload. Mentions remain disabled. |
| Fail the outbox write path while the owner presses stop | Stop activation still commits. System health shows the gap. Run recovery twice and find one logical notice for that generation. |
| Restart after an outage that spanned two hourly reviews | Recheck current state. Summarize the gap. No expired approval prompts or missed trades are replayed. |

[Continue to 15 · Security and credential management](15%20-%20Security%20and%20Credential%20Management.md)
