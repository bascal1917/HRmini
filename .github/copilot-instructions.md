# HRmini - Project Instructions & Architecture Rules

## 1. Tech Stack & Environment
- **Backend:** Python 3.11+ with FastAPI (RESTful API, Pydantic v2, SQLAlchemy 2.0).
- **Database:** MySQL 8.0 running in Docker (with optional phpMyAdmin service in Docker Compose).
- **Containerization:** Docker & `docker-compose.yml` for app and DB services.
- **UI Language:** Arabic (RTL layout support) for any frontend views/templates; English for code, variable names, and API endpoints.

## 2. Coding Standards & Structure
- Follow a clean modular architecture:
  - `app/main.py` (Entry point & router registration)
  - `app/database.py` (SQLAlchemy connection & session)
  - `app/models/` (SQLAlchemy ORM models)
  - `app/schemas/` (Pydantic validation schemas)
  - `app/routers/` (API endpoints)
  - `app/core/config.py` (Environment variables via `.env`)
- Use type hints everywhere in Python.
- Never hardcode database credentials; always read from `.env`.
- Use `.env.example` for documentation on GitHub.

## 3. Agent Behavior Rules
- Work in small, verifiable steps. Explain the plan briefly before modifying multiple files.
- Always check for port conflicts (use port `3306:3306` in Docker Compose).
- After implementing a new feature or endpoint, provide a quick verification command (e.g., `pytest` or `curl` / Swagger UI check).
- Do not delete existing database migrations or `.env` files without explicit confirmation.