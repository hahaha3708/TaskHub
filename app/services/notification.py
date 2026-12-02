import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import messages
from app.core.exceptions import NotFoundException
from app.db.session import async_session_factory
from app.models.enums import NotificationType
from app.models.notification import Notification
from app.repositories.notification import NotificationRepository
from app.schemas.base import PaginatedResponse, PaginationParams
from app.schemas.notification import NotificationResponse

logger = logging.getLogger("taskhub.notifications")


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = NotificationRepository(session)

    async def list_for_user(
        self, user_id: int, pagination: PaginationParams
    ) -> PaginatedResponse[NotificationResponse]:
        items, total = await self.repository.list_for_user(user_id, pagination)
        return PaginatedResponse[NotificationResponse](
            items=[NotificationResponse.model_validate(item) for item in items],
            total=total,
            page=pagination.page,
            limit=pagination.limit,
        )

    async def mark_read(self, notification_id: int, user_id: int) -> Notification:
        notification = await self.repository.get_for_user(notification_id, user_id)
        if notification is None:
            raise NotFoundException(messages.NOTIFICATION_NOT_FOUND)
        return await self.repository.mark_read(notification)


async def create_task_assignment_notification(
    *, recipient_id: int, task_id: int, task_title: str
) -> None:
    """Persist an assignment notification after the task API response completes."""
    try:
        async with async_session_factory() as session:
            session.add(
                Notification(
                    recipient_id=recipient_id,
                    task_id=task_id,
                    notification_type=NotificationType.TASK_ASSIGNED,
                    message=f"You were assigned to task: {task_title}",
                )
            )
            await session.commit()
    except Exception:
        logger.exception(
            "Failed to create task assignment notification for task %s", task_id
        )
