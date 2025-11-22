from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from app.deps import get_db
from app.auth import verify_token
from app.store_manager.schemas import StoreManagerCreate, StoreManagerOut, StoreManagerUpdate
from app.store_manager.service import manager_service

router = APIRouter(
    prefix="/managers",
    tags=["Store Managers"]
)

@router.post("/", response_model=StoreManagerOut, status_code=status.HTTP_201_CREATED)
async def create_manager(
        manager_data: StoreManagerCreate,
        session: AsyncSession = Depends(get_db),
        user_payload: dict = Depends(verify_token)
):
    """
    Створення нового менеджера.
    """
    try:
        return await manager_service.create(session, manager_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[StoreManagerOut])
async def get_all_managers(
        session: AsyncSession = Depends(get_db),
        user_payload: dict = Depends(verify_token)
):
    """
    Отримання списку всіх менеджерів.
    """
    return await manager_service.get_all(session)


@router.get("/{manager_id}", response_model=StoreManagerOut)
async def get_manager(
        manager_id: UUID,
        session: AsyncSession = Depends(get_db),
        user_payload: dict = Depends(verify_token)
):
    """
    Отримання конкретного менеджера за його ID.
    """
    manager = await manager_service.get(session, manager_id)
    if not manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manager not found"
        )
    return manager


@router.patch("/{manager_id}", response_model=StoreManagerOut)
async def patch_manager(
        manager_id: UUID,
        manager_data: StoreManagerUpdate,
        session: AsyncSession = Depends(get_db),
        user_payload: dict = Depends(verify_token)
):
    """
    Часткове оновлення даних менеджера.
    """
    try:
        updated_manager = await manager_service.patch(session, manager_id, manager_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    if not updated_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manager not found"
        )

    return updated_manager


@router.delete("/{manager_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_manager(
        manager_id: UUID,
        session: AsyncSession = Depends(get_db),
        user_payload: dict = Depends(verify_token)
):
    """
    Видалення менеджера.
    """
    is_deleted = await manager_service.delete(session, manager_id)

    if not is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manager not found"
        )

    return None