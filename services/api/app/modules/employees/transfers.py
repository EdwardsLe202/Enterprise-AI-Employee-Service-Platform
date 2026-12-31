"""Append one HR-approved assignment without rewriting earlier reporting history."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Path
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from app.contracts import TRY, WRITE, errors
from app.modules.employees.hr import MANAGERS, Scope
from app.modules.onboarding.access import Rejected

router = APIRouter(prefix="/api/v1/hr", tags=["Employees"])


class Transfer(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "manager_id": "65983797-74da-49c7-b044-ebd27c286760",
                "department_id": "2107d652-bfb2-4ed7-af3a-24556ac37355",
                "version": 1,
                "valid_from_at": "now",
            }
        },
    )
    manager_id: UUID
    department_id: UUID
    version: int = Field(gt=0, strict=True, description="Version read from the HR profile.")
    valid_from_at: Literal["now"] | AwareDatetime = Field(
        description="Use now for immediate transfer or a future ISO 8601 timestamp with offset."
    )


class Assignment(BaseModel):
    id: UUID
    employee_id: UUID
    manager_id: UUID
    department_id: UUID
    valid_from_at: datetime
    version: int


@router.post(
    "/employees/{employee_id}/assignments",
    status_code=201,
    response_model=Assignment,
    summary="Transfer an employee to a new line manager",
    description="HR in the same office closes the previous assignment and opens a new one atomically. The employee version increases. The previous manager loses access at the effective instant. Use the HR directory for manager and department IDs. Retry identical requests with the original key."
    + TRY,
    dependencies=WRITE,
    responses=errors(400, 401, 403, 404, 409, 422, 503),
)
async def transfer(
    hr: Scope,
    employee_id: Annotated[UUID, Path(description="Onboarding employee in the HR office scope.")],
    payload: Transfer,
):
    await hr.lock_employee(employee_id)
    employee = await hr.one(
        """
        SELECT office_id,version FROM employees WHERE tenant_id=%s AND id=%s
        AND office_id=ANY(%s) AND lifecycle IN ('PRE_HIRE','ONBOARDING') FOR UPDATE
        """,
        (hr.tenant, employee_id, hr.offices),
    )
    await hr.one(
        MANAGERS + " AND e.id=%s AND e.id<>%s",
        (hr.tenant, [employee["office_id"]], payload.manager_id, employee_id),
    )
    await hr.one(
        "SELECT id FROM departments WHERE tenant_id=%s AND id=%s",
        (hr.tenant, payload.department_id),
    )
    operation, ref = await hr.begin("employee.transferred", employee_id, payload)
    if ref:
        return await hr.one(
            """SELECT id,employee_id,manager_id,department_id,valid_from_at,%s::bigint AS version
            FROM assignments WHERE tenant_id=%s AND employee_id=%s AND id=%s""",
            (payload.version + 1, hr.tenant, employee_id, ref),
        )
    if employee["version"] != payload.version:
        raise Rejected(409, "stale_version", "Hồ sơ đã thay đổi. Hãy tải lại hồ sơ.")
    current = await hr.one(
        """SELECT id,manager_id,valid_from_at,statement_timestamp() AS checked
        FROM assignments WHERE tenant_id=%s AND employee_id=%s AND valid_to_at IS NULL FOR UPDATE""",
        (hr.tenant, employee_id),
    )
    effective = current["checked"] if payload.valid_from_at == "now" else payload.valid_from_at
    if (
        effective < current["checked"]
        or effective <= current["valid_from_at"]
        or effective.year > 9998
    ):
        raise Rejected(
            409, "invalid_time", "Chọn thời điểm trong tương lai và sau lần phân công gần nhất."
        )
    if current["manager_id"] == payload.manager_id:
        raise Rejected(409, "same_manager", "Hãy chọn người quản lý khác.")
    await hr.one(
        """UPDATE assignments SET valid_to_at=%s
        WHERE tenant_id=%s AND id=%s AND valid_to_at IS NULL RETURNING id""",
        (effective, hr.tenant, current["id"]),
    )
    assigned = await hr.one(
        """INSERT INTO assignments
        (tenant_id,employee_id,department_id,manager_id,valid_from_at)
        VALUES (%s,%s,%s,%s,%s) RETURNING id,employee_id,department_id,manager_id,valid_from_at""",
        (hr.tenant, employee_id, payload.department_id, payload.manager_id, effective),
    )
    row = await hr.one(
        """UPDATE employees SET version=version+1
        WHERE tenant_id=%s AND id=%s RETURNING id,version""",
        (hr.tenant, employee_id),
    )
    await hr.complete(
        operation, "employee", {**row, "valid_from_at": effective}, 201, result_ref=assigned["id"]
    )
    return {**assigned, "version": row["version"]}
