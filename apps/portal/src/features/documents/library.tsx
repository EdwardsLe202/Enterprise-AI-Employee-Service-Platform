"use client";

import { useState } from "react";
import { BookOpen, ChevronLeft, ChevronRight, FileText, LibraryBig, RefreshCw, Search, Upload } from "lucide-react";
import { Feedback } from "@/components/shared/feedback";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useWorkspace } from "@/features/auth/workspace-context";
import { Avatar } from "@/features/onboarding/hr/person";
import { audienceNames, period } from "./format";
import { useLibrary } from "./queries";
import { Badge, selectStyle, tabStyle } from "./shared";
import { roles, statuses, type Filters } from "./types";
import { ImportPanel } from "./import-panel";
import { Review } from "./review";

const empty = { search: "", office_id: "", audience_code: "", status: "" };

export function Library() {
  const profile = useWorkspace();
  const [filters, setFilters] = useState(empty);
  const [cursors, setCursors] = useState([""]);
  const [panel, setPanel] = useState<string>();
  const { directory, documents } = useLibrary(filters, cursors.at(-1)!);
  const offices = directory.data?.offices ?? [];
  const failed = documents.isError || directory.isError;
  const ready = !failed && documents.data && directory.data;
  const next = documents.data?.next_cursor;
  const filtered = Object.values(filters).some(Boolean);

  function filter(update: Partial<Filters>) {
    setCursors([""]);
    setFilters({ ...filters, ...update });
  }

  function reload() {
    void directory.refetch();
    void documents.refetch();
  }

  return <section className="grid min-w-0 gap-6">
    <div className="flex min-h-18 items-center justify-between gap-3 border-b border-line text-caption text-muted">
      <span className="flex items-center gap-2"><LibraryBig size={18} />Nhân sự<ChevronRight size={15} /><b>Chính sách</b></span>
      <span className="hidden items-center gap-2 text-ink sm:flex"><Avatar name={profile.display_name} />{profile.display_name}</span>
    </div>
    <div className="flex flex-wrap items-center justify-between gap-4">
      <h1>Thư viện chính sách</h1>
      <Button disabled={!directory.data || directory.isError} onClick={() => setPanel("import")}><Upload size={18} />Nhập tài liệu</Button>
    </div>
    <div className="min-w-0 overflow-hidden rounded-2xl border border-line bg-surface shadow-sm">
      <div role="group" aria-label="Trạng thái xuất bản" className="grid grid-cols-2 gap-x-3 border-b border-line px-4 pt-2 sm:flex sm:flex-wrap sm:gap-x-5 sm:px-6">
        {Object.entries({ "": "Tất cả", ...statuses }).map(([key, name]) =>
          <button key={key} className={tabStyle + " pb-2"} aria-pressed={filters.status === key}
            onClick={() => filter({ status: key })}>{name}</button>)}
      </div>
      <div className="flex flex-wrap items-center gap-3 p-4 sm:px-6">
        <label className="relative min-w-0 flex-[2_1_18rem]">
          <Search className="absolute top-3 left-3 text-muted" size={19} />
          <Input type="search" className="pl-10 font-normal" placeholder="Tìm theo tiêu đề hoặc mã" aria-label="Tìm chính sách"
            maxLength={120} value={filters.search} onChange={e => filter({ search: e.target.value })} />
        </label>
        <select className={selectStyle + " flex-[1_1_11rem]"} aria-label="Văn phòng" value={filters.office_id}
          onChange={e => filter({ office_id: e.target.value })}>
          <option value="">Mọi văn phòng</option>
          {offices.map(office => <option key={office.id} value={office.id}>{office.name}</option>)}
        </select>
        <select className={selectStyle + " flex-[1_1_11rem]"} aria-label="Đối tượng" value={filters.audience_code}
          onChange={e => filter({ audience_code: e.target.value })}>
          <option value="">Mọi đối tượng</option>
          {Object.entries(roles).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
        </select>
        <Button variant="outline" className="px-2" aria-label="Tải lại" onClick={reload}><RefreshCw size={18} /></Button>
        {filtered && <Button variant="ghost" onClick={() => filter(empty)}>Xóa bộ lọc</Button>}
      </div>
      {failed ? <Feedback state="error" message="Chưa tải được thư viện." onRetry={reload} /> :
        !ready ? <Feedback state="loading" message="Đang tải tài liệu…" /> :
        !documents.data.items.length ?
          <div role="status" className="grid justify-items-center gap-3 border-t border-line px-5 py-14 text-center">
            <BookOpen className="text-[var(--accent)]" size={36} />
            <h2>{filtered || cursors.length > 1 ? "Không có kết quả" : "Chưa có chính sách"}</h2>
            <p className="text-muted">{filtered || cursors.length > 1 ? "Thử đổi bộ lọc hoặc quay lại trang trước." : "Nhập tệp PDF, DOCX hoặc Markdown để tạo bản nháp đầu tiên."}</p>
          </div> :
          <ul className="divide-y divide-line border-y border-line">
            {documents.data.items.map(row => <li key={row.id}>
              <button className="grid w-full grid-cols-[minmax(0,1fr)_auto] gap-3 rounded-none px-4 py-4 text-left hover:bg-page sm:px-6 md:grid-cols-[auto_1.4fr_1fr_9rem_auto] md:gap-5"
                onClick={() => setPanel(row.id)}>
                <span className="hidden rounded-xl bg-[var(--tint)] p-3 text-[var(--accent)] md:block"><FileText size={21} /></span>
                <span className="grid min-w-0 gap-1">{row.title}
                  <small className="font-normal text-muted">{row.code} · Bản {row.revision}</small>
                </span>
                <span className="col-span-2 row-start-2 grid gap-1 text-caption font-normal text-muted md:col-auto md:row-auto">
                  {audienceNames(row, offices).map(name => <span key={name}>{name}</span>)}
                  <span>{period(row)}</span>
                </span>
                <Badge status={row.status} /><ChevronRight size={18} className="hidden text-muted md:block" />
              </button>
            </li>)}
          </ul>}
      <div className="flex items-center justify-end gap-2 px-4 py-3 text-caption">
        <span className="mr-auto text-muted" aria-live="polite">Trang {cursors.length}</span>
        <Button variant="outline" className="px-2 disabled:opacity-40" aria-label="Trang trước"
          disabled={cursors.length === 1} onClick={() => setCursors(cursors.slice(0, -1))}><ChevronLeft size={18} /></Button>
        <Button variant="outline" className="px-2 disabled:opacity-40" aria-label="Trang sau"
          disabled={!next || failed} onClick={() => next && setCursors([...cursors, next])}><ChevronRight size={18} /></Button>
      </div>
    </div>
    {panel === "import" ? <ImportPanel offices={offices} close={() => setPanel(undefined)} open={setPanel} /> :
      panel && <Review key={panel} id={panel} offices={offices} close={() => setPanel(undefined)} open={setPanel} />}
  </section>;
}
