"use client";

import { ChevronLeft, ChevronRight, RefreshCw, UsersRound } from "lucide-react";
import { PageHeading } from "@/components/layouts/page-heading";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Feedback } from "@/components/shared/feedback";
import { useReports } from "./use-reports";
import { ReportDetails } from "./report-details";

export function ManagerBoard() {
  const {
    day,
    changeDate,
    page,
    current,
    select,
    complete,
    changePage,
    pageNumber,
    missing,
    failed,
    busy,
    message,
    reload,
  } = useReports();
  return (
    <>
      <PageHeading title="Nhóm của tôi">
        <label className="flex flex-wrap items-center gap-2">
          Ngày hẹn
          <input
            className="min-h-control min-w-0 rounded-control border border-field bg-surface px-3"
            type="date"
            value={day}
            disabled={busy}
            onChange={(event) => changeDate(event.target.value)}
          />
        </label>
        {day && (
          <Button variant="ghost" disabled={busy} onClick={() => changeDate("")}>
            Tất cả ngày
          </Button>
        )}
        <Button variant="outline" disabled={busy} onClick={reload}>
          <RefreshCw size={16} />
          Làm mới
        </Button>
      </PageHeading>
      {message && (
        <p role="alert" className="mb-4 text-error">
          {message}
        </p>
      )}
      {failed ? (
        <Feedback state="error" message="Chưa thể kiểm tra danh sách nhân viên." onRetry={reload} />
      ) : !page ? (
        <Feedback state="loading" message="Đang kiểm tra phân công…" />
      ) : (
        <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[minmax(17rem,1fr)_2fr]">
          <Card className="p-3">
            <h2 className="flex items-center gap-2 px-3 py-3 text-body">
              <UsersRound size={20} />
              Nhân viên mới
            </h2>
            {!page.items.length && (
              <p className="p-3 text-muted">Chưa có nhân viên được phân công.</p>
            )}
            {page.items.map((row) => (
              <button
                key={row.id}
                disabled={busy}
                aria-pressed={row.id === current?.id}
                onClick={() => select(row.id)}
                className="w-full gap-3 rounded-control px-3 py-3 text-left hover:bg-raised aria-pressed:bg-info/10 aria-pressed:text-info"
              >
                <span
                  aria-hidden="true"
                  className="grid size-10 shrink-0 place-items-center rounded-full bg-raised text-ink"
                >
                  {row.display_name.split(" ").at(-1)?.[0]}
                </span>
                <span className="min-w-0 flex-1">
                  {row.display_name}
                  <span className="block text-caption font-normal text-muted">
                    {row.employee_no} · {row.appointments.length} lịch hẹn
                  </span>
                </span>
                <ChevronRight size={16} />
              </button>
            ))}
            {(pageNumber > 1 || page.next_cursor) && (
              <div className="mt-3 flex items-center justify-between border-t border-line pt-2">
                <Button
                  variant="ghost"
                  aria-label="Trang trước"
                  disabled={busy || pageNumber === 1}
                  onClick={() => changePage()}
                >
                  <ChevronLeft size={17} />
                </Button>
                Trang {pageNumber}
                <Button
                  variant="ghost"
                  aria-label="Trang sau"
                  disabled={busy || !page.next_cursor}
                  onClick={() => changePage(page.next_cursor ?? undefined)}
                >
                  <ChevronRight size={17} />
                </Button>
              </div>
            )}
          </Card>
          {current ? (
            <ReportDetails
              key={current.id}
              row={current}
              day={day}
              busy={busy}
              complete={complete}
            />
          ) : (
            <Card className="py-8">
              <Feedback
                state={missing ? "denied" : "empty"}
                message={
                  missing
                    ? "Phân công đã thay đổi. Hồ sơ này không còn trong danh sách của bạn."
                    : "Chọn nhân viên để xem lịch hẹn và công việc."
                }
              />
            </Card>
          )}
        </div>
      )}
    </>
  );
}
