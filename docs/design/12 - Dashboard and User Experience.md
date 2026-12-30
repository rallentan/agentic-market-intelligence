# 12 · Dashboard and user experience

**I01 · Revision 3 baseline · 26 December 2026.** An open or delayed release review ends at the earlier of elapsed browser time and observed server expiry. Keep the greatest trusted control or health time for review expiry only. Discard outdated responses and check again on confirmation. A new review requires an explicit owner action.

**AMI** · Design draft 0.5 · 29 December 2026 · [Overview](00%20-%20Project%20Overview.md) · [Data model](11%20-%20Database%20and%20Data%20Structures.md) · [Next · Conversation](13%20-%20Conversational%20Interface.md)

The first screen should tell the owner what the portfolio is worth, whether the figures are reliable, what needs attention and which actions AMI can currently take. The owner should be able to check a recommendation without hunting through agent transcripts.

The proposed interface uses React and TypeScript served by the local FastAPI application. The Windows dashboard is available only on the owner's PC. Future cloud access keeps the authenticated dashboard as the sole financial confirmation surface. Discord is outbound only. A separate mobile application remains later work.

## 1. Navigation and visual hierarchy

| Destination | Primary question | Essential content |
| --- | --- | --- |
| Overview | What changed and what needs me? | Portfolio value, change, drawdown and limit, data time, requests, holdings and available capital by mandate |
| Agent activity | Why did the committee choose this? | Review queue, coverage, provider status, independent views, objections, revisions, conclusion and cost |
| Risk | What could cause a loss or block a trade? | Current and peak equity, drawdown coverage, leverage, liquidation proximity, overlapping exposure, stress comparisons and active restrictions |
| Trade history | What actually happened? | Intended parent, authority, attempts, partial fills, charges, corrections, current state, results, unresolved basis and exports |
| AI performance | Which contributions helped? | Individual and group forecasts, horizon, sample size, missing outcomes, revisions, accuracy where applicable and spend |
| Economic calendar | What is coming next? | Scheduled releases, issuer events, changes, availability times, actual publications and affected holdings |
| System health | Can I trust this snapshot? | Feed age, market hours, monitoring gaps, synchronization, provider errors, notifications and operating budget |

Put Pending reviews, Ask AMI and the manual stop within reach on every page. Open settings, policy editing and the version history from a persistent owner menu. Keep the current mode, account alias, last verified time and stop state visible when navigating. Switching books clears action forms, invalidates that session's old confirmation previews and refreshes the data. Show the selected book separately from the active deployment and the scope of the master stop. Viewing another book must never redirect the stop, silently release it or change deployment mode. Observation views have no order submission controls.

Use a quiet neutral canvas, high-contrast text, one accent for navigation and explicit severity labels. Reserve red for critical conditions and destructive actions. Use tabular digits, aligned amounts, currency labels and separate columns for market value and spendable cash. Positive or negative changes include a sign and comparison period. Small changes at policy boundaries show full precision on inspection.

## 2. Overview at desktop width

The following paper wireframe illustrates the existing `REV-125` fixture. In this example the deployment runs only paper automation and the master stop covers all its automated submissions. All prices and state labels are synthetic. At this point the committee has recommended a purchase and no money has been reserved.

```text
AMI   PAPER · fixture-account    09:02 CST · 22 Dec 2026    [Stop automation]
      Monitoring active         Last verified 09:02 CST     [Ask AMI]

Overview       Portfolio equity       30-day drawdown      Pending reviews
Agents              $12,000.00          0.00% / 20.00%            1
Risk
History        Needs your review                              Due 09:15 CST
Performance    Buy up to 125 units · fixture:token-usd              [Review]
Calendar       $125.00 principal exceeds the $120.00 delegated threshold
Health
               Mandate                  Holdings      Free USD       Reserved
               Core                    $9,000.00     $2,820.00          $0.00
               High volatility             $0.00       $180.00          $0.00
               Total                   $9,000.00     $3,000.00          $0.00

               Equity and drawdown                 Upcoming events
               [Period] [Compare] [View table]     [Open calendar]
```

The top priority is an active stop or critical data problem, then pending requests, then routine performance. If the portfolio cannot be valued, show the last verified value with its time and a conspicuous warning. Never replace unknown balances with $0.00 or an incomplete drawdown with a reassuring 0%.

Show 30-day coverage alongside the peak. Explain when an old peak leaving the rolling window caused a drawdown to decrease. Keep the manual stop separate. Portfolio charts offer the owner's three benchmarks and the unchanged opening portfolio, using the return basis and aligned periods in [06](06%20-%20Investment%20and%20Portfolio%20Management.md). Mark closed sessions, external flows, fees and missing intervals.

