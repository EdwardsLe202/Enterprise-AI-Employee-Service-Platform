"""Preview the three synthetic schedules with the API's restricted connection."""

import asyncio
from datetime import date
from zoneinfo import ZoneInfo

from employee_data import fixture_id

from app.core.config import load_settings
from app.db.session import connect
from app.modules.onboarding.schedule import read_my_schedule


async def preview() -> None:
    settings = load_settings()
    if settings.app_env not in {"local", "test"}:
        raise RuntimeError("Schedule preview requires a local or test environment")

    day = date(2027, 1, 4)
    print(f"Welcome appointments for {day} (office local time)")
    async with await connect(settings) as conn:
        for company, number in [("A", "EMP001"), ("A", "EMP002"), ("B", "EMP001")]:
            schedule = await read_my_schedule(
                conn, tenant_id=fixture_id(company), actor_id=fixture_id(number), day=day
            )
            if schedule is None:
                raise SystemExit("Missing sample profile. Run make seed first.")
            zone = ZoneInfo(schedule.profile.timezone)
            for item in schedule.appointments:
                print(
                    f"Company {company} | {number} | {schedule.profile.display_name} | "
                    f"{item.starts_at.astimezone(zone):%H:%M}–{item.ends_at.astimezone(zone):%H:%M}"
                    f" | {item.manager} | {item.location}"
                )


if __name__ == "__main__":
    asyncio.run(preview())
