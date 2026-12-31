import type { ProfileValues, ScheduleValues } from "./forms/schemas";
import type { Meeting } from "./types";

export type Command =
  | { mode: "new"; values: ProfileValues }
  | {
      mode: "transfer";
      employeeId: string;
      values: { manager_id: string; department_id: string; valid_from_at: string; version: number };
    }
  | { mode: "invite"; employeeId: string; recipient: string; ttlHours: number }
  | { mode: "revoke"; employeeId: string; invitationId: string }
  | {
      mode: "schedule";
      employeeId: string;
      officeId: string;
      meeting?: Meeting;
      values: ScheduleValues;
    };

export type Change = {
  employeeId?: string;
  path: string;
  method: "POST" | "PATCH";
  key: string;
  data: object;
};

function buildChange(command: Command): Change {
  const key = crypto.randomUUID();
  const path = "/hr/employees";
  if (command.mode === "new") return { path, method: "POST", key, data: command.values };
  const { employeeId } = command;
  switch (command.mode) {
    case "transfer":
      return {
        employeeId,
        path: `${path}/${employeeId}/assignments`,
        method: "POST",
        key,
        data: command.values,
      };
    case "invite": {
      const expires_at = new Date(Date.now() + command.ttlHours * 3600000 - 60000).toISOString();
      return {
        employeeId,
        path: `${path}/${employeeId}/invitations`,
        method: "POST",
        key,
        data: { recipient: command.recipient, expires_at },
      };
    }
    case "revoke":
      return {
        employeeId,
        path: `/hr/invitations/${command.invitationId}/revoke`,
        method: "POST",
        key,
        data: {},
      };
    case "schedule": {
      const { meeting, values, officeId } = command;
      if (!meeting) {
        return {
          employeeId,
          path: `${path}/${employeeId}/appointments`,
          method: "POST",
          key,
          data: { ...values, office_id: officeId },
        };
      }
      const { starts_at, ends_at, location } = values;
      return {
        employeeId,
        path: `/hr/appointments/${meeting.id}`,
        method: "PATCH",
        key,
        data: { starts_at, ends_at, location, version: meeting.version },
      };
    }
  }
}

export type Submission = { intent: string; change: Change };

// A manual retry after an unknown outcome must reuse the exact body, including expiry.
export function prepareSubmission(command: Command, previous?: Submission): Submission {
  const intent = JSON.stringify(command);
  return previous?.intent === intent ? previous : { intent, change: buildChange(command) };
}
