from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis.asyncio import Redis

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.error_handlers import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.db.session import engine

logger = get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
    app.state.redis = redis_client
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)
    try:
        yield
    finally:
        await redis_client.aclose()
        await engine.dispose()
        logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "TaskHub API for workspaces, projects, tasks, labels, comments, "
        "and assignment notifications. Use the Authorize button to provide "
        "a Bearer access token for protected endpoints."
    ),
    openapi_url="/api/v1/openapi.json",
    openapi_tags=[
        {"name": "System", "description": "Health and service status."},
        {
            "name": "Auth",
            "description": "Registration, login, token rotation, and logout.",
        },
        {"name": "Users", "description": "User profiles and administrator operations."},
        {
            "name": "Workspaces",
            "description": "Workspace membership and access control.",
        },
        {"name": "Projects", "description": "Projects within a workspace."},
        {"name": "Tasks", "description": "Tasks, filtering, assignment, and labels."},
        {"name": "Labels", "description": "Project-scoped task labels."},
        {"name": "Comments", "description": "Comments on tasks."},
        {
            "name": "Notifications",
            "description": "Task assignment notifications for the current user.",
        },
    ],
    swagger_ui_parameters={"persistAuthorization": True},
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(
    api_router,
    prefix="/api/v1",
    responses={
        401: {
            "description": "Missing or invalid Bearer access token.",
            "headers": {
                "WWW-Authenticate": {
                    "description": "Authentication scheme challenge.",
                    "schema": {"type": "string"},
                }
            },
        },
        403: {"description": "The current user lacks permission for this resource."},
        404: {"description": "The requested resource was not found."},
        409: {"description": "The request conflicts with existing data or state."},
        422: {"description": "Request validation failed."},
    },
)


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
