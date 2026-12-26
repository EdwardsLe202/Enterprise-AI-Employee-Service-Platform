export function Brand() {
  return (
    <div className="flex min-w-0 items-center gap-2 font-semibold tracking-tight sm:text-lg">
      <svg aria-hidden="true" viewBox="0 0 36 36" className="size-8 max-w-[10vw] shrink-0">
        <rect width="36" height="36" rx="11" className="fill-action" />
        <g className="fill-on-action">
          <circle cx="18" cy="11" r="4" />
          <path d="M7 16q12 0 12 13Q7 28 7 16" opacity=".66" />
          <path d="M29 16Q17 16 17 29Q29 28 29 16" />
        </g>
      </svg>
      Cổng nhân viên
    </div>
  );
}
