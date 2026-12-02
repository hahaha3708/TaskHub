# TaskHub

Task management API built with FastAPI, SQLAlchemy async, MySQL, and Redis.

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

Protected endpoints use the Bearer access token. In Swagger UI, click **Authorize** and enter the access token returned by login.

## Run the full stack with Docker

Copy `.env.example` to `.env`, set a private `SECRET_KEY` and database passwords, then run:

```bash
docker compose up --build
```

The app waits for MySQL and Redis health checks, runs Alembic migrations, and serves on `http://127.0.0.1:8000`. Set `APP_PORT` to change the host port. Persistent Docker volumes hold MySQL and Redis data.

To stop the services, run `docker compose down`. Add `-v` only when you intend to remove the persisted database and cache data.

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

## Day 7 task search, filtering, pagination, and cache

The project task list supports repeated `status` and `priority` filters, `assignee_id`, pagination with `page` and `limit`, and case-insensitive search with `q` across task titles and descriptions. Filtered pages are cached in Redis using `REDIS_URL` and `TASK_CACHE_TTL_SECONDS`; task and label changes invalidate the affected project's cached pages. If Redis is unavailable, requests continue against the database without caching.

## Day 8 background notifications and API docs

When a task is assigned or reassigned, FastAPI schedules creation of an in-app notification after sending the task response. The notification is persisted in MySQL and belongs to its recipient.

- `GET /api/v1/notifications/me` lists the signed-in user's notifications with pagination.
- `PATCH /api/v1/notifications/{notification_id}/read` marks one of the signed-in user's notifications as read.
- Swagger UI is available at `/docs`; OpenAPI JSON is available at `/api/v1/openapi.json`.

The Docker setup runs the API, MySQL 8.4, and Redis 7. Alembic migrations run when the API container starts.
## Day 6 label and comment management

- Labels are scoped to a project. Their names must be unique within that project; the same name can be used in a different project.
- Labels can be listed, created, updated, deleted, and attached to or detached from tasks in their project.
- Comments can be listed with pagination and created on tasks. Authors can edit or delete their comments; workspace owners and system admins can moderate comments.
- Label and comment operations use the workspace role checks and centralized conflict/error responses.
