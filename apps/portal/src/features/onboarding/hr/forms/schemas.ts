import { z } from "zod";
import { instant } from "../time";

export const profileSchema = z.object({
  display_name: z.string().trim().min(1, "Nhập họ và tên.").max(120),
  employee_no: z
    .string()
    .max(32)
    .regex(/^[A-Za-z0-9_-]+$/, "Mã nhân viên không hợp lệ."),
  start_date: z.iso.date("Ngày nhận việc không hợp lệ."),
  office_id: z.string().min(1, "Chọn văn phòng."),
  department_id: z.string().min(1, "Chọn phòng ban."),
  manager_id: z
    .string("Chọn một người quản lý trong danh sách.")
    .min(1, "Chọn một người quản lý trong danh sách."),
});

export function scheduleSchema(zone: string) {
  return z
    .object({
      kind: z.enum(["WELCOME", "ORIENTATION"]),
      starts_at: z.string(),
      ends_at: z.string(),
      location: z.string().trim().min(1, "Nhập địa điểm.").max(160),
    })
    .transform((values, ctx) => {
      let field = "starts_at";
      try {
        const starts_at = instant(values.starts_at, zone);
        field = "ends_at";
        const ends_at = instant(values.ends_at, zone);
        if (ends_at > starts_at) return { ...values, starts_at, ends_at };
        ctx.addIssue({
          code: "custom",
          path: [field],
          message: "Giờ kết thúc phải sau giờ bắt đầu.",
        });
      } catch {
        ctx.addIssue({
          code: "custom",
          path: [field],
          message: "Giờ không hợp lệ tại văn phòng. Hãy chọn giờ khác.",
        });
      }
      return z.NEVER;
    });
}

export type ProfileValues = z.infer<typeof profileSchema>;
export type ScheduleValues = z.infer<ReturnType<typeof scheduleSchema>>;

export function transferSchema(zone: string) {
  return z
    .object({
      manager_id: z.string().min(1, "Chọn quản lý mới."),
      department_id: z.string().min(1, "Chọn phòng ban."),
      effective: z.string(),
    })
    .transform(({ effective, ...fields }, ctx) => {
      if (!effective) return { ...fields, valid_from_at: "now" };
      try {
        const valid_from_at = instant(effective, zone);
        if (Date.parse(valid_from_at) > Date.now()) return { ...fields, valid_from_at };
      } catch {
        // An invalid local time cannot be scheduled.
      }
      ctx.addIssue({
        code: "custom",
        path: ["effective"],
        message: "Chọn giờ hợp lệ trong tương lai hoặc để trống để đổi ngay.",
      });
      return z.NEVER;
    });
}
