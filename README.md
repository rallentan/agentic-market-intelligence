# Agentic Market Intelligence

AMI runs an offline Windows demonstration with Paper A, Paper B and a synthetic observation book. The Kraken reader replays invented responses locally. No Kraken connection, trading, credentials for external services, remote AI calls or notifications are enabled. Keep [M0 restrictions](docs/Backlog.md) in place.

## First launch

Use a normal Windows x64 account, Windows PowerShell 5.1 (`powershell.exe`) and Google Chrome. These are the only supported shell and browser for the Windows fixture. The tested tools include uv 0.13.15, Python 3.14.6 and Node 24.22.3. Put uv, Node (20.19+ within 20.x or 22.12+) and Windows tar on PATH. Use an AMI terminal without inherited `PGHOSTADDR`, `PGHOST`, `PGPORT`, `PGSERVICE` or `PGSERVICEFILE`. An ambiguous target stops setup or startup. Setup needs network access for dependencies. It fetches a checksum-verified local npm 11.6.2, synchronizes both lockfiles, builds React and uses the pinned Windows PostgreSQL 17.12 binaries. No system database or administrator installation is needed.

From the repository root, run these commands in order. Skip Setup if this checkout is already built with the current locks.

```powershell
.\scripts\Setup.ps1
.\scripts\Owner.ps1 init
.\scripts\Start.ps1 -Profile Fixture
```

Initialization asks for a new local password twice with input hidden. Use 12–256 characters and save it privately. Only the salted Argon2 verifier is persisted. There is no default password, recovery backdoor or credential for Kraken. Installation refuses an existing profile. On later launches use only Start. For an existing revision 1, 2, 3, 4 or 5 profile, follow the upgrade procedure below first.

Keep the first terminal running. In a second Windows PowerShell 5.1 window at the same path, run the following.

```powershell
.\scripts\Open.ps1
```

Open launches a dedicated Google Chrome window at https://127.0.0.1:8443/ using a separate browser profile. It supplies the local certificate’s [public key exception](https://chromium.googlesource.com/chromium/src/+/main/services/network/public/cpp/network_switches.cc) to that process. Chrome accepts an otherwise invalid chain with that key. The exception does not require normally trusted certificates to match it. No new system trust root is installed. Use this profile exclusively for AMI and stop if a certificate warning appears. A normal browser profile will not trust the self-signed certificate by default. To rotate the certificate after 180 days, close the dedicated browser, stop AMI, run `.\scripts\Owner.ps1 renew`, then start and open it again.

## Walkthrough

1. Check **Fixture**, **Paper A**, **No submission adapter**, $12,000 total equity and the fixed Central timestamp. The worker heartbeat updates independently.
2. Switch to Paper B. Expect $500 in cash and no holdings. Press **Stop automation** once. When the reply is lost, wait for a verified status or choose **Recheck**. Pressing Stop again requests a new generation.
3. Switch back to A. Close Chrome and press Ctrl+C in the server terminal. Allow the worker and database to shut down. Run Start and Open again. The stop remains active across all books. In the footer check the control verification instant, worker start, last job outcome and any recorded gap. Times show Central, numeric offset and UTC.
4. Choose **Review release**. Cancel first. Review again and confirm to clear just the manual stop. Sign out when finished. Sessions last eight hours. Release requires sign-in within ten minutes and a preview less than two minutes old. Sign out and back in to renew authentication. An observed backward jump in UTC blocks release for that session. Verify the system clock and sign in again. A later server check or the local countdown can end the review. Request a fresh review if the dialog closes.
5. On a fresh web-only installation the worker stays **Waiting** until the first heartbeat, even after a minute. To demonstrate an interruption, run normally until the worker shows **Current**, stop both services, then run `.\scripts\Start.ps1 -WebOnly`. A heartbeat less than 15 seconds old is Current. At 15 seconds it becomes **Delayed**. An unresolved fixture job failure shows **Failed** even if the heartbeat is late. Stop remains available. Restart normally to resume the worker.

With a valid session you can open a new tab, reload or reconnect while the book list is unavailable. Use **Stop automation** immediately. **Retry portfolio** reloads the books separately. Release needs verified context and control status. A new sign-in still requires the default book. If AMI cannot verify the session, retry the service or sign in again when prompted. Treat **Stop status unknown** as unconfirmed until AMI reads a verified result.

## Replay the I02 account example

Use a fresh isolated revision 007 fixture with the worker running. The dashboard does not need a key or a file from the owner. Never paste real account data into the fixture.

