"""Version-checked changes to a new hire's schedule."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from app.modules.onboarding.access import Access, Rejected, authorize

router = APIRouter(prefix="/api/v1/hr")
Scope = Annotated[Access, Depends(authorize, scope="function")]
COLUMNS = "id,employee_id,office_id,kind,starts_at,ends_at,location,version"


class Details(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    location: str = Field(min_length=1, max_length=160, pattern=r"^[^\x00-\x1f]+$")

    @model_validator(mode="after")
    def valid_interval(self):
        if self.ends_at <= self.starts_at or self.starts_at.year < 1900 or self.ends_at.year > 9998:
            raise ValueError("Invalid interval")
        return self


class NewAppointment(Details):
    office_id: UUID
    kind: Literal["WELCOME", "ORIENTATION"]


class Edit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: int = Field(strict=True, gt=0)
    starts_at: AwareDatetime | None = None
    ends_at: AwareDatetime | None = None
    location: str | None = None

    @model_validator(mode="after")
    def changed(self):
        if (
            self.model_fields_set == {"version"}
            or None in self.model_dump(exclude_unset=True).values()
        ):
            raise ValueError("Missing changes")
        return self


@router.post("/employees/{employee_id}/appointments", status_code=201)
async def create(employee_id: UUID, payload: NewAppointment, hr: Scope):
    hr.check(payload.office_id)
    await hr.one(
        """SELECT id FROM employees WHERE tenant_id=%s AND id=%s AND office_id=%s
                    AND lifecycle IN ('PRE_HIRE','ONBOARDING')""",
        (hr.tenant, employee_id, payload.office_id),
    )
    operation, ref = await hr.begin("appointment.created", employee_id, payload)
    if ref:
        return await hr.one(
            f"""SELECT {COLUMNS} FROM appointments WHERE tenant_id=%s AND id=%s
                        AND employee_id=%s AND office_id=%s AND cancelled_at IS NULL""",
            (hr.tenant, ref, employee_id, payload.office_id),
        )
    row = await hr.one(
        f"""INSERT INTO appointments (tenant_id,employee_id,office_id,kind,starts_at,ends_at,location)
            VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING {COLUMNS}""",
        (
            hr.tenant,
            employee_id,
            payload.office_id,
            payload.kind,
            payload.starts_at,
            payload.ends_at,
            payload.location,
        ),
    )
    await hr.complete(operation, "appointment", row, 201)
    return row


@router.patch("/appointments/{appointment_id}")
async def edit(appointment_id: UUID, payload: Edit, hr: Scope):
    current = await hr.one(
        f"""SELECT {COLUMNS} FROM appointments p
        WHERE p.tenant_id=%s AND p.id=%s AND p.office_id=ANY(%s) AND p.cancelled_at IS NULL
        AND EXISTS (SELECT FROM employees e WHERE (e.tenant_id,e.id,e.office_id)=(p.tenant_id,p.employee_id,p.office_id)
        AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')) FOR UPDATE""",
        (hr.tenant, appointment_id, hr.offices),
    )
    operation, ref = await hr.begin("appointment.updated", appointment_id, payload)
    if ref:
        return current
    if current["version"] != payload.version:
        raise Rejected(409, "stale_version", "Lịch đã thay đổi. Tải lại để xem giờ hẹn mới nhất.")
    try:
        details = Details.model_validate(
            {
                **{key: current[key] for key in Details.model_fields},
                **payload.model_dump(exclude_unset=True, exclude={"version"}),
            }
        )
    except ValueError:
        raise Rejected(422, "invalid_request", "Kiểm tra thời gian và địa điểm.") from None
    row = await hr.one(
        f"""UPDATE appointments SET starts_at=%s,ends_at=%s,location=%s,version=version+1
        WHERE tenant_id=%s AND id=%s AND version=%s RETURNING {COLUMNS}""",
        (
            details.starts_at,
            details.ends_at,
            details.location,
            hr.tenant,
            appointment_id,
            payload.version,
        ),
    )
    await hr.complete(operation, "appointment", row, 200)
    return row
