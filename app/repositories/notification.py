from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification
from app.schemas.base import PaginationParams


class NotificationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_for_user(
        self, user_id: int, pagination: PaginationParams
    ) -> tuple[list[Notification], int]:
        condition = Notification.recipient_id == user_id
        total = await self.session.scalar(
            select(func.count(Notification.id)).where(condition)
        )
        statement = (
            select(Notification)
            .where(condition)
            .order_by(Notification.created_at.desc(), Notification.id.desc())
            .offset(pagination.offset)
            .limit(pagination.limit)
        )
        result = await self.session.execute(statement)
        return list(result.scalars().all()), int(total or 0)

    async def get_for_user(
        self, notification_id: int, user_id: int
    ) -> Notification | None:
        statement = select(Notification).where(
            Notification.id == notification_id,
            Notification.recipient_id == user_id,
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def mark_read(self, notification: Notification) -> Notification:
        if notification.read_at is None:
            notification.read_at = datetime.now(UTC)
            await self.session.commit()
            await self.session.refresh(notification)
        return notification
