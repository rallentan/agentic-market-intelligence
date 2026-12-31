const central = (s: string) =>
  new Date(s).toLocaleString("en-US", {
    timeZone: "America/Chicago",
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hourCycle: "h23",
    timeZoneName: "short",
  });
export function timestamp(s: string) {
  const instant = new Date(s);
  if (!Number.isFinite(instant.getTime()))
    return <span>Unverified timestamp</span>;
  const zone = new Intl.DateTimeFormat("en-US", {
    timeZone: "America/Chicago",
    timeZoneName: "longOffset",
  })
    .formatToParts(instant)
    .find((p) => p.type === "timeZoneName")
    ?.value.replace("GMT", "UTC");
  return (
    <time dateTime={s}>
      {central(s)} ({zone}) <span>{instant.toISOString()}</span>
    </time>
  );
}
export function age(s: string) {
  const sec = Math.floor((Date.now() - Date.parse(s)) / 1000);
  if (!Number.isFinite(sec)) return "Age unknown";
  if (sec < 0) return "Ahead of local clock";
  return sec < 60
    ? sec + "s ago"
    : sec < 3600
      ? Math.floor(sec / 60) + "m ago"
      : sec < 86400
        ? Math.floor(sec / 3600) + "h ago"
        : Math.floor(sec / 86400) + "d ago";
}
