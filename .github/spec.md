# HRmini - MVP Specification

## Goal
A lightweight, containerized HR management API built with FastAPI and MySQL, designed for managing core employee records and departments, with full Arabic RTL readiness.

## Core Entities (MVP)
1. **Departments (`departments`):**
   - `id`, `name_ar`, `name_en`, `code`, `created_at`
2. **Employees (`employees`):**
   - `id`, `employee_code` (الرقم الرمزي/الوظيفي - unique), `full_name_ar`, `email`, `phone`, `department_id` (FK), `job_title`, `status` (active/on_leave/inactive), `created_at`

## Required API Endpoints (Phase 1)
- `GET /health` - Check API and DB connection status.
- `POST /departments/`, `GET /departments/` - Create and list departments.
- `POST /employees/`, `GET /employees/`, `GET /employees/{id}`, `PUT /employees/{id}`, `DELETE /employees/{id}` - Full CRUD for employees.

## Development Workflow
- Phase 1: Setup Docker (`Dockerfile`, `docker-compose.yml`), `.env.example`, `.gitignore`, and FastAPI `/health` endpoint.
- Phase 2: Database connection, SQLAlchemy models, and Alembic/auto-table creation.
- Phase 3: CRUD Routers & Pydantic Schemas.
- Phase 4: Minimal Arabic RTL web dashboard (or Swagger UI verification) + GitHub Actions CI check.