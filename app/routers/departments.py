from fastapi import APIRouter, status
from sqlalchemy import select

from app.models import Department
from app.routers.common import DbSession
from app.schemas import DepartmentCreate, DepartmentRead

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.post("/", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
def create_department(data: DepartmentCreate, db: DbSession) -> Department:
    department = Department(**data.model_dump())
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


@router.get("/", response_model=list[DepartmentRead])
def list_departments(db: DbSession) -> list[Department]:
    return list(db.scalars(select(Department).order_by(Department.id)).all())
