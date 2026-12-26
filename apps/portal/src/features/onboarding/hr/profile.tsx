import { useState } from "react";
import { CalendarDays, Mail, MapPin, Pencil, Plus, Search, Send } from "lucide-react";
import { Button } from "@/components/ui/button";
import { day, search, type Detail, type Directory, type Meeting } from "./api";
import { Avatar, Status } from "./person";
import { localTime } from "./time";
import s from "./hr.module.css";

export type Mode = "new" | "detail" | "invite" | "revoke" | "schedule";
const meetingNames = { WELCOME: "Đón nhân viên", ORIENTATION: "Định hướng" };

export function NewProfile({ directory, office: initial }: { directory: Directory; office: string }) {
  const [office, setOffice] = useState(initial || directory.offices[0]?.id);
  const [query, setQuery] = useState("");
  const managers = directory.managers.filter(
    (m) => m.office_id === office && search(m.name + " " + m.employee_no).includes(search(query)),
  );
  return (
    <>
      <label>
        Họ và tên
        <input name="display_name" required maxLength={120} placeholder="Họ và tên nhân viên" />
      </label>
      <div className={s.pair}>
        <label>
          Mã nhân viên
          <input
            name="employee_no"
            required
            maxLength={32}
            pattern="[A-Za-z0-9_\-]+"
            placeholder="VD: EMP003"
          />
        </label>
        <label>
          Ngày nhận việc
          <input name="start_date" required type="date" min="1900-01-01" max="9998-12-31" />
        </label>
      </div>
      <label>
        Văn phòng
        <select
          name="office_id"
          value={office}
          onChange={(event) => {
            setOffice(event.target.value);
            setQuery("");
          }}
          required
        >
          {directory.offices.map((item) => (
            <option key={item.id} value={item.id}>
              {item.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Phòng ban
        <select name="department_id" required>
          {directory.departments.map((item) => (
            <option key={item.id} value={item.id}>
              {item.name}
            </option>
          ))}
        </select>
      </label>
      <fieldset>
        <legend>Người quản lý trực tiếp</legend>
        <label className={s.find}>
          <Search size={18} />
          <input
            aria-label="Tìm người quản lý"
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Tìm theo tên hoặc mã"
          />
        </label>
        <div className={s.options} key={office}>
          {managers.map((m) => (
            <label key={m.id}>
              <input type="radio" required name="manager_id" value={m.id} />
              <Avatar name={m.name} />
              {m.name} <small>{m.employee_no}</small>
            </label>
          ))}
          {!managers.length && <p role="status">Không tìm thấy quản lý tại văn phòng này.</p>}
        </div>
      </fieldset>
    </>
  );
}

export function Schedule({ row, meeting }: { row: Detail; meeting?: Meeting }) {
  function value(field: "starts_at" | "ends_at", time: string) {
    return meeting ? localTime(meeting[field], row.timezone) : row.start_date + "T" + time;
  }
  return (
    <>
      <label>
        Loại lịch hẹn
        <select name="kind" disabled={!!meeting} defaultValue={meeting?.kind}>
          {Object.entries(meetingNames).map(([id, name]) => (
            <option key={id} value={id}>
              {name}
            </option>
          ))}
        </select>
      </label>
      <p>
        Giờ văn phòng {row.office} · {row.timezone.replaceAll("_", " ")}
      </p>
      <label>
        Bắt đầu
        <input
          name="starts_at"
          required
          type="datetime-local"
          defaultValue={value("starts_at", "09:00")}
        />
      </label>
      <label>
        Kết thúc
        <input name="ends_at" required type="datetime-local" defaultValue={value("ends_at", "09:30")} />
      </label>
      <label>
        Địa điểm
        <input
          name="location"
          required
          maxLength={160}
          placeholder="VD: Sảnh tầng 1"
          defaultValue={meeting?.location}
        />
      </label>
    </>
  );
}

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
          <dt>Quản lý trực tiếp</dt>
          <dd>{row.manager || "—"}</dd>
        </div>
      </dl>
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
