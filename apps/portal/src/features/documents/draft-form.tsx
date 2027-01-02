import { FileUp } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { roles, type Draft, type Office, type Scope } from "./types";
import { fileSummary } from "./validation";
import { Markdown } from "./shared";
import type { useDraft } from "./use-draft";

export function DraftForm({ draft, offices, mode, busy, submit, cancel }: {
  draft: ReturnType<typeof useDraft>;
  offices: Office[];
  mode: "import" | "edit" | "upload";
  busy: boolean;
  submit: (rows: Draft[], scope: Scope) => void;
  cancel: () => void;
}) {
  const { form, rows, file, errors, select, reading } = draft;
  const { register, handleSubmit, formState } = form;
  const issues = formState.errors;
  const batch = mode === "import";

  return <form onSubmit={handleSubmit(({ rows, ...fields }) => {
    submit(rows, { ...fields, valid_to_date: fields.valid_to_date || null });
  })} noValidate>
    <fieldset className="grid min-w-0 gap-5" disabled={busy || reading}>
      {mode !== "edit" && <>
        <label className="grid min-w-0 gap-2">
          <span className="flex min-h-16 cursor-pointer items-center justify-center gap-2 rounded-xl border border-dashed border-field bg-[var(--tint)] text-[var(--accent)] focus-within:outline-2 focus-within:outline-focus">
            <FileUp size={20} />Chọn tệp PDF, DOCX hoặc Markdown
            <input type="file" multiple={batch} accept=".pdf,.docx,.md" className="sr-only"
              onChange={event => {
                void select(Array.from(event.target.files ?? []));
                event.target.value = "";
              }} />
          </span>
          <small className="font-normal text-muted">PDF và DOCX tối đa 10 MiB mỗi tệp, Markdown UTF-8 tối đa 512 KiB. {batch ? "Tối đa 100 tệp, tổng 20 MiB. Nếu chỉ nhập Markdown, giới hạn 4 MiB kể cả thông tin đi kèm. Các tệp dùng chung phạm vi áp dụng." : "Bản mới không kế thừa nguồn và FAQ của bản cũ."}</small>
        </label>
        {reading && <p role="status">Đang đọc tệp…</p>}
        {errors.length > 0 && <div role="alert" className="text-error">Đã bỏ qua các tệp sau
          {errors.map((message, i) => <p key={i}>{message}</p>)}</div>}
        {rows.fields.map((row, i) => <div key={row.id} className="grid min-w-0 gap-3 rounded-xl border border-line p-3">
          <div className="flex items-center justify-between gap-2"><div className="min-w-0 break-all"><b>{row.filename}</b><p className="text-muted">{fileSummary(row)}</p></div>
            {batch && <Button variant="ghost" onClick={() => rows.remove(i)}>Bỏ tệp</Button>}
          </div>
          {batch && <div className="grid gap-3 sm:grid-cols-[1fr_2fr]">
            <label className="grid content-start gap-1">Mã chính sách
              <Input {...register(`rows.${i}.code`)} aria-invalid={!!issues.rows?.[i]?.code} />
              <small className="text-error">{issues.rows?.[i]?.code?.message}</small>
            </label>
            <label className="grid content-start gap-1">Tiêu đề
              <Input {...register(`rows.${i}.title`)} aria-invalid={!!issues.rows?.[i]?.title} />
              <small className="text-error">{issues.rows?.[i]?.title?.message}</small>
            </label>
          </div>}
          {row.file ? <p className="text-muted">Sau khi kiểm tra tệp, bản nháp sẽ chờ trích xuất nội dung.</p> : <details open={rows.fields.length === 1}><summary className="cursor-pointer py-2 text-label text-[var(--accent)]">Xem trước nội dung</summary>
            <Markdown text={row.markdown} />
          </details>}
        </div>)}
      </>}
      <div className="grid gap-3 sm:grid-cols-2">
        <label className="grid min-w-0 content-start gap-1">Có hiệu lực từ
          <Input type="date" {...register("valid_from_date")} aria-invalid={!!issues.valid_from_date} />
          <small className="text-error">{issues.valid_from_date?.message}</small>
        </label>
        <label className="grid min-w-0 content-start gap-1">Kết thúc trước ngày
          <Input type="date" {...register("valid_to_date")} aria-invalid={!!issues.valid_to_date} />
          <small className="font-normal text-muted">Để trống nếu không có ngày kết thúc.</small>
          <small className="text-error">{issues.valid_to_date?.message}</small>
        </label>
      </div>
      <fieldset className="grid gap-2">
        <legend className="mb-2 font-semibold">Đối tượng theo văn phòng</legend>
        {offices.map(office => <div key={office.id} className="grid items-center gap-x-5 rounded-xl bg-page px-3 py-2 sm:flex sm:flex-wrap">
          <b className="mr-auto">{office.name}</b>
          {Object.entries(roles).map(([key, label]) =>
            <label key={key} className="flex min-h-control items-center gap-2 font-normal">
              <input type="checkbox" className="size-5 accent-action" value={office.id + ":" + key}
                aria-label={office.name + " · " + label} {...register("audiences")} />{label}
            </label>)}
        </div>)}
        {issues.audiences && <p role="alert" className="text-error">{issues.audiences.message}</p>}
      </fieldset>
      <div className="flex flex-wrap justify-end gap-2">
        <Button variant="ghost" onClick={cancel}>Hủy</Button>
        <Button type="submit" className="disabled:opacity-50"
          disabled={busy || reading || (batch && !rows.fields.length) || (mode === "upload" && !file)}>
          {busy ? "Đang lưu…" : batch ? `Nhập ${rows.fields.length} bản nháp` : mode === "edit" ? "Lưu phạm vi" : "Tạo bản nháp"}
        </Button>
      </div>
    </fieldset>
  </form>;
}
