from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import TaskListCache
from app.core import messages
from app.core.exceptions import ConflictException
from app.models.label import Label
from app.repositories.label import LabelRepository
from app.schemas.base import PaginatedResponse, PaginationParams
from app.schemas.label import LabelCreate, LabelResponse, LabelUpdate


class LabelService:
    def __init__(
        self,
        session: AsyncSession,
        repository: LabelRepository | None = None,
        cache: TaskListCache | None = None,
    ) -> None:
        self.session = session
        self.repository = repository or LabelRepository(session)
        self.cache = cache or TaskListCache(None)

    async def create_label(self, project_id: int, payload: LabelCreate) -> Label:
        try:
            label = await self.repository.create(project_id, payload)
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictException(messages.LABEL_ALREADY_EXISTS) from exc
        return label

    async def list_labels(
        self, project_id: int, pagination: PaginationParams
    ) -> PaginatedResponse[LabelResponse]:
        items, total = await self.repository.list_by_project(project_id, pagination)
        return PaginatedResponse[LabelResponse](
            items=[LabelResponse.model_validate(label) for label in items],
            total=total,
            page=pagination.page,
            limit=pagination.limit,
        )

    async def update_label(self, label: Label, payload: LabelUpdate) -> Label:
        try:
            updated = await self.repository.update(label, payload)
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictException(messages.LABEL_ALREADY_EXISTS) from exc
        return updated

    async def delete_label(self, label: Label) -> None:
        project_id = label.project_id
        await self.repository.delete(label)
        await self.session.commit()
        await self.cache.invalidate_project(project_id)
