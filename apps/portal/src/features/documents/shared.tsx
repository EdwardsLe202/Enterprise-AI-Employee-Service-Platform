import { useEffect, useRef, type ReactNode } from "react";
import { CheckCircle2, FilePenLine, Ban, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { statuses, type Revision } from "./types";

const badges = {
  APPROVED: [CheckCircle2, "text-success bg-success/10"],
  DRAFT: [FilePenLine, "text-warning bg-warning/10"],
  REVOKED: [Ban, "text-error bg-error/10"],
} as const;

export function Badge({ status }: Pick<Revision, "status">) {
  const [Icon, tone] = badges[status];
  return <span className={"inline-flex w-fit items-center gap-1.5 rounded-full px-3 py-1 text-caption font-semibold " + tone}>
    <Icon size={15} aria-hidden />{statuses[status]}
  </span>;
}

export function Panel({ title, busy, close, children }: {
  title: string; busy: boolean; close: () => void; children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current!;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog ref={ref} aria-labelledby="policy-title" onCancel={event => {
      event.preventDefault();
      if (!busy) close();
    }} className="m-auto max-h-[92dvh] w-[min(48rem,94vw)] rounded-2xl bg-surface text-ink shadow-xl backdrop:bg-black/45">
      <header className="sticky top-0 z-10 flex items-center justify-between gap-3 border-b border-line bg-surface px-4 py-3 sm:px-6">
        <h2 id="policy-title">{title}</h2>
        <Button variant="ghost" className="px-2" aria-label="Đóng" disabled={busy} onClick={close}><X size={20} /></Button>
      </header>
      <div className="grid min-w-0 gap-5 p-4 sm:p-6">{children}</div>
    </dialog>
  );
}

export function Markdown({ text }: { text: string }) {
  return <pre className="max-h-80 overflow-auto rounded-xl border border-line bg-page p-4 font-sans text-label font-normal leading-7 whitespace-pre-wrap [overflow-wrap:anywhere]">{text}</pre>;
}

export const selectStyle = "min-h-control min-w-0 rounded-control border border-field bg-surface px-3 text-label font-normal";
export const tabStyle = "rounded-none border-b-2 border-transparent px-2 text-muted hover:text-ink aria-pressed:border-[var(--accent)] aria-pressed:text-[var(--accent)]";
