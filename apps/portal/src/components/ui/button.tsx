import type { ComponentProps } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "../../lib/utils";

const buttonVariants = cva(
  "px-4 py-2 aria-disabled:bg-raised aria-disabled:text-muted aria-disabled:hover:bg-raised",
  {
    variants: {
      variant: {
        default: "bg-action text-on-action hover:bg-action-hover",
        outline: "border border-line bg-surface hover:bg-raised",
        secondary: "bg-raised hover:underline",
        ghost: "text-muted hover:bg-raised hover:text-ink",
      },
    },
    defaultVariants: { variant: "default" },
  },
);

export function Button({
  className, variant, type = "button", ...props
}: ComponentProps<"button"> & VariantProps<typeof buttonVariants>) {
  return (
    <button data-slot="button" type={type}
      className={cn(buttonVariants({ variant }), className)} {...props} />
  );
}
