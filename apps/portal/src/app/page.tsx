"use client";

import { useEffect, useState } from "react";
import { checkReadiness, type Readiness } from "../lib/api";
import { StatusGraphic } from "./status-graphic";

const messages = {
  checking: ["Đang kiểm tra…", "Đang kết nối với máy chủ và cơ sở dữ liệu."],
  ready: ["Hệ thống sẵn sàng", "Máy chủ và cơ sở dữ liệu đều đang hoạt động."],
  unavailable: ["Tạm gián đoạn", "Máy chủ đang chờ cơ sở dữ liệu. Vui lòng thử lại sau ít phút."],
  unreachable: ["Mất kết nối", "Không thể kết nối với máy chủ API. Vui lòng thử lại sau ít phút."],
};

export default function Home() {
  const [status, setStatus] = useState<Readiness | "checking">("checking");
  const [lastCheck, setLastCheck] = useState<Date>();
  const checking = status === "checking";
  const [title, description] = messages[status];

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
    <main>
      <header>
        <svg aria-hidden="true" viewBox="0 0 36 36" width="36" height="36">
          <rect width="36" height="36" rx="11" fill="#006c60" />
          <circle cx="18" cy="11" r="4" fill="white" />
          <path d="M7 16q12 0 12 13Q7 28 7 16" fill="#83edc7" />
          <path d="M29 16Q17 16 17 29Q29 28 29 16" fill="white" />
        </svg>
        Cổng nhân viên
      </header>
      <section data-status={status}>
        <div className="summary" role="status" aria-atomic="true">
          <div>
            <p className="label">Trạng thái hệ thống</p>
            <h1>{title}</h1>
            <p>{description}</p>
          </div>
          <StatusGraphic status={status} />
        </div>
        <footer>
          <div className="timestamp">
            <svg aria-hidden="true" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="9" />
              <path d="M12 7v5l3 2" />
            </svg>
            <span>Kiểm tra lần cuối{" "}
              <time dateTime={lastCheck?.toISOString()}>
                {lastCheck?.toLocaleTimeString("vi-VN") ?? "—"}
              </time>
            </span>
          </div>
          <button disabled={checking} onClick={() => setStatus("checking")}>
            <svg aria-hidden="true" viewBox="0 0 24 24">
              <path d="M20 10a8.2 8.2 0 1 0-.8 6M20 4v6h-6" />
            </svg>
            Thử lại
          </button>
        </footer>
      </section>
    </main>
  );
}
