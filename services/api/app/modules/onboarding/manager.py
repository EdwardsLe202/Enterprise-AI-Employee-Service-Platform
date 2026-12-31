"""Read current reporting relationships and complete manager-owned onboarding work."""

from datetime import date, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query
from pydantic import BaseModel, ConfigDict, Field

from app.contracts import SESSION, TRY, WRITE, errors
from app.modules.onboarding.access import Access, Rejected, manager_scope, require_scope

router = APIRouter(prefix="/api/v1", tags=["Onboarding"])
Manager = Annotated[Access, Depends(manager_scope, scope="function")]
Reader = Annotated[Access, Depends(require_scope("read_onboarding"), scope="function")]
MANUAL_CODES = ("GREET", "INTRODUCE_TEAM", "FIRST_WEEK")


class Appointment(BaseModel):
    id: UUID
    kind: str = Field(examples=["WELCOME"])
    starts_at: datetime = Field(examples=["2027-01-04T09:00:00+07:00"])
    ends_at: datetime = Field(examples=["2027-01-04T09:30:00+07:00"])
    location: str = Field(examples=["First-floor reception"])


class Task(BaseModel):
    id: UUID
    label: str = Field(examples=["Welcome the new employee"])
    responsible_role: str = Field(examples=["LINE_MANAGER"])
    due_at: datetime | None
    completed_at: datetime | None
    can_complete: bool


class Report(BaseModel):
    id: UUID
    display_name: str = Field(examples=["An"])
    employee_no: str = Field(examples=["EMP001"])
    start_date: date = Field(examples=["2027-01-04"])
    office: str = Field(examples=["Hanoi"])
    timezone: str = Field(examples=["Asia/Ho_Chi_Minh"])
    manager: str | None = Field(examples=["Hà"])
    appointments: list[Appointment]
    tasks: list[Task]


class Page(BaseModel):
    items: list[Report]
    next_cursor: UUID | None