## 3. A review from recommendation to outcome

**Open the request.** The first action is Review. A list row never executes a transaction. Use a stable request and revision ID so navigation, reopening a tab or refreshing the browser cannot repeat the action.

**Explain the decision.** Show the recommendation, expected improvement over holding, supporting evidence, strongest objection, before/after exposure and policy result. Label missing estimates. Expand individual recommendations, cited facts, disagreements, discussion rounds and changes without leaving the request. Distinguish an analyst's thesis from a calculation or a recorded fill.

**Show the exact terms.** For `INT-125` display the following server-calculated values.

| Review field | Display |
| --- | --- |
| Mode and source | Paper · High-volatility committee · REV-125 |
| Proposed action | Buy up to 125 units of fixture:token-usd at no more than $1.00 each |
| Why confirmation is needed | $125.00 is above 1% of $12,000.00. The threshold is $120.00. |
| Cost bounds | Up to $125.00 principal and $0.25 fees. Maximum cash debit $125.25. |
| Delegated cash | $180.00 available now. $54.75 free if the entire amount is reserved. |
| Evidence and validity | Review cutoff 09:00 CST. Expires 09:15 CST on 22 December 2026. Policy P7. |
| Strongest objection | Exit depth could deteriorate. |
| Available controls | Decline, request revision or confirm paper purchase. Closing the view leaves the request pending until it expires or its state changes. |

**Confirm once.** Use a dedicated confirmation view backed by the authoritative request. Repeat mode, instrument, quantity and maximum debit next to the action. Focus the least consequential choice first. Do not make Enter in a chat or search box a confirmation shortcut. On submission, show that validation is underway. If the response is lost, query the existing request by ID before offering any retry.

**Recheck the context.** Bind the review to the owner session, book, mode, parent revision, policy version and deadline. Recheck that binding on the server. A tab opened before a book switch, policy edit or expiry cannot submit its cached preview. Distinguish an invalid preview from an already confirmed action. Changing the view never cancels an in-flight order. Retrieve its status in the originating book.

**Show the result precisely.** Approval is separate from reservation and execution. After a $70 fill and $0.14 fee, show 70 units held, $109.86 settled cash, $55.11 reserved and $54.75 available. After confirmed cancellation, show $109.86 available and the final label “Partially filled · remainder canceled.” Link the full event history. A canceled remainder does not erase the fill.

## 4. Safety and failure states

| State | Owner-facing message or action |
| --- | --- |
| Manual stop active | “Automation stopped. Check outstanding orders.” Show affected book, recorded time, unresolved attempts and a separate authenticated release flow. |
| Stop request unconfirmed | “Stop status unknown. Connection lost.” Keep financial controls unavailable. Show last verified state and a path to verify independent venue activity. Never claim the server stopped without acknowledgement. |
| Drawdown limit reached | Show the calculation, active limit and withheld actions. Explain which restriction can clear automatically and what still needs review. |
| Monitoring gap | State when monitoring last ran, the uncovered interval and recovery progress. Do not characterize the local PC as continuously protected. |
| Stale or superseded request | Disable confirmation, explain the changed terms and offer the current review. Never transfer consent to the replacement. |
| Result unknown | Show the latest verified fills and outstanding commitment separately. For the example after the $70 fill, show $55.11 reserved and $54.75 available until cancellation is verified. Offer status refresh and reconciliation details. Do not offer a second purchase button. |
| Unverified equity route | Show the research and a manual review ticket. State that AMI cannot place this brokerage order. |
| Missing source or analyst | Show partial coverage and the reason for abstention. Do not call it a hold. |

Display order state separately from notification state. A failed Discord alert does not mean an approval or execution failed. After a disconnect, read the persisted stop state, current authorization and latest reconciliation boundary before enabling financial controls. Keep Stop available even if every other action is disabled.

The manual stop must remain reachable from a transaction review, including when a modal is open. Activation uses a direct authenticated control without waiting for an assistant response or an additional dialog. Releasing the stop requires its own confirmation and does not restart an old order.

### I01 first render and reconnect

