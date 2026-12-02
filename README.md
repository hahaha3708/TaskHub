# TaskHub

Task management API for the FastAPI learning module. Day 1 covers layered architecture, Pydantic v2 schemas, dependency injection, and in-memory Task CRUD.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## Run

```bash
uvicorn app.main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- Health: `GET /health`

## Day 1 endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Liveness check |
| POST | `/api/v1/tasks/` | Create a task |
| GET | `/api/v1/tasks/` | List tasks |
| GET | `/api/v1/tasks/{task_id}` | Get one task |
| PATCH | `/api/v1/tasks/{task_id}` | Partial update |
| DELETE | `/api/v1/tasks/{task_id}` | Delete a task |

Required fields such as `title`, `status`, and `priority` reject JSON `null` on PATCH. `description` and `due_date` may be cleared with `null`.

## Day 3 authentication and authorization
## Day 4 is in this branch

- `POST /api/v1/auth/register`, `/login`, `/refresh`, `/logout`, `/change-password`
- `GET/PATCH /api/v1/users/me`; user administration is restricted to active admins.
- Workspace changes are restricted to the owner; task reads and writes require membership, with writes limited to owners and editors.
- Access and refresh JWTs use distinct token types. Refresh tokens rotate atomically and are revoked after password changes.
- Interactive API docs: http://127.0.0.1:8000/docs

## Day 6 label and comment management

- Labels are scoped to a project. Their names must be unique within that project; the same name can be used in a different project.
- Labels can be listed, created, updated, deleted, and attached to or detached from tasks in their project.
- Comments can be listed with pagination and created on tasks. Authors can edit or delete their comments; workspace owners and system admins can moderate comments.
- Label and comment operations use the workspace role checks and centralized conflict/error responses.
