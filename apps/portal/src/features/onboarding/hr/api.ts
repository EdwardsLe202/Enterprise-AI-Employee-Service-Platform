import { request } from "@/features/auth/session";

type Option = { id: string; name: string };
export type Directory = {
  offices: (Option & { timezone: string })[];
  departments: Option[];
  managers: (Option & { employee_no: string; office_id: string })[];
  invitation_ttl_hours: number;
};
export type Employee = {
  id: string;
  employee_no: string;
  display_name: string;
  office_id: string;
  office: string;
  timezone: string;
  start_date: string;
  department: string | null;
  manager: string | null;
  invitation_status: "sent" | "none" | "revoked" | "expired";
  appointment_count: number;
};
export type Meeting = {
  id: string;
  kind: "WELCOME" | "ORIENTATION";
  starts_at: string;
  ends_at: string;
  location: string;
  version: number;
};
export type Detail = Employee & {
  invitation: { id: string; recipient: string; expires_at: string } | null;
  appointments: Meeting[];
};
export type Change = { method: "PATCH" | "POST"; data: object; key: string };
export type Api = <T>(path: string, change?: Change) => Promise<T>;
export class HRFailure extends Error {
  constructor(
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

export function client(csrf: string, deny: () => void): Api {
  return async (path, change) => {
    const result = await request("/hr" + path, {
      method: change?.method ?? "GET",
      headers: {
        "X-CSRF-Token": csrf,
        ...(change && { "Content-Type": "application/json", "Idempotency-Key": change.key }),
      },
      body: change ? JSON.stringify(change.data) : undefined,
    });
    if (result.status === 401) location.replace("/invitation");
    if (result.status === 403) deny();
    if (!result.ok) {
      const error = (await result.json().catch(() => null))?.error;
      throw new HRFailure(error?.type, error?.message ?? "Chưa thể kết nối. Vui lòng thử lại.");
    }
    return result.json();
  };
}

export function search(value: string) {
  return value.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replaceAll("đ", "d").trim();
}

export function day(value: string) {
  return value.slice(0, 10).split("-").reverse().join("/");
}
