import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useWorkspace } from "../../auth/workspace-context";
import { getDirectory, getEmployee, getEmployees, saveChange } from "./api";
import type { Change } from "./changes";

const lists = ["hr", "employees"] as const;
const detail = (id: string) => ["hr", "employee", id] as const;

export function useBoard(office: string, date: string) {
  const { csrf_token } = useWorkspace();
  const directory = useQuery({
    queryKey: ["hr", "directory"],
    queryFn: ({ signal }) => getDirectory(csrf_token, signal),
  });
  const employees = useQuery({
    queryKey: [...lists, office, date],
    queryFn: ({ signal }) => getEmployees(csrf_token, office, date, signal),
  });

  function reload() {
    void directory.refetch();
    void employees.refetch();
  }

  return {
    directory: directory.data,
    employees: employees.data,
    failed: directory.isError || employees.isError,
    reload,
  };
}

export function useEmployee(id: string) {
  const { csrf_token } = useWorkspace();
  return useQuery({
    queryKey: detail(id),
    queryFn: ({ signal }) => getEmployee(csrf_token, id, signal),
    enabled: id !== "new",
    // Reopen an editor with the latest version, even after another tab has saved.
    gcTime: 0,
  });
}

export function useSaveChange() {
  const { csrf_token } = useWorkspace();
  const client = useQueryClient();
  return useMutation({
    mutationFn: (change: Change) => saveChange(csrf_token, change),
    async onSuccess(result, change) {
      await Promise.all([
        client.invalidateQueries({ queryKey: lists }),
        client.invalidateQueries({ queryKey: detail(change.employeeId ?? result.id) }),
      ]);
    },
  });
}
