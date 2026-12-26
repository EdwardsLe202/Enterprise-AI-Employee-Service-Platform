import { describe, expect, it } from "vitest";
import { available, destinations } from "./destinations";

// Only the test registry includes unshipped pages.
const planned = [
  ["view_leave", "/leave"],
  ["view_reports", "/manager"],
  ["issue_invitations", "/hr"],
  ["manage_handover", "/it"],
  ["review_installations", "/security"],
].map(([permission, href]) => ({ label: permission, href, requires: [permission] }));

const personal = ["view_own_schedule", "view_own_tasks"];
const live = ["/dashboard", "/dashboard#tasks", "/dashboard#support"];

describe("session menu", () => {
  it.each([
    ["invitee", [], []],
    ["employee", ["view_leave"], ["/leave"]],
    ["manager", ["view_reports"], ["/manager"]],
    ["HR", ["issue_invitations"], ["/hr"]],
    ["IT", ["manage_handover"], ["/it"]],
    ["Security", ["review_installations"], ["/security"]],
    ["HR and manager", ["issue_invitations", "view_reports", "view_reports"], ["/manager", "/hr"]],
  ] as const)("%s sees exactly the authorized, implemented destinations", (_, grants, extra) => {
    const me = { display_name: "HR", capabilities: [...personal, ...grants] };
    expect(available(destinations, me.capabilities).map(item => item.href)).toEqual(live);
    expect(available([...destinations, ...planned], me.capabilities).map(item => item.href))
      .toEqual([...live, ...extra]);
  });

  it("blocks old links and never trusts a name, route or malformed permission list", () => {
    for (const value of [null, undefined, "view_own_schedule", [], [null, ...personal],
      ["HR", "/dashboard", "view_own_tasks"]]) {
      expect(available(destinations, value)).toEqual([]);
    }
    expect(available(destinations, ["view_own_schedule"]).map(item => item.href))
      .toEqual(["/dashboard", "/dashboard#support"]);
  });
});
