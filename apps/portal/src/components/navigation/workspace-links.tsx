"use client";

import { useEffect, useState } from "react";
import { LibraryBig, UserRoundCheck, CalendarDays, CircleHelp, ListChecks, UsersRound } from "lucide-react";
import type { destinations } from "./destinations";

export type WorkspaceLinks = readonly (typeof destinations)[number][];
const icons = {
  "/hr/documents": LibraryBig,
  "/hr": UsersRound,
  "/manager": UserRoundCheck,
  "/dashboard": CalendarDays,
  "/dashboard#tasks": ListChecks,
  "/dashboard#support": CircleHelp,
};

export function NavigationLinks({ links }: { links: WorkspaceLinks }) {
  const [current, setCurrent] = useState("");
  useEffect(() => {
    function update() { setCurrent(location.pathname + location.hash); }
    update();
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);

  return links.map(({ label, href }) => {
    const Icon = icons[href];
    return (
      <a key={href} href={href} aria-current={current === href ? "location" : undefined}
        className="flex min-h-control items-center gap-2 rounded-control px-3 md:px-2 lg:px-3 text-caption text-muted hover:bg-raised aria-[current]:bg-raised aria-[current]:font-semibold aria-[current]:text-ink">
        <Icon size={18} aria-hidden="true" /> {label}
      </a>
    );
  });
}
