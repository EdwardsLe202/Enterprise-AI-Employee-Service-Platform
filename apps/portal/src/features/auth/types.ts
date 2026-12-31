export type Profile = {
  display_name: string;
  start_date: string;
  today: string;
  csrf_token: string;
  capabilities: string[];
  office: { name: string; timezone: string };
};
