from typing import Annotated, TypeVar

from fastapi import Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, get_db
from app.models import Employee

DbSession = Annotated[Session, Depends(get_db)]
Record = TypeVar("Record", bound=Base)


def integrity_code(exc: IntegrityError) -> object:
    code = getattr(exc.orig, "sqlite_errorcode", None)
    if code is None and exc.orig.args:
        return exc.orig.args[0]
    return code


def find_record(model: type[Record], record_id: int, db: Session) -> Record:
    record = db.get(model, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return record


def list_records(model: type[Record], db: Session) -> list[Record]:
    return list(db.scalars(select(model).order_by("id")).all())


def save_record(record: Record, data: BaseModel, db: Session) -> Record:
    values = data.model_dump()
    if db.get(Employee, values["employee_id"]) is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    for field, value in values.items():
        setattr(record, field, value)
    db.add(record)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if integrity_code(exc) in (1452, 787):
            raise HTTPException(status_code=404, detail="Employee not found") from exc
        raise
    db.refresh(record)
    return record


def delete_record(model: type[Record], record_id: int, db: Session) -> Response:
    db.delete(find_record(model, record_id, db))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
