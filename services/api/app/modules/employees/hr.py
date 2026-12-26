"""Onboarding directory and initial assignment within the current HR grant."""

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from app.modules.onboarding.access import HR, Rejected, authorize

router = APIRouter(prefix="/api/v1/hr")
Scope = Annotated[HR, Depends(authorize, scope="function")]

MANAGERS = """
    SELECT e.id,e.display_name AS name,e.employee_no,e.office_id
    FROM employees e WHERE e.tenant_id=%s AND e.office_id=ANY(%s)
    AND e.lifecycle='ACTIVE' AND EXISTS (
        SELECT FROM role_grants g WHERE (g.tenant_id,g.employee_id)=(e.tenant_id,e.id)
        AND (g.office_id IS NULL OR g.office_id=e.office_id)
        AND g.role_code='LINE_MANAGER' AND g.revoked_at IS NULL AND g.granted_at<=now())
"""


@router.get("/directory")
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
           o.name AS office,o.timezone,d.name AS department,m.display_name AS manager,
           CASE WHEN i.id IS NULL THEN 'none' WHEN i.revoked_at IS NOT NULL THEN 'revoked'
                WHEN i.expires_at<=now() THEN 'expired' ELSE 'sent' END AS invitation_status,
           (SELECT count(*) FROM appointments p WHERE (p.tenant_id,p.employee_id)=(e.tenant_id,e.id)
            AND p.office_id=e.office_id AND p.cancelled_at IS NULL) AS appointment_count
    FROM employees e JOIN offices o ON (o.tenant_id,o.id)=(e.tenant_id,e.office_id)
    LEFT JOIN assignments a ON (a.tenant_id,a.employee_id)=(e.tenant_id,e.id)
        AND tstzrange(a.valid_from_at,a.valid_to_at,'[)') @> (e.start_date::timestamp AT TIME ZONE o.timezone)
    LEFT JOIN employees m ON (m.tenant_id,m.id)=(a.tenant_id,a.manager_id) AND m.office_id=e.office_id
    LEFT JOIN departments d ON (d.tenant_id,d.id)=(a.tenant_id,a.department_id)
    LEFT JOIN LATERAL (
        SELECT id,expires_at,revoked_at FROM invitations
        WHERE tenant_id=e.tenant_id AND employee_id=e.id ORDER BY created_at DESC,id LIMIT 1
    ) i ON true
    WHERE e.tenant_id=%s AND e.office_id=ANY(%s) AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')
"""


@router.get("/employees")
async def employees(hr: Scope, office_id: UUID | None = None, start_date: date | None = None):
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


@router.get("/employees/{employee_id}")
async def employee(employee_id: UUID, hr: Scope):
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
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    employee_no: str = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")
    display_name: str = Field(min_length=1, max_length=120, pattern=r"^[^\x00-\x1f]+$")
    office_id: UUID
    department_id: UUID
    manager_id: UUID
    start_date: date = Field(ge=date(1900, 1, 1), le=date(9998, 12, 31))


@router.post("/employees", status_code=201)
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
