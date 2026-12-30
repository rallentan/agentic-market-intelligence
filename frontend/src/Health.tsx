import { useState } from "react";
import { Database, Activity, WifiOff } from "lucide-react";
import { usePoll } from "./requests";
import { timestamp } from "./time";

type Health = {
  worker: string;
  now: string;
  pulse: null | {
    started: string;
    last_seen: string;
    last_success: string | null;
    failed_at: string | null;
    gap_start: string | null;
    gap_end: string | null;
  };
};

export function useHealth(
  observe: (time: string) => void,
  checkSession: (e: unknown) => void,
) {
  const [health, setHealth] = useState<Health | null>();
  const worker = usePoll<Health>(
    "health",
    (value) => {
      if (!Number.isFinite(Date.parse(value.now))) {
        setHealth(null);
        return;
      }
      observe(value.now);
      setHealth(value);
    },
    (e) => {
      setHealth(null);
      checkSession(e);
    },
  );
  function offline() {
    worker.cancel();
    setHealth(null);
  }
  return { health, refresh: worker.run, offline };
}

export function HealthPanel({
  health,
  verified,
}: {
  health?: Health | null;
  verified?: string;
}) {
  return (
    <>
      {health === null && (
        <p className="error" role="alert">
          Worker health unavailable. Checking again automatically.
        </p>
      )}
      <section className="card health">
        <h2>System health</h2>
        <div>
          <Database />
          Database <b>{health ? "Connected" : "Unknown"}</b>
        </div>
        <div>
          <Activity />
          Worker <b>{health?.worker || "Unknown"}</b>
        </div>
        <div>
          <WifiOff />
          External calls <b>Disabled</b>
        </div>
      </section>
      <footer>
        Heartbeat ·{" "}
        {health?.pulse ? timestamp(health.pulse.last_seen) : "Unverified"}
        <p>Control verified · {verified ? timestamp(verified) : "Unknown"}</p>
        {health?.pulse && (
          <>
            <p>Worker started · {timestamp(health.pulse.started)}</p>
            <p>
              Last success ·{" "}
              {health.pulse.last_success
                ? timestamp(health.pulse.last_success)
                : "None recorded"}
            </p>
            <p>
              Last failure ·{" "}
              {health.pulse.failed_at
                ? timestamp(health.pulse.failed_at)
                : "None recorded"}
            </p>
          </>
        )}
        {health?.pulse?.gap_start && health.pulse.gap_end && (
          <p>
            Last gap · {timestamp(health.pulse.gap_start)} –{" "}
            {timestamp(health.pulse.gap_end)}
          </p>
        )}
      </footer>
    </>
  );
}
