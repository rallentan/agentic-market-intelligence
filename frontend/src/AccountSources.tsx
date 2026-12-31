import { previewDeadline } from "./control";
import { Component, useState, useEffect, useRef } from "react";
import { api, Failure, usePoll } from "./requests";
import { timestamp, age } from "./time";
import type { Context } from "./Portfolio";

type Statement = {
  statement_id: string;
  scope: string;
  as_of: string;
  basis_gaps: number;
  rows: {
    instrument_id: string;
    units: string;
    kind: string;
    source_row: string;
  }[];
};
type Preview = {
  preview_id: string;
  expires: string;
  verified_at: string;
  issued: string;
  statement: Statement;
  base: number;
};
type Sources = {
  version: number;
  book_id: string;
  revision: number;
  verified_at: string;
  history: {
    scope: string;
    published: string;
    evidence: { statement_id?: string };
  }[];
  job: null | {
    id: string;
    state: string;
    reason: string | null;
    started: string;
    gap: Record<string, string | null> | null;
  };
  spot: null | {
    as_of: string;
    history_start: string;
    cash: string;
    available: string;
    units: string;
    fees: string;
    held: string;
    orders: Record<
      string,
      { remaining: string; asset: string; status: string; confirmed_at: string }
    >;
    basis_gap: string;
    fills: { id: string; units: string; price: string; fee: string }[];
  };
  statements: Statement[];
  products: {
    id: string;
    alias: string;
    kind: string;
    capability: string;
    eligibility: string;
    pricing: string;
    route: string;
    terms: null | { pair: string; lot: string; tick: string; status: string };
  }[];
};
const sample = [
  ["stock", "protected-share", "10"],
  ["etf", "tech-fund", "20"],
].map(([kind, key, units], i) => ({
  version: "1",
  statement_id: "S1",
  source_row: String(i + 1),
  as_of: "2026-12-21T15:00:00-06:00",
  scope: "holdings",
  kind,
  instrument_id: "fixture:" + key,
  units,
  basis_usd: "",
}));
function StatementView({ data }: { data: Statement }) {
  return (
    <div>
      <h3>
        {data.statement_id} · {data.scope} only
      </h3>
      <p>Effective {timestamp(data.as_of)}</p>
      <ul>
        {data.rows.map((r) => (
          <li key={r.source_row}>
            {r.units} × {r.instrument_id} ({r.kind})
          </li>
        ))}
      </ul>
      <p>
        {data.basis_gaps} missing acquisition costs ·{" "}
        {data.scope === "holdings"
          ? "Open orders unverified"
          : "Holdings unverified"}
      </p>
    </div>
  );
}

type Props = {
  ctx: Context;
  checkSession: (error: unknown) => void;
  serverTime: number;
};

export class AccountSources extends Component<Props> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <section className="card sources" role="alert">
        Account sources unavailable. Reselect the book to retry.
      </section>
    ) : (
      <SourcesPanel {...this.props} />
    );
  }
}

