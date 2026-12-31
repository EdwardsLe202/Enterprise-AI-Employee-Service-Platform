"""Onboarding profiles and latest assignments within the current HR grant."""

from datetime import date, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query
from pydantic import BaseModel, ConfigDict, Field, field_serializer

from app.contracts import SESSION, TRY, WRITE, Office, errors
from app.modules.onboarding.access import Access, Rejected, authorize

router = APIRouter(prefix="/api/v1/hr", tags=["Employees"])
Scope = Annotated[Access, Depends(authorize, scope="function")]

MANAGERS = """
    SELECT e.id,e.display_name AS name,e.employee_no,e.office_id
    FROM employees e WHERE e.tenant_id=%s AND e.office_id=ANY(%s)
    AND e.lifecycle='ACTIVE' AND EXISTS (
        SELECT FROM role_grants g WHERE (g.tenant_id,g.employee_id)=(e.tenant_id,e.id)
        AND (g.office_id IS NULL OR g.office_id=e.office_id)
        AND g.role_code='LINE_MANAGER' AND g.revoked_at IS NULL AND g.granted_at<=now())
"""


class DirectoryItem(BaseModel):
    id: UUID
    name: str = Field(examples=["Engineering"])


class ManagerOption(BaseModel):
    id: UUID
    name: str = Field(examples=["Mai"])
    employee_no: str = Field(examples=["MGR03"])
    office_id: UUID


class Directory(BaseModel):
    offices: list[Office]
    departments: list[DirectoryItem]
    managers: list[ManagerOption]
    invitation_ttl_hours: int


@router.get(
    "/directory",
    summary="Read HR assignment options",
    description="HR can select a department and a manager in an authorized office. Returns active managers and invitation lifetime. No writes."
    + TRY,
    response_model=Directory,
    dependencies=SESSION,
    responses=errors(400, 401, 403, 422, 503),
)
async def directory(hr: Scope):
    await hr.cur.execute(
        "SELECT id,name,timezone FROM offices WHERE tenant_id=%s AND id=ANY(%s) ORDER BY name",
        (hr.tenant, hr.offices),
    )
    offices = await hr.cur.fetchall()
    await hr.cur.execute(
        "SELECT id,name FROM departments WHERE tenant_id=%s ORDER BY name", (hr.tenant,)
    )
    departments = await hr.cur.fetchall()
    await hr.cur.execute(MANAGERS + " ORDER BY name", (hr.tenant, hr.offices))
    return {
        "offices": offices,
        "departments": departments,
        "managers": await hr.cur.fetchall(),
        "invitation_ttl_hours": hr.request.app.state.settings.invitation_ttl_hours,
    }


PROFILES = """
    SELECT e.id,e.employee_no,e.display_name,e.office_id,e.start_date,e.version,
           a.department_id,a.manager_id,a.valid_from_at,
           o.name AS office,o.timezone,d.name AS department,m.display_name AS manager,
           CASE WHEN i.id IS NULL THEN 'none' WHEN i.revoked_at IS NOT NULL THEN 'revoked'
                WHEN i.expires_at<=now() THEN 'expired' ELSE 'sent' END AS invitation_status,
           (SELECT count(*) FROM appointments p WHERE (p.tenant_id,p.employee_id)=(e.tenant_id,e.id)
            AND p.office_id=e.office_id AND p.cancelled_at IS NULL) AS appointment_count
    FROM employees e JOIN offices o ON (o.tenant_id,o.id)=(e.tenant_id,e.office_id)
    LEFT JOIN assignments a ON (a.tenant_id,a.employee_id)=(e.tenant_id,e.id)
        AND a.valid_to_at IS NULL
    LEFT JOIN employees m ON (m.tenant_id,m.id)=(a.tenant_id,a.manager_id) AND m.office_id=e.office_id
    LEFT JOIN departments d ON (d.tenant_id,d.id)=(a.tenant_id,a.department_id)
    LEFT JOIN LATERAL (
        SELECT id,expires_at,revoked_at FROM invitations
        WHERE tenant_id=e.tenant_id AND employee_id=e.id ORDER BY created_at DESC,id LIMIT 1
    ) i ON true
    WHERE e.tenant_id=%s AND e.office_id=ANY(%s) AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')
"""


class Employee(BaseModel):
    id: UUID
    employee_no: str = Field(examples=["EMP001"])
    display_name: str = Field(examples=["An"])
    office_id: UUID
    start_date: date = Field(examples=["2027-01-04"])
    version: int
    office: str = Field(examples=["Hanoi"])
    timezone: str = Field(examples=["Asia/Ho_Chi_Minh"])
    department: str | None
    manager: str | None
    department_id: UUID | None
    manager_id: UUID | None
    valid_from_at: datetime | None = Field(
        description="Effective time of the latest assignment, possibly in the future."
    )
    invitation_status: str
    appointment_count: int


class DirectoryPage(BaseModel):
    employees: list[Employee]


class HRDates(BaseModel):
    # Preserve the ISO offset used by appointment writes and older HR clients.
    @field_serializer(
        "starts_at", "ends_at", "expires_at", "revoked_at", check_fields=False, when_used="json"
    )
    def iso_date(self, value):
        return value.isoformat() if value is not None else None


class InvitationInfo(HRDates):
    id: UUID
    recipient: str = Field(examples=["an@example.test"])
    expires_at: datetime
    revoked_at: datetime | None