1. Sign in and select **Synthetic observation**. Under **Account sources**, expand **Product coverage**. The share and token have the same example symbol and separate IDs. Only a dated statement supplies the share. Check account eligibility, pricing and routing separately. All routes are disabled.
2. Choose **Standard replay** and **Refresh spot**. Wait for completion. Verify 60 coins, $3,000 settled, $200 held for O1 and $2,800 available. This is the opening result on a new book.
3. Choose **Preview statement**, check S1, ten shares, twenty ETF units and two unknown bases. Choose **Confirm import**. The statement covers holdings only. The reported date predates the spot observation. The panel shows the effective and publication times separately. A book switch, a newer revision or the two-minute deadline requires a fresh preview. If the sources panel becomes unavailable, Stop remains in the dashboard. Reselect the observation book to retry.
4. Choose **Interrupt ledger** and **Refresh spot**. Check that the last verified spot remains visible. Press **Stop automation**, then **Resume refresh**. Stop does not block reconciliation. T1 and T2 cost $50 plus $0.10 in fees. Expect 65 coins, $2,949.90 settled and $2,749.90 available. Further standard replays retain those quantities.
5. Try **Missing permission** or **Unsupported position**. The warning belongs to the refresh. Switch back to Paper A to check its unchanged $12,000. The stop still applies.

A web-only launch leaves queued jobs waiting for the worker. An interrupted example waits for explicit resume. The dashboard sends the paused job ID with the request. The API requires `resume_id` only for `scenario=resume`. Equivalent pending resumes share the job. An abandoned running claim becomes eligible after 30 seconds. Earlier verified data remains dated and available. There is no combined valuation in I02.

