import { useEffect, useState } from "react";
import { CircleHelp, Headphones, ListChecks } from "lucide-react";
import { ScheduleCard } from "@/components/shared/schedule-card";
import { Card } from "@/components/ui/card";
import type { Profile } from "../../auth/types";
import type { Schedule, Task } from "./types";
import { translate } from "../labels";
import styles from "./schedule.module.css";

type View = { profile: Profile; schedule: Schedule; tasks: Task[] | null };

export function Details({ profile, schedule, tasks }: View) {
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
