# 1CS_Backend Naming Conventions & Code Style

This document outlines the strict naming methodology and architectural structure adopted in this codebase. Always follow these rules when adding new objects, routes, or features.

---

## 1. Directory Structure & Architecture

The application is heavily modularized. Each layer has a specific responsibility:

*   `models/`: SQLAlchemy ORM definitions and Enums.
*   `schemas/`: Pydantic models for validation, serialization, and deserialization.
*   `services/`: Core business logic and database queries/mutations.
*   `routers/`: HTTP endpoint definitions and dependency injections (like Auth and Role checks).
*   `error/`: Custom exceptions and API error handlers.
*   `utils/`: Helper utilities (connection managers, pagination, authentication logic).

---

## 2. File Naming Rules

*   **Models**: PascalCase (e.g., `Users.py`, `Message.py`, `Topic.py`). Exceptionally, lowercase/snake_case might occasionally occur (e.g., `specialty.py`), but PascalCase is preferred for strictly defining database entities.
*   **Schemas**: `snake_case` corresponding to the entity (e.g., `message.py`, `topic.py`, `specialty.py`).
*   **Services**: `snake_case` corresponding to the entity (e.g., `message.py`, `topic.py`, `specialty.py`).
*   **Routers**: `snake_case` corresponding to the entity.

---

## 3. Database Models (`models/`)

*   **Class Names**: `PascalCase`, strictly singular (e.g., `class User(Base):`, `class Specialty(Base):`).
*   **Table Names** (`__tablename__`): Lowercase, typically plural, using underscores if multiple words (e.g., `users`, `specialties`, `message_reads`).
*   **Column / Field Attributes**: `camelCase` (e.g., `groupId`, `createdAt`, `messageType`, `specialtyId`). This allows seamless JSON mapping to Javascript frontends natively.
*   **Foreign Keys**: Follow the format `[entity]Id` (e.g., `groupId`, `userId`).

---

## 4. Pydantic Schemas (`schemas/`)

*   **Class Names**: `PascalCase`. The name should reflect the intent of the DTO (Data Transfer Object):
    *   `[Model]Base`: For shared fields between creation and reading.
    *   `[Model]Create`: Used for HTTP POST bodies (e.g., `SpecialtyCreate`).
    *   `[Model]Update`: Used for HTTP PATCH/PUT bodies, normally all fields marked `Optional` (e.g., `SpecialtyUpdate`).
    *   `[Model]Response`: Used as response models. They should inherit from the Base schema, add `id`, and contain `model_config = ConfigDict(from_attributes=True)` to parse SQLAlchemy objects directly.

---

## 5. Services (`services/`)

*   **Function Names**: Always `camelCase` with the suffix `Service` appended to the end (e.g., `createSpecialtyService`, `getTopicsByTagsService`, `sendMessageService`).
*   **Responsibilities**: Functions handle the database operations, business logic checking, exception throwing (e.g., `raise NotFoundException`), and committing.
*   **Database Interactions**: Use `sqlalchemy.select`, `sqlalchemy.orm.selectinload`, and the `paginate` utility for fetching items.
*   **Parameters**: The first arguments should ideally be identifying keys or body payloads, followed by the `db: AsyncSession`. Optionally pass `current_user: User` if authorization restrictions or records linking depend on who called the action.

---

## 6. Routers (`routers/`)

*   **Prefixes**: Usually set once on the `APIRouter()` instantiation (e.g., `prefix="/specialty"`). Avoid duplicating it on endpoint routes unless distinguishing specifics.
*   **Function Names**: `snake_case` followed by `_router` suffix (e.g., `create_specialty_router`, `get_all_specialties_router`).
*   **Dependencies (`Depends`)**:
    *   Always use `Depends(get_db)` to acquire the asynchronous database session.
    *   Use `Depends(RoleChecker([...]))` to restrict endpoints (e.g., `current_user=Depends(allow_students_and_teachers)`).

---

## 7. Error Handling

Do not return generic HTTP responses manually upon failure; throw Custom Application Exceptions. These cleanly interface with FastAPI Exception handlers:
*   `raise NotFoundException(resource="Item")` (Returns 404)
*   `raise BadRequestException(detail="...")` (Returns 400)
*   `raise UnauthorizedException(detail="...")` (Returns 401/403)

---

## 8. Import Order Preferences

A typical file block imports in this order to maximize readability:
1.  Python standard typing libraries (`from typing import ...`)
2.  FastAPI specific (`from fastapi import ...`)
3.  SQLAlchemy extensions (`from sqlalchemy import ...`)
4.  Database Base Configuration (`from db.database import ...`)
5.  Project Models (`from models.Users import ...`)
6.  Project Schemas (`from schemas.user import ...`)
7.  Project Services (`from services import ...`)
8.  Utilities and Exceptions (`from error.exceptions import ...`)
