// Entries are defined by the application. The API only supplies permission names.
export type Destination = {
  label: string;
  href: string;
  requires: readonly string[];
};

export const destinations = [
  { label: "Lịch đón", href: "/dashboard", requires: ["view_own_schedule"] },
  { label: "Công việc", href: "/dashboard#tasks", requires: ["view_own_schedule", "view_own_tasks"] },
  { label: "Trợ giúp", href: "/dashboard#support", requires: ["view_own_schedule"] },
  { label: "Nhóm của tôi", href: "/manager", requires: ["view_reports"] },
  { label: "Tiếp nhận", href: "/hr", requires: ["manage_onboarding"] },
  { label: "Chính sách", href: "/hr/documents", requires: ["manage_documents"] },
] as const satisfies readonly Destination[];

export function available<T extends Destination>(entries: readonly T[], capabilities: unknown): T[] {
  if (!Array.isArray(capabilities) || !capabilities.every(item => typeof item === "string")) return [];
  const granted = new Set(capabilities);
  return entries.filter(entry => entry.requires.length > 0 && entry.requires.every(key => granted.has(key)));
}
