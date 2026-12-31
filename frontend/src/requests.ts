import { useEffect, useRef } from "react";

export class Failure extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}
export async function request(
  path: string,
  csrf?: string,
  data?: unknown,
  method = csrf ? "POST" : "GET",
  cancel?: AbortSignal,
): Promise<Response> {
  const timeout = AbortSignal.timeout(path === "control" ? 4000 : 6000);
  const response = await fetch("/api/v1/" + path, {
    method,
    signal: cancel ? AbortSignal.any([cancel, timeout]) : timeout,
    headers: {
      ...(path === "context" || path === "context/book"
        ? { "X-AMI-Observations": "fixture" }
        : {}),
      ...(csrf
        ? { "X-AMI-CSRF": csrf, "Content-Type": "application/json" }
        : {}),
    },
    body: data === undefined ? undefined : JSON.stringify(data),
  });
  if (!response.ok) {
    const result = await response.json();
    throw new Failure(result.detail || "Request refused", response.status);
  }
  return response;
}

export async function api<T>(...args: Parameters<typeof request>): Promise<T> {
  return (await request(...args)).json();
}

export function usePoll<T>(
  path: string,
  receive: (v: T, retry: boolean) => void,
  reject: (e: unknown, retry: boolean) => void,
) {
  const pending = useRef<AbortController | null>(null);
  function cancel() {
    pending.current?.abort();
    pending.current = null;
  }
  async function run(retry = false) {
    if (pending.current) return;
    const current = new AbortController();
    pending.current = current;
    try {
      const value = await api<T>(
        path,
        undefined,
        undefined,
        "GET",
        current.signal,
      );
      if (!current.signal.aborted) receive(value, retry);
    } catch (e) {
      if (!current.signal.aborted) reject(e, retry);
    } finally {
      if (pending.current === current) pending.current = null;
    }
  }
  useEffect(() => cancel, []);
  return { run, cancel };
}
