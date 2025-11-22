from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.deps import get_db
from app.auth import verify_token

from app.orders.schemas import (
    OrderCreate, OrderOut, OrderUpdate, OrderConfirm, OrderInfoByMonth
)
from app.orders.service import order_service

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_token)])
async def create_order(
    order_data: OrderCreate,
    session: AsyncSession = Depends(get_db),
):
    """
    Створити нове замовлення.
    """
    return await order_service.create(session, order_data)


@router.get("/", response_model=List[OrderOut], dependencies=[Depends(verify_token)])
async def get_all_orders(
    session: AsyncSession = Depends(get_db)
):
    """
    Отримати список всіх замовлень (сортування за датою).
    """
    return await order_service.get_all(session)


@router.get("/{order_id}", response_model=OrderOut, dependencies=[Depends(verify_token)])
async def get_order(
    order_id: UUID,
    session: AsyncSession = Depends(get_db)
):
    """
    Отримати замовлення за ID.
    """
    order = await order_service.get(session, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    return order


@router.patch("/{order_id}", response_model=OrderOut, dependencies=[Depends(verify_token)])
async def update_order(
    order_id: UUID,
    order_data: OrderUpdate,
    session: AsyncSession = Depends(get_db)
):
    """
    Оновити замовлення (з перерахунком суми, якщо змінилися товари).
    """
    updated_order = await order_service.patch(session, order_id, order_data)
    if not updated_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    return updated_order


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(verify_token)])
async def delete_order(
    order_id: UUID,
    session: AsyncSession = Depends(get_db)
):
    """
    Видалити замовлення.
    """
    await order_service.delete(session, order_id)
    return None


@router.post("/{order_id}/confirm", status_code=status.HTTP_200_OK, dependencies=[Depends(verify_token)])
async def confirm_order(
    order_id: UUID,
    confirm_data: OrderConfirm,
    session: AsyncSession = Depends(get_db)
):
    """
    Підтвердити замовлення (призначити менеджера).
    """
    await order_service.confirm(session, order_id, confirm_data)
    return {"detail": "Order confirmed successfully"}


@router.get("/manager/{manager_id}", response_model=List[OrderOut], dependencies=[Depends(verify_token)])
async def get_orders_by_manager(
    manager_id: UUID,
    session: AsyncSession = Depends(get_db)
):
    """
    Отримати всі замовлення конкретного менеджера.
    """
    return await order_service.get_all_for_manager(session, manager_id)


@router.get("/manager/{manager_id}/{year}/{month}", response_model=List[OrderOut], dependencies=[Depends(verify_token)])
async def get_orders_by_manager_and_month(
    manager_id: UUID,
    year: int,
    month: int,
    session: AsyncSession = Depends(get_db)
):
    """
    Отримати замовлення менеджера за конкретний місяць.
    """
    return await order_service.get_all_for_manager_by_month(session, manager_id, month, year)


@router.get("/archive/{year}/{month}", response_model=List[OrderOut], dependencies=[Depends(verify_token)])
async def get_all_orders_by_month(
    year: int,
    month: int,
    session: AsyncSession = Depends(get_db)
):
    """
    Отримати всі замовлення магазину за вказаний місяць.
    """
    return await order_service.get_all_by_month(session, month, year)


@router.get("/stats/{year}/{month}", response_model=OrderInfoByMonth, dependencies=[Depends(verify_token)])
async def get_month_stats(
    year: int,
    month: int,
    session: AsyncSession = Depends(get_db)
):
    """
    Отримати агреговану статистику (сума та кількість) за місяць.
    """
    return await order_service.get_info_by_month(session, month, year)