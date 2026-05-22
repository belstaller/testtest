# anthropic test

A production-ready full-stack application built with **Next.js**, **Python**, **PostgreSQL**, and **Docker**, structured around **Clean Architecture** principles.

---

## Table of Contents

- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Clean Architecture Layers](#clean-architecture-layers)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Running with Docker](#running-with-docker)
- [Development](#development)
- [API Overview](#api-overview)
- [Database Migrations](#database-migrations)
- [Linting & Formatting](#linting--formatting)

---

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Frontend   | Next.js 14 (App Router, TypeScript) |
| Backend    | Python 3.12 (FastAPI)               |
| Database   | PostgreSQL 15                       |
| Container  | Docker & Docker Compose             |
| ORM        | SQLAlchemy 2.x + Alembic            |

---

## Project Structure

```
anthropic-test/
├── src/
│   ├── domain/               # Entities, Value Objects, Repository Interfaces
│   │   ├── entities/
│   │   ├── value-objects/
│   │   ├── repositories/
│   │   └── services/
│   ├── application/          # Use Cases, DTOs, Application Services
│   │   ├── use-cases/
│   │   ├── dtos/
│   │   └── ports/
│   ├── infrastructure/       # DB, ORM, External Adapters
│   │   ├── database/
│   │   ├── repositories/
│   │   └── config/
│   └── interfaces/           # Controllers, Route Handlers, Next.js App
│       ├── api/
│       └── web/              # Next.js frontend
├── alembic/                  # Database migrations
├── tests/
│   ├── unit/
│   └── integration/
├── docker/
│   ├── Dockerfile.frontend
│   └── Dockerfile.backend
├── docker-compose.yml
├── docker-compose.override.yml
├── pyproject.toml
├── package.json
├── tsconfig.json
├── next.config.ts
├── .env.example
├── .gitignore
└── README.md
```

---

## Clean Architecture Layers

This project strictly follows Clean Architecture. Dependencies point **inward only**:

```
interfaces → application → domain
infrastructure → application → domain
```

### `src/domain/` — The Core
The heart of the application. Contains all business rules with **zero external dependencies**.
- **Entities**: Objects with identity and lifecycle (e.g., `User`)
- **Value Objects**: Immutable, equality by value (e.g., `Email`)
- **Repository Interfaces**: Abstractions describing *what* persistence does, not *how*
- **Domain Services**: Business logic that spans multiple entities

### `src/application/` — Use Cases
Orchestrates domain objects to fulfil use cases. Knows *what* to do, not *how*.
- **Use Cases**: Single-responsibility classes with an `execute(dto)` method
- **DTOs**: Input/output contracts that cross layer boundaries
- **Ports**: Interfaces for infrastructure needs (e.g., `IUserRepository`)

### `src/infrastructure/` — Implementation Details
All I/O lives here. Implements interfaces defined in `domain/` and `application/`.
- **Repository Implementations**: Map DB rows ↔ domain entities via SQLAlchemy
- **Database Config**: SQLAlchemy engine, session factory, Alembic setup
- **ORM Models**: SQLAlchemy table definitions (never leak into domain)

### `src/interfaces/` — Entry Points
Translates external input into use case calls and serialises responses.
- **FastAPI Routers**: Thin HTTP controllers — validate → call use case → serialise
- **Next.js App**: Frontend pages and API route handlers that consume the backend

---

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/)
- [Node.js 20+](https://nodejs.org/) (for local frontend development)
- [Python 3.12+](https://www.python.org/) (for local backend development)

### Quick Start (Docker)

```bash
# 1. Clone the repository
git clone <repo-url>
cd anthropic-test

# 2. Copy and configure environment variables
cp .env.example .env

# 3. Start all services
docker compose up --build

# Frontend → http://localhost:3000
# Backend API → http://localhost:8000
# API Docs → http://localhost:8000/docs
```

---

## Environment Variables

Copy `.env.example` to `.env` and fill in the values:

```bash
cp .env.example .env
```

| Variable              | Description                          | Default                  |
|-----------------------|--------------------------------------|--------------------------|
| `DATABASE_URL`        | PostgreSQL connection string         | see `.env.example`       |
| `POSTGRES_USER`       | PostgreSQL username                  | `postgres`               |
| `POSTGRES_PASSWORD`   | PostgreSQL password                  | `postgres`               |
| `POSTGRES_DB`         | PostgreSQL database name             | `anthropic_test`         |
| `NEXT_PUBLIC_API_URL` | Backend URL used by Next.js          | `http://localhost:8000`  |
| `SECRET_KEY`          | Application secret (JWT signing etc) | —                        |

---

## Running with Docker

```bash
# Start all services (detached)
docker compose up -d --build

# View logs
docker compose logs -f

# Stop all services
docker compose down

# Stop and remove volumes (wipes DB)
docker compose down -v
```

---

## Development

### Backend (Python / FastAPI)

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Run development server
uvicorn src.interfaces.api.main:app --reload --port 8000
```

### Frontend (Next.js)

```bash
# Install dependencies
npm install

# Run development server
npm run dev  # → http://localhost:3000
```

---

## Database Migrations

Migrations are managed by [Alembic](https://alembic.sqlalchemy.org/).

```bash
# Apply all pending migrations
alembic upgrade head

# Create a new migration
alembic revision --autogenerate -m "your migration message"

# Roll back one migration
alembic downgrade -1
```

---

## API Overview

| Method | Path           | Description          |
|--------|----------------|----------------------|
| GET    | `/health`      | Health check         |
| POST   | `/api/users`   | Create a new user    |
| GET    | `/api/users`   | List all users       |
| GET    | `/api/users/{id}` | Get user by ID    |

Interactive API documentation is available at **http://localhost:8000/docs** (Swagger UI).

---

## Linting & Formatting

### Python

```bash
# Format
ruff format .

# Lint
ruff check .

# Type check
mypy src/
```

### TypeScript / Next.js

```bash
# Lint
npm run lint

# Format
npm run format

# Type check
npm run type-check
```

---

## Testing

```bash
# Python unit tests
pytest tests/unit -v

# Python integration tests (requires running DB)
pytest tests/integration -v

# All Python tests with coverage
pytest --cov=src tests/

# Frontend tests
npm run test
```
