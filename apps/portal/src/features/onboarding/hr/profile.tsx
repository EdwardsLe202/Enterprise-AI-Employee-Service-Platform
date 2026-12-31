import { CalendarDays, Mail, MapPin, Pencil, Plus, Send } from "lucide-react";
import { Button } from "@/components/ui/button";
import { day, meetingNames } from "./format";
import type { Detail, Meeting, Mode } from "./types";
import { Status } from "./person";
import { localTime } from "./time";
import s from "./hr.module.css";

export function Overview({
  row,
  open,
}: {
  row: Detail;
  open: (mode: Mode, meeting?: Meeting) => void;
}) {
  return (
    <>
      <dl className={s.facts}>
        <div>
          <dt>Ngày nhận việc</dt>
          <dd>{day(row.start_date)}</dd>
        </div>
        <div>
          <dt>Văn phòng</dt>
          <dd>{row.office}</dd>
        </div>
        <div>
          <dt>Phòng ban</dt>
          <dd>{row.department || "—"}</dd>
        </div>
        <div>
          <dt>Phân công gần nhất</dt>
          <dd>{row.manager || "—"}</dd>
        </div>
      </dl>
      <div className={s.actions}>
        {row.valid_from_at && (
          <p>
            Hiệu lực từ {day(localTime(row.valid_from_at, row.timezone))} ·{" "}
            {localTime(row.valid_from_at, row.timezone).slice(11)}
          </p>
        )}
        <Button variant="outline" onClick={() => open("transfer")}>
          Đổi quản lý
        </Button>
      </div>
      <section>
        <h3>
          <Mail size={18} />
          Thư mời <Status row={row} />
        </h3>
        {row.invitation && <p>{row.invitation.recipient}</p>}
        <div className={s.actions}>
          <Button variant="outline" onClick={() => open("invite")}>
            <Send size={16} />
            {row.invitation ? "Gửi lại thư mời" : "Gửi thư mời"}
          </Button>
          {row.invitation_status === "sent" && (
            <Button variant="ghost" className="text-error" onClick={() => open("revoke")}>
              Thu hồi
            </Button>
          )}
        </div>
      </section>
      <section>
        <h3>
          <CalendarDays size={18} />
          Lịch hẹn
        </h3>
        <p>Giờ văn phòng · {row.timezone.replaceAll("_", " ")}</p>
        {row.appointments.map((meeting) => {
          const start = localTime(meeting.starts_at, row.timezone);
          const end = localTime(meeting.ends_at, row.timezone);
          return (
            <div className={s.meeting} key={meeting.id}>
              <div>
                <b>{meetingNames[meeting.kind]}</b>
                <p>
                  {day(start)} · {start.slice(11)} – {day(end) !== day(start) && day(end) + " "}
                  {end.slice(11)}
                </p>
                <p>
                  <MapPin size={15} />
                  {meeting.location}
                </p>
              </div>
              <Button
                variant="ghost"
                aria-label={"Sửa lịch " + meetingNames[meeting.kind]}
                onClick={() => open("schedule", meeting)}
              >
                <Pencil size={17} />
              </Button>
            </div>
          );
        })}
        <Button variant="outline" onClick={() => open("schedule")}>
          <Plus size={16} />
          Thêm lịch hẹn
        </Button>
      </section>
    </>
  );
}
