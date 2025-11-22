from uuid import UUID
from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.store_manager.models import StoreManager
from app.store_manager.schemas import StoreManagerCreate, StoreManagerOut, StoreManagerUpdate
from app.store_manager.enums import Role

class ManagerService:
    def _map_to_out(self, manager: StoreManager) -> StoreManagerOut:
        return StoreManagerOut(
            id=manager.id,
            name=manager.name,
            surname=manager.surname,
            patronymic=manager.patronymic,
            phone_number=manager.phone_number,
            date_of_birth=manager.date_of_birth.strftime("%Y-%m-%d"),
            role=Role.to_string(manager.role)
        )

    async def create(self, session: AsyncSession, data: StoreManagerCreate) -> StoreManagerOut:
        try:
            dob = datetime.strptime(data.date_of_birth, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Неправильний формат дати. Очікується YYYY-MM-DD")

        new_manager = StoreManager(
            name=data.name,
            surname=data.surname,
            patronymic=data.patronymic,
            phone_number=data.phone_number,
            date_of_birth=dob,
            role=data.role
        )

        session.add(new_manager)
        await session.commit()
        await session.refresh(new_manager)

        return self._map_to_out(new_manager)

    async def get(self, session: AsyncSession, manager_id: UUID) -> Optional[StoreManagerOut]:
        query = select(StoreManager).where(StoreManager.id == manager_id)
        result = await session.execute(query)
        manager = result.scalar_one_or_none()

        if not manager:
            return None

        return self._map_to_out(manager)

    async def get_all(self, session: AsyncSession) -> List[StoreManagerOut]:
        query = select(StoreManager)
        result = await session.execute(query)
        managers = result.scalars().all()

        return [self._map_to_out(manager) for manager in managers]

    async def patch(
            self,
            session: AsyncSession,
            manager_id: UUID,
            data: StoreManagerUpdate
    ) -> Optional[StoreManagerOut]:

        query = select(StoreManager).where(StoreManager.id == manager_id)
        result = await session.execute(query)
        manager = result.scalar_one_or_none()

        if not manager:
            return None

        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            if key == "date_of_birth":
                try:
                    value = datetime.strptime(value, "%Y-%m-%d").date()
                except ValueError:
                    raise ValueError("Неправильний формат дати. Очікується YYYY-MM-DD")

            setattr(manager, key, value)

        await session.commit()
        await session.refresh(manager)

        return self._map_to_out(manager)

    async def delete(self, session: AsyncSession, manager_id: UUID) -> bool:
        query = select(StoreManager).where(StoreManager.id == manager_id)
        result = await session.execute(query)
        manager = result.scalar_one_or_none()

        if not manager:
            return False

        await session.delete(manager)
        await session.commit()
        return True

manager_service = ManagerService()
