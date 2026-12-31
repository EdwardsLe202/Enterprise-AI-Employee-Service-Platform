"use client";

import { useState } from "react";
import { RefreshCw } from "lucide-react";
import { PageHeading } from "@/components/layouts/page-heading";
import { ScheduleCard } from "@/components/shared/schedule-card";
import { Button } from "@/components/ui/button";
import { Details } from "./details";
import { useDashboard } from "./use-dashboard";

export function Dashboard() {
  const [day, setDay] = useState("");
  const { profile, schedule, tasks, loading, failed, reload } = useDashboard(day);
  if (loading) return <ScheduleCard title="Lịch đón" state="loading" message="Đang tải lịch đón…" />;
  if (failed || !schedule || tasks === undefined) return (
    <ScheduleCard title="Lịch đón" state="error" message="Chưa tải được lịch đón. Vui lòng thử lại." onRetry={reload} />
  );
  return (
    <>
      <PageHeading title={`Xin chào, ${profile.display_name}!`}>
        <p className="text-caption text-muted">Cập nhật lúc {new Date(schedule.as_of_at).toLocaleTimeString("vi-VN", {
          timeZone: profile.office.timezone,
        })}</p>
        <label className="text-caption">
          <span className="sr-only">Ngày xem lịch</span>
          <input type="date" className="min-h-control max-w-full rounded-control border border-field bg-surface px-3"
            value={schedule.date} onChange={event => {
              const selected = event.target.value;
              if (selected && selected !== schedule.date) {
                setDay(selected);
              }
            }} />
        </label>
        <Button variant="ghost" onClick={reload} className="px-1 text-caption sm:px-2">
          <RefreshCw size={16} aria-hidden="true" /> Làm mới
        </Button>
      </PageHeading>
      <Details profile={profile} schedule={schedule} tasks={tasks} />
    </>
  );
}
