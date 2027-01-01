import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/http";
import { DraftForm } from "./draft-form";
import { useImport } from "./queries";
import { Panel } from "./shared";
import { outcomes, type Office } from "./types";
import { useDraft } from "./use-draft";

import { fileSummary } from "./validation";

const reasons: Record<string, string> = {
  invalid_file: "Tệp hỏng hoặc sai định dạng. Hãy xuất lại tệp.",
  encrypted_file: "Hãy bỏ mật khẩu hoặc mã hóa tệp.",
  unsafe_file: "Tệp không an toàn. Hãy kiểm tra và gửi bản sạch.",
  file_too_large: "Tệp quá lớn. Hãy giảm dung lượng.",
};

export function ImportPanel({ offices, close, open }: {
  offices: Office[]; close: () => void; open: (id: string) => void;
}) {
  const draft = useDraft();
  const mutation = useImport();
  const results = mutation.data?.items;
  const rows = mutation.variables?.rows ?? [];
  const failed = results?.filter(item => item.outcome === "invalid" || item.outcome === "conflicting");

  return <Panel title={results ? "Kết quả nhập" : "Nhập tài liệu mới"} close={close} busy={mutation.isPending}>
    {results ? <>
      <p role="status">{results.length} tệp đã xử lý · {failed?.length} tệp cần xem lại</p>
      <ul className="divide-y divide-line">
        {results.map(result => <li key={result.row} className="flex flex-wrap items-center justify-between gap-2 py-2">
          <div className="grid gap-1">
            <b>{rows[result.row - 1].code} · {rows[result.row - 1].filename}</b>
            <small>{fileSummary(rows[result.row - 1])}</small>
            <span className={result.version_id ? "text-success" : "text-error"}>{reasons[result.error ?? ""] ?? outcomes[result.outcome]}</span>
          </div>
          {result.version_id && <Button variant="outline" onClick={() => open(result.version_id!)}>Xem bản 1</Button>}
        </li>)}
      </ul>
      {!!failed?.length && <>
        <p>Kiểm tra mã, tiêu đề và phạm vi. Để cập nhật tài liệu đã có, mở tài liệu đó và chọn “Thêm phiên bản”.</p>
        <Button onClick={() => {
          draft.rows.replace(failed.map(item => rows[item.row - 1]));
          mutation.reset();
        }}>Sửa và nhập lại tệp lỗi</Button>
      </>}
      <Button variant="outline" onClick={close}>Hoàn tất</Button>
    </> : <>
      {mutation.error && <p role="alert" className="text-error">{mutation.error instanceof ApiError || mutation.error instanceof RangeError
        ? mutation.error.message : "Chưa nhận được kết quả. Hãy thử lại."}</p>}
      <DraftForm offices={offices} mode="import" draft={draft} cancel={close}
        busy={mutation.isPending} submit={(rows, scope) => mutation.mutate({ rows, scope })} />
    </>}
  </Panel>;
}