class Confirm(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": {}})


# One statement reads the relationship, meetings and checklist using the same snapshot.
# The date filter never changes the time at which authorization is evaluated.
REPORTS = """
SELECT e.id,e.display_name,e.employee_no,e.start_date,o.name AS office,o.timezone,
       m.display_name AS manager,
       COALESCE((
           SELECT jsonb_agg(jsonb_build_object(
               'id',p.id,'kind',p.kind,'starts_at',p.starts_at,'ends_at',p.ends_at,
               'location',p.location) ORDER BY p.starts_at,p.id)
           FROM appointments p WHERE (p.tenant_id,p.employee_id,p.office_id)=(e.tenant_id,e.id,e.office_id)
             AND p.cancelled_at IS NULL AND (%(day)s::date IS NULL
                 OR (p.starts_at AT TIME ZONE o.timezone)::date=%(day)s)
       ),'[]') AS appointments,
       COALESCE((
           SELECT jsonb_agg(jsonb_build_object(
               'id',t.id,'label',t.label,'responsible_role',t.responsible_role,
               'due_at',t.due_at,'completed_at',t.completed_at,
               'can_complete',COALESCE(a.manager_id=%(actor)s AND e.office_id=ANY(%(managed)s)
                   AND t.completed_at IS NULL AND t.responsible_role='LINE_MANAGER'
                   AND t.task_code=ANY(%(codes)s),false))
               ORDER BY (t.responsible_role='LINE_MANAGER') DESC,t.responsible_role,t.due_at,t.id)
           FROM onboarding_tasks t WHERE (t.tenant_id,t.employee_id)=(e.tenant_id,e.id)
       ),'[]') AS tasks
FROM employees e
JOIN offices o ON (o.tenant_id,o.id)=(e.tenant_id,e.office_id)
LEFT JOIN assignments a ON (a.tenant_id,a.employee_id)=(e.tenant_id,e.id)
    AND tstzrange(a.valid_from_at,a.valid_to_at,'[)') @> statement_timestamp()
LEFT JOIN employees m ON (m.tenant_id,m.id)=(a.tenant_id,a.manager_id)
WHERE e.tenant_id=%(tenant)s AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')
    AND ((a.manager_id=%(actor)s AND e.office_id=ANY(%(managed)s)) OR e.office_id=ANY(%(hr)s))
"""


def filters(scope: Access, day: date | None = None):
    return {
        "actor": scope.actor,
        "tenant": scope.tenant,
        "managed": scope.manager_offices,
        "hr": [],
        "day": day,
        "codes": list(MANUAL_CODES),
    }


@router.get(
    "/manager/onboarding",
    summary="List the current manager's direct reports",
    description="Requires a line manager account. Lists onboarding data only. The optional office date filters appointments, never access or tasks. No writes."
    + TRY,
    response_model=Page,
    dependencies=SESSION,
    responses=errors(400, 401, 403, 422, 503),
)
async def reports(
    scope: Manager,
    day: Annotated[
        date | None,
        Query(
            alias="date",
            description="Appointment date in each office time zone.",
            examples=["2027-01-04"],
        ),
    ] = None,
    cursor: Annotated[
        UUID | None, Query(description="Last employee ID from the previous page.")
    ] = None,
    limit: Annotated[
        int, Query(ge=1, le=100, description="Maximum direct reports in this page.")
    ] = 20,
):
    await scope.cur.execute(
        REPORTS
        + """
        AND (%(cursor)s::uuid IS NULL OR e.id>%(cursor)s)
        ORDER BY e.id LIMIT %(limit)s
    """,
        {**filters(scope, day), "cursor": cursor, "limit": limit + 1},
    )
    rows = await scope.cur.fetchall()
    return {
        "items": rows[:limit],
        "next_cursor": rows[limit - 1]["id"] if len(rows) > limit else None,
    }


@router.get(
    "/employees/{employee_id}/onboarding",
    summary="Read one onboarding record",
    description="Current line managers and HR staff in the employee's office may read this checklist and schedule. Returns 404 after a transfer out of scope. No writes."
    + TRY,
    response_model=Report,
    dependencies=SESSION,
    responses=errors(400, 401, 403, 404, 422, 503),
)
async def detail(
    scope: Reader,
    employee_id: Annotated[UUID, Path(description="Employee ID from an authorized list.")],
):
    return await scope.one(
        REPORTS + " AND e.id=%(employee)s",
        {**filters(scope), "hr": scope.offices, "employee": employee_id},
    )


@router.post(
    "/tasks/{task_id}/complete",
    summary="Complete a line manager onboarding task",
    description="Send an empty JSON object. Only the current line manager may complete greeting, team introduction or first-week guidance. Records the actor, time, audit and event once. Other owners and device handover are excluded."
    + TRY,
    response_model=Task,
    dependencies=WRITE,
    responses=errors(400, 401, 403, 404, 409, 422, 503),
)
async def complete_task(
    scope: Manager,
    task_id: Annotated[UUID, Path(description="Task ID with can_complete true.")],
    payload: Confirm,
):
    target = await scope.one(
        "SELECT employee_id FROM onboarding_tasks WHERE tenant_id=%s AND id=%s",
        (scope.tenant, task_id),
    )
    await scope.lock_employee(target["employee_id"])
    task = await scope.one(
        """
        SELECT t.id,t.label,t.responsible_role,t.task_code,t.due_at,t.completed_at,false AS can_complete
        FROM onboarding_tasks t
        JOIN employees e ON (e.tenant_id,e.id)=(t.tenant_id,t.employee_id)
        JOIN assignments a ON (a.tenant_id,a.employee_id)=(e.tenant_id,e.id)
        WHERE t.tenant_id=%s AND t.id=%s AND a.manager_id=%s AND e.office_id=ANY(%s)
          AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')
          AND tstzrange(a.valid_from_at,a.valid_to_at,'[)') @> statement_timestamp()
        """,
        (scope.tenant, task_id, scope.actor, scope.manager_offices),
    )
    if task["responsible_role"] != "LINE_MANAGER" or task["task_code"] not in MANUAL_CODES:
        raise Rejected(403, "wrong_owner", "Không thể hoàn thành công việc này tại đây.")
    operation, ref = await scope.begin("task.completed", task_id, payload)
    if ref:
        return task
    if task["completed_at"]:
        raise Rejected(409, "already_completed", "Công việc đã được hoàn thành.")
    updated = await scope.one(
        """
        UPDATE onboarding_tasks SET completed_by=%s,completed_at=statement_timestamp()
        WHERE tenant_id=%s AND id=%s AND completed_at IS NULL RETURNING completed_at
        """,
        (scope.actor, scope.tenant, task_id),
    )
    await scope.complete(operation, "onboarding_task", {"id": task_id, "version": 1}, 200)
    return {**task, **updated}
