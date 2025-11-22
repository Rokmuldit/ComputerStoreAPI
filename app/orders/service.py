from uuid import UUID
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, extract, func
from app.orders.models import Order
from app.product.models import Product
from app.orders.schemas import (OrderCreate, OrderOut, OrderItemSchema,
                                OrderUpdate, OrderConfirm, OrderInfoByMonth)
from decimal import Decimal
from fastapi import HTTPException, status


class OrderService:
    async def _prepare_order_items(
            self,
            session: AsyncSession,
            items_in: List[OrderItemSchema]
    ) -> Tuple[List[Dict[str, Any]], Decimal]:
        """
        Приймає список ID та кількості.
        Повертає:
        1. Список словників для запису в JSONB (з фіксацією назви та ціни).
        2. Загальну суму замовлення.
        """
        if not items_in:
            return [], Decimal(0)

        product_ids = [item.product_id for item in items_in]

        query = select(Product).where(Product.id.in_(product_ids))
        result = await session.execute(query)
        products_db = result.scalars().all()

        products_map = {p.id: p for p in products_db}

        json_items = []
        total_amount = Decimal(0)

        for item in items_in:
            product = products_map.get(item.product_id)

            if not product:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product with id {item.product_id} not found"
                )

            if product.quantity < item.quantity:
                raise HTTPException(detail=f"Not enough stock for {product.name}", status_code=status.HTTP_400_BAD_REQUEST)

            line_total = product.price * item.quantity
            total_amount += line_total

            json_items.append({
                "product_id": str(product.id),
                "quantity": item.quantity,
                "price": float(product.price),
                "name": product.name,
                "product_type": product.product_type
            })

        return json_items, total_amount

    async def create(self, session: AsyncSession, order_data: OrderCreate) -> OrderOut:
        """
        Створення замовлення з розрахунком суми.
        """
        json_items, total_amount = await self._prepare_order_items(session, order_data.items)

        new_order = Order(
            first_name=order_data.first_name,
            last_name=order_data.last_name,
            patronymic=order_data.patronymic,
            phone_number=order_data.phone_number,
            items=json_items,
            total_amount=total_amount,
            is_paid=False
        )

        session.add(new_order)
        await session.commit()
        await session.refresh(new_order)

        return OrderOut.model_validate(new_order)

    async def get(self, session: AsyncSession, order_id: UUID) -> Optional[OrderOut]:
        query = select(Order).where(Order.id == order_id)
        result = await session.execute(query)
        order = result.scalar_one_or_none()

        if not order:
            return None

        return OrderOut.model_validate(order)

    async def get_all(self, session: AsyncSession) -> List[OrderOut]:
        query = select(Order).order_by(Order.created_at.desc())
        result = await session.execute(query)
        orders = result.scalars().all()
        return [OrderOut.model_validate(o) for o in orders]

    async def patch(
            self,
            session: AsyncSession,
            order_id: UUID,
            order_data: OrderUpdate
    ) -> Optional[OrderOut]:
        """
        Оновлення замовлення. Якщо змінюються товари, перераховуємо суму.
        """
        query = select(Order).where(Order.id == order_id)
        result = await session.execute(query)
        order = result.scalar_one_or_none()

        if not order:
            return None

        update_data = order_data.model_dump(exclude_unset=True)

        if 'items' in update_data:
            new_items_schema = order_data.items
            json_items, total_amount = await self._prepare_order_items(session, new_items_schema)

            order.items = json_items
            order.total_amount = total_amount

            del update_data['items']
            if 'total_amount' in update_data:
                del update_data['total_amount']

        for key, value in update_data.items():
            setattr(order, key, value)

        await session.commit()
        await session.refresh(order)

        return OrderOut.model_validate(order)

    async def delete(self, session: AsyncSession, order_id: UUID) -> None:
        query = select(Order).where(Order.id == order_id)
        result = await session.execute(query)
        order = result.scalar_one_or_none()

        if order:
            await session.delete(order)
            await session.commit()

    async def confirm(self, session: AsyncSession, order_id: UUID, confirm_data: OrderConfirm) -> None:
        """
        Підтвердження замовлення зі списанням товару.
        """
        query = select(Order).where(Order.id == order_id)
        result = await session.execute(query)
        order = result.scalar_one_or_none()

        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        if order.is_paid:
            raise HTTPException(status_code=400, detail="Order is already confirmed and paid")

        items_map = {item['product_id']: item['quantity'] for item in order.items}
        product_ids = list(items_map.keys())

        products_query = select(Product).where(Product.id.in_(product_ids)).with_for_update()
        products_result = await session.execute(products_query)
        products = products_result.scalars().all()

        if len(products) != len(product_ids):
            raise HTTPException(status_code=400, detail="Some products from order were not found in DB")

        for product in products:
            qty_to_reduce = items_map[str(product.id)]

            if product.quantity < qty_to_reduce:
                raise HTTPException(
                    status_code=400,
                    detail=f"Not enough stock for product '{product.name}'. Available: {product.quantity}, Required: {qty_to_reduce}"
                )

            product.quantity -= qty_to_reduce

        order.manager_id = confirm_data.manager_id
        order.is_paid = True

        await session.commit()

    async def get_all_for_manager(self, session: AsyncSession, manager_id: UUID) -> List[OrderOut]:
        """
        Всі замовлення конкретного менеджера.
        """
        query = select(Order).where(Order.manager_id == manager_id).order_by(Order.created_at.desc())
        result = await session.execute(query)
        orders = result.scalars().all()
        return [OrderOut.model_validate(o) for o in orders]

    async def get_all_for_manager_by_month(
        self,
        session: AsyncSession,
        manager_id: UUID,
        month: int,
        year: int
    ) -> List[OrderOut]:
        """
        Замовлення менеджера за конкретний місяць.
        """
        query = select(Order).where(
            Order.manager_id == manager_id,
            extract('month', Order.created_at) == month,
            extract('year', Order.created_at) == year
        )
        result = await session.execute(query)
        orders = result.scalars().all()
        return [OrderOut.model_validate(o) for o in orders]

    async def get_all_by_month(self, session: AsyncSession, month: int, year: int) -> List[OrderOut]:
        """
        Всі замовлення магазину за місяць.
        """
        query = select(Order).where(
            extract('month', Order.created_at) == month,
            extract('year', Order.created_at) == year
        )
        result = await session.execute(query)
        orders = result.scalars().all()
        return [OrderOut.model_validate(o) for o in orders]

    async def get_info_by_month(self, session: AsyncSession, month: int, year: int) -> OrderInfoByMonth:
        """
        Агрегована статистика за місяць (сума продажів та кількість замовлень).
        """
        query = select(
            func.sum(Order.total_amount).label("total_amount"),
            func.count(Order.id).label("total_orders")
        ).where(
            extract('month', Order.created_at) == month,
            extract('year', Order.created_at) == year
        )

        result = await session.execute(query)
        data = result.one()  # Поверне кортеж (sum, count)

        total_amount = data.total_amount if data.total_amount else Decimal(0)
        total_orders = data.total_orders if data.total_orders else 0

        return OrderInfoByMonth(
            month=month,
            year=year,
            total_amount=total_amount,
            total_orders=total_orders
        )

order_service = OrderService()