For an existing session, call [GET session](../iterations/01%20-%20Application%20Foundation.md#4-application-contract) independently of the book catalog. As soon as the session is verified, display a keyboard-accessible control strip with Stop and the fixture and no-submission labels. Start status, health and portfolio loading independently. Show “Stop status unknown” until verified. Keep Stop available while a poll is pending, while switching books and inside the release dialog.

| Condition | Owner experience |
| --- | --- |
| Catalog slow or unavailable | Show “Portfolio unavailable” with a separate retry. Keep the signed-in view. Disable release until context and control state are verified. |
| Session rejected or local service unavailable | Request sign-in for an invalid session. For a service failure show uncertainty and allow retry. Do not infer sign-out from a portfolio failure. |
| Stop reply lost | Show unknown and recheck durable state. A transport retry uses the original command ID. A new press creates a new command. Never confirm a release on reconnect. |
| No worker heartbeat yet | Show **Waiting** until the first observation. Use [observed time](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence) for age. Show **Delayed** for a future pulse or age of at least 15 seconds. An unresolved failure takes precedence. |

Apply the [session deadline rules](28%20-%20Concurrency%20and%20Consistency%20Strategy.md#4-time-order-and-evidence) to both open reviews and responses still in flight. Discard replies from superseded sessions. A late reply cannot revive a dismissed review or replace a newer control generation.

### One control state per dashboard

Use one small React reducer for control status, generation, verification time, pending review and control feedback. The server owns the durable state. Render the strip, dialog, release action and control messages from the same reducer result. Keep portfolio, catalog and worker messages separate.

Only that reducer can express a current Stop verdict. Generic errors describe service failure. Session handling owns sign-in, expiry and logout. Connectivity events invalidate pending requests. The health and portfolio views each own their availability and retire their own errors on recovery. A health observation can expire a review but cannot determine Stop state.

Derive completeness from the snapshot reason and available totals. For a complete snapshot show the count of known holdings or confirm cash only when empty. For incomplete data label remaining holdings partially verified or show holdings unavailable when none can be verified. Retain independent cash and quantities. Omit a definitive count and allocation for incomplete data.

| Input for the current session and deployment | Display and action |
| --- | --- |
| Verified stopped | Show the verified generation. Offer review only with current context and eligible session. |
| Verified clear | Show clear and its generation. Dismiss any obsolete review and remove release actions. |
| A preview contradicts the displayed state, or verification fails | Immediately show **Stop status unknown**, dismiss the review and disable release. Request fresh control status without waiting for the next poll. Never infer a generation or state from error text. |
| A fresh verification or command result supersedes uncertainty | Replace state, generation and time together. Retire obsolete control feedback, preserving unrelated errors. For a replay use the current state returned alongside the receipt. |

Scope each result, including errors, to its session, deployment and request. A context change invalidates book-bound reviews. Ignore superseded requests and older generations. A conflict at the same generation requires rechecking. A late response cannot undo a newer command or resolve uncertainty that arose after its request began. Keep any last-known value clearly historical. A signed-in owner retains direct Stop in every state. Never resubmit release automatically.

## 5. Interaction and accessibility

- Keep focus order aligned with the reading order. Support keyboard operation, visible focus, labels and non-color status cues. Use the [WCAG 2.2 AA criteria](https://www.w3.org/TR/WCAG22/) as the proposed acceptance target.
- Follow the [WAI-ARIA modal dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/). Contain focus, provide an accessible name, allow dismissal before confirmation and restore focus to the initiating control. Include a reachable stop control inside the dialog when the background is inert.
- At narrow widths collapse navigation, stack totals and keep an explicit row detail view for dense tables. Never hide a maximum debit, mode, deadline or blocking reason behind horizontal scrolling.
- Render local dates with zone abbreviation and expose the UTC instant and offset. For repeated fall-back times distinguish CDT from CST. Do not rely on the browser clock to validate a deadline.
- Announce meaningful state changes without moving focus or reading every market tick. Provide data tables for charts. Keep financial values stable while the owner reads. Surface changed terms and require review rather than replacing them under the pointer.

## Acceptance walkthrough

1. **UX-01, UX-03.** Open the paper example, inspect all three original assessments, find the exit-depth objection and follow the linked fee posting after the simulated fill.
2. **AU-04, AU-05.** Leave two copies of the same request open. Decline in one. The other must not authorize it. Repeat with a policy revision and an expired request.
3. **RK-04, RK-05.** Switch away from the active book and verify the stop still targets the deployment. Activate stop from the confirmation view. Let the rolling drawdown block clear. Verify the stop remains active and no old request resumes.
4. **OP-01, OP-02, OP-05.** Restore a disconnected session across a time change with Discord unavailable. Show time coverage, actual delivery status and authoritative action states.
5. **OP-03, OP-04.** Inspect monthly spend by provider and category, including forecasts and skipped calls. Inspect the provenance and time basis of each benchmark.

[Continue to 13 · Conversational interface](13%20-%20Conversational%20Interface.md)
