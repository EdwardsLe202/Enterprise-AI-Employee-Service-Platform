import { useRef, useState } from "react";
import { ApiError } from "../../../lib/http";
import { prepareSubmission, type Command, type Submission } from "./changes";
import { useEmployee, useSaveChange } from "./queries";
import type { Meeting, Mode } from "./types";

const notices = {
  new: "Đã tạo hồ sơ.",
  transfer: "Đã lưu phân công quản lý.",
  invite: "Đã gửi thư mời.",
  revoke: "Đã thu hồi thư mời.",
  schedule: "Đã lưu lịch hẹn.",
};

export function useEditor(id: string) {
  const [target, setTarget] = useState(id);
  const [mode, setMode] = useState<Mode>(id === "new" ? "new" : "detail");
  const [meeting, setMeeting] = useState<Meeting>();
  const [notice, setNotice] = useState("");
  const previous = useRef<Submission | undefined>(undefined);
  const submitting = useRef(false);
  const detail = useEmployee(target);
  const mutation = useSaveChange();
  const failure = mutation.error;
  const conflict =
    failure instanceof ApiError && ["stale_version", "invalid_state"].includes(failure.code);
  const error =
    failure instanceof ApiError
      ? failure.message
      : failure
        ? "Chưa nhận được phản hồi. Hãy thử lại."
        : "";

  function open(next: Mode, item?: Meeting) {
    setNotice("");
    setMeeting(item);
    setMode(next);
    previous.current = undefined;
    mutation.reset();
  }

  function reload() {
    open("detail");
    void detail.refetch();
  }

  function save(command: Command) {
    if (submitting.current || conflict || command.mode !== mode) return;
    previous.current = prepareSubmission(command, previous.current);
    submitting.current = true;
    mutation.mutate(previous.current.change, {
      onSuccess(result) {
        submitting.current = false;
        if (command.mode === "new") setTarget(result.id);
        open("detail");
        setNotice(notices[command.mode]);
      },
      onError() {
        submitting.current = false;
      },
    });
  }

  return {
    mode,
    meeting,
    notice,
    conflict,
    error,
    open,
    reload,
    save,
    row: detail.isFetching ? undefined : detail.data,
    failed: detail.isError && !detail.isFetching,
    busy: mutation.isPending,
  };
}