A failed comparison leaves the previous amounts dated. Look for the affected order, hold or missing balance in the warning. A prior available amount does not establish current availability. See [the offline contract](docs/iterations/02%20-%20Kraken%20Integration.md#remediation-01-implementation) and [remediation evidence](docs/reviews/02%20-%20Kraken%20Integration%20Remediation%201.md).

## Reading the dashboard

If a release review disagrees with the strip or cannot verify the restriction, the strip shows **Stop status unknown** and requests fresh status. Use **Recheck** after a lost reply. Verify the generation before deciding whether to act again. Stop stays available while signed in. A new press is a new command. A refused release may require fresh sign-in and a new review.

An unavailable worker check affects only system health. Stop remains available while signed in. A successful health poll clears that warning. Use **Retry portfolio** for a failed snapshot.

A missing holding makes the snapshot incomplete. Cash and independently reliable lines can still appear while invested value and equity are unavailable. The holdings card distinguishes partially verified lines from unavailable holdings. Only verified empty holdings mean cash only. A missing mark has its own explanation. A heartbeat ahead of observed UTC shows Delayed until catch-up unless a failure takes precedence.

## Data and recovery

The private installation is under `%LOCALAPPDATA%\AMI\fixture-v1`. The directory is restricted to the installing Windows user. User-scoped Windows DPAPI protects the encrypted TLS key password and role passwords. Retain that user’s DPAPI recovery material and use the same Windows profile for restore. It contains the data directory, database role secrets, local TLS key, certificate, database log and dedicated browser profile. Treat the entire directory and any backup as sensitive. The web process and worker have different database grants but share the same Windows identity. Keep other local software and accounts outside this trust boundary.

Before upgrades, close Chrome, stop AMI and verify both `data\postmaster.pid` and `shutdown.pending` are absent. Preserve a protected, offline copy of the entire installation with the matching PostgreSQL major version and application revision. Do not run setup against a running server. To test recovery while stopped, run the following.

```powershell
.\scripts\Owner.ps1 drill
```

The drill makes a temporary copy of the stopped cluster, runs it on a separate loopback port, checks book and snapshot identities, exact fixture values, owner record structure, job and heartbeat history, bootstrap, control receipts and audit evidence in a read-only transaction, then shuts it down and discards the temporary copy. No web server or jobs start. Compare the printed deployment, generation and audit count with the latest known evidence. A consistent old copy cannot prove that a newer stop never occurred. Rehearse sign-in separately on a disposable restore. A structural check alone cannot establish that the saved password works.

For rollback preserve the failed directory separately. With the matching code and binaries, restore a **verified latest** offline copy to the original private location with the same user permissions. Repeat the drill before opening the web-only profile. If the latest restriction is uncertain, keep services stopped. Never delete a database lock file, reseed over an existing installation or clear a stop to resolve a startup error.

### Interrupted initialization or shutdown

- First setup builds a restricted sibling directory named `install-*` and publishes it as `fixture-v1` only after migration and confirmed shutdown. If first setup fails, preserve the staged directory privately and inspect its `server.log` and console errors. A failed stage can contain secrets. After confirming shutdown and correcting the cause, retry `.\scripts\Owner.ps1 init` only if no installation exists and this was the first initialization. A pre-existing final directory, even an incomplete one, calls for diagnosis and verified recovery. Do not move it aside to manufacture a fresh deployment.
- The web service requests worker shutdown and gives remaining connections four seconds to drain. Wait for worker exit and allow up to 120 seconds for a normal database stop. A pending marker, remaining PID file, timeout or preserved `ami-isolated-*` directory requires investigation. Keep AMI offline. From the repository root, set `$profilePath` to the exact affected directory and use the bundled process controller.

```powershell
$ctl = Resolve-Path .\frontend\node_modules\@embedded-postgres\windows-x64\native\bin\pg_ctl.exe
& $ctl -D "$profilePath\data" status
```

Compare the reported command, data directory and PID with the installed binary and the matching log. For a confirmed surviving AMI process only, after closing clients, use `& $ctl -D "$profilePath\data" -w -t 120 -m fast stop`. Recheck status for exit code 3, the absence of a PID file and a clean shutdown log. Preserve the evidence. Only then archive AMI’s `shutdown.pending` marker outside the profile and run the drill on the stopped installation. Never remove PostgreSQL lock files. If anything disagrees, preserve the directory and seek recovery help before restarting.

### Upgrade a stopped revision 1 through 6 profile

**Revision 006 compatibility.** Use only disposable copies for I02 verification. Keep the owner installation and any uncertain copy offline. Revision 006 did not retain enough evidence to verify published spot or partially staged work. Revision 007 rejects that history on the staged copy. Preserve the original for forward repair. Never clear affected records to obtain a successful drill. Paper history and compatible normalized statements can carry forward. See the [storage and recovery rules](docs/design/11%20-%20Database%20and%20Data%20Structures.md#i02-fixture-storage).

1. Preserve a verified offline backup using the matching old binaries. Record deployment, last generation, restriction and audit count outside the backup. Keep the original offline throughout. Revision 1 contains reusable plaintext secrets.
2. Run `.\scripts\Owner.ps1 stage-upgrade` under the same Windows identity. It copies the stopped data into a restricted sibling, applies outstanding migrations through 007, revokes sessions and invalidates pending consent, rotates service credentials and TLS material, and drills the staged copy. Compare the printed evidence and both balances with the original. Existing history is retained. Revision 004 checks release timing against prior events in the same session. Revision 005 requires bootstrap to precede dependent events in audit sequence. Revision 006 registers the synthetic observation book at revision zero and preserves both paper openings. Revision 007 checks statement evidence and recomputes each completed spot comparison from retained inputs. Compare the observation revision on subsequent drills. The drill checks modern session books against retained identities and checks job outcomes, lease, activity and completion audit. Historical retry totals for this synthetic job are diagnostic. Compare freshness independently before acceptance. An inconsistent candidate must stay offline. Retain the latest evidence for forward repair. Historical confirmation details that were never recorded cannot be recovered. Keep the installation offline if the staged drill cannot reconcile older heartbeat evidence. In particular a revision 2 pulse without any recorded boundaries may reflect either inherited activity or lost records. Preserve the source and compare with independently retained history before recovery. Never fill in missing events by hand.
3. If the command fails or the latest evidence is uncertain, preserve both directories without activating either. After successful comparison and while everything is stopped, archive the original securely and rename the verified `upgrade-*` directory to `fixture-v1` on the same volume, preserving its ACL. Repeat the drill, then use `.\scripts\Start.ps1 -WebOnly` and Open to inspect the deployment. Sign in again. Never overwrite later history with an earlier copy.

## Verification

Use Windows PowerShell 5.1 and Google Chrome without initializing an owner. For implementation handoff, run the following once on the final candidate. Use Fast, Integration or Browser separately only for focused work. Follow the [verification frequency rules](docs/iterations/00%20-%20Development%20Standards.md#verification-frequency) for evidence reuse and independent review. Documentation-only edits require no application tests.

```powershell
.\scripts\Check.ps1 -Suite All
```

Fast runs formatting, Python lint and types, TypeScript build, architecture and precision checks. Integration runs against disposable PostgreSQL databases. Browser coverage requires headless Google Chrome walkthroughs and a Windows PowerShell 5.1 launcher check with temporary certificates and profiles. All includes the three suites. Each scripted suite checks the corresponding required pytest cases in [the mandatory inventory](backend/tests/required.txt). Missing, unregistered, skipped and expected-failure cases fail verification. The I02 Remediation 02 inventory contains 200 cases across Fast (56), Integration (128) and Browser (16). Private check I02-T10 remains outside this inventory and blocked. Review this inventory when adding or renaming tests. No owner setup is required for tests. The browser screenshot under `.tools/dashboard.png` is synthetic. No tests use an external database URL.

Use the [Remediation 02 verification procedure](docs/reviews/02%20-%20Kraken%20Integration%20Remediation%202.md#verification-procedure) to compare candidate bytes and logged case IDs. It also gives the correction for the interrupted example in the historical Remediation 01 report.

See [status](STATUS.md), [I02 acceptance cases](docs/iterations/02%20-%20Kraken%20Integration.md), [I01 acceptance cases](docs/iterations/01%20-%20Application%20Foundation.md) and the [design index](docs/design/00%20-%20Project%20Overview.md).
