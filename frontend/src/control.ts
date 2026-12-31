export type State = {
  deployment: string;
  stopped: boolean;
  generation: number;
  verified_at: string;
};
export type Preview = State & {
  preview_id: string;
  expires: string;
  version: number;
  book_id: string;
};

type Control = {
  last: State | null;
  known: boolean;
  blocked: boolean;
  feedback: string;
  pending: number | null;
  preview: Preview | null;
  until: number;
  serverTime: number;
  recheck: boolean;
};
export const initial: Control = {
  last: null,
  known: false,
  blocked: false,
  feedback: "",
  pending: null,
  preview: null,
  until: 0,
  serverTime: 0,
  recheck: false,
};

type Action =
  | { type: "verified"; value: State; retry?: boolean }
  | { type: "failed"; message: string; retry: boolean }
  | { type: "unknown"; message?: string }
  | { type: "request"; id: number }
  | { type: "rejected"; id: number; blocked?: boolean }
  | {
      type: "review";
      id: number;
      value: Preview;
      issued: string;
      began: number;
      now: number;
    }
  | { type: "dismiss"; message?: string }
  | { type: "time"; value: string };

function dismiss(s: Control, feedback = s.feedback): Control {
  return { ...s, preview: null, pending: null, until: 0, feedback };
}
function unknown(s: Control, feedback = "", recheck = false): Control {
  return { ...dismiss(s, feedback), known: false, recheck };
}
function observe(s: Control, value: string) {
  const serverTime = Math.max(s.serverTime, Date.parse(value));
  if (!Number.isFinite(serverTime)) return unknown(s, "Invalid server time");
  const next = { ...s, serverTime };
  return s.preview && serverTime >= Date.parse(s.preview.expires)
    ? dismiss(next, "Release preview expired. Review again.")
    : next;
}
export function reduceControl(s: Control, a: Action): Control {
  const prior = s.last;
  switch (a.type) {
    case "time":
      return observe(s, a.value);
    case "dismiss":
      return dismiss(s, a.message);
    case "unknown":
      return unknown(s, a.message);
    case "failed":
      if (s.recheck && !a.retry) return s;
      return unknown(s, a.message, !a.retry);
    case "verified": {
      // A reply already queued before the mandatory reread cannot resolve it.
      if (s.recheck && !a.retry) return s;
      const v = a.value;
      if (
        prior &&
        prior.deployment === v.deployment &&
        v.generation < prior.generation &&
        !a.retry
      )
        return s;
      if (
        prior &&
        (prior.deployment !== v.deployment ||
          v.generation < prior.generation ||
          (prior.generation === v.generation && prior.stopped !== v.stopped))
      )
        return unknown(
          s,
          "Control changed. Recheck the deployment.",
          !s.recheck,
        );
      const keep = v.stopped && prior?.generation === v.generation;
      return observe(
        {
          ...(keep ? s : dismiss(s)),
          last: v,
          known: true,
          feedback: "",
          recheck: false,
        },
        v.verified_at,
      );
    }
    case "request":
      return { ...dismiss(s, ""), pending: a.id };
    case "rejected":
    case "review": {
      if (s.pending !== a.id) return s;
      if (a.type === "rejected" && a.blocked)
        return { ...dismiss(s), blocked: true };
      if (
        a.type === "rejected" ||
        !s.known ||
        !prior?.stopped ||
        !a.value.stopped ||
        a.value.deployment !== prior.deployment ||
        a.value.generation !== prior.generation
      )
        return unknown(s, "Checking Stop status.", true);
      const p = a.value;
      const until = previewDeadline(p, a.issued, a.began, a.now);
      if (!Number.isFinite(until) || until <= a.now)
        return dismiss(s, "Release preview expired. Review again.");
      return observe({ ...s, preview: p, pending: null, until }, p.verified_at);
    }
  }
}

// Count request time against the original lifetime. Server verification
// already accounts for waits between issuance and the final decision.
export function previewDeadline(
  p: { expires: string; verified_at: string },
  issued: string,
  began: number,
  now: number,
) {
  const expiry = Date.parse(p.expires);
  return Math.min(
    began + (expiry - Date.parse(issued)),
    now + (expiry - Date.parse(p.verified_at)),
  );
}
