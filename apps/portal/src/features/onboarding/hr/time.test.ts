import { expect, it } from "vitest";
import { instant, localTime } from "./time";

it("round trips office midnight across a UTC date boundary", () => {
  const zone = "Asia/Ho_Chi_Minh";
  const saved = instant("2027-01-05T00:15", zone);
  expect(saved).toBe("2027-01-04T17:15:00.000Z");
  expect(localTime(saved, zone)).toBe("2027-01-05T00:15");
});

it("rejects a missing local time during a daylight saving transition", () => {
  expect(() => instant("2027-03-14T02:30", "America/New_York")).toThrow();
});
