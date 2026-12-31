export type Task = {
  id: string;
  label: string;
  responsible_role: string;
  due_at: string | null;
  completed_at: string | null;
  can_complete: boolean;
};

type Appointment = {
  id: string;
  kind: "WELCOME" | "ORIENTATION";
  starts_at: string;
  ends_at: string;
  location: string;
};

export type Report = {
  id: string;
  display_name: string;
  employee_no: string;
  office: string;
  timezone: string;
  start_date: string;
  manager: string | null;
  appointments: Appointment[];
  tasks: Task[];
};

export type Page = { items: Report[]; next_cursor: string | null };
export type Completion = { id: string; key: string };
