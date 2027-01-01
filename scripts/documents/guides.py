"""Read the authored Vietnamese procedures and short, individually coded cases."""

import csv
import re
from pathlib import Path

CONTENT = Path(__file__).with_name("content")
TOPICS = {
    "ONB": "onboarding",
    "HR": "hr-and-leave",
    "IT": "it-support",
    "SEC": "security",
    "BEN": "benefits",
    "LRN": "learning",
    "FIN": "expenses",
    "OPS": "office",
    "GOV": "compliance",
    "ENG": "engineering",
    "COM": "collaboration",
    "FAQ": "faq",
}
OFFICES = {"A": ("HN", "HCM"), "B": ("HCM",)}
# Only these short case groups are relevant before account activation.
INVITEE_GROUPS = {
    "ONB-10",
    "ONB-11",
    "ONB-12",
    "ONB-13",
    "ONB-14",
    "ONB-15",
    "ONB-16",
    "ONB-17",
    "IT-10",
    "IT-19",
    "SEC-10",
    "FAQ-10",
    "FAQ-11",
    "FAQ-12",
    "FAQ-13",
    "FAQ-14",
    "FAQ-15",
    "FAQ-16",
}


def audiences(company, scope):
    office, _, kind = scope.rpartition("-")
    if kind not in ("B", "E") or (office and office not in OFFICES[company]):
        raise ValueError(f"Invalid audience {company}/{scope}")
    roles = ["EMPLOYEE", "INVITEE"] if kind == "B" else ["EMPLOYEE"]
    return [
        {"office_code": city, "audience_code": role}
        for city in OFFICES[company]
        if not office or office == city
        for role in roles
    ]


def guide(company, code, revision, scope, start, end, research, title, heading, steps, note):
    if not re.fullmatch(r"[A-Z]+-[0-9]{3}", code) or revision < 1:
        raise ValueError(f"Invalid code or revision for {code}")
    if not all(s.strip() for s in (title, heading, *steps, note)):
        raise ValueError(f"Missing content in {code}")
    kind = "procedure" if len(steps) > 1 else "case"
    body = (
        "\n".join(f"{i}. {step}" for i, step in enumerate(steps, 1))
        if kind == "procedure"
        else steps[0]
    )
    text = (
        f"# {title}\n\n> Dữ liệu giả lập · Công ty {company} · {code} · Phiên bản {revision}\n\n"
        f"## {heading}\n\n{body}\n\n## Lưu ý\n\n{note}\n"
    )
    row = {
        "company_code": f"COMPANY_{company}",
        "code": code,
        "revision": revision,
        "title": title,
        "topic": TOPICS[code.split("-")[0]],
        "language": "vi",
        "kind": kind,
        "synthetic": True,
        "status": "DRAFT",
        "source_ids": ["synthetic"],
        "valid_from_date": start,
        "valid_to_date": end or None,
        "audiences": audiences(company, scope),
    }
    # References describe research context. All policy text was authored for these fixtures.
    if research != "-":
        row["research_ref"] = research
    return row, text


def procedures():
    with (CONTENT / "core.psv").open(encoding="utf-8", newline="") as stream:
        for item in csv.DictReader(stream, delimiter="|"):
            if None in item:
                raise ValueError("Unexpected procedure column")
            yield guide(
                item["company"],
                item["code"],
                int(item["revision"]),
                item["scope"],
                item["start"],
                item["end"],
                item["research"],
                item["title"],
                item["heading"],
                [item["first"], item["second"]],
                item["exception"],
            )


def cases():
    # Each row is a distinct situation and response. The group supplies a shared follow-up.
    group = None
    with (CONTENT / "cases.psv").open(encoding="utf-8", newline="") as stream:
        for key, label, content in csv.reader(stream, delimiter="|"):
            if key.startswith("@"):
                group, heading, note = key[1:], label, content
                continue
            if key[:-1] != group:
                raise ValueError(f"Wrong case group for {key}")
            scope = "B" if group in INVITEE_GROUPS else "E"
            yield guide("A", key, 1, scope, "2027-01-01", "", "-", label, heading, [content], note)
