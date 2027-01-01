import { useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useWorkspace } from "@/features/auth/workspace-context";
import { getDirectory } from "@/features/onboarding/hr/api";
import { ApiError } from "@/lib/http";
import { importDrafts, inspect, list, save } from "./api";
import type { Action, Draft, Filters, Revision, Scope } from "./types";

export function useLibrary(filters: Filters, cursor: string) {
  const { csrf_token } = useWorkspace();
  const directory = useQuery({
    queryKey: ["hr", "directory"],
    queryFn: ({ signal }) => getDirectory(csrf_token, signal),
  });
  const documents = useQuery({
    queryKey: ["documents", "list", filters, cursor],
    queryFn: ({ signal }) => list(csrf_token, filters, cursor, signal),
  });
  return { directory, documents };
}

export function useReview(id: string) {
  const { csrf_token } = useWorkspace();
  return useQuery({
    queryKey: ["documents", "review", id],
    queryFn: ({ signal }) => inspect(csrf_token, id, signal),
    gcTime: 0,
  });
}

type Write = { rows: Draft[]; scope: Scope } | { row: Revision; action: Action };

// Keep the same key only for a manual retry of an identical, uncertain write.
function useWrite<T extends Write, R>(write: (csrf: string, key: string, input: T) => Promise<R>) {
  const { csrf_token } = useWorkspace();
  const client = useQueryClient();
  const attempt = useRef<{ payload: string; files: (File | undefined)[]; key: string } | null>(null);
  const refresh = () => client.invalidateQueries({ queryKey: ["documents"] });
  return useMutation({
    mutationFn: (input: T) => {
      const payload = JSON.stringify(input);
      const files = "rows" in input ? input.rows.map(row => row.file)
        : input.action.kind === "upload" ? [input.action.file] : [];
      const previous = attempt.current;
      if (previous?.payload !== payload || files.some((file, i) => previous.files[i] !== file)) {
        attempt.current = { payload, files, key: crypto.randomUUID() };
      }
      return write(csrf_token, attempt.current!.key, input);
    },
    onSuccess: () => {
      attempt.current = null;
      return refresh();
    },
    onError: error => {
      if (error instanceof ApiError && error.status === 409) return refresh();
    },
  });
}

export function useImport() {
  return useWrite((csrf, key, input: { rows: Draft[]; scope: Scope }) =>
    importDrafts(csrf, key, input.rows, input.scope));
}

export function useChange() {
  return useWrite((csrf, key, input: { row: Revision; action: Action }) =>
    save(csrf, key, input.row, input.action));
}
