"use client";

import { request } from "@/features/auth/session";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { CalendarDays, CircleHelp, LogOut, Menu, X } from "lucide-react";
import { ThemeToggle } from "@/app/theme-toggle";
import { Brand } from "./brand";

export function WorkspaceHeader() {
  const [open, setOpen] = useState(false);
  const [signingOut, setSigningOut] = useState(false);
  const [failed, setFailed] = useState(false);

  async function signOut() {
    if (signingOut) return;
    setSigningOut(true);
    setFailed(false);
    try {
      const me = await request("/me");
      if (me.status !== 401) {
        if (!me.ok) throw new Error();
        const result = await request("/auth/session", {
          method: "DELETE",
          headers: { "X-CSRF-Token": (await me.json()).csrf_token },
        });
        if (!result.ok && result.status !== 401) throw new Error();
      }
      window.location.replace("/invitation");
    } catch {
      setFailed(true);
      setSigningOut(false);
    }
  }

  const toggle = useRef<HTMLButtonElement>(null);
  const header = useRef<HTMLElement>(null);

  useEffect(() => {
    if (!open) return;
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setOpen(false);
        toggle.current?.focus();
      }
    }
    function outside(event: Event) {
      if (event.target instanceof Node && !header.current?.contains(event.target)) setOpen(false);
    }
    const desktop = window.matchMedia("(min-width: 48rem)");
    function reset() { setOpen(false); }
    document.addEventListener("keydown", onKey);
    document.addEventListener("pointerdown", outside);
    document.addEventListener("focusin", outside);
    desktop.addEventListener("change", reset);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("focusin", outside);
      desktop.removeEventListener("change", reset);
    };
  }, [open]);

  return (
    <header ref={header} className="border-b border-line bg-surface">
      <div className="mx-auto flex max-w-[76rem] flex-wrap items-center gap-2 px-gutter py-3 md:py-4">
        <Brand />
        <div className="ml-auto flex gap-1">
          <ThemeToggle />
          <button ref={toggle} type="button" className="hover:bg-raised md:hidden"
            aria-label="Menu" aria-expanded={open} aria-controls="workspace-nav"
            onClick={() => setOpen(!open)}>
            {open ? <X aria-hidden="true" /> : <Menu aria-hidden="true" />}
          </button>
        </div>
        <nav id="workspace-nav" aria-label="Không gian làm việc"
          className={`${open ? "flex" : "hidden"} w-full flex-col gap-1 md:flex md:w-auto md:flex-row md:items-center`}
          onClick={() => setOpen(false)}>
          <Link href="/dashboard" aria-current="page" className="flex min-h-control items-center gap-2 rounded-control bg-raised px-4 text-label">
            <CalendarDays size={18} aria-hidden="true" /> Lịch đón
          </Link>
          <a href="#support" className="flex min-h-control items-center gap-2 rounded-control px-4 text-caption text-muted hover:bg-raised">
            <CircleHelp size={18} aria-hidden="true" /> Trợ giúp
          </a>
          <button type="button" onClick={signOut} aria-disabled={signingOut} className="flex min-h-control items-center gap-2 rounded-control px-4 text-caption text-muted hover:bg-raised">
            <LogOut size={18} aria-hidden="true" /> {signingOut ? "Đang đăng xuất…" : "Đăng xuất"}
          </button>
        </nav>
      </div>
      {failed && <p className="pb-3 text-center text-error" role="alert">Chưa đăng xuất được. Vui lòng thử lại.</p>}
    </header>
  );
}
