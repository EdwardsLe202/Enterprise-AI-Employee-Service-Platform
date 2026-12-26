"use client";

import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { usePathname } from "next/navigation";
import shell from "./hr-shell.module.css";
import { WorkspaceHeader } from "@/components/layouts/header";
import { available, destinations } from "@/components/navigation/destinations";
import { PublicLayout } from "@/components/layouts/public-layout";
import { Feedback } from "@/components/shared/feedback";
import { Card } from "@/components/ui/card";
import { request, sessionChannel, type Profile } from "./session";

type Access = { profile: Profile; deny: () => void };
const Session = createContext<Access | null>(null);

export function useWorkspace() {
  const value = useContext(Session);
  if (!value) throw new Error("Missing workspace session");
  return value;
}

type State = "loading" | "failed" | "denied" | Profile;

async function verify(signal: AbortSignal): Promise<State> {
  const response = await request("/me", { signal });
  if (response.status === 401) {
    if (!signal.aborted) location.replace("/invitation");
    return "loading";
  }
  if (response.status === 403) return "denied";
  if (!response.ok) return "failed";
  const profile = await response.json();
  if (!profile?.csrf_token || !available(destinations, profile.capabilities).length) return "denied";
  return profile;
}

export function Workspace({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [state, setState] = useState<State>("loading");
  const [paused, setPaused] = useState(false);
  const [revision, setRevision] = useState(0);

  const deny = useCallback(() => setState("denied"), []);

  function retry() {
    setState("loading");
    setRevision(value => value + 1);
  }

  useEffect(() => {
    let verified: State = "loading";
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
      const next = await verify(signal).catch(() => "failed" as const);
      if (controller.signal.aborted) return;
      verified = next;
      setState(next);
    }

    // Keep an unsaved HR form and its original version while switching tabs.
    // Hide it until the same session and grants have been verified again.
    async function visibility() {
      if (pathname !== "/hr" || typeof verified === "string") return validate();
      pending?.abort();
      setPaused(true);
      if (document.hidden) return;
      const controller = new AbortController();
      pending = controller;
      const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]);
      const next = await verify(signal).catch(() => "failed" as const);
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
      const next = await verify(signal).catch(() => "failed" as const);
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

  if (typeof state === "string") {
    return (
      <PublicLayout>
        <Card className="w-full max-w-md text-center shadow-panel">
          {state === "loading" && <Feedback state="loading" message="Đang kiểm tra quyền truy cập…" />}
          {state === "failed" && <Feedback state="error" message="Chưa thể kiểm tra phiên đăng nhập." onRetry={retry} />}
          {state === "denied" && (
            <>
              <Feedback state="denied" message="Bạn không có quyền truy cập trang này." />
              <button className="mb-4 px-4 text-info hover:underline" onClick={retry}>Kiểm tra lại</button>
            </>
          )}
        </Card>
      </PublicLayout>
    );
  }

  const links = available(destinations, state.capabilities);
  const hr = pathname === "/hr" && links.some(link => link.href === "/hr");
  return (
    <Session.Provider value={{ profile: state, deny }}>
      <div hidden={paused} className={hr ? shell.workspace : undefined}>
        <WorkspaceHeader links={links} csrf={state.csrf_token} onStale={retry} />
        <main className="mx-auto max-w-[76rem] px-gutter py-6 sm:py-11">
          {links.some(link => link.href === pathname)
            ? children
            : <Feedback state="denied" message="Bạn không có quyền truy cập trang này." />}
        </main>
      </div>
    </Session.Provider>
  );
}
