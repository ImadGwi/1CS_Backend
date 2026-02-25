# Project Setup Guide

This document outlines the steps required to set up the backend project locally and the workflow to follow when collaborating. We use [uv](https://github.com/astral-sh/uv) for fast Python package management.

## 1. First-time Installation

Follow these steps when setting up the project for the first time on your machine.

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd 1CS_Backend
    ```

2.  **Environment Variables:**
    Copy the `.env.example` file to create your local `.env` file. Fill in your local database credentials and any other required secrets.
    ```bash
    cp .env.example .env
    ```

3.  **Install Dependencies using uv:**
    Run the following command to automatically create a virtual environment (if it doesn't exist) and install all required dependencies listed in `pyproject.toml` / `uv.lock`.
    ```bash
    uv sync
    ```

4.  **Run Database Migrations:**
    Before running the app, ensure your database schema is up-to-date.
    *Make sure your database server is running and the database specified in your `.env` exists.*
    ```bash
    uv run alembic upgrade head
    ```

5.  **Start the Development Server:**
    ```bash
    uv run main.py
    ```

---

## 2. Daily Workflow (After `git pull`)

Whenever you pull new changes from the shared repository (`git pull origin main`), you should always perform the following steps to ensure your local environment is synchronized with the new code.

1.  **Sync Dependencies:**
    Someone might have added or updated a library. Running `uv sync` ensures your local virtual environment matches the `uv.lock` file.
    ```bash
    uv sync
    ```

2.  **Apply New Migrations:**
    Someone might have changed the database schema (added a table, modified a column). Apply these changes to your local database.
    ```bash
    uv run alembic upgrade head
    ```
