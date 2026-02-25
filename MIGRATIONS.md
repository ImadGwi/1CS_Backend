# Database Migrations Guide

We use **Alembic** alongside SQLAlchemy to manage database migrations. This document explains how to create new migrations and apply them to your database.

> [!IMPORTANT]
> Always prefix alembic commands with `uv run` to ensure they execute within the project's virtual environment.

## 1. Creating a New Migration

Whenever you modify a SQLAlchemy model (e.g., adding a new field to `Users.py` or creating a new model), you must create a migration script so the database schema reflects your code changes.

1.  **Make sure your models are imported:**
    Ensure any new models you create are imported into your `alembic/env.py` (or wherever your `Base.metadata` is configured for Alembic) so Alembic can detect them.

2.  **Generate the migration script:**
    Run the autogenerate command. Provide a clear, descriptive message explaining what changed.
    ```bash
    uv run alembic revision --autogenerate -m "added phone_number to users"
    ```

3.  **Review the generated script:**
    Alembics autogenerate is smart, but not perfect (especially with things like column renames). Always open the newly generated file in the `alembic/versions/` directory and review the `upgrade()` and `downgrade()` functions to ensure they look correct.

## 2. Applying Migrations

To apply your newly generated migration (or migrations created by others that you just pulled), run the upgrade command.

```bash
uv run alembic upgrade head
```
This updates your database schema to the latest version.

## 3. Reverting Migrations (Optional)

If you made a mistake and need to roll back the last applied migration:

```bash
# Revert the last single migration
uv run alembic downgrade -1
```

If you need to downgrade to a specific revision or the base state:
```bash
# Downgrade to base (empty database)
uv run alembic downgrade base
```
