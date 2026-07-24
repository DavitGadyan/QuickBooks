import { useRef } from "react";

interface CallbackParams {
  connected: boolean;
  error: string | null;
}

/**
 * Reads the ?connected=1 / ?error=... params the OAuth callback appends when it
 * redirects the browser back here, then strips them from the address bar so a
 * refresh doesn't re-trigger any messaging. Runs once per mount.
 */
export function useCallbackParams(): CallbackParams {
  const parsed = useRef<CallbackParams>();
  if (!parsed.current) {
    const url = new URL(window.location.href);
    const params = url.searchParams;
    parsed.current = {
      connected: params.get("connected") === "1",
      error: params.get("error"),
    };
    if (params.has("connected") || params.has("error")) {
      params.delete("connected");
      params.delete("error");
      window.history.replaceState({}, "", url.pathname + (url.search ? url.search : ""));
    }
  }
  return parsed.current;
}
