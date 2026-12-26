import type { ComponentProps } from "react";
import { cn } from "../../lib/utils";

export function Input({ className, ...props }: ComponentProps<"input">) {
  return (
    <input data-slot="input" className={cn(
      "min-h-control w-full min-w-0 rounded-control border border-field bg-surface px-3 py-2 placeholder:text-muted aria-invalid:border-error",
      className,
    )} {...props} />
  );
}
