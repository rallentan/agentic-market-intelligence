import { useState, useEffect, useRef } from "react";
import { Bitcoin, Cpu, Layers, Clock3 } from "lucide-react";
import { api, usePoll } from "./requests";
import { AccountSources } from "./AccountSources";
import { age, timestamp } from "./time";

export type Context = {
  mode: "paper" | "observation";
  book_id: string;
  version: number;
  csrf: string;
  books: { id: string; label: string }[];
};
type Line = {
  instrument: string;
  name: string;
  kind: "stock" | "etf" | "crypto";
  units: string;
  mark: string | null;
  value: string | null;
};
type Snapshot = {
  book_id: string;
  version: number;
  source: string;
  as_of: string;
  lines: Line[];
  equity: string | null;
  invested: string | null;
  cash: string;
  committed: string;
  reason: string | null;
};
const cents = (n: string) => BigInt(n.replace(".", ""));
function money(n: string | null) {
  if (n === null) return "Unavailable";
  const v = cents(n);
  const abs = v < 0n ? -v : v;
  return (
    (v < 0n ? "-$" : "$") +
    (abs / 100n).toLocaleString("en-US") +
    "." +
    (abs % 100n).toString().padStart(2, "0")
  );
}

export function usePortfolio(
  csrf: string,
  restart: () => void,
  onChange: () => void,
  checkSession: (e: unknown) => void,
) {
  const [ctx, setCtx] = useState<Context | null>(null);
  // An outstanding read has no result yet. A failed read has an explicit null result.
  const [data, setData] = useState<Snapshot | null>();
  const [changing, setChanging] = useState(false);
  const selection = useRef<AbortController | null>(null);
  const snapshot = usePoll<Snapshot>(
    "portfolio?book_id=" + ctx?.book_id,
    (value) =>
      setData(
        value.book_id === ctx?.book_id && value.version === ctx.version
          ? value
          : null,
      ),
    (e) => {
      setData(null);
      checkSession(e);
    },
  );
  useEffect(() => {
    if (ctx?.mode === "paper") void snapshot.run();
    return snapshot.cancel;
  }, [ctx]);

  function replace(next: Context | null) {
    snapshot.cancel();
    onChange();
    setCtx(next);
    setData(undefined);
  }
  function adopt(next: Context) {
    if (next.csrf !== csrf) return restart();
    if (!ctx || next.version > ctx.version) replace(next);
  }
  function unavailable(e: unknown) {
    replace(null);
    checkSession(e);
  }
  const catalog = usePoll<Context>("context", adopt, unavailable);
  useEffect(() => () => selection.current?.abort(), []);
  async function change(book_id: string) {
    if (!ctx || selection.current) return;
    catalog.cancel();
    snapshot.cancel();
    onChange();
    setChanging(true);
    setData(undefined);
    const pending = new AbortController();
    selection.current = pending;
    try {
      const selected = await api<Context>(
        "context/book",
        csrf,
        { book_id, version: ctx.version },
        "POST",
        pending.signal,
      );
      if (!pending.signal.aborted) adopt(selected);
    } catch (e) {
      if (!pending.signal.aborted) unavailable(e);
    } finally {
      if (selection.current === pending) {
        selection.current = null;
        setChanging(false);
      }
    }
  }
  function offline() {
    selection.current?.abort();
    selection.current = null;
    setChanging(false);
    catalog.cancel();
    replace(null);
  }
  function refresh() {
    if (!selection.current) void catalog.run();
  }
  function retry() {
    if (ctx?.mode === "paper") void snapshot.run();
    else refresh();
  }
  return { ctx, data, changing, change, refresh, offline, retry, checkSession };
}

