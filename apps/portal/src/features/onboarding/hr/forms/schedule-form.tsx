import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { scheduleSchema, type ScheduleValues } from "./schemas";
import type { Command } from "../changes";
import type { Detail, Meeting } from "../types";
import { meetingNames } from "../format";
import { localTime } from "../time";
import s from "../hr.module.css";

type Props = {
  row: Detail;
  meeting?: Meeting;
  disabled: boolean;
  save: (command: Command) => void;
};

export function ScheduleForm({ row, meeting, disabled, save }: Props) {
  function value(field: "starts_at" | "ends_at", time: string) {
    return meeting ? localTime(meeting[field], row.timezone) : row.start_date + "T" + time;
  }
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ScheduleValues>({
    resolver: zodResolver(scheduleSchema(row.timezone)),
    defaultValues: {
      kind: meeting?.kind ?? "WELCOME",
      starts_at: value("starts_at", "09:00"),
      ends_at: value("ends_at", "09:30"),
      location: meeting?.location ?? "",
    },
  });
  const error = Object.values(errors)[0];
  return (
    <form
      id="hr-change"
      onSubmit={handleSubmit((values) =>
        save({
          mode: "schedule",
          employeeId: row.id,
          officeId: row.office_id,
          meeting,
          values,
        }),
      )}
    >
      <fieldset className={s.fields} disabled={disabled}>
        <label>
          Loại lịch hẹn
          <select {...register("kind")} disabled={!!meeting}>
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
          <input {...register("starts_at")} required type="datetime-local" />
        </label>
        <label>
          Kết thúc
          <input {...register("ends_at")} required type="datetime-local" />
        </label>
        <label>
          Địa điểm
          <input {...register("location")} required maxLength={160} placeholder="VD: Sảnh tầng 1" />
        </label>
      </fieldset>
      {error && <p role="alert">{error.message}</p>}
    </form>
  );
}
