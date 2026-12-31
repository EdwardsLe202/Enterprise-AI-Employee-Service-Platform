"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { QueryClientProvider } from "@tanstack/react-query";
import { createQueryClient } from "../lib/query-client";
import { ApiError } from "../lib/http";

export function WorkspaceQueries({ children, deny }: { children: ReactNode; deny: () => void }) {
  const active = useRef(true);
  const [client] = useState(() => {
    function onError(error: Error) {
      // An old mutation can finish after its workspace has been discarded.
      if (!active.current || !(error instanceof ApiError)) return;
      if (error.status === 401) window.location.replace("/invitation");
      if (error.status === 401 || error.status === 403) deny();
    }

    return createQueryClient(onError);
  });

  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
      client.clear();
    };
  }, [client]);

  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}
