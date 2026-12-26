"use client";

import { useEffect, useMemo, useState } from "react";
import {
  ArrowDown,
  ArrowUp,
  Building2,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  LayoutGrid,
  List,
  Plus,
  RefreshCw,
  Search,
  UsersRound,
} from "lucide-react";
import { Feedback } from "@/components/shared/feedback";
import { Button } from "@/components/ui/button";
import { useWorkspace } from "@/features/auth/workspace";
import { client, day, search, type Directory, type Employee } from "./api";
import { Editor } from "./editor";
import { Avatar, Status } from "./person";
import s from "./hr.module.css";

const filters = [
  ["Tất cả", () => true],
  ["Cần gửi thư", (row: Employee) => row.invitation_status !== "sent"],
  ["Chưa có lịch", (row: Employee) => !row.appointment_count],
  ["Có thư và lịch", (row: Employee) => row.appointment_count && row.invitation_status === "sent"],
] as const;

export function Onboarding() {
  const { profile, deny } = useWorkspace();
  const api = useMemo(() => client(profile.csrf_token, deny), [profile.csrf_token, deny]);
  const [data, setData] = useState<{ directory: Directory; employees: Employee[] }>();
  const [failed, setFailed] = useState(false);
  const [revision, setRevision] = useState(0);
  const [office, setOffice] = useState("");
  const [date, setDate] = useState("");
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState(0);
  const [page, setPage] = useState(0);
  const [reverse, setReverse] = useState(false);
  const [grid, setGrid] = useState(false);
  const [editor, setEditor] = useState<string>();

  useEffect(() => {
    let active = true;
    const params = new URLSearchParams();
    if (office) params.set("office_id", office);
    if (date) params.set("start_date", date);
    Promise.all([api<Directory>("/directory"), api<{ employees: Employee[] }>("/employees?" + params)])
      .then(([directory, { employees }]) => {
        if (active) setData({ directory, employees });
      })
      .catch(() => {
        if (active) {
          setData(undefined);
          setFailed(true);
        }
      });
    return () => {
      active = false;
    };
  }, [api, office, date, revision]);

  function reload() {
    setFailed(false);
    setData(undefined);
    setRevision((n) => n + 1);
  }
  const term = search(query);
  const rows = (data?.employees ?? []).filter((row) =>
    search([row.display_name, row.employee_no, row.manager, row.department].join(" ")).includes(term),
  );
  const matches = rows.filter(filters[filter][1]);
  if (reverse) matches.reverse();
  const size = grid ? 9 : 8;
  const last = Math.max(0, Math.ceil(matches.length / size) - 1);
  const current = Math.min(page, last);
  const start = current * size;
  const visible = matches.slice(start, start + size);
  function reset() {
    setFilter(0);
    setQuery("");
    setDate("");
    setOffice("");
    setPage(0);
  }
  function view(mode: boolean) {
    setGrid(mode);
    setPage(0);
  }

  return (
    <section className={s.board}>
      <div className={s.top}>
        <span>
          <UsersRound size={18} /> Nhân sự <ChevronRight size={15} /> <b>Tiếp nhận</b>
        </span>
        <span>
          <Avatar name={profile.display_name} />
          <b>{profile.display_name}</b>
        </span>
      </div>
      <div className={s.heading}>
        <h1>Tiếp nhận nhân viên</h1>
        <Button disabled={!data} onClick={() => setEditor("new")}>
          <Plus size={18} />
          Thêm hồ sơ
        </Button>
      </div>
      <div className={s.panel}>
        <div className={s.tabs} role="group" aria-label="Lọc theo tiến độ">
          {filters.map(([label, test], i) => (
            <button
              key={label}
              aria-pressed={i === filter}
              onClick={() => {
                setFilter(i);
                setPage(0);
              }}
            >
              {label}
              <span>{data ? rows.filter(test).length : "…"}</span>
            </button>
          ))}
        </div>
        <div className={s.tools}>
          <label>
            <Search size={18} />
            <input
              type="search"
              aria-label="Tìm hồ sơ"
              placeholder="Tên, mã hoặc quản lý"
              value={query}
              onChange={(event) => {
                setPage(0);
                setQuery(event.target.value);
              }}
            />
          </label>
          <label>
            <Building2 size={17} />
            <select
              aria-label="Văn phòng"
              value={office}
              onChange={(event) => {
                setOffice(event.target.value);
                setPage(0);
                reload();
              }}
            >
              <option value="">Văn phòng</option>
              {data?.directory.offices.map((item) => (
                <option value={item.id} key={item.id}>
                  {item.name}
                </option>
              ))}
            </select>
          </label>
          <label title="Ngày nhận việc">
            <input
              type="date"
              aria-label="Ngày nhận việc"
              value={date}
              onChange={(event) => {
                setDate(event.target.value);
                setPage(0);
                reload();
              }}
            />
          </label>
          <button aria-label="Làm mới" title="Làm mới" onClick={reload}>
            <RefreshCw size={17} />
          </button>
          <div className={s.views}>
            <button aria-label="Danh sách" aria-pressed={!grid} onClick={() => view(false)}>
              <List size={19} />
            </button>
            <button aria-label="Dạng thẻ" aria-pressed={grid} onClick={() => view(true)}>
              <LayoutGrid size={18} />
            </button>
          </div>
        </div>
        {failed ? (
          <Feedback state="error" message="Chưa tải được danh sách hồ sơ." onRetry={reload} />
        ) : !data ? (
          <Feedback state="loading" message="Đang tải hồ sơ…" />
        ) : !visible.length ? (
          <div className={s.empty}>
            <UsersRound />
            <h2>Không có hồ sơ phù hợp</h2>
            <Button variant="outline" onClick={reset}>
              Xóa bộ lọc
            </Button>
          </div>
        ) : (
          <>
            <table className={grid ? s.grid : s.table} aria-label="Danh sách nhân viên mới">
              <thead>
                <tr>
                  <th>Nhân viên</th>
                  <th>Văn phòng</th>
                  <th>Quản lý</th>
                  <th aria-sort={reverse ? "descending" : "ascending"}>
                    <button
                      onClick={() => {
                        setReverse(!reverse);
                        setPage(0);
                      }}
                    >
                      Nhận việc {reverse ? <ArrowDown size={15} /> : <ArrowUp size={15} />}
                    </button>
                  </th>
                  <th>Thư mời</th>
                  <th>Lịch hẹn</th>
                  <th aria-label="Mở hồ sơ" />
                </tr>
              </thead>
              <tbody>
                {visible.map((row) => (
                  <tr key={row.id} onClick={() => setEditor(row.id)}>
                    <td>
                      <button className={s.person} onClick={() => setEditor(row.id)}>
                        <Avatar name={row.display_name} />
                        <span>
                          {row.display_name}
                          <small>
                            {row.employee_no} · {row.department}
                          </small>
                        </span>
                      </button>
                    </td>
                    <td data-label="Văn phòng">{row.office}</td>
                    <td data-label="Quản lý">{row.manager ?? "Chưa phân công"}</td>
                    <td data-label="Nhận việc">{day(row.start_date)}</td>
                    <td data-label="Thư mời">
                      <Status row={row} />
                    </td>
                    <td data-label="Lịch hẹn">
                      <span className={s.count}>
                        <CalendarDays size={16} />
                        {row.appointment_count || "Chưa có"}
                      </span>
                    </td>
                    <td>
                      <ChevronRight size={17} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <footer className={s.footer}>
              <span role="status">
                {start + 1}–{start + visible.length} trong {matches.length} hồ sơ
              </span>
              <div>
                <button
                  disabled={!current}
                  aria-label="Trang trước"
                  onClick={() => setPage(current - 1)}
                >
                  <ChevronLeft size={17} />
                </button>
                <b>
                  {current + 1} / {last + 1}
                </b>
                <button
                  disabled={current === last}
                  aria-label="Trang sau"
                  onClick={() => setPage(current + 1)}
                >
                  <ChevronRight size={17} />
                </button>
              </div>
            </footer>
          </>
        )}
      </div>
      {editor && data && (
        <Editor
          key={editor}
          id={editor}
          office={office}
          directory={data.directory}
          api={api}
          close={(changed) => {
            setEditor(undefined);
            if (changed) reload();
          }}
        />
      )}
    </section>
  );
}
