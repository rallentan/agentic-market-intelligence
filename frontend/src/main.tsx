import { initial, reduceControl, type State, type Preview } from "./control";
import {
  useReducer,
  useState,
  useEffect,
  useEffectEvent,
  useRef,
  type FormEvent,
} from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowRight,
  ArrowUpRight,
  CircleAlert,
  Eye,
  EyeOff,
  LockKeyhole,
  LogOut,
  OctagonPause,
  RefreshCw,
  ShieldCheck,
  ShieldOff,
} from "lucide-react";
import "./styles.css";
import { Failure, api, request, usePoll } from "./requests";
import { usePortfolio, PortfolioPanel, type Context } from "./Portfolio";
import { useHealth, HealthPanel } from "./Health";
import { timestamp } from "./time";

function Brand() {
  return (
    <div className="brand">
      <svg viewBox="0 0 40 36" width="36" aria-hidden="true">
        <path fill="#00a47d" d="M0 34 17 2h8L8 34z" />
        <path fill="currentColor" d="m13 34 7-13 7 13zm10-18 5-9 12 27h-8z" />
      </svg>
      AMI
    </div>
  );
}

function Login({
  enter,
  error,
}: {
  enter: (c: Context) => void;
  error: string;
}) {
  const [show, setShow] = useState(false),
    [busy, setBusy] = useState(false),
    [message, setMessage] = useState(error);
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const password = new FormData(e.currentTarget).get("password");
    setBusy(true);
    try {
      enter(await api<Context>("session", "login", { password }));
    } catch (err) {
      setMessage(
        err instanceof Failure
          ? err.message
          : "Cannot reach AMI. Check the local service.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="login">
      <section className="loginCard">
        <div className="art">
          <Brand />
          <svg
            viewBox="0 0 440 156"
            preserveAspectRatio="none"
            aria-hidden="true"
          >
            {Array.from({ length: 29 }, (_, i) => (
              <path
                key={i}
                d={
                  "M-5 " +
                  (65 + i * 4) +
                  " Q 92 " +
                  (202 - i * 4) +
                  " 198 " +
                  (97 + i * 3) +
                  " T 455 " +
                  (13 + i * 4)
                }
                stroke="currentColor"
                fill="none"
                strokeWidth=".8"
              />
            ))}
          </svg>
        </div>
        <form onSubmit={submit}>
          <small>LOCAL FIXTURE</small>
          <h1>Owner sign-in</h1>
          <p>Open your synthetic portfolio.</p>
          <label htmlFor="password">Password</label>
          <div className="field">
            <LockKeyhole size={17} />
            <input
              autoComplete="current-password"
              required
              id="password"
              name="password"
              type={show ? "text" : "password"}
            />
            <button
              type="button"
              aria-label={show ? "Hide password" : "Show password"}
              onClick={() => setShow(!show)}
            >
              {show ? <EyeOff /> : <Eye />}
            </button>
          </div>
          {message && (
            <p className="error" role="alert">
              {message}
            </p>
          )}
          <button className="primary" disabled={busy}>
            {busy ? "Signing in…" : "Sign in"} <ArrowRight size={18} />
          </button>
          <footer>No submission adapter · Stop status unknown</footer>
        </form>
      </section>
    </main>
  );
}

function ControlStrip({
  control,
  stop,
  logout,
  review,
  canReview,
}: {
  control: State | null;
  stop: React.ReactNode;
  logout: () => void;
  review: () => void;
  canReview: boolean;
}) {
  const Status = control?.stopped
    ? ShieldOff
    : control
      ? ShieldCheck
      : CircleAlert;
  return (
    <>
      <header>
        <div className="wrap">
          <Brand />
          <span className="badge">FIXTURE</span>
          <span className="no">
            <ShieldOff size={15} />
            No submission adapter
          </span>
          {stop}
          <button
            className="exit"
            onClick={logout}
            aria-label="Sign out"
            title="Sign out"
          >
            <LogOut size={19} />
          </button>
        </div>
      </header>
      <div className="wrap">
        <div
          className={
            "status " + (!control ? "uncertain" : control.stopped ? "halt" : "")
          }
          role="status"
        >
          <Status size={19} />
          <b>
            {!control
              ? "Stop status unknown"
              : control.stopped
                ? "Automation stopped"
                : "Manual stop clear"}
          </b>
          <span className="meta">
            Local deployment {control && " · Generation " + control.generation}
          </span>
          {control?.stopped && canReview && (
            <button onClick={review}>
              Review release <ArrowUpRight size={16} />
            </button>
          )}
        </div>
      </div>
    </>
  );
}

function Dashboard({
  csrf,
  restart,
  exit,
}: {
  csrf: string;
  restart: () => void;
  exit: (m: string) => void;
}) {
  const [view, dispatch] = useReducer(reduceControl, initial);
  const { preview, until } = view;
  const control = view.known ? view.last : null;
  const [logoutError, setLogoutError] = useState(false);
  const modal = useRef<HTMLDialogElement>(null),
    cancel = useRef<HTMLButtonElement>(null),
    seq = useRef(0),
    writing = useRef(0);
  const mounted = useRef(true);
  const reviewId = useRef(0);
  function dismiss(message?: string) {
    dispatch({ type: "dismiss", message });
  }
  function checkSession(e: unknown) {
    if (mounted.current && e instanceof Failure && e.status === 401)
      exit("Session ended. Sign in again.");
  }
  const portfolio = usePortfolio(csrf, restart, dismiss, checkSession);
  const worker = useHealth(
    (value) => dispatch({ type: "time", value }),
    checkSession,
  );

  function message(e: unknown) {
    return e instanceof Failure
      ? "Control request failed. Recheck status."
      : "Connection interrupted. Check the latest verified state.";
  }
  const status = usePoll<State>(
    "control",
    (value, retry) => dispatch({ type: "verified", value, retry }),
    (e, retry) => {
      dispatch({ type: "failed", message: message(e), retry });
      checkSession(e);
    },
  );
  function verify() {
    if (!writing.current) void status.run();
  }
  const refresh = useEffectEvent(() => {
    verify();
    void worker.refresh();
    portfolio.refresh();
  });
  const offline = useEffectEvent(() => {
    ++seq.current;
    status.cancel();
    dispatch({ type: "unknown" });
    worker.offline();
    portfolio.offline();
  });
  useEffect(() => {
    refresh();
    window.addEventListener("offline", offline);
    window.addEventListener("online", refresh);
    const timer = setInterval(refresh, 5000);
    return () => {
      mounted.current = false;
      clearInterval(timer);
      window.removeEventListener("offline", offline);
      window.removeEventListener("online", refresh);
    };
  }, []);
  useEffect(() => {
    if (view.recheck) {
      status.cancel();
      if (!writing.current) void status.run(true);
    }
  }, [view.recheck]);
  useEffect(() => {
    if (!preview) {
      modal.current?.close();
      return;
    }
    modal.current?.showModal();
    cancel.current?.focus();
    const timer = setTimeout(
      () => dismiss("Release preview expired. Review again."),
      Math.max(0, until - performance.now()),
    );
    return () => clearTimeout(timer);
  }, [preview, until]);
  async function command(release?: Preview) {
    if (release && (preview !== release || performance.now() >= until)) {
      dismiss("Release preview is stale. Review again.");
      return;
    }
    const id = ++seq.current;
    status.cancel();
    writing.current++;
    dispatch({ type: "unknown" });
    try {
      const result = await api<{ current: State }>(
        release ? "control/release" : "control/stop",
        csrf,
        {
          command_id: crypto.randomUUID(),
          ...(release
            ? { preview_id: release.preview_id, confirm: "release" }
            : {}),
        },
      );
      if (id === seq.current && writing.current === 1)
        dispatch({ type: "verified", value: result.current });
    } catch (e) {
      if (id === seq.current) {
        checkSession(e);
        dispatch({ type: "unknown", message: message(e) });
      }
    } finally {
      writing.current--;
      if (!writing.current && mounted.current && id !== seq.current) verify();
    }
  }
  async function review() {
    const session = portfolio.ctx;
    if (!session || portfolio.changing) return;
    const id = ++reviewId.current,
      began = performance.now();
    dispatch({ type: "request", id });
    try {
      const response = await request("control/release-preview", csrf, {});
      const value: Preview = await response.json();
      if (
        value.version !== session.version ||
        value.book_id !== session.book_id
      ) {
        dispatch({ type: "rejected", id });
        return;
      }
      const issued =
        response.headers.get("X-AMI-Preview-Issued") ?? value.verified_at;
      dispatch({
        type: "review",
        id,
        value,
        issued,
        began,
        now: performance.now(),
      });
    } catch (e) {
      checkSession(e);
      dispatch({
        type: "rejected",
        id,
        blocked: e instanceof Failure && e.status === 403,
      });
    }
  }
  async function logout() {
    dismiss();
    try {
      await api("session", csrf, undefined, "DELETE");
      if (mounted.current) exit("");
    } catch (e) {
      checkSession(e);
      setLogoutError(true);
    }
  }
  const stop = (
    <button className="stop" onClick={() => command()}>
      <OctagonPause size={17} />
      Stop automation
    </button>
  );
  return (
    <>
      <ControlStrip
        control={control}
        stop={stop}
        logout={logout}
        review={review}
        canReview={!!portfolio.ctx && !portfolio.changing && !view.blocked}
      />
      <main className="wrap">
        {view.blocked && control?.stopped && (
          <p role="alert">
            Sign out and sign in again before reviewing a release.
          </p>
        )}
        {logoutError && (
          <p role="alert">Sign-out unconfirmed. Try signing out again.</p>
        )}
        {view.feedback && (
          <div className="error" role="alert">
            {view.feedback}{" "}
            <button onClick={verify}>
              <RefreshCw size={14} />
              Recheck
            </button>
          </div>
        )}
        <PortfolioPanel
          portfolio={portfolio}
          connected={!!worker.health}
          serverTime={view.serverTime}
        />
        <HealthPanel health={worker.health} verified={control?.verified_at} />
      </main>
      <dialog ref={modal} onCancel={() => dismiss()} aria-labelledby="release">
        {preview && (
          <>
            <div className="terms">
              <h2 id="release">Release manual stop?</h2>
              <p>
                Clear generation {preview.generation} across the entire fixture
                deployment. Other restrictions remain active. No submission
                adapter.
              </p>
              <p>
                Local deployment {preview.deployment}
                <br />
                Expires {timestamp(preview.expires)}
              </p>
            </div>
            <div className="actions">
              <button ref={cancel} onClick={() => dismiss()}>
                Cancel
              </button>
              <button className="primary" onClick={() => command(preview)}>
                Confirm release
              </button>
            </div>
            {stop}
          </>
        )}
      </dialog>
    </>
  );
}
function App() {
  const [session, set] = useState<{ csrf: string } | null>();
  const [message, note] = useState("");
  const [unavailable, setUnavailable] = useState(false);
  const attempt = useRef(0);
  function exit(m: string) {
    ++attempt.current;
    note(m);
    set(null);
  }
  async function start() {
    const id = ++attempt.current;
    set(undefined);
    setUnavailable(false);
    try {
      const current = await api<{ csrf: string }>("session");
      if (attempt.current === id) set(current);
    } catch (e) {
      if (attempt.current !== id) return;
      if (e instanceof Failure && e.status === 401) exit("");
      else setUnavailable(true);
    }
  }
  useEffect(() => {
    void start();
  }, []);
  useEffect(() => {
    if (!unavailable) return;
    window.addEventListener("online", start);
    return () => window.removeEventListener("online", start);
  }, [unavailable]);
  if (session === undefined)
    return (
      <main className="login">
        <section>
          <p>No submission adapter · Stop status unknown</p>
          {unavailable ? (
            <>
              <p role="alert">Local service unavailable</p>
              <button onClick={start}>Retry session</button>
            </>
          ) : (
            <p>Checking local session…</p>
          )}
        </section>
      </main>
    );
  return session ? (
    <Dashboard
      key={session.csrf}
      csrf={session.csrf}
      exit={exit}
      restart={start}
    />
  ) : (
    <Login enter={set} error={message} />
  );
}
createRoot(document.getElementById("root")!).render(<App />);
