import type { FormEvent } from "react";
import type { Command } from "../changes";
import type { Detail, Directory } from "../types";
import s from "../hr.module.css";

type Props = {
  mode: "invite" | "revoke";
  row: Detail;
  directory: Directory;
  disabled: boolean;
  save: (command: Command) => void;
};

export function InvitationForm({ mode, row, directory, disabled, save }: Props) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (mode === "invite") {
      const recipient = new FormData(event.currentTarget).get("recipient");
      if (typeof recipient === "string") {
        save({ mode, employeeId: row.id, recipient, ttlHours: directory.invitation_ttl_hours });
      }
    } else if (row.invitation) {
      save({ mode, employeeId: row.id, invitationId: row.invitation.id });
    }
  }
  return (
    <form id="hr-change" onSubmit={submit}>
      <fieldset className={s.fields} disabled={disabled}>
        {mode === "invite" && (
          <>
            <label>
              Email nhận thư
              <input
                type="email"
                name="recipient"
                required
                maxLength={254}
                defaultValue={row.invitation?.recipient}
                placeholder="ten@example.test"
              />
            </label>
            <p>
              Thư có hiệu lực tối đa {directory.invitation_ttl_hours} giờ.{" "}
              {row.invitation_status === "sent" &&
                "Gửi lại sẽ vô hiệu hóa liên kết và phiên đăng nhập cũ."}
            </p>
          </>
        )}
        {mode === "revoke" && (
          <p>
            Liên kết gửi đến <b>{row.invitation?.recipient}</b> sẽ ngừng hoạt động. Nhân viên sẽ bị
            đăng xuất khỏi các phiên dùng thư này.
          </p>
        )}
      </fieldset>
    </form>
  );
}
