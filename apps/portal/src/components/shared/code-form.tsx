"use client";

import { useId, useRef, useState, type FormEvent } from "react";
import { Button } from "../ui/button";
import { Input } from "../ui/input";
import { Label } from "../ui/label";

type CodeFormProps = {
  onVerify: (code: string) => Promise<"verified" | "invalid" | "expired">;
  submitLabel: string;
  hint: string;
  initialCode?: string;
};

export function CodeForm({ onVerify, submitLabel, hint, initialCode = "" }: CodeFormProps) {
  const id = useId();
  const field = useRef<HTMLInputElement>(null);
  const locked = useRef(false);
  const [code, setCode] = useState(initialCode);
  const [error, setError] = useState("");
  const [phase, setPhase] = useState<"idle" | "pending" | "verified">("idle");

  function fail(message: string) {
    locked.current = false;
    setPhase("idle");
    setError(message);
    field.current?.focus();
    field.current?.select();
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (locked.current) return;
    if (!/^\d{6}$/.test(code)) return fail("Vui lòng nhập đủ 6 chữ số.");

    locked.current = true;
    setPhase("pending");
    setError("");
    try {
      const result = await onVerify(code);
      if (result === "verified") {
        setCode("");
        setPhase("verified");
      } else {
        fail(result === "expired" ? "Mã đã hết hạn. Hãy yêu cầu mã mới." : "Mã chưa đúng hoặc đã hết hạn. Hãy thử lại hoặc liên hệ Nhân sự để nhận thư mời mới.");
      }
    } catch {
      fail("Chưa thể xác minh. Vui lòng thử lại.");
    }
  }

  return (
    <form onSubmit={submit} className="@container grid gap-5">
      <div className="grid gap-2">
        <Label htmlFor={id}>Mã xác minh</Label>
        <Input
          ref={field}
          id={id}
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={6}
          placeholder="––––––"
          className="py-3 text-center text-xl font-semibold tracking-[.24em] tabular-nums @max-[10rem]:px-1 @max-[10rem]:tracking-normal"
          aria-describedby={`${id}-hint ${id}-error`}
          aria-invalid={!!error}
          readOnly={phase !== "idle"}
          value={code}
          onChange={(event) => { setCode(event.target.value); setError(""); }}
        />
        <p id={`${id}-hint`} className="text-caption text-muted">{hint}</p>
        <p id={`${id}-error`} className="text-caption text-error empty:sr-only" role="alert">{error}</p>
      </div>
      <Button type="submit" aria-disabled={phase !== "idle"} className="py-3">
        <span role="status">
          {phase === "pending" ? "Đang xác minh…" : phase === "verified" ? "Đã xác minh" : submitLabel}
        </span>
      </Button>
    </form>
  );
}
