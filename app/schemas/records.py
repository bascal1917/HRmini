from datetime import date, datetime, time
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class RecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class LeaveCreate(BaseModel):
    employee_id: int = Field(gt=0)
    leave_type: Literal["سنوية", "مرضية", "اضطرارية", "زمنية"]
    start_date: date
    end_date: date
    days_count: Decimal = Field(gt=0, max_digits=8, decimal_places=2)
    status: Literal["قيد الانتظار", "موافق عليها", "مرفوضة"]
    notes: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError("end_date must not be before start_date")
        return self


class LeaveRead(LeaveCreate, RecordRead):
    pass


class AttendanceCreate(BaseModel):
    employee_id: int = Field(gt=0)
    work_date: date
    check_in: time
    check_out: time | None = None
    status: Literal["حاضر", "متأخر", "غائب", "إجازة"]
    notes: str | None = Field(default=None, max_length=4000)

    @field_validator("check_in", "check_out")
    @classmethod
    def validate_time(cls, value: time | None) -> time | None:
        if value is not None and (value.tzinfo is not None or value.microsecond):
            raise ValueError("time must be local and have at most second precision")
        return value


class AttendanceRead(AttendanceCreate, RecordRead):
    pass


class EducationCreate(BaseModel):
    employee_id: int = Field(gt=0)
    degree: Literal["بكالوريوس", "ماجستير", "دكتوراه", "دبلوم", "أخرى"]
    major: str = Field(min_length=1, max_length=255)
    university: str = Field(min_length=1, max_length=255)
    graduation_year: int = Field(ge=1, le=9999)
    country: str = Field(min_length=1, max_length=255)


class EducationRead(EducationCreate, RecordRead):
    pass


class ProjectCreate(BaseModel):
    employee_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=4000)
    start_date: date
    end_date: date | None = None
    status: Literal["قيد التنفيذ", "مكتمل", "متوقف"]

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date must not be before start_date")
        return self


class ProjectRead(ProjectCreate, RecordRead):
    pass


class ActivityCreate(BaseModel):
    employee_id: int = Field(gt=0)
    activity_type: Literal["دورة تدريبية", "ورشة عمل", "مؤتمر", "كتاب شكر", "أخرى"]
    title: str = Field(min_length=1, max_length=255)
    activity_date: date
    location: str = Field(min_length=1, max_length=255)
    notes: str | None = Field(default=None, max_length=4000)


class ActivityRead(ActivityCreate, RecordRead):
    pass
