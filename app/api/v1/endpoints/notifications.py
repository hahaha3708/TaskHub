from fastapi import APIRouter

from app.dependencies import (
    CurrentUser,
    NotificationId,
    NotificationServiceDep,
    PaginationDep,
)
from app.models.notification import Notification
from app.schemas.base import PaginatedResponse
from app.schemas.notification import NotificationResponse

router = APIRouter()


@router.get("/me", response_model=PaginatedResponse[NotificationResponse])
async def list_my_notifications(
    current_user: CurrentUser,
    pagination: PaginationDep,
    service: NotificationServiceDep,
) -> PaginatedResponse[NotificationResponse]:
    return await service.list_for_user(current_user.id, pagination)


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_read(
    notification_id: NotificationId,
    current_user: CurrentUser,
    service: NotificationServiceDep,
) -> Notification:
    return await service.mark_read(notification_id, current_user.id)