export function PortfolioPanel({
  portfolio,
  connected,
  serverTime,
}: {
  portfolio: ReturnType<typeof usePortfolio>;
  connected: boolean;
  serverTime: number;
}) {
  const { ctx, data, changing, change, retry } = portfolio;
  return (
    <>
      <div className="heading">
        <div>
          <h1>Portfolio overview</h1>
          <p>Synthetic balances for testing only</p>
        </div>
        {ctx && (
          <select
            aria-label="Paper book or synthetic observation"
            disabled={changing}
            value={ctx.book_id}
            onChange={(e) => change(e.target.value)}
          >
            {ctx.books.map((b) => (
              <option value={b.id} key={b.id}>
                {b.label}
              </option>
            ))}
          </select>
        )}
      </div>
      {ctx?.mode === "observation" && !changing && (
        <AccountSources
          key={ctx.version}
          serverTime={serverTime}
          ctx={ctx}
          checkSession={portfolio.checkSession}
        />
      )}
      {!ctx || data === null ? (
        <div className="error" role="alert">
          <b>Portfolio unavailable</b> {ctx && "Snapshot unavailable"}
          <button onClick={retry}>Retry portfolio</button>
        </div>
      ) : null}
      {data && !connected && (
        <p className="error">Connection unverified · Portfolio may be stale</p>
      )}
      {data && (
        <>
          <Portfolio data={data} />
          <div className="asof">
            <Clock3 size={14} /> As of {timestamp(data.as_of)} ·{" "}
            {age(data.as_of)}
          </div>
        </>
      )}
    </>
  );
}

function Portfolio({ data }: { data: Snapshot }) {
  const { reason, invested, equity } = data;
  const complete = reason === null && invested !== null && equity !== null;
  const share =
    complete && cents(equity) > 0n
      ? Number((10000n * cents(invested)) / cents(equity)) / 100
      : null;
  return (
    <>
      <section className="summary">
        <div className="equity">
          <div className="caption">
            Total equity <small>USD</small>
          </div>
          <strong>{money(data.equity)}</strong>
          {share !== null && (
            <>
              <svg
                className="bar"
                viewBox="0 0 100 1"
                preserveAspectRatio="none"
                aria-label="Portfolio allocation"
              >
                <rect width="100" height="1" fill="#566579" />
                <rect width={share} height="1" fill="#47dfbb" />
              </svg>
              <div className="legend">
                <span>Invested {share.toFixed(0)}%</span>
                <span>Cash {(100 - share).toFixed(0)}%</span>
              </div>
            </>
          )}
          {data.reason && <p>{data.reason}</p>}
        </div>
        <div className="balances">
          {(
            [
              ["Holdings", data.invested],
              ["Cash", data.cash],
              ["Commitments", data.committed],
            ] as const
          ).map(([name, value]) => (
            <div key={name}>
              <span>{name}</span>
              <b>{money(value)}</b>
            </div>
          ))}
        </div>
      </section>
      <section className="card">
        <div className="title">
          <h2>
            {complete ? (
              <>
                Holdings <span className="count">{data.lines.length}</span>
              </>
            ) : data.lines.length ? (
              "Partially verified holdings"
            ) : (
              "Holdings unavailable"
            )}
          </h2>
          <span>{data.source}</span>
        </div>
        {data.lines.length === 0 ? (
          complete && <p className="empty">Cash only · No open holdings</p>
        ) : (
          <table>
            <thead>
              <tr>
                {["Instrument", "Type", "Units", "Mark", "Value"].map((h) => (
                  <th key={h}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {data.lines.map((line) => {
                const Icon = { stock: Cpu, etf: Layers, crypto: Bitcoin }[
                  line.kind
                ];
                return (
                  <tr key={line.instrument}>
                    <td>
                      <div className="instrument">
                        <span className={"icon " + line.kind}>
                          <Icon size={19} />
                        </span>
                        {line.name}
                      </div>
                    </td>
                    <td data-label="Type">
                      {
                        { stock: "Stock", etf: "ETF", crypto: "Crypto" }[
                          line.kind
                        ]
                      }
                    </td>
                    <td data-label="Units">{line.units}</td>
                    <td data-label="Mark">{money(line.mark)}</td>
                    <td data-label="Value">
                      <b>{money(line.value)}</b>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
