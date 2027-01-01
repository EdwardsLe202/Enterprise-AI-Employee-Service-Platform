import { describe, expect, it } from "vitest";
import { available, destinations } from "./destinations";

// Only the test registry includes unshipped pages.
const planned = [
  ["view_leave", "/leave"],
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
    ["invitation issuer", ["issue_invitations"], []],
    ["IT", ["manage_handover"], ["/it"]],
    ["Security", ["review_installations"], ["/security"]],
    ["two grants", ["issue_invitations", "view_reports", "view_reports"], ["/manager"]],
  ] as const)("%s sees exactly the authorized, implemented destinations", (_, grants, extra) => {
    const me = { display_name: "HR", capabilities: [...personal, ...grants] };
    expect(available(destinations, me.capabilities).map(item => item.href)).toEqual([...live, ...extra.filter(href => href === "/manager")]);
    expect(available([...destinations, ...planned], me.capabilities).map(item => item.href))
      .toEqual([...live, ...extra]);
  });

  it("shows HR only with the onboarding capability", () => {
    expect(available(destinations, [...personal, "manage_onboarding"]).map(item => item.href))
      .toEqual([...live, "/hr"]);
  });

  it("requires an independent grant for policy management", () => {
    expect(available(destinations, ["manage_documents"]).map(item => item.href))
      .toEqual(["/hr/documents"]);
    expect(available(destinations, personal).some(item => item.href === "/hr/documents")).toBe(false);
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
