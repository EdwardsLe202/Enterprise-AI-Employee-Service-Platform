import { useQuery } from "@tanstack/react-query";
import { useWorkspace } from "../../auth/workspace-context";
import { getSchedule, getTasks } from "./api";

export function useDashboard(day: string) {
  const profile = useWorkspace();
  const date = day || (profile.start_date > profile.today ? profile.start_date : profile.today);
  const canRead = profile.capabilities.includes("view_own_schedule");
  const canReadTasks = canRead && profile.capabilities.includes("view_own_tasks");
  const schedule = useQuery({
    queryKey: ["me", "schedule", date],
    queryFn: ({ signal }) => getSchedule(profile.csrf_token, date, signal),
    enabled: canRead,
  });
  const tasks = useQuery({
    queryKey: ["me", "tasks"],
    queryFn: ({ signal }) => getTasks(profile.csrf_token, signal),
    enabled: canReadTasks,
  });

  function reload() {
    if (canRead) void schedule.refetch();
    if (canReadTasks) void tasks.refetch();
  }

  return {
    profile,
    schedule: schedule.data,
    tasks: canReadTasks ? tasks.data : null,
    loading: schedule.isFetching || tasks.isFetching,
    failed: !canRead || schedule.isError || tasks.isError,
    reload,
  };
}