function SourcesPanel({ ctx, checkSession, serverTime }: Props) {
  const live = useRef(true);
  const [data, setData] = useState<Sources>();
  const [preview, setPreview] = useState<Preview & { until: number }>();
  const [pending, setPending] = useState(false);
  const [failure, setFailure] = useState("");
  const [notice, setNotice] = useState("");
  const [scenario, setScenario] = useState("normal");
  const current = { book_id: ctx.book_id, version: ctx.version };
  const poll = usePoll<Sources>(
    "account/sources?version=" + ctx.version,
    (d) => {
      if (d.book_id === ctx.book_id && d.version === ctx.version) {
        setData(d);
        setFailure("");
      }
    },
    (e) => {
      setData(undefined);
      setPreview(undefined);
      setFailure("Account sources unavailable. Rechecking…");
      checkSession(e);
    },
  );
  useEffect(() => {
    live.current = true;
    void poll.run();
    const id = setInterval(() => void poll.run(), 2500);
    return () => {
      live.current = false;
      clearInterval(id);
      poll.cancel();
    };
  }, []);
  const stale =
    !!preview &&
    (data?.revision !== preview.base ||
      !(
        Math.max(serverTime, Date.parse(data.verified_at)) <
        Date.parse(preview.expires)
      ) ||
      !(performance.now() < preview.until));
  function invalidate() {
    setPreview(undefined);
    setNotice("Statement preview expired or superseded. Preview again.");
  }
  useEffect(() => {
    if (!preview) return;
    if (stale) {
      invalidate();
      return;
    }
    const id = setTimeout(
      invalidate,
      Math.max(0, preview.until - performance.now()),
    );
    return () => clearTimeout(id);
  }, [preview, stale]);
  const job = data?.job;
  const spot = data?.spot;
  const paused = job?.state === "paused";
  const active = job?.state === "queued" || job?.state === "running";
  async function submit(path: string, fields: object) {
    const began = performance.now();
    if (
      path === "import-confirm" &&
      (!preview || stale || began >= preview.until)
    )
      return invalidate();
    setPending(true);
    setNotice("");
    poll.cancel();
    try {
      const result = await api<Preview>("account/" + path, ctx.csrf, {
        ...current,
        ...fields,
      });
      if (!live.current) return;
      if (path === "import-preview")
        setPreview({
          ...result,
          until: previewDeadline(
            result,
            result.issued,
            began,
            performance.now(),
          ),
        });
      else {
        setPreview(undefined);
        setNotice(
          path === "refresh" ? "Refresh requested." : "Statement confirmed.",
        );
      }
    } catch (e) {
      if (!live.current) return;
      checkSession(e);
      setNotice(
        e instanceof Failure
          ? e.message
          : "Result unknown. Check current sources.",
      );
      setPreview(undefined);
    } finally {
      if (live.current) {
        setPending(false);
        poll.cancel();
        void poll.run();
      }
    }
  }
  return (
    <section className="card sources">
      <div className="title">
        <h2>Account sources</h2>
        <span>Observation · Synthetic only · Trading unavailable</span>
      </div>
      {failure && <p role="alert">{failure}</p>}
      <div className="sourceGrid">
        <div>
          <h3>Spot · Kraken recording</h3>
          {spot ? (
            <>
              <p>
                Last verified {timestamp(spot.as_of)} · {age(spot.as_of)}
              </p>
              <dl>
                {[
                  ["Settled USD", spot.cash],
                  ["Held USD", spot.held],
                  ["Available USD", spot.available],
                  ["Example Coin", spot.units + " units"],
                  ["Fees paid (USD)", spot.fees],
                ].map(([k, v]) => (
                  <div key={k}>
                    <dt>{k}</dt>
                    <dd>{v}</dd>
                  </div>
                ))}
              </dl>
              {Object.entries(spot.orders).map(([key, order]) => (
                <p key={key}>
                  Order {key} · {order.status} · {order.remaining} {order.asset}{" "}
                  remaining · confirmed {timestamp(order.confirmed_at)}
                </p>
              ))}
              <p>History from {timestamp(spot.history_start)}</p>
              {spot.fills.map((f) => (
                <p key={f.id}>
                  {f.id} · {f.units} × ${f.price} · fee ${f.fee}
                </p>
              ))}
              <p>{spot.basis_gap} · Combined valuation unavailable</p>
            </>
          ) : data ? (
            <p>No verified spot snapshot yet.</p>
          ) : (
            <p>Loading sources…</p>
          )}
          {job && (
            <p aria-live="polite">
              Last attempt {timestamp(job.started)} · {job.state} {job.reason}
            </p>
          )}
          {job?.gap && (
            <p className="error">
              {Object.entries(job.gap)
                .map(([name, value]) => name + " " + (value ?? "unknown"))
                .join(" · ")}
            </p>
          )}
          {job?.reason && spot && (
            <p className="error">
              Showing the previous verified spot snapshot.
            </p>
          )}
          <div className="sourceTools">
            {!paused && (
              <select
                aria-label="Recording"
                value={scenario}
                onChange={(e) => setScenario(e.target.value)}
              >
                <option value="normal">Standard replay</option>
                {spot && <option value="interrupt">Interrupt ledger</option>}
                <option value="missing">Missing permission</option>
                <option value="unsupported">Unsupported position</option>
              </select>
            )}
            <button
              className="primary"
              disabled={!data || pending || active}
              onClick={() =>
                void submit("refresh", {
                  command_id: crypto.randomUUID(),
                  scenario: paused ? "resume" : scenario,
                  resume_id: paused ? job.id : undefined,
                })
              }
            >
              {paused ? "Resume refresh" : "Refresh spot"}
            </button>
          </div>
        </div>
        <div>
          <h3>Securities · Dated statement</h3>
          {data?.statements.map((d) => {
            const source = data.history.find(
              (h) =>
                h.scope === "statement" &&
                h.evidence.statement_id === d.statement_id,
            );
            return (
              <div key={d.statement_id}>
                <StatementView data={d} />
                {source && <p>Published {timestamp(source.published)}</p>}
              </div>
            );
          })}
          {data && !data.statements.length && (
            <p>
              No imported holdings. Preview the synthetic example to check
              coverage.
            </p>
          )}
          {preview && !stale ? (
            <>
              <p>Preview · Synthetic securities · revision {preview.base}</p>
              <StatementView data={preview.statement} />
              <p>Expires {timestamp(preview.expires)}</p>
              <button
                className="primary"
                disabled={pending}
                onClick={() =>
                  void submit("import-confirm", {
                    preview_id: preview.preview_id,
                    command_id: crypto.randomUUID(),
                    confirm: "import",
                  })
                }
              >
                Confirm import
              </button>
              <button disabled={pending} onClick={() => setPreview(undefined)}>
                Cancel
              </button>
            </>
          ) : (
            <button
              className="primary"
              disabled={!data || pending}
              onClick={() =>
                void submit("import-preview", {
                  account: "synthetic-securities",
                  rows: sample,
                })
              }
            >
              Preview statement
            </button>
          )}
          <details>
            <summary>Product coverage</summary>
            {data?.products.map((p) => (
              <p key={p.id}>
                {p.alias} · {p.kind} · {p.capability} · Eligibility{" "}
                {p.eligibility} · Pricing {p.pricing} · Route {p.route}
                {p.terms && (
                  <>
                    {" "}
                    · {p.terms.pair} {p.terms.status} · Lot {p.terms.lot} · Tick{" "}
                    {p.terms.tick}
                  </>
                )}
              </p>
            ))}
          </details>
        </div>
      </div>
      <p aria-live="polite">{notice}</p>
    </section>
  );
}
