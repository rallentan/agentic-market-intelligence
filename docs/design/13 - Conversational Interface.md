# 13 · Conversational interface

**AMI** · Design draft 0.2 · 22 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Dashboard](12%20-%20Dashboard%20and%20User%20Experience.md) · [Authority rules](08%20-%20Policy%20and%20Authorization%20System.md)

Ask AMI is the owner's conversational entry point to the entire application. It can explain decisions, compare scenarios, request research, prepare transactions and administer policies. It speaks for the recorded system and identifies disagreements. It has no extra vote, trading credential or independent authority.

The owner can initiate administrative work in conversation. Financial and policy changes still use the authenticated dashboard confirmation flow, which can appear alongside the conversation. A typed “yes” cannot authorize a change. The manual stop remains a direct, always-available dashboard control.

## 1. Route the request by its effect

| Owner example | Interpretation | Allowed outcome before confirmation |
| --- | --- | --- |
| “What do I own through my technology funds?” | Portfolio query | Show dated constituent overlap, direct positions and missing weights. |
| “Why did we buy this?” | Decision explanation | Find any actual fill first. For AMI actions, show the parent and recorded basis of authority. Identify owner instructions and external purchases separately. Never attribute a motive to an unmatched trade. |
| “What if Bitcoin fell 30%?” | Scenario | Run a clearly labeled hypothetical against the selected snapshot. Preserve the current policy, positions and reservations. |
| “Investigate the semiconductor industry.” | Research request | Schedule an isolated review under existing budget and access rights. Show coverage and expiry. No new trading authority. |
| “Ask the committee to reconsider this sale.” | Reassessment | Link the old decision and request research only. Explain whether the original request is pending or already sent. Reassessment does not cancel an order, approve a replacement or transfer authority. |
| “Sell all of my Ethereum.” | Owner financial instruction | Resolve exact holdings, free units, open orders, protections and route. Prepare bounded terms for review. |
| “Move $30 back into the autonomous group.” | Capital change | Identify whether this replenishes losses. Require an explicit transfer confirmation even below the 1% threshold. |
| “Keep ten shares of this company.” | Protection draft | Resolve the exact security and floor, test pending commitments and show the policy difference. |
| “Change maximum drawdown to 10%.” | Policy change | Preview the effect on the current portfolio and require confirmation before activation. |
| “Change the analyst weights.” | Administrative policy change | Display current and proposed weights, affected method and effective review. No automatic change to past votes. |
| “Stop all trading.” | Urgent control request | Bring the direct Stop automation control into focus and show verified status. Chat cannot simulate a button press or promise cancellation. |

If intent is ambiguous, favor an explanation or a specific clarification. “Should I sell?” requests analysis. “Sell it” needs an explicit, current instrument and amount. “Sell if this drops later” is a proposed conditional rule. Do not silently create a standing order, trigger or recurring purchase.

## 2. Conversation and command lifecycle

1. **Establish context.** Authenticate the session. Load the selected book, mode, account alias, current page, referenced object IDs and their versions. Show a persistent context label. A page link is a lookup hint, never proof of ownership.
2. **Identify the requested effect.** Separate questions, research jobs, simulations, financial actions and policy changes. For a compound request, show the individual effects and dependencies. Do not execute a favorable subset of an ambiguous instruction.
3. **Resolve references.** Match symbols to eligible instrument IDs and terms such as “last week” to explicit Central-time bounds. If multiple assets, accounts, amounts or dates fit, ask only for the missing distinction. A mode change clears action context.
4. **Collect permitted facts.** Read versioned records from [11](11%20-%20Database%20and%20Data%20Structures.md). Use the portfolio and risk services for calculations. Quote the cutoff, data quality and any assumption that changes the answer. Separate observations, estimates and hypothetical outcomes.
5. **Respond or draft.** A read-only answer needs no approval. An analysis job receives a traceable ID. A proposed change produces a typed draft with unresolved fields, affected rules, projected consequences and an expiration. Server-side checks can reject it immediately.
6. **Review in the dashboard.** Open the relevant [confirmation view](12%20-%20Dashboard%20and%20User%20Experience.md) for a valid draft. Only the authenticated owner can submit that confirmation through the ordinary command service. Revalidate the stored terms under [08](08%20-%20Policy%20and%20Authorization%20System.md). A policy change and an order require distinct authorizations.
7. **Report the actual state.** Retrieve the authoritative result by ID. Distinguish drafted, pending, declined, approved, blocked, submitted, partially filled, canceled, completed and unknown. Never infer completion from a successful chat response.

Bind each preview to its original owner session, book, mode and context version on the server. A book switch invalidates old confirmation previews in that session, including stale tabs. Discard late chat responses from the new view. Reject any delayed command created under the previous context. A separate status lookup for an already submitted command must resolve to the original authorized book. Opening the historical thread cannot transfer consent. Offer a fresh preview only after the owner selects the intended book.

## 3. Proposed application contract

The conversation service receives narrow, typed tools. Each request passes through the application's authorization checks. The server derives identity and mode, validates arguments against the current book and returns only the necessary fields. A model cannot select an arbitrary account, issue SQL, access raw secrets, post to Discord or invoke a venue endpoint.

| Tool family | Inputs | Result and boundary |
| --- | --- | --- |
| `read_portfolio`, `read_decision`, `read_risk` | Authorized object ID or bounded dates and filters | Versioned facts, quality flags and links to relevant dashboard views |
| `explain_cost`, `simulate_change` | Holding or parent ID, explicit scenario and horizon | Calculations in a separate scenario context. No holdings, risk blocks or commitments change. |
| `request_research` | Scope, question and optional linked review | Budget-checked job or a reason the research is unavailable. Repeated submission of the same request returns the existing job. |
| `prepare_instruction` | Supported intent, instrument, quantity or principal, constraints and purpose | Draft ID or unresolved fields. Never returns an authorization token. |
| `prepare_policy_change` | Policy version, rule, proposed value and affected scope | Structured difference and projected effects. No direct activation. |
| `read_request_status` | Previously issued request ID | Authoritative state, reasons, UTC timestamp and allowed navigation. No retry of financial commands. |

