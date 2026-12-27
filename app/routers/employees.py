from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Department, Employee
from app.routers.common import DbSession, integrity_code
from app.schemas import EmployeeCreate, EmployeeRead

router = APIRouter(prefix="/employees", tags=["Employees"])


def find_employee(employee_id: int, db: Session) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


def save_employee(employee: Employee, data: EmployeeCreate, db: Session) -> Employee:
    if db.get(Department, data.department_id) is None:
        raise HTTPException(status_code=404, detail="Department not found")
    for field, value in data.model_dump().items():
        setattr(employee, field, value)
    db.add(employee)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        code = integrity_code(exc)
        if code in (1062, 2067):
            raise HTTPException(status_code=409, detail="Employee code already exists") from exc
        if code in (1452, 787):
            raise HTTPException(status_code=404, detail="Department not found") from exc
        raise
    db.refresh(employee)
    return employee


@router.post("/", response_model=EmployeeRead, status_code=status.HTTP_201_CREATED)
def create_employee(data: EmployeeCreate, db: DbSession) -> Employee:
    return save_employee(Employee(), data, db)


@router.get("/", response_model=list[EmployeeRead])
def list_employees(db: DbSession) -> list[Employee]:
    return list(db.scalars(select(Employee).order_by(Employee.id)).all())


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(employee_id: int, db: DbSession) -> Employee:
    return find_employee(employee_id, db)


@router.put("/{employee_id}", response_model=EmployeeRead)
def update_employee(employee_id: int, data: EmployeeCreate, db: DbSession) -> Employee:
    return save_employee(find_employee(employee_id, db), data, db)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int, db: DbSession) -> Response:
    db.delete(find_employee(employee_id, db))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if integrity_code(exc) in (1451, 787):
            raise HTTPException(status_code=409, detail="Employee has linked records") from exc
        raise
    return Response(status_code=status.HTTP_204_NO_CONTENT)
