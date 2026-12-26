"use client";

import { useEffect, useRef, useState } from "react";
import { ChevronDown, CircleHelp, Headphones, ListChecks, RefreshCw } from "lucide-react";
import { ScheduleCard } from "@/components/shared/schedule-card";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { PageHeading } from "@/components/layouts/page-heading";
import { sample } from "./sample";
import styles from "./schedule.module.css";

const scenarios = {
  ready: "Có lịch",
  loading: "Đang tải",
  empty: "Chưa có lịch",
  error: "Lỗi kết nối",
  denied: "Hết phiên",
};

type Scenario = keyof typeof scenarios;

function Help() {
  return (
    <aside id="support" tabIndex={-1} className="grid gap-5">
      <Card className="p-5 sm:px-6">
        <h2 className="flex items-center gap-3">
          <span className="rounded-xl bg-info/10 p-2.5 text-info"><CircleHelp size={19} aria-hidden="true" /></span>
          Câu hỏi thường gặp
        </h2>
        <div className="mt-3 divide-y divide-line">
          {sample.questions.map(([question, answer]) => (
            <details className="group" key={question}>
              <summary className="flex min-h-control cursor-pointer items-center justify-between gap-3 py-4 text-[.9375rem]">
                {question}
                <ChevronDown aria-hidden="true" className="shrink-0 text-muted group-open:rotate-180" size={17} />
              </summary>
              <p className="pb-4 text-caption text-muted">{answer}</p>
            </details>
          ))}
        </div>
      </Card>
      <Card className="p-5 sm:p-6">
        <h2 className="flex items-center gap-3">
          <span className="rounded-xl bg-raised p-2.5 text-muted"><Headphones size={19} aria-hidden="true" /></span>
          Hỗ trợ từ Nhân sự
        </h2>
        <p className="mt-4 text-[.9375rem] text-muted">
          Để thay đổi lịch đón, hãy trả lời email mời nhận việc và đề xuất giờ phù hợp.
        </p>
      </Card>
    </aside>
  );
}

export function SchedulePreview() {
  const [state, setState] = useState<Scenario>("ready");
  const [refreshing, setRefreshing] = useState(false);
  const refreshButton = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!refreshing) return;
    const timer = window.setTimeout(() => {
      setState("ready");
      setRefreshing(false);
    }, 700);
    return () => window.clearTimeout(timer);
  }, [refreshing]);

  function refresh() {
    if (refreshing) return;
    refreshButton.current?.focus();
    setState("loading");
    setRefreshing(true);
  }

  const content = {
    ready: { state: "ready", appointment: sample.appointment },
    loading: { state: "loading", message: "Đang tải lịch đón…" },
    error: { state: "error", message: "Chưa tải được lịch đón. Vui lòng thử lại.", onRetry: refresh },
    denied: { state: "denied", message: "Phiên đã hết hạn. Mở lại thư mời để tiếp tục." },
    empty: { state: "empty", message: "Bạn chưa có lịch đón." },
  } as const;

  return (
    <>
      <PageHeading title={state === "ready" ? `Xin chào, ${sample.name}!` : "Lịch đón"}>
        {state === "ready" && <p className="text-caption text-muted">Cập nhật <span className="max-sm:hidden">lúc </span>{sample.updated}</p>}
        {state !== "denied" && (
          <Button variant="ghost" ref={refreshButton} aria-disabled={refreshing} onClick={refresh} className="px-1 text-caption sm:px-2">
            <RefreshCw size={16} aria-hidden="true" className={refreshing ? "motion-safe:animate-spin" : "max-sm:hidden"} />
            Làm mới
          </Button>
        )}
      </PageHeading>
      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[1.9fr_1fr] lg:gap-6">
        <div className="@container grid min-w-0 grid-cols-1 gap-5 lg:gap-6">
          <ScheduleCard title="Lịch đón của bạn" bannerClassName={styles.banner} {...content[state]} />
          {state === "ready" && (
            <Card className="p-5 sm:p-6">
              <h2>Việc trong ngày</h2>
              <div className="mt-4 flex flex-wrap items-center gap-4 border-t border-line pt-5">
                <span className="rounded-xl bg-raised p-2.5 text-muted"><ListChecks size={20} aria-hidden="true" /></span>
                <div className="grow">
                  <p className="font-semibold">{sample.task.title}</p>
                  <p className="mt-1 text-caption text-muted">{sample.task.detail}</p>
                </div>
                <span className="rounded-full bg-warning/10 px-3 py-1 text-caption text-warning">
                  ● {sample.task.status}
                </span>
              </div>
            </Card>
          )}
        </div>
        {state === "ready" ? <Help /> : (
          <p id="support" tabIndex={-1} className="p-4 text-caption text-muted">
            Cần hỗ trợ? Hãy trả lời thư mời nhận việc để liên hệ phòng Nhân sự.
          </p>
        )}
      </div>
      <label className="mx-auto mt-10 flex w-fit max-w-full flex-wrap items-center justify-center gap-3 rounded-panel border border-line bg-surface px-4 py-2 text-caption text-muted shadow-sm">
        Dữ liệu mẫu
        <select className="min-h-control max-w-full rounded-control border border-field bg-surface px-3 text-ink"
          value={state} onChange={(event) => {
            setRefreshing(false);
            setState(event.target.value as Scenario);
          }}>
          {Object.entries(scenarios).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>
    </>
  );
}
