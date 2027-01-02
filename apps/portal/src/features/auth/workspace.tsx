"use client";

import type { ReactNode } from "react";
import { WorkspaceQueries } from "../../providers/workspace-queries";
import { useSession } from "./use-session";
import { Session } from "./workspace-context";
import shell from "./hr-shell.module.css";
import { WorkspaceHeader } from "@/components/layouts/header";
import { available, destinations } from "@/components/navigation/destinations";
import { PublicLayout } from "@/components/layouts/public-layout";
import { Feedback } from "@/components/shared/feedback";
import { Card } from "@/components/ui/card";

export function Workspace({ children }: { children: ReactNode }) {
  const { pathname, state, paused, generation, deny, retry } = useSession();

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
  const hr = (pathname === "/hr" || pathname === "/hr/documents") && links.some(link => link.href === pathname);
  return (
    <Session.Provider value={state}>
      <div hidden={paused} className={hr ? shell.workspace : undefined}>
        <WorkspaceHeader links={links} csrf={state.csrf_token} onStale={retry} />
        <main className="mx-auto max-w-[76rem] px-gutter py-6 sm:py-11">
          {links.some(link => link.href === pathname)
            ? <WorkspaceQueries key={generation} deny={deny}>{children}</WorkspaceQueries>
            : <Feedback state="denied" message="Bạn không có quyền truy cập trang này." />}
        </main>
      </div>
    </Session.Provider>
  );
}
