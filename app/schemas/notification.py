from datetime import datetime

from app.models.enums import NotificationType
from app.schemas.base import BaseResponseSchema


class NotificationResponse(BaseResponseSchema):
    id: int
    recipient_id: int
    task_id: int
    notification_type: NotificationType
    message: str
    read_at: datetime | None
    created_at: datetime
