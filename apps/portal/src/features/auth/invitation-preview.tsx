"use client";

import { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowRight, ChevronDown } from "lucide-react";
import { CodeForm } from "@/components/shared/code-form";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import styles from "./invitation.module.css";

const sampleCode = "042715";

export function InvitationPreview() {
  const [entering, setEntering] = useState(false);
  const router = useRouter();
  const heading = useRef<HTMLHeadingElement>(null);

  function changeStep(next: boolean) {
    setEntering(next);
    heading.current?.focus();
  }

  function verify(code: string) {
    if (code !== sampleCode) return Promise.resolve("invalid" as const);
    router.replace("/dashboard");
    return Promise.resolve("verified" as const);
  }

  return (
    <Card className="w-full max-w-[28rem] px-5 py-7 text-center shadow-panel sm:p-10">
      {entering ? (
        <Button variant="ghost" className="mb-3 flex px-1" onClick={() => changeStep(false)}>
          <ArrowLeft size={18} aria-hidden="true" /> Thư mời nhận việc
        </Button>
      ) : <div aria-hidden="true" className={styles.letter} />}
      <h1 ref={heading} tabIndex={-1} className="outline-none">
        {entering ? "Nhập mã xác minh" : "Chào mừng bạn!"}
      </h1>
      {entering ? (
        <div className="mt-6 text-left">
          <CodeForm
            onVerify={verify}
            submitLabel="Xác minh và xem lịch"
            hint={`Nhập mã mẫu ${sampleCode} để xem lịch đón.`}
          />
        </div>
      ) : (
        <>
          <p className="mt-4 text-pretty text-muted">
            Xem giờ hẹn, địa điểm và người đón bạn trong ngày đầu đi làm.
          </p>
          <Button className="mt-7 w-full py-3" onClick={() => changeStep(true)}>
            Nhận mã mẫu <ArrowRight size={18} aria-hidden="true" />
          </Button>
        </>
      )}
      <p className="mt-4 text-caption text-muted">Bản xem trước · Không gửi email</p>
      <details className="group mt-3 border-t border-line pt-2">
        <summary className="flex min-h-control cursor-pointer items-center justify-center gap-2 text-caption">
          Thư mời đã hết hạn?
          <ChevronDown size={16} aria-hidden="true" className="group-open:rotate-180" />
        </summary>
        <p className="text-caption text-muted">
          Hãy trả lời email mời nhận việc để phòng Nhân sự gửi lại thư mời.
        </p>
      </details>
    </Card>
  );
}
