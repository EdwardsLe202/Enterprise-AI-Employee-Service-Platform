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
  department_id: string | null;
  manager_id: string | null;
  valid_from_at: string | null;
  version: number;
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

export type Mode = "new" | "detail" | "invite" | "revoke" | "schedule" | "transfer";
