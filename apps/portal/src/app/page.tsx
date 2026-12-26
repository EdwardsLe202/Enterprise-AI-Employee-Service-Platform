"use client";

import { PublicLayout } from "@/components/layouts/public-layout";
import { Button } from "@/components/ui/button";
import { useEffect, useState } from "react";
import { checkReadiness, type Readiness } from "../lib/api";
import { StatusGraphic } from "./status-graphic";

const messages = {
  checking: {
    title: "Đang kiểm tra…",
    detail: "Đang kết nối với máy chủ và cơ sở dữ liệu.",
    tone: "text-info",
  },
  ready: {
    title: "Hệ thống sẵn sàng",
    detail: "Máy chủ và cơ sở dữ liệu đều đang hoạt động.",
    tone: "text-success",
  },
  unavailable: {
    title: "Tạm gián đoạn",
    detail: "Máy chủ đang chờ cơ sở dữ liệu. Vui lòng thử lại sau ít phút.",
    tone: "text-warning",
  },
  unreachable: {
    title: "Mất kết nối",
    detail: "Không thể kết nối với máy chủ API. Vui lòng thử lại sau ít phút.",
    tone: "text-error",
  },
};

export default function Home() {
  const [status, setStatus] = useState<Readiness | "checking">("checking");
  const [lastCheck, setLastCheck] = useState<Date>();
  const checking = status === "checking";
  const { title, detail, tone } = messages[status];

  useEffect(() => {
    if (!checking) return;
    let active = true;
    checkReadiness().then((result) => {
      if (active) {
        setStatus(result);
        setLastCheck(new Date());
      }
    });
    return () => { active = false; };
  }, [checking]);

  return (
    <PublicLayout>
      <section
        aria-label="Trạng thái hệ thống"
        data-status={status}
        className="w-full min-w-0 max-w-lg rounded-panel border border-line bg-surface px-gutter shadow-panel"
      >
        <div role="status" aria-atomic="true" className="flex flex-col items-center gap-3 py-8 text-center">
          <div className={tone}>
            <StatusGraphic status={status} />
          </div>
          <p className="text-caption text-muted">Trạng thái hệ thống</p>
          <h1>{title}</h1>
          <p className="max-w-sm text-muted text-pretty">{detail}</p>
        </div>
        <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-line py-6">
          <p className="grow text-center text-caption text-muted sm:text-left">
            Kiểm tra lần cuối{" "}
            <time className="font-semibold tabular-nums" dateTime={lastCheck?.toISOString()}>
              {lastCheck?.toLocaleTimeString("vi-VN") ?? "—"}
            </time>
          </p>
          <Button
            type="button"
            aria-disabled={checking}
            onClick={() => { if (!checking) setStatus("checking"); }}
            className="w-full px-3 py-3 sm:w-auto sm:px-5"
          >
            <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
              strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"
              className={checking ? "size-5 shrink-0 motion-safe:animate-spin" : "size-5 shrink-0"}>
              <path d="M20 10a8.2 8.2 0 1 0-.8 6M20 4v6h-6" />
            </svg>
            {checking ? "Đang kiểm tra" : "Thử lại"}
          </Button>
        </footer>
      </section>
    </PublicLayout>
  );
}
