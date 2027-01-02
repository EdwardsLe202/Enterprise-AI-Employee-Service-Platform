import { useState } from "react";
import { CircleAlert, Plus } from "lucide-react";
import { Feedback } from "@/components/shared/feedback";
import { Button } from "@/components/ui/button";
import { useWorkspace } from "@/features/auth/workspace-context";
import { ApiError } from "@/lib/http";
import { useChange, useReview } from "./queries";
import { useDraft } from "./use-draft";
import { DraftForm } from "./draft-form";
import { Evidence } from "./evidence";
import { audienceNames, eventDate, job, period } from "./format";
import { fileInfo } from "./validation";
import { Badge, Markdown, Panel, selectStyle, tabStyle } from "./shared";
import type { Action, Office, Preview, Revision } from "./types";

type Props = { offices: Office[]; open: (id: string) => void; close: () => void };

export function Review({ id, ...props }: Props & { id: string }) {
  const query = useReview(id);
  const change = useChange();
  const [message, setMessage] = useState("");
  const [mode, setMode] = useState<"read" | Action["kind"]>("read");
  const busy = change.isPending || query.isFetching;

  function show(next: typeof mode) {
    setMode(next);
    setMessage("");
    change.reset();
  }

  function submit(row: Revision, action: Action) {
    if (busy) return;
    setMessage("");
    change.mutate({ row, action }, {
      onSuccess: saved => {
        show("read");
        if (id !== saved.id) props.open(saved.id);
        else setMessage("Đã lưu thay đổi.");
      },
      onError: error => {
        if (error instanceof ApiError && error.status === 409) {
          if (action.kind === "approve" || action.kind === "revoke") show("read");
          setMessage("Dữ liệu đã thay đổi hoặc trùng thời gian áp dụng. Hãy kiểm tra bản vừa tải lại trước khi tiếp tục.");
        }
      },
    });
  }

  return <Panel title="Chi tiết chính sách" busy={change.isPending} close={props.close}>
    {query.isError ? <Feedback state="error" message="Chưa lấy được bản mới nhất. Vui lòng tải lại." onRetry={() => void query.refetch()} /> :
      !query.data ? <Feedback state="loading" message="Đang tải chính sách…" /> :
      <>
        {message && <p role="status" className="rounded-xl bg-page p-3">{message}</p>}
        {change.error && !message && <p role="alert" className="text-error">{change.error instanceof ApiError ?
          change.error.message : "Chưa nhận được kết quả. Hãy thử lại."}</p>}
        <RecordView open={props.open} offices={props.offices} {...query.data} mode={mode} busy={busy} show={show}
          submit={action => submit(query.data.current, action)} />
      </>}
  </Panel>;
}

