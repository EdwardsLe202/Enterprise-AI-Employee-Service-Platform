import type { ReactNode } from "react";

export function PageHeading({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="mb-5 flex flex-wrap items-center justify-between gap-2 sm:mb-7">
      <h1>{title}</h1>
      <div className="flex flex-wrap items-center justify-between gap-2 max-sm:w-full sm:gap-5">
        {children}
      </div>
    </div>
  );
}
