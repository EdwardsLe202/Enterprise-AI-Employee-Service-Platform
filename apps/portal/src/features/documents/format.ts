import { roles, type Revision, type Office, type Scope } from "./types";

export function eventDate(value: string, timeZone: string) {
  return new Intl.DateTimeFormat("vi-VN", { timeZone, dateStyle: "short" }).format(new Date(value));
}

function day(value: string) {
  return value.slice(0, 10).split("-").reverse().join("/");
}

export function period(row: Scope) {
  return "Từ " + day(row.valid_from_date) +
    (row.valid_to_date ? " đến trước " + day(row.valid_to_date) : "");
}

export function audienceNames(row: Scope, offices: Office[]) {
  return offices.flatMap(office => {
    const names = row.audiences.filter(a => a.office_id === office.id).map(a => roles[a.audience_code]);
    return names.length ? [office.name + " · " + names.join(", ")] : [];
  });
}

const jobs = { PENDING: "đang chờ", PROCESSING: "đang xử lý", DONE: "hoàn tất", FAILED: "thất bại" };

export function job(row: Revision) {
  if (!row.job_status) return "";
  return (row.job_action === "INDEX" ? "Lập chỉ mục " : "Gỡ chỉ mục ") + jobs[row.job_status];
}
