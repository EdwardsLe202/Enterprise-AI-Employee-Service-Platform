import type { Employee } from "./types";
import s from "./hr.module.css";

export function Avatar({ name }: { name: string }) {
  const parts = name.split(/\s+/);
  const initials = parts.length === 1 ? parts[0][0] : parts[0][0] + parts[parts.length - 1][0];
  return (
    <span
      aria-hidden
      className={s.avatar}
      data-tone={(name.charCodeAt(name.length - 1) + name.length) % 5}
    >
      {initials.toUpperCase()}
    </span>
  );
}

const states = { sent: "Đã gửi", none: "Chưa gửi", revoked: "Đã thu hồi", expired: "Hết hạn" };
export function Status({ row }: { row: Employee }) {
  return (
    <span className={s.status} data-state={row.invitation_status}>
      {states[row.invitation_status]}
    </span>
  );
}
