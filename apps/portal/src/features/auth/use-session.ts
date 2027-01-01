import { useCallback, useEffect, useState } from "react";
import { usePathname } from "next/navigation";
import { sessionChannel } from "./session";
import { verifySession, type SessionState } from "./api";

export function useSession() {
  const pathname = usePathname();
  const [state, setState] = useState<SessionState>("loading");
  const [paused, setPaused] = useState(false);
  const [revision, setRevision] = useState(0);

  const [generation, setGeneration] = useState(0);
  const deny = useCallback(() => setState("denied"), []);

  function retry() {
    setState("loading");
    setRevision(value => value + 1);
  }

  useEffect(() => {
    let verified: SessionState = "loading";
    let pending: AbortController | undefined;
    const channel = sessionChannel();

    function clear() {
      setPaused(false);
      verified = "loading";
      pending?.abort();
      setState("loading");
    }

    async function validate() {
      clear();
      if (document.hidden) return;
      const controller = new AbortController();
      pending = controller;
      const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]);
      const next = await verifySession(signal).catch(() => "failed" as const);
      if (controller.signal.aborted) return;
      verified = next;
      setGeneration(value => value + 1);
      setState(next);
    }

    // Keep an unsaved HR form and its original version while switching tabs.
    // Hide it until the same session and grants have been verified again.
    async function visibility() {
      if ((pathname !== "/hr" && pathname !== "/hr/documents") || typeof verified === "string") return validate();
      pending?.abort();
      setPaused(true);
      if (document.hidden) return;
      const controller = new AbortController();
      pending = controller;
      const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]);
      const next = await verifySession(signal).catch(() => "failed" as const);
      if (controller.signal.aborted) return;
      if (JSON.stringify(verified) !== JSON.stringify(next)) return validate();
      setPaused(false);
    }

    function restore(event: PageTransitionEvent) {
      if (event.persisted) void validate();
    }

    // Detect server-side revocation in a tab that stays open. A session or
    // permission change must unmount the previous workspace before any new reads.
    const timer = window.setInterval(async () => {
      if (typeof verified === "string" || !pending || document.hidden) return;
      const controller = pending;
      const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]);
      const next = await verifySession(signal).catch(() => "failed" as const);
      if (controller.signal.aborted) return;
      if (typeof next === "string") {
        verified = next;
        setState(next);
      } else if (JSON.stringify(verified) !== JSON.stringify(next)) {
        void validate();
      }
    }, 30000);

    void validate();
    channel?.addEventListener("message", validate);
    window.addEventListener("pageshow", restore);
    window.addEventListener("pagehide", clear);
    document.addEventListener("visibilitychange", visibility);
    return () => {
      pending?.abort();
      window.clearInterval(timer);
      channel?.close();
      window.removeEventListener("pageshow", restore);
      window.removeEventListener("pagehide", clear);
      document.removeEventListener("visibilitychange", visibility);
    };
  }, [pathname, revision]);

  return { pathname, state, paused, generation, deny, retry };
}