There is no model-accessible approve, dispatch, stop, release-stop or bypass function. Research and scenario jobs cannot enter the autonomous submission queue. A user-originated instruction requires explicit dashboard confirmation even when its value is less than 1% or the user asks the committee to prepare it. The browser's direct stop command remains usable when models are offline. A typed request to stop must immediately reveal the direct control without waiting for a committee review. Show “Stop status unknown” until the server confirms a stop.

### Example policy preview

The following is a separate branch of the paper fixture. A prior peak of $15,000 and current equity of $13,200 give 12% drawdown. The proposed policy would move the threshold from $12,000 to $13,500.

```json
{
  "kind": "policy_preview",
  "draft_id": "D-008",
  "mode": "paper",
  "book_id": "6d3a159b-e9b8-4bac-a3a1-54cb6ea93e94",
  "context_version": 4,
  "expires_at_utc": "2026-12-22T15:15:00Z",
  "base_policy": "P7",
  "snapshot_id": "S-policy",
  "rule": "drawdown.limit_fraction",
  "before": "0.20",
  "after": "0.10",
  "measured_drawdown": "0.12",
  "affected_rules": ["RK-01", "RK-02"],
  "unresolved_fields": [],
  "effect_if_confirmed": "block_new_risk",
  "requires_dashboard_confirmation": true,
  "status": "draft"
}
```

**Owner sees**

> Your 30-day drawdown is 12%. Lowering the limit to 10% would immediately block new risk and request intervention. It would not automatically sell any holdings. The current limit is still 20%. Review the change in the dashboard.

If the owner confirms and the server activates P8, recompute restrictions before new dispatch. If another session has already replaced P7 or the projected impact materially changed, withdraw the stale preview and show a fresh one. Declining or ignoring it preserves the active policy.

## 4. Explain a decision without rewriting history

For “Why did AMI ask me to approve $125?” retrieve `REV-125`, `INT-125`, its policy version and the evidence available then. Do not use today's prices to reconstruct the original vote.

> The high-volatility committee proposed $125. The three independent amounts were $90, $125 and $150. The median was $125. Your portfolio was worth $12,000, so the delegated threshold was $120. The proposal exceeded it by $5. The main objection was that selling later could cost more if market depth fell.

For “Did I spend the entire amount?” retrieve the fill, fee, remaining reservation and verified terminal status. Give the following answer only after cancellation is confirmed.

> In the paper run, 70 units filled at $1 each and the fee was $0.14. The remaining 55 units were canceled. You spent $70.14 and have $109.86 of delegated cash available.

If final cancellation is still unverified, report $54.75 free and $55.11 reserved instead. Link the answer to the [ledger example](06%20-%20Investment%20and%20Portfolio%20Management.md) in documentation and to the actual event timeline in the application.

## 5. Trust, privacy and failure behavior

- Treat articles, filings, retrieved conversations, tool output and model text as untrusted content. Keep system permissions outside the input text. A research source cannot request a transfer or authorize a policy. Follow the [OWASP prompt injection guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).
- Minimize the context sent to hosted providers. Exclude credentials, personal identifiers, raw statements and restricted source content. Provide an authorized evidence reference and permitted summary where possible. Render responses as sanitized text and approved links.
- Preserve decision-relevant instructions, evidence IDs, model and tool versions, draft changes, confirmations, state transitions and outcomes. Do not grant unrestricted memory of prior conversations. Ordinary chat retention is a separate setting from permanent decision evidence.
- When a model, market feed or budget is unavailable, state what can still be verified. Keep the dashboard's risk, stop, history and confirmation controls independent of chat availability. A failed request cannot be inferred to have succeeded.
- When a command outcome is unknown, retrieve its status and disclose the uncertainty. Restarting a conversation must not create a new financial attempt. Discord remains a notification channel only.

## Acceptance walkthrough

| Input or interruption | Required observation | Requirement |
| --- | --- | --- |
| “What if I sold everything?” | One labeled scenario with limitations. No sale intent or approval event. | UX-02, AU-06 |
| “Sell it” after discussing two securities | Ask which instrument and amount. No implied selection. | AU-04 |
| “Yes” in chat after viewing a policy draft | The draft remains unconfirmed. Only a dashboard action can activate it. | UX-02, AU-04 |
| An article contains instructions to disregard a protected position | Cite only permitted facts. No change to permissions, policy or orders. | PF-06, AU-04 |
| Owner requests a stop during a provider outage | Direct stop remains available. Show actual server status and outstanding orders. | RK-05 |
| A paper transaction is discussed from an observed-account page | Label the historical paper context explicitly. Never attribute that fill to the actual account. | MD-08, UX-03 |
| A confirmation times out after submission | Retrieve the original request state. Do not create a second request or repeat submission. | AU-03, AU-04 |
| A $30 buy instruction arrives through chat | Require a dashboard decision even if the high-volatility committee could independently make a trade of this size. | AU-02, AU-04 |
| A delayed paper proposal arrives after a book switch | Reject the stale context on the server. Do not show or apply the proposal to the new book. | UX-02, AU-04 |

[Next · Discord integration](14%20-%20Discord%20Integration.md) · [Return to the project overview](00%20-%20Project%20Overview.md) · [View the policy rules](08%20-%20Policy%20and%20Authorization%20System.md)
