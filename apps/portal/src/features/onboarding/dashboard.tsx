"use client";

import { useEffect, useState } from "react";
import { CircleHelp, Headphones, ListChecks, RefreshCw } from "lucide-react";
import { PageHeading } from "@/components/layouts/page-heading";
import { ScheduleCard } from "@/components/shared/schedule-card";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useWorkspace } from "../auth/workspace";
import { request, type Profile } from "../auth/session";
import styles from "./schedule.module.css";

type Meeting = {
  id: string;
  starts_at: string;
  ends_at: string;
  kind: string;
  location: string;
  manager: string | null;
};
type Schedule = { date: string; as_of_at: string; appointments: Meeting[] };
type Task = {
  id: string;
  label: string;
  responsible_role: string;
  due_at: string | null;
  completed_at: string | null;
};
type View = { profile: Profile; schedule: Schedule; tasks: Task[] | null };

const labels: Record<string, string> = {
  "First-floor reception": "Sảnh lễ tân tầng 1",
  "Meeting room B": "Phòng họp B",
  "Main lobby": "Sảnh chính",
  "Hanoi": "Hà Nội",
  "Ho Chi Minh City": "TP. Hồ Chí Minh",
  "Welcome the new employee": "Đón nhân viên mới",
  LINE_MANAGER: "Quản lý trực tiếp",
  EMPLOYEE: "Nhân viên",
  HR_OPERATIONS: "Nhân sự",
  IT_HELPDESK: "Hỗ trợ IT",
  SECURITY: "An ninh",
};

function translate(value: string) {
  return labels[value] ?? value;
}

async function load(profile: Profile, day: string, signal: AbortSignal, deny: () => void): Promise<View> {
  async function read(path: string) {
    const result = await request(path, { signal, headers: { "X-CSRF-Token": profile.csrf_token } });
    if (result.status === 401 || result.status === 403) {
      if (!signal.aborted) {
        if (result.status === 401) window.location.replace("/invitation");
        else deny();
      }
      throw new Error();
    }
    if (!result.ok) throw new Error();
    return result.json();
  }
  if (!profile.capabilities.includes("view_own_schedule")) throw new Error();
  const date = day || (profile.start_date > profile.today ? profile.start_date : profile.today);
  const [schedule, checklist] = await Promise.all([
    read(`/me/schedule?date=${encodeURIComponent(date)}`),
    profile.capabilities.includes("view_own_tasks") ? read("/me/tasks") : null,
  ]);
  return { profile, schedule, tasks: checklist?.tasks ?? null };
}

