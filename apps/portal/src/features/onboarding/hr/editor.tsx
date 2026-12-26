import { useEffect, useRef, useState, type FormEvent } from "react";
import { ChevronLeft, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Feedback } from "@/components/shared/feedback";
import {
  HRFailure,
  type Api,
  type Change,
  type Detail,
  type Directory,
  type Employee,
  type Meeting,
} from "./api";
import { NewProfile, Overview, Schedule, type Mode } from "./profile";
import { Avatar } from "./person";
import { instant } from "./time";
import s from "./hr.module.css";

type Props = {
  id: string;
  api: Api;
  directory: Directory;
  office: string;
  close: (changed: boolean) => void;
};
const title = {
  new: "Thêm hồ sơ",
  detail: "Hồ sơ nhân viên",
  invite: "Gửi thư mời",
  revoke: "Thu hồi thư mời",
  schedule: "Lịch hẹn",
};
const labels = {
  new: "Tạo hồ sơ",
  invite: "Gửi thư mời",
  revoke: "Xác nhận thu hồi",
  schedule: "Lưu lịch hẹn",
};
const notices = {
  new: "Đã tạo hồ sơ.",
  invite: "Đã gửi thư mời.",
  revoke: "Đã thu hồi thư mời.",
  schedule: "Đã lưu lịch hẹn.",
};

export function Editor({ id, api, office, directory, close }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const [target, setTarget] = useState(id);
  const [row, setRow] = useState<Detail>();
  const [mode, setMode] = useState<Mode>(id === "new" ? "new" : "detail");
  const [meeting, setMeeting] = useState<Meeting>();
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const [revision, setRevision] = useState(0);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [conflict, setConflict] = useState(false);
  const changed = useRef(false);
  const previous = useRef<{ intent: string; change: Change } | null>(null);

  useEffect(() => {
    const node = dialog.current!;
    node.showModal();
    return () => node.close();
  }, []);
  useEffect(() => {
    heading.current?.focus();
  }, [mode, revision]);
  useEffect(() => {
    if (target === "new") return;
    let active = true;
    api<Detail>("/employees/" + target)
      .then((result) => {
        if (active) setRow(result);
      })
      .catch(() => {
        if (active) setFailed(true);
      });
    return () => {
      active = false;
    };
  }, [target, api, revision]);

  function open(next: Mode, item?: Meeting) {
    setError("");
    setNotice("");
    setConflict(false);
    setMeeting(item);
    setMode(next);
    previous.current = null;
    dialog.current?.scrollTo(0, 0);
  }
  function reload() {
    open("detail");
    setRow(undefined);
    setFailed(false);
    setRevision((n) => n + 1);
  }
  function dismiss() {
    if (!busy) close(changed.current);
  }
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || conflict || mode === "detail") return;
    const values = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
    let path = "/employees",
      data: object = values;
    let method: Change["method"] = "POST";
    const now = Date.now();
    if (mode === "new" && !values.manager_id)
      return setError("Chọn một người quản lý trong danh sách.");
    if (mode === "invite") {
      path += "/" + target + "/invitations";
      data = {
        ...values,
        expires_at: new Date(now + directory.invitation_ttl_hours * 3600000 - 60000).toISOString(),
      };
    }
    if (mode === "revoke") path = "/invitations/" + row!.invitation!.id + "/revoke";
    if (mode === "schedule") {
      try {
        const starts_at = instant(values.starts_at, row!.timezone);
        const ends_at = instant(values.ends_at, row!.timezone);
        if (ends_at <= starts_at) return setError("Giờ kết thúc phải sau giờ bắt đầu.");
        const details = { starts_at, ends_at, location: values.location };
        if (meeting) {
          method = "PATCH";
          path = "/appointments/" + meeting.id;
          data = { ...details, version: meeting.version };
        } else {
          path += "/" + target + "/appointments";
          data = { ...details, kind: values.kind, office_id: row!.office_id };
        }
      } catch {
        return setError("Giờ không hợp lệ tại văn phòng. Hãy chọn giờ khác.");
      }
    }
    const intent = JSON.stringify([method, path, values]);
    if (previous.current?.intent !== intent)
      previous.current = { intent, change: { method, data, key: crypto.randomUUID() } };
    setBusy(true);
    setError("");
    try {
      const result = await api<Pick<Employee, "id">>(path, previous.current.change);
      changed.current = true;
      if (mode === "new") setTarget(result.id);
      reload();
      setNotice(notices[mode]);
    } catch (reason) {
      if (reason instanceof HRFailure) {
        setError(reason.message);
        if (reason.code === "stale_version" || reason.code === "invalid_state") setConflict(true);
      } else setError("Chưa nhận được phản hồi. Hãy thử lại.");
    } finally {
      setBusy(false);
    }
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
            <form onSubmit={submit}>
              <fieldset className={s.fields} disabled={busy || conflict}>
                {mode === "new" && <NewProfile directory={directory} office={office} />}
                {mode === "invite" && (
                  <>
                    <label>
                      Email nhận thư
                      <input
                        type="email"
                        name="recipient"
                        required
                        maxLength={254}
                        defaultValue={row?.invitation?.recipient}
                        placeholder="ten@example.test"
                      />
                    </label>
                    <p>
                      Thư có hiệu lực tối đa {directory.invitation_ttl_hours} giờ.{" "}
                      {row?.invitation_status === "sent" &&
                        "Gửi lại sẽ vô hiệu hóa liên kết và phiên đăng nhập cũ."}
                    </p>
                  </>
                )}
                {mode === "revoke" && (
                  <p>
                    Liên kết gửi đến <b>{row?.invitation?.recipient}</b> sẽ ngừng hoạt động. Nhân viên
                    sẽ bị đăng xuất khỏi các phiên dùng thư này.
                  </p>
                )}
                {mode === "schedule" && <Schedule row={row!} meeting={meeting} />}
              </fieldset>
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
            </form>
          )}
        </div>
      )}
    </dialog>
  );
}
