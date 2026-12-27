# HRmini

An MVP HR application using FastAPI and MySQL, with an Arabic RTL dashboard.
Text fields support Arabic via MySQL's `utf8mb4` character set.
The application has no authentication and is intended for local development; do not
expose it to an untrusted network without adding appropriate access controls.

## Run with Docker

1. Copy `.env.example` to `.env` and replace both example passwords.
2. Run `docker compose up --build`.
3. Open `http://localhost:8000/` for the dashboard,
   `http://localhost:8000/docs` for Swagger UI, or
   `http://localhost:8000/health` to check the API and database.

Use the dashboard to add departments and manage employees. Search filters the
employee list in the browser. At least one department is needed before adding
an employee. The dashboard also manages employee-linked leave, attendance,
education, project, and activity records, each with its own search.
Use the navigation menu or overview cards to switch between sections; each
section has a linkable URL and the browser back and forward buttons work.

The database is stored in the `mysql_data` Docker volume. MySQL initializes its
database and credentials only when the volume is first created; changing `.env`
later does not change existing MySQL users or passwords. Keep `.env` private.
The API creates missing tables on startup and requires the database to be
available then. Automatic table creation does not migrate existing tables;
schema changes to an existing installation require a migration.
The five employee-record tables are new tables and are created automatically
at startup without changing existing employee or department data. MySQL is
available on `127.0.0.1:3306` for local database tools.

## API

- `GET /health` checks the database, returning HTTP 503 when it is unavailable.
- `POST /departments/` and `GET /departments/` create and list departments.
- `POST /employees/`, `GET /employees/`, `GET /employees/{id}`,
  `PUT /employees/{id}`, and `DELETE /employees/{id}` manage employees.
- `/leaves/`, `/attendance/`, `/educations/`, `/projects/`, and `/activities/`
  support `POST` and `GET`; each also supports `GET`, `PUT`, and `DELETE` on
  `/{id}`. Each record requires an existing `employee_id`.

Create a department before creating an employee. All employee fields shown in
Swagger are required on creation and full replacement with `PUT`. Employee
status must be `active`, `on_leave`, or `inactive`. Duplicate employee codes
return HTTP 409; a missing department or employee returns HTTP 404. Deletes
return HTTP 204.
An employee with linked records cannot be deleted until those records are
deleted (HTTP 409). Leave `days_count` accepts fractional days to two decimal
places. Attendance `check_out`, project `end_date`, and record notes are
optional. `check_in` is required for every attendance status. Attendance
times are local times without a timezone, with precision up to seconds.

## Tests

With Python 3.12 installed, run:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests use an isolated in-memory SQLite database. Docker uses MySQL.
