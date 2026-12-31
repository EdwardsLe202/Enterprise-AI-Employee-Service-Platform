import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useWorkspace } from "../../auth/workspace-context";
import { ApiError } from "../../../lib/http";
import { completeTask, reports } from "./api";
import type { Completion } from "./types";

const key = ["manager", "onboarding"] as const;

export function useReports() {
  const { csrf_token } = useWorkspace();
  const client = useQueryClient();
  const [day, setDay] = useState("");
  const [pages, setPages] = useState([""]);
  const cursor = pages[pages.length - 1];
  const [selected, setSelected] = useState<string>();
  const query = useQuery({
    queryKey: [...key, day, cursor],
    queryFn: ({ signal }) => reports(csrf_token, day, cursor, signal),
    refetchInterval: 5000,
    gcTime: 0,
  });
  // Never hold a second copy of a profile after access changes or a read fails.
  const page = query.isSuccess ? query.data : undefined;
  const current = page?.items.find((row) => row.id === selected);
  const pending = useRef(false);
  const retry = useRef<Completion | null>(null);
  const mutation = useMutation({
    mutationFn: (change: Completion) => completeTask(csrf_token, change),
    onSettled: async (_, error) => {
      if (error instanceof ApiError && error.status === 404) {
        setSelected(undefined);
        await client.resetQueries({ queryKey: key });
      } else {
        await client.invalidateQueries({ queryKey: key });
      }
      pending.current = false;
    },
  });
  function complete(id: string) {
    if (pending.current || !current?.tasks.some((t) => t.id === id && t.can_complete)) return;
    if (retry.current?.id !== id) retry.current = { id, key: crypto.randomUUID() };
    pending.current = true;
    mutation.mutate(retry.current);
  }
  function select(id?: string) {
    setSelected(undefined);
    mutation.reset();
    if (id) {
      void query.refetch().then((result) => {
        if (result.isSuccess) setSelected(id);
      });
    }
  }
  function changeDate(value: string) {
    setDay(value);
  }
  function changePage(next?: string) {
    select();
    setPages((previous) => (next ? [...previous, next] : previous.slice(0, -1)));
  }
  const error = mutation.error;
  return {
    day,
    changeDate,
    page,
    current,
    select,
    complete,
    changePage,
    pageNumber: pages.length,
    missing: Boolean(selected && page && !current),
    failed: query.isError,
    busy: mutation.isPending,
    message:
      error instanceof ApiError
        ? error.message
        : error
          ? "Chưa nhận được phản hồi. Hãy kiểm tra và thử lại."
          : "",
    reload: () => void query.refetch(),
  };
}
