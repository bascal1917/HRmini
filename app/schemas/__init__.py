from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DepartmentCreate(BaseModel):
    name_ar: str = Field(min_length=1, max_length=255)
    name_en: str = Field(min_length=1, max_length=255)
    code: str = Field(min_length=1, max_length=100)


class DepartmentRead(DepartmentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=1, max_length=100)
    full_name_ar: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=1, max_length=255)
    phone: str = Field(min_length=1, max_length=50)
    department_id: int = Field(gt=0)
    job_title: str = Field(min_length=1, max_length=255)
    status: Literal["active", "on_leave", "inactive"]


class EmployeeRead(EmployeeCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


from app.schemas.records import (
    ActivityCreate, ActivityRead, AttendanceCreate, AttendanceRead,
    EducationCreate, EducationRead, LeaveCreate, LeaveRead, ProjectCreate, ProjectRead,
)

__all__ = [
    "DepartmentCreate", "DepartmentRead", "EmployeeCreate", "EmployeeRead",
    "ActivityCreate", "ActivityRead", "AttendanceCreate", "AttendanceRead",
    "EducationCreate", "EducationRead", "LeaveCreate", "LeaveRead", "ProjectCreate", "ProjectRead",
]