class Meeting(HRDates):
    id: UUID
    kind: str
    starts_at: datetime
    ends_at: datetime
    location: str
    version: int


class EmployeeDetail(Employee):
    invitation: InvitationInfo | None
    appointments: list[Meeting]


@router.get(
    "/employees",
    summary="List onboarding profiles for HR",
    description="Read-only. HR sees only assigned offices. The latest assignment can be scheduled for the future."
    + TRY,
    dependencies=SESSION,
    response_model=DirectoryPage,
    responses=errors(400, 401, 403, 404, 422, 503),
)
async def employees(
    hr: Scope,
    office_id: Annotated[
        UUID | None, Query(description="Office from the authorized HR directory.")
    ] = None,
    start_date: Annotated[
        date | None, Query(description="Local start date.", examples=["2027-01-04"])
    ] = None,
):
    if office_id:
        hr.check(office_id)
    await hr.cur.execute(
        PROFILES
        + """
        AND (%s::date IS NULL OR e.start_date=%s) ORDER BY e.start_date,e.employee_no
    """,
        (hr.tenant, [office_id] if office_id else hr.offices, start_date, start_date),
    )
    return {"employees": await hr.cur.fetchall()}


@router.get(
    "/employees/{employee_id}",
    summary="Inspect an HR onboarding profile",
    description="HR can read the latest assignment, profile version, invitation and appointments in scope. No writes."
    + TRY,
    response_model=EmployeeDetail,
    dependencies=SESSION,
    responses=errors(400, 401, 403, 404, 422, 503),
)
async def employee(
    employee_id: Annotated[UUID, Path(description="Employee ID from the HR list.")], hr: Scope
):
    row = await hr.one(PROFILES + " AND e.id=%s", (hr.tenant, hr.offices, employee_id))
    await hr.cur.execute(
        """
        SELECT id,recipient,expires_at,revoked_at FROM invitations
        WHERE tenant_id=%s AND employee_id=%s ORDER BY created_at DESC,id LIMIT 1
    """,
        (hr.tenant, employee_id),
    )
    row["invitation"] = await hr.cur.fetchone()
    await hr.cur.execute(
        """
        SELECT id,kind,starts_at,ends_at,location,version FROM appointments
        WHERE tenant_id=%s AND employee_id=%s AND office_id=%s AND cancelled_at IS NULL
        ORDER BY starts_at,id
    """,
        (hr.tenant, employee_id, row["office_id"]),
    )
    row["appointments"] = await hr.cur.fetchall()
    return row


class NewEmployee(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "employee_no": "EMP112",
                "display_name": "Lan",
                "start_date": "2027-01-04",
                "office_id": "513af1f1-e165-4a86-93b0-04a301fc627f",
                "department_id": "2107d652-bfb2-4ed7-af3a-24556ac37355",
                "manager_id": "65983797-74da-49c7-b044-ebd27c286760",
            }
        },
    )
    employee_no: str = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")
    display_name: str = Field(min_length=1, max_length=120, pattern=r"^[^\x00-\x1f]+$")
    office_id: UUID
    department_id: UUID
    manager_id: UUID
    start_date: date = Field(ge=date(1900, 1, 1), le=date(9998, 12, 31))


@router.post(
    "/employees",
    status_code=201,
    summary="Create an onboarding profile",
    description="HR creates a profile and initial assignment in an authorized office. Use manager, office and department IDs from the HR directory."
    + TRY,
    dependencies=WRITE,
    response_model=Employee,
    responses=errors(400, 401, 403, 404, 409, 422, 503),
)
async def create(hr: Scope, payload: NewEmployee):
    hr.check(payload.office_id)
    await hr.one(MANAGERS + " AND e.id=%s", (hr.tenant, [payload.office_id], payload.manager_id))
    await hr.one(
        "SELECT id FROM departments WHERE tenant_id=%s AND id=%s",
        (hr.tenant, payload.department_id),
    )
    operation, ref = await hr.begin("employee.created", payload.office_id, payload)
    if ref:
        return await hr.one(
            PROFILES + " AND e.id=%s AND e.office_id=%s",
            (hr.tenant, hr.offices, ref, payload.office_id),
        )
    await hr.cur.execute(
        """
        INSERT INTO employees (tenant_id,employee_no,display_name,office_id,lifecycle,start_date)
        VALUES (%s,%s,%s,%s,'PRE_HIRE',%s) ON CONFLICT (tenant_id,employee_no) DO NOTHING RETURNING id,version
    """,
        (
            hr.tenant,
            payload.employee_no.upper(),
            payload.display_name,
            payload.office_id,
            payload.start_date,
        ),
    )
    row = await hr.cur.fetchone()
    if not row:
        raise Rejected(409, "duplicate_employee", "Mã nhân viên đã được sử dụng.")
    await hr.cur.execute(
        """
        INSERT INTO assignments (tenant_id,employee_id,department_id,manager_id,valid_from_at)
        SELECT tenant_id,%s,%s,%s,%s::timestamp AT TIME ZONE timezone FROM offices WHERE tenant_id=%s AND id=%s
    """,
        (
            row["id"],
            payload.department_id,
            payload.manager_id,
            payload.start_date,
            hr.tenant,
            payload.office_id,
        ),
    )
    await hr.complete(operation, "employee", row, 201)
    return await hr.one(PROFILES + " AND e.id=%s", (hr.tenant, hr.offices, row["id"]))
