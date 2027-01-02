import { z } from "zod";
import type { Draft, Scope } from "./types";

const audience = z.string().transform((key, context) => {
  const [office_id, audience_code] = key.split(":");
  if (!office_id || (audience_code !== "EMPLOYEE" && audience_code !== "INVITEE")) {
    context.addIssue({ code: "custom", message: "Chọn lại đối tượng." });
    return z.NEVER;
  }
  return { office_id, audience_code } as Scope["audiences"][number];
});

export const formSchema = z.object({
  valid_from_date: z.iso.date("Chọn ngày bắt đầu."),
  valid_to_date: z.union([z.literal(""), z.iso.date("Ngày kết thúc không hợp lệ.")]),
  audiences: z.array(audience).min(1, "Chọn ít nhất một đối tượng.").max(100, "Tối đa 100 lựa chọn."),
  rows: z.array(z.object({
    code: z.string().trim().regex(/^[A-Z][A-Z0-9_-]{0,63}$/, "Bắt đầu bằng A–Z, tối đa 64 ký tự A–Z, 0–9, _ hoặc -."),
    title: z.string().trim().min(1, "Nhập tiêu đề.").max(240, "Tối đa 240 ký tự."),
    filename: z.string(),
    markdown: z.string(),
    file: z.instanceof(File).optional(),
  })),
}).refine(data => !data.valid_to_date || data.valid_to_date > data.valid_from_date, {
  path: ["valid_to_date"], message: "Ngày kết thúc phải sau ngày bắt đầu.",
});

export type FormValues = z.input<typeof formSchema>;
export type Validated = z.output<typeof formSchema>;

export function defaults(today: string, current?: Scope): FormValues {
  return {
    valid_from_date: current?.valid_from_date ?? today,
    valid_to_date: current?.valid_to_date ?? "",
    audiences: current?.audiences.map(a => a.office_id + ":" + a.audience_code) ?? [],
    rows: [],
  };
}

export async function readDraft(file: File): Promise<Draft> {
  if (!/\.(md|pdf|docx)$/i.test(file.name) || file.name.length > 160 || /[/\\\0]/.test(file.name)) {
    throw new Error("Chọn tệp .md, .pdf hoặc .docx có tên tối đa 160 ký tự.");
  }
  const binary = !/\.md$/i.test(file.name);
  if (binary) {
    if (file.size > 10 * 1024 * 1024) throw new Error("Tệp vượt 10 MiB.");
    const prefix = await file.slice(0, 5).text();
    if (/\.pdf$/i.test(file.name) ? prefix !== "%PDF-" : !prefix.startsWith("PK\x03\x04")) {
      throw new Error("Tệp hỏng hoặc sai định dạng. Hãy xuất lại bản không có mật khẩu.");
    }
  }
  const markdown = binary ? "" : await readMarkdown(file);
  const stem = file.name.slice(0, file.name.lastIndexOf("."));
  const guess = stem.toUpperCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/Đ/g, "D")
    .replace(/[^A-Z0-9_-]+/g, "-").slice(0, 64);
  const code = /^[A-Z]/.test(guess) ? guess : ("DOC-" + guess).slice(0, 64);
  const title = markdown.match(/^#\s+(.+)$/m)?.[1]?.trim() || stem;
  return { code, title, markdown, filename: file.name, ...(binary && { file }) };
}

async function readMarkdown(file: File) {
  if (file.size > 512 * 1024) throw new Error("Tệp vượt 512 KiB.");
  let markdown: string;
  try {
    markdown = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(await file.arrayBuffer());
  } catch {
    throw new Error("Không đọc được tệp UTF-8.");
  }
  if (!markdown.trim() || /[\x00-\x08\x0b\x0c\x0e-\x1f]/.test(markdown)) {
    throw new Error("Tệp trống hoặc có ký tự điều khiển.");
  }
  return markdown;
}

export function fileSummary(row: Draft) {
  return fileInfo(row.filename, row.file?.size ?? new Blob([row.markdown]).size);
}

export function fileInfo(name: string, size: number) {
  const type = name.split(".").pop()?.toUpperCase();
  return (type === "MD" ? "Markdown" : type) + " · " + size.toLocaleString("vi-VN") + " byte";
}

export const evidenceSchema = z.object({
  changes: z.object({ adaptation: z.string() }).optional(),
  files: z.record(z.string(), z.object({
    publisher: z.string(), path: z.string(), url: z.string(), license: z.string(),
  })),
  rules: z.record(z.string(), z.object({
    passages: z.array(z.object({
      file_id: z.string(), line_start: z.number(), line_end: z.number(),
      original_meaning: z.string(), heading_path: z.array(z.string()),
    })),
  })),
});
