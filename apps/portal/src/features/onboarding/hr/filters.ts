import type { Employee } from "./types";
import { search } from "./format";

export const filters = [
  ["Tất cả", () => true],
  ["Cần gửi thư", (row: Employee) => row.invitation_status !== "sent"],
  ["Chưa có lịch", (row: Employee) => !row.appointment_count],
  ["Có thư và lịch", (row: Employee) => row.appointment_count && row.invitation_status === "sent"],
] as const;

type Selection = { query: string; filter: number; reverse: boolean; grid: boolean; page: number };

export function selectPage(
  employees: Employee[],
  { query, filter, reverse, grid, page }: Selection,
) {
  const term = search(query);
  const rows = employees.filter((row) =>
    search([row.display_name, row.employee_no, row.manager, row.department].join(" ")).includes(
      term,
    ),
  );
  const matches = rows.filter(filters[filter][1]);
  if (reverse) matches.reverse();
  const size = grid ? 9 : 8;
  const last = Math.max(0, Math.ceil(matches.length / size) - 1);
  const current = Math.min(page, last);
  const start = current * size;
  const visible = matches.slice(start, start + size);
  return { rows, matches, current, last, start, visible };
}
