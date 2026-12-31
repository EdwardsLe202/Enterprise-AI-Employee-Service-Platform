type Meeting = {
  id: string;
  starts_at: string;
  ends_at: string;
  kind: string;
  location: string;
  manager: string | null;
};
export type Schedule = { date: string; as_of_at: string; appointments: Meeting[] };
export type Task = {
  id: string;
  label: string;
  responsible_role: string;
  due_at: string | null;
  completed_at: string | null;
};