function RecordView({ current, history, offices, open, mode, busy, show, submit }: Omit<Props, "close"> & {
  current: Preview; history: Revision[]; mode: "read" | Action["kind"]; busy: boolean;
  show: (mode: "read" | Action["kind"]) => void; submit: (action: Action) => void;
}) {
  const { office } = useWorkspace();
  const [tab, setTab] = useState("Nội dung");
  const next = history[0].revision + 1;
  const editing = mode === "edit" && current.status === "DRAFT";
  const exit = () => show("read");

  return <>
    <div className="grid gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2 text-caption text-muted">
        <span>{current.code} · Bản {current.revision}</span><Badge status={current.status} />
      </div>
      <h3 className="text-xl font-semibold">{current.title}</h3>
      <div className="text-caption text-muted">
        {audienceNames(current, offices).map(name => <p key={name}>{name}</p>)}
        <p>{period(current)}</p>
        {current.job_status && <p>{job(current)}</p>}
      </div>
    </div>
    {editing || mode === "upload" ? <>
      {editing ? <b>Chỉnh phạm vi áp dụng</b> : <b>Thêm phiên bản {next}</b>}
      <RevisionForm current={current} editing={editing} next={next} offices={offices} cancel={exit}
        busy={busy} submit={submit} />
    </> : mode === "approve" || mode === "revoke" ?
      <Decision current={current} history={history} mode={mode} busy={busy} cancel={exit} submit={submit} /> :
      <>
        <div className="flex flex-wrap gap-x-3 border-b border-line">
          {["Nội dung", "Nguồn và FAQ", "Lịch sử"].map(name =>
            <button className={tabStyle} key={name} aria-pressed={tab === name} onClick={() => setTab(name)}>{name}</button>)}
        </div>
        {tab === "Nội dung" && <>
          <div className="grid gap-1 rounded-xl border border-line p-3">
            <b className="break-all">{current.filename}</b>
            <span className="text-muted">{fileInfo(current.filename, current.byte_count)}</span>
            <a className="py-2 text-[var(--accent)] underline" href={"/api/v1/hr/document-versions/" + current.id + "/file"} download>Tải tệp gốc</a>
          </div>
          {current.extraction_status === "UPLOADED"
            ? <p role="status">Đã tải lên · Chờ trích xuất nội dung. Chỉ có thể duyệt sau khi HR kiểm tra nội dung đã trích xuất.</p>
            : <Markdown text={current.markdown ?? ""} />}
        </>}
        {tab === "Nguồn và FAQ" && <Evidence row={current} />}
        {tab === "Lịch sử" && <ul className="divide-y divide-line">
          {history.map(row => <li key={row.id}>
            <button disabled={busy || row.id === current.id} className="w-full flex-wrap justify-between px-2 py-3 text-left hover:bg-page disabled:cursor-default disabled:bg-page"
              onClick={() => open(row.id)}>
              <span className="grid gap-1">Bản {row.revision}{row.id === current.id && " · Đang xem"}
                <small className="font-normal text-muted">{period(row)}</small>
                {row.approved_at && <small>Đã duyệt ngày {eventDate(row.approved_at, office.timezone)}</small>}
                {row.revoked_at && <small>Thu hồi ngày {eventDate(row.revoked_at, office.timezone)}</small>}
                {row.replaced_by && <small>Thay bằng bản {history.find(v => v.id === row.replaced_by)?.revision}</small>}
              </span>
              <Badge status={row.status} />
            </button>
          </li>)}
        </ul>}
        <div className="flex flex-wrap justify-end gap-2">
          <Button variant="outline" disabled={busy} onClick={() => show("upload")}><Plus size={16} />Thêm phiên bản</Button>
          {current.status === "DRAFT" && <>
            <Button variant="outline" disabled={busy} onClick={() => show("edit")}>Sửa phạm vi</Button>
            {current.extraction_status === "NOT_REQUIRED" && <Button disabled={busy} onClick={() => show("approve")}>Duyệt bản nháp</Button>}
          </>}
          {current.status === "APPROVED" &&
            <Button variant="outline" className="text-error" disabled={busy} onClick={() => show("revoke")}>Thu hồi</Button>}
        </div>
      </>}
  </>;
}

// Mount with the latest reviewed scope. Preserve unsaved inputs during a conflict.
function RevisionForm({ current, editing, next, offices, cancel, busy, submit }: {
  current: Revision; editing: boolean; next: number; offices: Office[];
  cancel: () => void; busy: boolean; submit: (action: Action) => void;
}) {
  const draft = useDraft(current);
  return <DraftForm mode={editing ? "edit" : "upload"} draft={draft} offices={offices} cancel={cancel}
    busy={busy} submit={(_, scope) => {
      if (editing) submit({ kind: "edit", scope });
      else if (draft.file) submit({ kind: "upload", scope, revision: next, file: draft.file });
    }} />;
}

function Decision({ current, history, mode, busy, cancel, submit }: {
  current: Revision; history: Revision[]; mode: "approve" | "revoke"; busy: boolean;
  cancel: () => void; submit: (action: Action) => void;
}) {
  const [replace, setReplace] = useState("");
  const previous = history.filter(row => row.status === "APPROVED" && row.revision < current.revision);
  const revoke = mode === "revoke";
  const old = previous.find(row => row.id === replace);

  return <>
    {!revoke && !!previous.length && <label className="grid gap-2">Phiên bản cần thay thế
      <select className={selectStyle} disabled={busy} value={replace} onChange={e => setReplace(e.target.value)}>
        <option value="">Giữ các bản đã duyệt</option>
        {previous.map(row => <option key={row.id} value={row.id}>Bản {row.revision} · {period(row)}</option>)}
      </select>
    </label>}
    <div className="grid gap-2 rounded-xl bg-warning/10 p-4">
      <b className="flex items-center gap-2 text-warning"><CircleAlert size={19} />Kiểm tra trước khi xác nhận</b>
      {!revoke && <p>Bản {current.revision} sẽ được duyệt theo phạm vi và thời gian ở trên.</p>}
      {(revoke || old) && <p>Bản {old?.revision ?? current.revision} và các FAQ đi kèm sẽ bị thu hồi ngay, kể cả khi tra cứu ngày trước đây.</p>}
    </div>
    <div className="flex flex-wrap justify-end gap-2">
      <Button autoFocus variant="outline" disabled={busy} onClick={cancel}>Quay lại</Button>
      <Button disabled={busy} onClick={() => submit(revoke ? { kind: "revoke" } : { kind: "approve", replace_version_id: old?.id })}>
        {busy ? "Đang lưu…" : revoke ? "Xác nhận thu hồi" : old ? "Xác nhận thay thế" : "Xác nhận duyệt"}
      </Button>
    </div>
  </>;
}