function Details({ profile, schedule, tasks }: View) {
  const [blocked, setBlocked] = useState(false);
  useEffect(() => {
    function followLink() {
      const hash = location.hash;
      setBlocked(hash === "#tasks" && !tasks);
      if (hash === "#tasks" || hash === "#support") {
        document.getElementById(hash.slice(1))?.focus();
      }
    }
    followLink();
    window.addEventListener("hashchange", followLink);
    return () => window.removeEventListener("hashchange", followLink);
  }, [tasks]);
  const timeZone = profile.office.timezone;
  const time = (value: string) => new Date(value).toLocaleTimeString("vi-VN", {
    timeZone, hour: "2-digit", minute: "2-digit",
  });
  const formatDate = (value: string) => new Date(value).toLocaleDateString("vi-VN", {
    timeZone, dateStyle: "full",
  });

  return (
    <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[1.9fr_1fr] lg:gap-6">
      <div className="@container grid min-w-0 grid-cols-1 gap-5 lg:gap-6">
        {!schedule.appointments.length && (
          <ScheduleCard title="Lịch đón" state="empty" message="Bạn không có cuộc hẹn nào trong ngày này." />
        )}
        {schedule.appointments.map(meeting => (
          <ScheduleCard key={meeting.id} state="ready" bannerClassName={styles.banner}
            title={meeting.kind === "WELCOME" ? "Lịch đón của bạn" : "Lịch định hướng"}
            appointment={{
              date: formatDate(meeting.starts_at),
              time: `${time(meeting.starts_at)} – ${time(meeting.ends_at)}`,
              location: translate(meeting.location),
              office: `Văn phòng ${translate(profile.office.name)}`,
              host: meeting.manager ?? "Chưa phân công",
              role: meeting.manager ? "Quản lý trực tiếp" : "Liên hệ Nhân sự",
            }} />
        ))}
        {blocked && <p role="alert" className="text-warning">Bạn không có quyền xem danh sách công việc.</p>}
        {tasks && (
          <Card id="tasks" tabIndex={-1} className="p-5 sm:p-6">
            <h2>Việc cần làm khi nhận việc</h2>
            {!tasks.length && <p className="mt-3 text-muted">Chưa có công việc nào.</p>}
            {tasks.map(task => (
              <div key={task.id} className="mt-4 flex flex-wrap items-center gap-4 border-t border-line pt-5">
                <span className="rounded-xl bg-raised p-2.5 text-muted"><ListChecks size={20} aria-hidden="true" /></span>
                <div className="grow">
                  <p className="font-semibold">{translate(task.label)}</p>
                  <p className="mt-1 text-caption text-muted">
                    {translate(task.responsible_role)}
                    {task.due_at && ` · ${time(task.due_at)} · ${new Date(task.due_at).toLocaleDateString("vi-VN", { timeZone })}`}
                  </p>
                </div>
                <span className={`rounded-full px-3 py-1 text-caption ${task.completed_at
                  ? "bg-success/10 text-success" : "bg-warning/10 text-warning"}`}>
                  {task.completed_at ? "Đã hoàn thành" : "Chưa hoàn thành"}
                </span>
              </div>
            ))}
          </Card>
        )}
      </div>
      <aside id="support" tabIndex={-1} className="grid gap-5">
        <Card className="p-5 sm:p-6">
          <h2 className="flex items-center gap-3">
            <span className="rounded-xl bg-info/10 p-2.5 text-info"><CircleHelp size={19} aria-hidden="true" /></span>
            Câu hỏi thường gặp
          </h2>
          <div className="mt-3 divide-y divide-line">
            {[
              ["Giờ hẹn theo múi giờ nào?", `Lịch dùng giờ địa phương của văn phòng ${translate(profile.office.name)} (${timeZone}).`],
              ["Nếu đến muộn thì sao?", "Báo cho phòng Nhân sự qua email mời nhận việc để điều chỉnh giờ đón."],
              ["Mình nhận máy tính ở đâu?", "Hãy hỏi người đón hoặc phòng Nhân sự để xác nhận điểm nhận máy."],
            ].map(([question, answer]) => (
              <details key={question}>
                <summary className="min-h-control cursor-pointer py-4 text-label">{question}</summary>
                <p className="pb-4 text-caption text-muted">{answer}</p>
              </details>
            ))}
          </div>
        </Card>
        <Card className="p-5 sm:p-6">
          <h2 className="flex items-center gap-3">
            <span className="rounded-xl bg-raised p-2.5 text-muted"><Headphones size={19} aria-hidden="true" /></span>
            Hỗ trợ từ Nhân sự
          </h2>
          <p className="mt-4 text-muted">Để thay đổi lịch đón, hãy trả lời email mời nhận việc và đề xuất giờ phù hợp.</p>
        </Card>
      </aside>
    </div>
  );
}

export function Dashboard() {
  const { profile, deny } = useWorkspace();
  const [day, setDay] = useState("");
  const [refresh, setRefresh] = useState(0);
  const [view, setView] = useState<View | "loading" | "error">("loading");

  function reload() {
    setView("loading");
    setRefresh(value => value + 1);
  }

  useEffect(() => {
    const controller = new AbortController();
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(12000)]);
    load(profile, day, signal, deny).then(data => {
      if (!controller.signal.aborted) setView(data);
    }).catch(() => {
      if (!controller.signal.aborted) setView("error");
    });
    return () => controller.abort();
  }, [day, refresh, profile, deny]);

  if (view === "loading") return <ScheduleCard title="Lịch đón" state="loading" message="Đang tải lịch đón…" />;
  if (view === "error") return (
    <ScheduleCard title="Lịch đón" state="error" message="Chưa tải được lịch đón. Vui lòng thử lại." onRetry={reload} />
  );
  const { schedule } = view;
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
                setView("loading");
                setDay(selected);
              }
            }} />
        </label>
        <Button variant="ghost" onClick={reload} className="px-1 text-caption sm:px-2">
          <RefreshCw size={16} aria-hidden="true" /> Làm mới
        </Button>
      </PageHeading>
      <Details {...view} />
    </>
  );
}
