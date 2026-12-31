import { expect, it } from "vitest";
import { officeTime } from "./time";
import { transferSchema } from "../hr/forms/schemas";

it("shows both office dates when a meeting crosses midnight", () => {
  const { interval } = officeTime("Asia/Ho_Chi_Minh");
  expect(interval("2027-01-04T16:45:00Z", "2027-01-04T17:15:00Z")).toBe(
    "04/01/2027 · 23:45 – 05/01/2027 · 00:15",
  );
});

it("uses server time for immediate transfers and office time for scheduled transfers", () => {
  const schema = transferSchema("Asia/Ho_Chi_Minh");
  const values = { manager_id: "mai", department_id: "eng", effective: "" };
  expect(schema.parse(values).valid_from_at).toBe("now");
  expect(schema.parse({ ...values, effective: "2099-01-04T09:00" }).valid_from_at).toBe(
    "2099-01-04T02:00:00.000Z",
  );
  expect(schema.safeParse({ ...values, effective: "2000-01-04T09:00" }).success).toBe(false);
});
