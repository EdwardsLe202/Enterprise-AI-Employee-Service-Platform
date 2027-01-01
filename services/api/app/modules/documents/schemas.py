"""Request and response contracts shared by HR imports and employee reads."""

from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, JsonValue, SkipValidation, model_validator

MAX_FILE = 512 * 1024
Positive = Annotated[int, Field(strict=True, gt=0, le=2147483647)]
Role = Literal["INVITEE", "EMPLOYEE"]
Status = Literal["DRAFT", "APPROVED", "REVOKED"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewDocument(Input):
    code: str = Field(pattern=r"^[A-Z][A-Z0-9_-]{0,63}$", examples=["IT-001"])
    title: str = Field(
        min_length=1,
        max_length=240,
        pattern=r"^[^\x00\r\n]*[^\s\x00][^\x00\r\n]*$",
        examples=["Laptop pickup"],
    )


class Document(NewDocument):
    id: UUID
    version: int


class Audience(Input):
    office_id: UUID = Field(description="Office ID from the HR directory.")
    audience_code: Role


class Applicability(Input):
    valid_from_date: date = Field(examples=["2027-01-01"])
    valid_to_date: date | None = Field(
        default=None, description="Exclusive end date, null for no end."
    )
    audiences: list[Audience] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def check_dates(self):
        if self.valid_to_date and self.valid_to_date <= self.valid_from_date:
            raise ValueError("Empty effective period")
        self.audiences.sort(key=lambda a: (a.office_id, a.audience_code))
        if len({(a.office_id, a.audience_code) for a in self.audiences}) != len(self.audiences):
            raise ValueError("Duplicate audience")
        return self


class Decision(Input):
    document_version: Positive = Field(
        description="Current administrative version from HR history.", examples=[2]
    )


class Approval(Decision):
    replace_version_id: UUID | None = Field(
        default=None,
        description="Optional approved revision ID to withdraw immediately in this same transaction.",
    )


class Edit(Applicability, Decision):
    pass


class Metadata(Edit):
    revision: Positive = Field(examples=[1])


class Question(Input):
    clause: str = Field(pattern=r"^C[1-9][0-9]{0,5}$", examples=["C1"])
    question: str = Field(pattern=r"\S", max_length=512, examples=["Where can I collect a laptop?"])
    answer: str = Field(
        pattern=r"\S",
        max_length=8192,
        description="Exact paragraph below the matching clause heading.",
        examples=["Visit the IT desk."],
    )


class FileRow(NewDocument, Applicability):
    revision: Positive
    document_version: Positive | None = Field(
        default=None,
        description="Omit for a new code. Required for a new revision of an existing code.",
    )


class ImportRow(FileRow):
    filename: str = Field(max_length=160, examples=["pickup.md"])
    markdown: str = Field(
        max_length=MAX_FILE, examples=["# Pickup\n\n## Điều 1\n\nVisit the IT desk."]
    )
    evidence: dict[str, JsonValue] = Field(
        default_factory=dict, description="Private HR provenance, never shown in employee reads."
    )
    faqs: list[Question] = Field(default_factory=list, max_length=100)


class Batch(Input):
    items: list[SkipValidation[ImportRow]] = Field(min_length=1, max_length=100)


class RowResult(BaseModel):
    row: int
    outcome: Literal["created", "unchanged", "conflicting", "invalid"]
    version_id: UUID | None = None
    document_version: int | None = None
    error: str | None = None


class ImportResults(BaseModel):
    items: list[RowResult]


class Revision(Applicability):
    id: UUID
    document_id: UUID
    document_version: int
    code: str
    title: str
    revision: int
    content_digest: str
    filename: str
    media_type: str
    byte_count: int
    extraction_status: Literal["NOT_REQUIRED", "UPLOADED"]
    status: Status
    approved_by: UUID | None
    approved_at: datetime | None
    revoked_by: UUID | None
    revoked_at: datetime | None
    replaced_by: UUID | None
    job_action: Literal["INDEX", "REMOVE"] | None
    job_status: Literal["PENDING", "PROCESSING", "DONE", "FAILED"] | None


class Preview(Revision):
    markdown: str | None
    evidence: dict[str, JsonValue]
    faqs: list[Question]


class SectionLink(BaseModel):
    id: UUID
    heading: str


class Citation(SectionLink):
    title: str
    revision: int
    text: str
    source_locator: str


class Readable(BaseModel):
    id: UUID
    title: str
    code: str
    revision: int
    sections: list[SectionLink]


class Original(BaseModel):
    id: UUID
    title: str
    revision: int
    markdown: str


class Answer(Question):
    id: UUID
    version_id: UUID
    title: str
    code: str
    revision: int
