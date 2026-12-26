"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, ChevronDown } from "lucide-react";
import { CodeForm } from "@/components/shared/code-form";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { notifySessionChange, post } from "./session";
import styles from "./invitation.module.css";

export function Invitation() {
  const [token, setToken] = useState<string>();
  const [localHR, setLocalHR] = useState(false);
  const [challenge, setChallenge] = useState("");
  const [pending, setPending] = useState(false);
  const [failed, setFailed] = useState(false);
  const busy = useRef(false);
  const router = useRouter();
  const form = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function openLink() {
      const params = new URLSearchParams(location.hash.slice(1));
      const secret = params.get("hr") || params.get("token");
      if (secret) setLocalHR(!!params.get("hr"));
      if (location.hash) history.replaceState(history.state, "", location.pathname);
      if (secret) {
        setChallenge("");
        setFailed(false);
        setToken(secret);
      } else {
        setToken(current => current ?? "");
      }
    }
    openLink();
    window.addEventListener("hashchange", openLink);
    return () => window.removeEventListener("hashchange", openLink);
  }, []);

  useEffect(() => {
    if (challenge) form.current?.querySelector("input")?.focus();
  }, [challenge]);

  async function send() {
    if (!token || busy.current) return;
    busy.current = true;
    setPending(true);
    setFailed(false);
    setChallenge("");
    try {
      if (localHR) {
        const response = await post("/auth/local-hr", { token });
        if (!response.ok) throw new Error();
        notifySessionChange();
        window.location.replace("/hr");
        return;
      }
      const response = await post("/auth/invitations/challenge", { token });
      if (response.status !== 202) throw new Error();
      setChallenge((await response.json()).challenge_id);
    } catch {
      setFailed(true);
    } finally {
      busy.current = false;
      setPending(false);
    }
  }

  async function verify(otp: string): Promise<"verified" | "invalid"> {
    busy.current = true;
    setPending(true);
    try {
      const response = await post("/auth/invitations/verify", { challenge_id: challenge, otp });
      if (response.status === 401) return "invalid";
      if (!response.ok) throw new Error();
      notifySessionChange();
      router.replace("/dashboard");
      return "verified";
    } finally {
      busy.current = false;
      setPending(false);
    }
  }

  if (localHR) return (
    <Card className="grid w-full max-w-md gap-5 p-8 text-center shadow-panel">
      <h1>Không gian nhân sự</h1>
      <p className="text-muted">Bạn đang mở tài khoản HR mẫu của Linh trên máy này.</p>
      <Button onClick={send} disabled={pending}>{pending ? "Đang mở…" : "Vào trang nhân sự"}</Button>
      {failed && <p role="alert" className="text-error">Liên kết không còn hiệu lực. Hãy tạo liên kết mới.</p>}
    </Card>
  );

  return (
    <Card className="w-full max-w-[28rem] px-5 py-7 text-center shadow-panel sm:p-10">
      {!challenge && <div aria-hidden="true" className={styles.letter} />}
      <h1>{challenge ? "Nhập mã xác minh" : token ? "Chào mừng bạn!" : "Thư mời nhận việc"}</h1>
      {challenge ? (
        <div ref={form} className="mt-6 text-left">
          <CodeForm key={challenge} onVerify={verify} submitLabel="Xác minh và xem lịch"
            hint="Nhập 6 chữ số trong email xác minh mới nhất." />
        </div>
      ) : (
        <p className="mt-4 text-pretty text-muted">
          {token === undefined ? "Đang kiểm tra liên kết…" : token
            ? "Xác minh email để xem giờ hẹn, địa điểm và người đón bạn trong ngày đầu đi làm."
            : "Hãy mở liên kết trong email mời nhận việc để đăng nhập và xem lịch đón."}
        </p>
      )}
      {token && (
        <Button className="mt-5 w-full py-3" variant={challenge ? "ghost" : "default"}
          onClick={send} aria-disabled={pending}>
          {challenge ? "Gửi lại mã" : pending ? "Đang gửi…" : "Gửi mã xác minh"}
          {!challenge && <ArrowRight size={18} aria-hidden="true" />}
        </Button>
      )}
      {failed && <p role="alert" className="mt-3 text-error">Chưa thể gửi mã. Vui lòng thử lại.</p>}
      <details className="group mt-4 border-t border-line pt-2">
        <summary className="flex min-h-control cursor-pointer items-center justify-center gap-2 text-caption">
          Không nhận được mã hoặc thư mời đã hết hạn?
          <ChevronDown size={16} aria-hidden="true" className="shrink-0 group-open:rotate-180" />
        </summary>
        <p className="text-caption text-muted">
          Kiểm tra thư rác. Nếu vẫn chưa nhận được mã, hãy trả lời email mời nhận việc để phòng Nhân sự gửi lại thư mời.
        </p>
      </details>
    </Card>
  );
}
