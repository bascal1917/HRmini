from fastapi import APIRouter, Response, status

from app.models import Activity, Attendance, Education, Leave, Project
from app.routers.common import DbSession, delete_record, find_record, list_records, save_record
from app.schemas import (
    ActivityCreate, ActivityRead, AttendanceCreate, AttendanceRead,
    EducationCreate, EducationRead, LeaveCreate, LeaveRead, ProjectCreate, ProjectRead,
)

router = APIRouter()


@router.post("/leaves/", response_model=LeaveRead, status_code=status.HTTP_201_CREATED, tags=["Leaves"])
def create_leave(data: LeaveCreate, db: DbSession) -> Leave:
    return save_record(Leave(), data, db)


@router.get("/leaves/", response_model=list[LeaveRead], tags=["Leaves"])
def get_leaves(db: DbSession) -> list[Leave]:
    return list_records(Leave, db)


@router.get("/leaves/{record_id}", response_model=LeaveRead, tags=["Leaves"])
def get_leave(record_id: int, db: DbSession) -> Leave:
    return find_record(Leave, record_id, db)


@router.put("/leaves/{record_id}", response_model=LeaveRead, tags=["Leaves"])
def update_leave(record_id: int, data: LeaveCreate, db: DbSession) -> Leave:
    return save_record(find_record(Leave, record_id, db), data, db)


@router.delete("/leaves/{record_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Leaves"])
def delete_leave(record_id: int, db: DbSession) -> Response:
    return delete_record(Leave, record_id, db)


@router.post("/attendance/", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED, tags=["Attendance"])
def create_attendance(data: AttendanceCreate, db: DbSession) -> Attendance:
    return save_record(Attendance(), data, db)


@router.get("/attendance/", response_model=list[AttendanceRead], tags=["Attendance"])
def get_attendance_list(db: DbSession) -> list[Attendance]:
    return list_records(Attendance, db)


@router.get("/attendance/{record_id}", response_model=AttendanceRead, tags=["Attendance"])
def get_attendance(record_id: int, db: DbSession) -> Attendance:
    return find_record(Attendance, record_id, db)


@router.put("/attendance/{record_id}", response_model=AttendanceRead, tags=["Attendance"])
def update_attendance(record_id: int, data: AttendanceCreate, db: DbSession) -> Attendance:
    return save_record(find_record(Attendance, record_id, db), data, db)


@router.delete("/attendance/{record_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Attendance"])
def delete_attendance(record_id: int, db: DbSession) -> Response:
    return delete_record(Attendance, record_id, db)


@router.post("/educations/", response_model=EducationRead, status_code=status.HTTP_201_CREATED, tags=["Education"])
def create_education(data: EducationCreate, db: DbSession) -> Education:
    return save_record(Education(), data, db)


@router.get("/educations/", response_model=list[EducationRead], tags=["Education"])
def get_educations(db: DbSession) -> list[Education]:
    return list_records(Education, db)


@router.get("/educations/{record_id}", response_model=EducationRead, tags=["Education"])
def get_education(record_id: int, db: DbSession) -> Education:
    return find_record(Education, record_id, db)


@router.put("/educations/{record_id}", response_model=EducationRead, tags=["Education"])
def update_education(record_id: int, data: EducationCreate, db: DbSession) -> Education:
    return save_record(find_record(Education, record_id, db), data, db)


@router.delete("/educations/{record_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Education"])
def delete_education(record_id: int, db: DbSession) -> Response:
    return delete_record(Education, record_id, db)


@router.post("/projects/", response_model=ProjectRead, status_code=status.HTTP_201_CREATED, tags=["Projects"])
def create_project(data: ProjectCreate, db: DbSession) -> Project:
    return save_record(Project(), data, db)


@router.get("/projects/", response_model=list[ProjectRead], tags=["Projects"])
def get_projects(db: DbSession) -> list[Project]:
    return list_records(Project, db)


@router.get("/projects/{record_id}", response_model=ProjectRead, tags=["Projects"])
def get_project(record_id: int, db: DbSession) -> Project:
    return find_record(Project, record_id, db)


@router.put("/projects/{record_id}", response_model=ProjectRead, tags=["Projects"])
def update_project(record_id: int, data: ProjectCreate, db: DbSession) -> Project:
    return save_record(find_record(Project, record_id, db), data, db)


@router.delete("/projects/{record_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Projects"])
def delete_project(record_id: int, db: DbSession) -> Response:
    return delete_record(Project, record_id, db)


@router.post("/activities/", response_model=ActivityRead, status_code=status.HTTP_201_CREATED, tags=["Activities"])
def create_activity(data: ActivityCreate, db: DbSession) -> Activity:
    return save_record(Activity(), data, db)


@router.get("/activities/", response_model=list[ActivityRead], tags=["Activities"])
def get_activities(db: DbSession) -> list[Activity]:
    return list_records(Activity, db)


@router.get("/activities/{record_id}", response_model=ActivityRead, tags=["Activities"])
def get_activity(record_id: int, db: DbSession) -> Activity:
    return find_record(Activity, record_id, db)


@router.put("/activities/{record_id}", response_model=ActivityRead, tags=["Activities"])
def update_activity(record_id: int, data: ActivityCreate, db: DbSession) -> Activity:
    return save_record(find_record(Activity, record_id, db), data, db)


@router.delete("/activities/{record_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Activities"])
def delete_activity(record_id: int, db: DbSession) -> Response:
    return delete_record(Activity, record_id, db)
