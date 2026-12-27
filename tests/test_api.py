import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    monkeypatch.setattr(Base.metadata, "create_all", lambda **kwargs: None)

    def override_db():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    with TestClient(app, raise_server_exceptions=True) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def department(client):
    response = client.post(
        "/departments/", json={"name_ar": "الموارد البشرية", "name_en": "Human Resources", "code": "HR"}
    )
    assert response.status_code == 201
    return response.json()


def employee_data(department_id):
    return {
        "employee_code": "EMP-001",
        "full_name_ar": "أحمد محمد",
        "email": "ahmed@example.com",
        "phone": "123456",
        "department_id": department_id,
        "job_title": "مدير",
        "status": "active",
    }


def test_dashboard_and_assets_are_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert 'lang="ar"' in response.text
    assert 'dir="rtl"' in response.text
    for path in ("/static/dashboard.css", "/static/dashboard.js", "/static/records.js"):
        assert client.get(path).status_code == 200


def test_health_and_database_failure(client):
    assert client.get("/health").json() == {"status": "ok", "database": "ok"}

    class BrokenSession:
        def execute(self, statement):
            raise OperationalError("SELECT 1", {}, Exception("unavailable"))

    app.dependency_overrides[get_db] = lambda: BrokenSession()
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database connection unavailable"}


def test_department_and_employee_crud(client):
    dept = department(client)
    assert dept["name_ar"] == "الموارد البشرية"
    assert client.get("/departments/").json() == [dept]

    data = employee_data(dept["id"])
    response = client.post("/employees/", json=data)
    assert response.status_code == 201
    employee = response.json()
    assert employee["full_name_ar"] == data["full_name_ar"]
    assert "created_at" in employee
    employee_id = employee["id"]
    assert client.get("/employees/").json() == [employee]
    assert client.get(f"/employees/{employee_id}").json() == employee

    data["status"] = "on_leave"
    data["job_title"] = "مهندس"
    updated = client.put(f"/employees/{employee_id}", json=data)
    assert updated.status_code == 200
    assert updated.json()["status"] == "on_leave"
    assert updated.json()["job_title"] == "مهندس"
    assert updated.json()["created_at"] == employee["created_at"]
    assert client.delete(f"/employees/{employee_id}").status_code == 204
    assert client.get(f"/employees/{employee_id}").status_code == 404
    assert client.delete(f"/employees/{employee_id}").status_code == 404
    assert client.get("/employees/").json() == []


def test_employee_validation_and_uniqueness(client):
    dept = department(client)
    data = employee_data(dept["id"])
    assert client.post("/employees/", json=data).status_code == 201
    assert client.post("/employees/", json=data).status_code == 409

    other = {**data, "employee_code": "EMP-002"}
    other_id = client.post("/employees/", json=other).json()["id"]
    assert client.put(f"/employees/{other_id}", json=data).status_code == 409
    assert client.get(f"/employees/{other_id}").json()["employee_code"] == "EMP-002"
    assert client.post("/employees/", json={**other, "department_id": 999}).status_code == 404
    assert client.post("/employees/", json={**other, "status": "unknown"}).status_code == 422
    assert client.put("/employees/999", json=other).status_code == 404


@pytest.mark.parametrize(
    ("path", "data", "changed_field", "changed_value"),
    [
        ("leaves", {"leave_type": "زمنية", "start_date": "2026-01-01", "end_date": "2026-01-01",
                    "days_count": "0.5", "status": "قيد الانتظار", "notes": None}, "status", "موافق عليها"),
        ("attendance", {"work_date": "2026-01-01", "check_in": "09:00", "check_out": None,
                        "status": "حاضر", "notes": None}, "check_out", "17:00:00"),
        ("educations", {"degree": "بكالوريوس", "major": "هندسة", "university": "جامعة",
                       "graduation_year": 2020, "country": "العراق"}, "degree", "ماجستير"),
        ("projects", {"title": "مشروع", "description": "وصف", "start_date": "2026-01-01",
                     "end_date": None, "status": "قيد التنفيذ"}, "status", "مكتمل"),
        ("activities", {"activity_type": "ورشة عمل", "title": "نشاط",
                       "activity_date": "2026-01-01", "location": "بغداد", "notes": None}, "title", "مؤتمر"),
    ],
)
def test_linked_record_crud_and_employee_protection(client, path, data, changed_field, changed_value):
    dept = department(client)
    employee_id = client.post("/employees/", json=employee_data(dept["id"])).json()["id"]
    payload = {**data, "employee_id": employee_id}
    assert client.post(f"/{path}/", json={**payload, "employee_id": 999}).status_code == 404
    response = client.post(f"/{path}/", json=payload)
    assert response.status_code == 201
    record = response.json()
    record_id = record["id"]
    assert record["employee_id"] == employee_id
    if path == "leaves":
        assert record["days_count"] == "0.50"
    assert client.get(f"/{path}/").json() == [record]
    assert client.get(f"/{path}/{record_id}").json() == record
    updated = client.put(f"/{path}/{record_id}", json={**payload, changed_field: changed_value})
    assert updated.status_code == 200
    assert updated.json()[changed_field] == changed_value
    assert updated.json()["created_at"] == record["created_at"]
    assert client.delete(f"/employees/{employee_id}").status_code == 409
    assert client.get(f"/employees/{employee_id}").status_code == 200
    assert client.delete(f"/{path}/{record_id}").status_code == 204
    assert client.get(f"/{path}/{record_id}").status_code == 404
    assert client.put(f"/{path}/{record_id}", json=payload).status_code == 404
    assert client.delete(f"/{path}/{record_id}").status_code == 404
    assert client.delete(f"/employees/{employee_id}").status_code == 204


def test_record_validation(client):
    employee_id = client.post("/employees/", json=employee_data(department(client)["id"])).json()["id"]
    leave = {"employee_id": employee_id, "leave_type": "سنوية", "start_date": "2026-01-02",
             "end_date": "2026-01-01", "days_count": "0.5", "status": "قيد الانتظار"}
    assert client.post("/leaves/", json=leave).status_code == 422
    assert client.post("/leaves/", json={**leave, "end_date": "2026-01-02", "days_count": 0}).status_code == 422
    assert client.post("/leaves/", json={**leave, "end_date": "2026-01-02", "status": "invalid"}).status_code == 422
    project = {"employee_id": employee_id, "title": "مشروع", "description": "وصف",
               "start_date": "2026-01-02", "end_date": "2026-01-01", "status": "قيد التنفيذ"}
    assert client.post("/projects/", json=project).status_code == 422
    attendance = {"employee_id": employee_id, "work_date": "2026-01-01", "check_in": "09:00:00+03:00",
                  "status": "حاضر"}
    assert client.post("/attendance/", json=attendance).status_code == 422
    assert client.post("/attendance/", json={**attendance, "check_in": "09:00:00.123"}).status_code == 422
