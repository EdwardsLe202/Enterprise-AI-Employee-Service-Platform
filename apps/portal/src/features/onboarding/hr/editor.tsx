import { useEffect, useRef } from "react";
import { ChevronLeft, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Feedback } from "@/components/shared/feedback";
import { TransferForm } from "./forms/transfer-form";
import { NewProfileForm } from "./forms/new-profile-form";
import { ScheduleForm } from "./forms/schedule-form";
import { InvitationForm } from "./forms/invitation-form";
import { Overview } from "./profile";
import { Avatar } from "./person";
import { useEditor } from "./use-editor";
import type { Directory } from "./types";
import s from "./hr.module.css";

type Props = {
  id: string;
  directory: Directory;
  office: string;
  close: () => void;
};
const title = {
  transfer: "Đổi quản lý",
  new: "Thêm hồ sơ",
  detail: "Hồ sơ nhân viên",
  invite: "Gửi thư mời",
  revoke: "Thu hồi thư mời",
  schedule: "Lịch hẹn",
};
const labels = {
  transfer: "Xác nhận đổi quản lý",
  new: "Tạo hồ sơ",
  invite: "Gửi thư mời",
  revoke: "Xác nhận thu hồi",
  schedule: "Lưu lịch hẹn",
};

export function Editor({ id, office, directory, close }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const { mode, row, meeting, failed, busy, notice, error, conflict, open, reload, save } =
    useEditor(id);

  useEffect(() => {
    const node = dialog.current!;
    node.showModal();
    return () => node.close();
  }, []);
  useEffect(() => {
    heading.current?.focus();
    dialog.current?.scrollTo(0, 0);
  }, [mode]);

  function dismiss() {
    if (!busy) close();
  }

  return (
    <dialog
      aria-labelledby="hr-title"
      className={s.drawer}
      ref={dialog}
      onCancel={(event) => {
        event.preventDefault();
        dismiss();
      }}
    >
      <header>
        {mode !== "detail" && mode !== "new" && (
          <button disabled={busy} aria-label="Trở lại hồ sơ" onClick={() => open("detail")}>
            <ChevronLeft />
          </button>
        )}
        <h2 id="hr-title" ref={heading} tabIndex={-1}>
          {title[mode]}
        </h2>
        <button disabled={busy} onClick={dismiss} aria-label="Đóng">
          <X size={20} />
        </button>
      </header>
      {failed ? (
        <Feedback
          state="error"
          message="Không thể mở hồ sơ. Hãy kiểm tra quyền truy cập."
          onRetry={reload}
        />
      ) : !row && mode !== "new" ? (
        <Feedback state="loading" message="Đang mở hồ sơ…" />
      ) : (
        <div className={s.content}>
          {row && (
            <div className={s.identity}>
              <Avatar name={row.display_name} />
              <div>
                <b>{row.display_name}</b>
                <p>
                  {row.employee_no} · {row.office}
                </p>
              </div>
            </div>
          )}
          {notice && (
            <p role="status" className={s.notice}>
              {notice}
            </p>
          )}
          {mode === "detail" ? (
            <Overview row={row!} open={open} />
          ) : (
            <>
              {mode === "new" && (
                <NewProfileForm
                  directory={directory}
                  office={office}
                  disabled={busy || conflict}
                  save={save}
                />
              )}
              {mode === "transfer" && row && (
                <TransferForm
                  row={row}
                  directory={directory}
                  disabled={busy || conflict}
                  save={save}
                />
              )}
              {mode === "schedule" && row && (
                <ScheduleForm row={row} meeting={meeting} disabled={busy || conflict} save={save} />
              )}
              {(mode === "invite" || mode === "revoke") && row && (
                <InvitationForm
                  mode={mode}
                  row={row}
                  directory={directory}
                  disabled={busy || conflict}
                  save={save}
                />
              )}
              {error && (
                <p role="alert" className="text-error">
                  {error}
                </p>
              )}
              <div className={s.actions}>
                {conflict ? (
                  <Button onClick={reload}>Tải lại hồ sơ</Button>
                ) : (
                  <Button
                    type="submit"
                    form="hr-change"
                    disabled={busy}
                    className={mode === "revoke" ? "bg-error text-surface hover:bg-error" : ""}
                  >
                    {busy ? "Đang lưu…" : labels[mode]}
                  </Button>
                )}
                <Button
                  variant="outline"
                  disabled={busy}
                  onClick={() => (mode === "new" ? dismiss() : open("detail"))}
                >
                  Hủy
                </Button>
              </div>
            </>
          )}
        </div>
      )}
    </dialog>
  );
}
