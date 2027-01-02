export const roles = { EMPLOYEE: "Nhân viên", INVITEE: "Người được mời" };
export const statuses = { DRAFT: "Bản nháp", APPROVED: "Đã duyệt", REVOKED: "Đã thu hồi" };
export const outcomes = {
  created: "Đã tạo bản nháp", unchanged: "Không thay đổi",
  conflicting: "Trùng mã hoặc khác nội dung", invalid: "Dữ liệu không hợp lệ",
};

export type Office = { id: string; name: string };
export type Scope = {
  valid_from_date: string;
  valid_to_date: string | null;
  audiences: { office_id: string; audience_code: keyof typeof roles }[];
};
export type Revision = Scope & {
  id: string;
  document_id: string;
  document_version: number;
  code: string;
  title: string;
  revision: number;
  filename: string;
  media_type: string;
  byte_count: number;
  extraction_status: "NOT_REQUIRED" | "UPLOADED";
  status: keyof typeof statuses;
  approved_at: string | null;
  revoked_at: string | null;
  replaced_by: string | null;
  job_action: "INDEX" | "REMOVE" | null;
  job_status: "PENDING" | "PROCESSING" | "DONE" | "FAILED" | null;
};
export type Preview = Revision & {
  markdown: string | null;
  evidence: Record<string, unknown>;
  faqs: { clause: string; question: string; answer: string }[];
};
export type Page = { items: Revision[]; next_cursor: string | null };
export type Filters = { search: string; office_id: string; audience_code: string; status: string };
export type Draft = { code: string; title: string; filename: string; markdown: string; file?: File };
export type RowResult = {
  row: number;
  outcome: keyof typeof outcomes;
  version_id: string | null;
  error: string | null;
};
export type ImportResults = { items: RowResult[] };
export type Action =
  | { kind: "edit"; scope: Scope }
  | { kind: "upload"; scope: Scope; revision: number; file: File }
  | { kind: "approve"; replace_version_id?: string }
  | { kind: "revoke" };
