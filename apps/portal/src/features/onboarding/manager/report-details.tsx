import { useState } from "react";
import { CalendarDays, Check, CheckCircle2, ClipboardList, MapPin } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { officeTime } from "./time";
import { translate } from "../labels";
import type { Report, Task } from "./types";

type Props = { row: Report; busy: boolean; complete: (id: string) => void; day: string };

function TaskAction({ task, busy, complete }: Pick<Props, "busy" | "complete"> & { task: Task }) {
  const [confirm, setConfirm] = useState(false);
  if (task.completed_at)
    return (
      <span className="flex items-center gap-1.5 text-caption text-success">
        <CheckCircle2 size={16} />
        Đã hoàn thành
      </span>
    );
  if (!task.can_complete) return <span className="text-caption text-muted">Chỉ xem</span>;
  return confirm ? (
    <div className="flex flex-wrap gap-2">
      <Button disabled={busy} onClick={() => complete(task.id)}>
        {busy ? "Đang lưu…" : "Xác nhận hoàn thành"}
      </Button>
      <Button variant="ghost" disabled={busy} onClick={() => setConfirm(false)}>
        Hủy
      </Button>
    </div>
  ) : (
    <Button variant="outline" disabled={busy} onClick={() => setConfirm(true)}>
      <Check size={16} />
      Hoàn thành
    </Button>
  );
}

export function ReportDetails({ row, busy, complete, day }: Props) {
  const { stamp, interval } = officeTime(row.timezone);
  const groups = Object.groupBy(row.tasks, (task) => task.responsible_role);
  const done = row.tasks.filter((t) => t.completed_at).length;
  return (
    <Card className="overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-3 bg-raised px-5 py-5 sm:px-7">
        <div>
          <h2>{row.display_name}</h2>
          <p className="mt-1 text-caption text-muted">
            {row.employee_no} · {translate(row.office)} · Nhận việc{" "}
            {row.start_date.split("-").reverse().join("/")}
          </p>
        </div>
        {row.tasks.length > 0 && (
          <div className="grid gap-2 text-caption font-semibold">
            {done}/{row.tasks.length} việc đã xong
            <progress
              aria-label="Tiến độ nhận việc"
              className="h-2 w-36 accent-success"
              max={row.tasks.length}
              value={done}
            />
          </div>
        )}
      </div>
      <div className="grid gap-6 p-5 sm:p-7">
        <section>
          <h3 className="flex items-center gap-2 font-semibold">
            <CalendarDays size={20} className="text-info" />
            Lịch hẹn
          </h3>
          <p className="mt-1 text-caption text-muted">
            Giờ văn phòng · {row.timezone.replaceAll("_", " ")}
          </p>
          {!row.appointments.length && (
            <p className="mt-3">
              {day ? "Không có cuộc hẹn trong ngày này." : "Chưa có lịch hẹn."}
            </p>
          )}
          {row.appointments.map((meeting) => (
            <div
              key={meeting.id}
              className="mt-4 rounded-r-control border-l-4 border-info bg-info/5 px-4 py-3"
            >
              <p className="font-semibold">
                {meeting.kind === "WELCOME" ? "Đón nhân viên" : "Định hướng"}
              </p>
              <p className="mt-1 tabular-nums">{interval(meeting.starts_at, meeting.ends_at)}</p>
              <p className="mt-1 flex items-center gap-1.5 text-caption text-muted">
                <MapPin size={15} />
                {translate(meeting.location)}
              </p>
            </div>
          ))}
        </section>
        <section>
          <h3 className="flex items-center gap-2 font-semibold">
            <ClipboardList size={20} className="text-info" />
            Công việc theo người phụ trách
          </h3>
          {!row.tasks.length && <p className="mt-3 text-muted">Chưa có công việc.</p>}
          {Object.entries(groups).map(([role, tasks]) => (
            <div key={role} className="mt-5">
              <h4 className="text-caption font-semibold text-muted">
                {role === "LINE_MANAGER" ? "Bạn · Quản lý trực tiếp" : translate(role)}
              </h4>
              {tasks?.map((task) => (
                <div
                  key={task.id}
                  className="mt-2 flex flex-wrap items-center justify-between gap-3 border-t border-line pt-3"
                >
                  <div>
                    <p>{translate(task.label)}</p>
                    {task.due_at && (
                      <p className="text-caption text-muted">Hạn {stamp(task.due_at)}</p>
                    )}
                  </div>
                  <TaskAction task={task} busy={busy} complete={complete} />
                </div>
              ))}
            </div>
          ))}
        </section>
      </div>
    </Card>
  );
}
