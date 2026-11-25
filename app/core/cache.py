import hashlib
import json

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("taskhub.cache")


class TaskListCache:
    """Best-effort Redis cache for a project's filtered task pages."""

    def __init__(self, client: Redis | None) -> None:
        self.client = client

    @staticmethod
    def fingerprint(query: dict[str, object]) -> str:
        serialized = json.dumps(query, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    async def get(
        self, project_id: int, fingerprint: str
    ) -> tuple[str | None, int | None]:
        client = self.client
        if client is None:
            return None, None
        try:
            version = await self._get_version(project_id)
            value = await client.get(self._page_key(project_id, version, fingerprint))
            return value, version
        except RedisError as exc:
            logger.debug("Task cache read failed: %s", exc)
            return None, None

    async def set(
        self,
        project_id: int,
        fingerprint: str,
        value: str,
        version: int | None,
    ) -> None:
        client = self.client
        if client is None or version is None:
            return
        try:
            await client.set(
                self._page_key(project_id, version, fingerprint),
                value,
                ex=settings.task_cache_ttl_seconds,
            )
        except RedisError as exc:
            logger.debug("Task cache write failed: %s", exc)

    async def invalidate_project(self, project_id: int) -> None:
        client = self.client
        if client is None:
            return
        try:
            await client.incr(self._version_key(project_id))
        except RedisError as exc:
            logger.debug("Task cache invalidation failed: %s", exc)

    async def _get_version(self, project_id: int) -> int:
        if self.client is None:
            return 0
        value = await self.client.get(self._version_key(project_id))
        return int(value) if value is not None else 0

    @staticmethod
    def _version_key(project_id: int) -> str:
        return f"taskhub:project:{project_id}:tasks:version"

    @staticmethod
    def _page_key(project_id: int, version: int, fingerprint: str) -> str:
        return f"taskhub:project:{project_id}:tasks:v{version}:{fingerprint}"
