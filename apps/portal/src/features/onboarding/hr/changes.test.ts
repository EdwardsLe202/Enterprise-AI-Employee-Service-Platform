import { expect, it } from "vitest";
import { prepareSubmission } from "./changes";
import { profileSchema, scheduleSchema } from "./forms/schemas";

it("reuses the invitation expiry and key only for the same submission", () => {
  const command = {
    mode: "invite",
    employeeId: "one",
    recipient: "an@example.test",
    ttlHours: 48,
  } as const;
  const first = prepareSubmission(command);
  expect(prepareSubmission(command, first)).toBe(first);
  const other = prepareSubmission({ ...command, recipient: "binh@example.test" }, first);
  expect(other.change.key).not.toBe(first.change.key);
});

it("rejects a missing manager and a blank profile name", () => {
  const profile = {
    display_name: "An",
    employee_no: "EMP001",
    start_date: "2027-01-04",
    department_id: "eng",
    office_id: "hn",
    manager_id: "manager",
  };
  expect(profileSchema.safeParse(profile).success).toBe(true);
  expect(profileSchema.safeParse({ ...profile, manager_id: undefined }).success).toBe(false);
  expect(profileSchema.safeParse({ ...profile, display_name: " " }).success).toBe(false);
});

it("checks the office times and sends only editable fields plus the original version", () => {
  const schema = scheduleSchema("Asia/Ho_Chi_Minh");
  const input = {
    kind: "WELCOME",
    location: " Sảnh ",
    starts_at: "2027-01-04T09:00",
    ends_at: "2027-01-04T09:30",
  };
  expect(schema.safeParse({ ...input, ends_at: input.starts_at }).success).toBe(false);
  expect(schema.safeParse({ ...input, location: " " }).success).toBe(false);
  const values = schema.parse(input);
  const { change } = prepareSubmission({
    mode: "schedule",
    employeeId: "one",
    officeId: "hn",
    values,
    meeting: { ...values, id: "appointment", version: 3 },
  });
  expect(change.method).toBe("PATCH");
  expect(change.path).toBe("/hr/appointments/appointment");
  expect(change.data).toEqual({
    starts_at: "2027-01-04T02:00:00.000Z",
    ends_at: "2027-01-04T02:30:00.000Z",
    location: "Sảnh",
    version: 3,
  });
});
